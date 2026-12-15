import contextvars
import datetime
import inspect
import logging
import typing
import uuid

import sqlalchemy
from uoishelpers.dataloaders.IDLoader import IDLoader

T = typing.TypeVar('T', bound=IDLoader)
logger = logging.getLogger(__name__)

# Seznam chyb aktualni operace (GraphQL request). Nastavuje ho SessionCommitExtension;
# neprazdny seznam znamena rollback cele operace.
operation_errors: contextvars.ContextVar[list | None] = contextvars.ContextVar('operation_errors', default=None)


class ServiceExceptionWithCode(Exception):
    def __init__(self, msg: str, code: typing.Union[str, int] = 'unknown', location: str | None = None):
        super().__init__(msg)
        self.code = code
        self.location = location


class BaseCreateProtocol(typing.Protocol):
    id: uuid.UUID | None
    rbacobject_id: uuid.UUID | None
    createdby_id: uuid.UUID | None


class BaseUpdateProtocol(typing.Protocol):
    id: uuid.UUID
    lastchange: datetime.datetime
    rbacobject_id: uuid.UUID | None
    changedby_id: uuid.UUID | None


class BaseDeleteProtocol(typing.Protocol):
    id: uuid.UUID
    lastchange: datetime.datetime
    rbacobject_id: uuid.UUID | None


async def maybe_await(value):
    if inspect.isawaitable(value):
        return await value
    return value


def filter_kwargs_for_callable(callable_, kwargs: dict):
    target = callable_
    if inspect.isclass(callable_):
        target = callable_.__init__

    signature = inspect.signature(target)
    parameters = signature.parameters
    accepts_kwargs = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in parameters.values())
    if accepts_kwargs:
        return kwargs
    return {key: value for key, value in kwargs.items() if key in parameters}


class BaseService(typing.Generic[T]):
    @classmethod
    async def getLoader(cls, ctx) -> T:
        raise NotImplementedError('getLoader method must be implemented by subclass of BaseService')

    @classmethod
    def EnsureId(cls, ctx, entity: BaseCreateProtocol) -> BaseCreateProtocol:
        if entity.id is None:
            entity.id = uuid.uuid4()
        return entity

    @classmethod
    async def Model(cls, ctx, **attributes) -> typing.Any:
        loader = await cls.getLoader(ctx)
        model = loader.getModel()(**attributes)
        return model

    @classmethod
    async def Create(cls, ctx, entity, extraAttributes=None) -> typing.Any:
        extraAttributes = extraAttributes or {}
        loader = await cls.getLoader(ctx)
        entity_with_id = cls.EnsureId(ctx, entity)
        return await loader.insert(entity=entity_with_id, extraAttributes=extraAttributes)

    @classmethod
    async def ReadById(cls, ctx, id) -> typing.Any:
        loader = await cls.getLoader(ctx)
        return await loader.load(id)

    @classmethod
    async def ReadPage(cls, ctx, skip: int = 0, limit: int = 10, where: typing.Any = None, orderby: str = None, desc: bool = None, extendedfilter: dict = None) -> list[typing.Any]:
        loader = await cls.getLoader(ctx)
        return await loader.page(skip=skip, limit=limit, where=where, orderby=orderby, desc=desc, extendedfilter=extendedfilter)

    @classmethod
    async def Update(cls, ctx, entity, extraValues=None) -> typing.Any:
        extraValues = extraValues or {}
        loader = await cls.getLoader(ctx)
        if getattr(entity, 'lastchange', None) is None:
            current = await loader.load(entity.id)
            if current is not None:
                entity.lastchange = current.lastchange
        result = await loader.update(entity=entity, extraValues=extraValues)
        if result is None:
            db_model = getattr(cls, 'dbModel', None)
            if db_model is not None:
                # Fresh DB read (bypasses dataloader cache) to get conflict info
                stmt = sqlalchemy.select(db_model).where(db_model.id == entity.id)
                rows = await loader.execute_select(stmt)
                if rows:
                    current = rows[0]
                    changedby = getattr(current, 'changedby_id', 'unknown')
                    when = getattr(current, 'lastchange', 'unknown')
                    raise ServiceExceptionWithCode(
                        f'Record was already modified by user {changedby} at {when}',
                        code='cb30622e-9cfb-48b9-bda9-3099eb458311',
                        location='Update',
                    )
            raise ServiceExceptionWithCode(
                'Entity was changed meanwhile or does not exist (lastchange mismatch)',
                code='cb30622e-9cfb-48b9-bda9-3099eb458311',
                location='Update',
            )
        return result

    @classmethod
    async def Delete(cls, ctx, entity) -> typing.Any:
        loader = await cls.getLoader(ctx)
        # optimisticky zamek jako u Update; vstup bez lastchange (napr. CLI) se nekontroluje
        lastchange = getattr(entity, 'lastchange', None)
        if lastchange is not None:
            row = await loader.load(entity.id)
            if row is None:
                raise ServiceExceptionWithCode('Entity not found', code='c075c6f0-61ab-49aa-9d5f-2d13379db46c', location='Delete')
            if row.lastchange != lastchange:
                raise ServiceExceptionWithCode('Entity was changed meanwhile (lastchange mismatch)', code='2d42b4fb-302f-4280-8e75-cc08eddfe9a2', location='Delete')
        return await loader.delete(entity.id)

    @classmethod
    async def ExecuteServiceMethod(cls, coroutine, *, Error, OK=lambda result: result, allow_none: bool = False):
        result = None
        try:
            result = await coroutine
            if result is None and not allow_none:
                return await cls.call_error_callback(
                    Error,
                    msg="Record not found or optimistic lock mismatch (lastchange)",
                    code='record-not-found',
                )
            return await cls.call_callback(OK, result)

        except sqlalchemy.exc.SQLAlchemyError as e:
            logger.exception("Database service operation failed")
            return await cls.call_error_callback(
                Error,
                msg=f"Database error: {e} code({getattr(e, 'code', 'unknown')})",
                exception=e,
                code=getattr(e, 'code', 'unknown'),
            )

        except ServiceExceptionWithCode as e:
            return await cls.call_error_callback(
                Error,
                msg=f"Service error: {e} code({e.code})",
                exception=e,
                code=e.code,
            )

        except Exception as e:
            code = getattr(e, 'code', 'unknown')
            tb = e.__traceback__
            filename = None
            lineno = None
            if tb is not None:
                while tb.tb_next:
                    tb = tb.tb_next
                filename = tb.tb_frame.f_code.co_filename
                lineno = tb.tb_lineno
            logger.exception("Unexpected service operation failure (code=%s)", code)
            return await cls.call_error_callback(
                Error,
                msg=f"Unexpected service error: {type(e).__name__}: {e} code({code})",
                code=code,
                filename=filename,
                lineno=lineno,
                exception=e,
            )

    @classmethod
    async def call_error_callback(cls, Error, *, msg, code, exception=None, filename=None, lineno=None):
        # Chyba se vraci jako typovy error objekt (zadna vyjimka), proto ji je nutne
        # zapsat do chyb operace, jinak by SessionCommitExtension castecne zmeny commitla.
        errors = operation_errors.get()
        if errors is not None:
            errors.append({'msg': msg, 'code': code, '_input': {}})
        return await cls.call_callback(Error, msg=msg, exception=exception, code=code, filename=filename, lineno=lineno)

    @classmethod
    async def call_callback(cls, callback, *args, **kwargs):
        safe_kwargs = filter_kwargs_for_callable(callback, kwargs)
        result = callback(*args, **safe_kwargs)
        return await maybe_await(result)

    @classmethod
    async def CreateError(cls, *, ErrorClass, code, location, msg, _input=None, _entity=None, exception=None, filename=None, lineno=None, extraParams=None):
        _entity = await maybe_await(_entity() if callable(_entity) else _entity)
        location_text = location if filename is None or lineno is None else f'{location} (File {filename}, line {lineno})'
        params = {
            'code': code,
            'location': location_text,
            'msg': msg,
            '_input': _input,
            '_entity': _entity,
            **(extraParams or {}),
        }
        safe_params = filter_kwargs_for_callable(ErrorClass, params)
        return ErrorClass(**safe_params)

    @classmethod
    def CreateErrorCallback(cls, *, ErrorClass, **predefinedParams):
        async def result(**args):
            allParams = {**predefinedParams, **args}
            return await cls.CreateError(ErrorClass=ErrorClass, **allParams)
        return result
