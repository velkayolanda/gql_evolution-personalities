import typing

import strawberry
from uoishelpers.gqlpermissions import OnlyForAuthentized
from uoishelpers.gqlpermissions.LoadDataExtension import LoadDataExtension
from uoishelpers.gqlpermissions.RbacProviderExtension import RbacProviderExtension
from uoishelpers.gqlpermissions.UserAccessControlExtension import UserAccessControlExtension
from uoishelpers.gqlpermissions.UserRoleProviderExtension import UserRoleProviderExtension
from uoishelpers.resolvers import (
    DeleteError,
    InsertError,
    InputModelMixin,
    PageResolver,
    UpdateError,
    VectorResolver,
    ScalarResolver,
    createInputs2,
)
import datetime

from src.GraphTypeDefinitions.ApplicationInfo import ApplicationInfo
from src.GraphTypeDefinitions.BaseGQLModel import BaseGQLModel, IDType


@createInputs2
class EducationTypeInputFilter:
    name: str
    parent_id: IDType
    id: IDType


EducationTypeGQLModelRef = typing.Annotated[
    "EducationTypeGQLModel",
    strawberry.lazy(".EducationTypeGQLModel"),
]


@strawberry.federation.type(
    description="Education type catalog node (tree). Examples: Bakalářské studium, Magisterské studium.",
    keys=["id"],
)
class EducationTypeGQLModel(BaseGQLModel):
    LoaderName = "EducationTypeModel"

    name: typing.Optional[str] = strawberry.field(
        default=None,
        description="Name of the education type, e.g. Bakalářské studium",
        permission_classes=[OnlyForAuthentized],
    )
    name_en: typing.Optional[str] = strawberry.field(
        default=None,
        description="English name of the education type",
        permission_classes=[OnlyForAuthentized],
    )
    path: typing.Optional[str] = strawberry.field(
        default=None,
        description="Materialized path for tree traversal",
        permission_classes=[OnlyForAuthentized],
    )
    parent_id: typing.Optional[IDType] = strawberry.field(
        default=None,
        description="Self-referencing FK → EducationTypeGQLModel; null = root node; use educationTypeById(id: parent_id) to resolve",
        permission_classes=[OnlyForAuthentized],
    )

    parent: typing.Optional[EducationTypeGQLModelRef] = strawberry.field(
        description="Parent education type node",
        permission_classes=[OnlyForAuthentized],
        resolver=ScalarResolver[EducationTypeGQLModelRef](fkey_field_name="parent_id"),
    )

    children: typing.List[EducationTypeGQLModelRef] = strawberry.field(
        description="Child education type nodes",
        permission_classes=[OnlyForAuthentized],
        resolver=VectorResolver[EducationTypeGQLModelRef](
            fkey_field_name="parent_id",
            whereType=EducationTypeInputFilter,
        ),
    )


@strawberry.interface(description="EducationType queries")
class EducationTypeQuery:
    education_type_by_id: typing.Optional[EducationTypeGQLModel] = strawberry.field(
        description="Get an education type by id",
        permission_classes=[OnlyForAuthentized],
        resolver=EducationTypeGQLModel.load_with_loader,
    )
    education_type_page: typing.List[EducationTypeGQLModel] = strawberry.field(
        description="Get a page of education types",
        permission_classes=[OnlyForAuthentized],
        resolver=PageResolver[EducationTypeGQLModel](whereType=EducationTypeInputFilter),
    )


@strawberry.input(description="Input for creating an EducationType")
class EducationTypeInsertGQLModel(InputModelMixin):
    getLoader = EducationTypeGQLModel.getLoader

    name: typing.Optional[str] = strawberry.field(description="Name of the education type", default=None)
    name_en: typing.Optional[str] = strawberry.field(description="English name", default=None)
    parent_id: typing.Optional[IDType] = strawberry.field(description="Parent node id", default=None)
    id: typing.Optional[IDType] = strawberry.field(description="Explicit id (optional)", default=None)
    createdby_id: strawberry.Private[IDType] = None
    rbacobject_id: strawberry.Private[IDType] = None


@strawberry.input(description="Input for updating an EducationType")
class EducationTypeUpdateGQLModel:
    id: IDType = strawberry.field(description="Id of the record to update")
    lastchange: datetime.datetime = strawberry.field(description="Optimistic locking timestamp")
    name: typing.Optional[str] = strawberry.field(description="Name of the education type", default=strawberry.UNSET)
    name_en: typing.Optional[str] = strawberry.field(description="English name", default=strawberry.UNSET)
    parent_id: typing.Optional[IDType] = strawberry.field(description="Parent node id", default=strawberry.UNSET)
    changedby_id: strawberry.Private[IDType] = None


@strawberry.input(description="Input for deleting an EducationType")
class EducationTypeDeleteGQLModel:
    id: IDType = strawberry.field(description="Id of the record to delete")
    lastchange: datetime.datetime = strawberry.field(description="Optimistic locking timestamp")


@strawberry.interface(description="EducationType mutations")
class EducationTypeMutation:

    @strawberry.mutation(
        description="Create a new EducationType node",
        permission_classes=[OnlyForAuthentized],
        extensions=[
            UserAccessControlExtension[InsertError, EducationTypeGQLModel](roles=["administrátor"]),
            UserRoleProviderExtension[InsertError, EducationTypeGQLModel](),
            RbacProviderExtension[InsertError, EducationTypeGQLModel](),
        ],
    )
    async def education_type_insert(
        self,
        info: ApplicationInfo,
        education_type: EducationTypeInsertGQLModel,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[EducationTypeGQLModel, InsertError[EducationTypeGQLModel]]:
        education_type.rbacobject_id = rbacobject_id
        service = info.ServiceCtx.Services.EducationTypeService
        return await service.ExecuteServiceMethod(
            service.Create(ctx=info.ServiceCtx, entity=education_type),
            Error=service.CreateErrorCallback(
                ErrorClass=InsertError[EducationTypeGQLModel],
                code="d4e5f6a7-b8c9-0123-def0-1234567890a1",
                location="education_type_insert",
                _input=education_type,
            ),
            OK=EducationTypeGQLModel.from_dataclass,
        )

    @strawberry.mutation(
        description="Update an existing EducationType node",
        permission_classes=[OnlyForAuthentized],
        extensions=[
            UserAccessControlExtension[UpdateError, EducationTypeGQLModel](roles=["administrátor"]),
            UserRoleProviderExtension[UpdateError, EducationTypeGQLModel](),
            RbacProviderExtension[UpdateError, EducationTypeGQLModel](),
            LoadDataExtension[UpdateError, EducationTypeGQLModel](),
        ],
    )
    async def education_type_update(
        self,
        info: ApplicationInfo,
        education_type: EducationTypeUpdateGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[EducationTypeGQLModel, UpdateError[EducationTypeGQLModel]]:
        service = info.ServiceCtx.Services.EducationTypeService
        return await service.ExecuteServiceMethod(
            service.Update(ctx=info.ServiceCtx, entity=education_type),
            Error=service.CreateErrorCallback(
                ErrorClass=UpdateError[EducationTypeGQLModel],
                code="e5f6a7b8-c9d0-1234-ef01-234567890ab2",
                location="education_type_update",
                _input=education_type,
                _entity=EducationTypeGQLModel.from_dataclass(db_row),
            ),
            OK=EducationTypeGQLModel.from_dataclass,
        )

    @strawberry.mutation(
        description="Delete an EducationType node",
        permission_classes=[OnlyForAuthentized],
        extensions=[
            UserAccessControlExtension[DeleteError, EducationTypeGQLModel](roles=["administrátor"]),
            UserRoleProviderExtension[DeleteError, EducationTypeGQLModel](),
            RbacProviderExtension[DeleteError, EducationTypeGQLModel](),
            LoadDataExtension[DeleteError, EducationTypeGQLModel](),
        ],
    )
    async def education_type_delete(
        self,
        info: ApplicationInfo,
        education_type: EducationTypeDeleteGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Optional[DeleteError[EducationTypeGQLModel]]:
        service = info.ServiceCtx.Services.EducationTypeService
        return await service.ExecuteServiceMethod(
            service.Delete(ctx=info.ServiceCtx, entity=education_type),
            Error=service.CreateErrorCallback(
                ErrorClass=DeleteError[EducationTypeGQLModel],
                code="f6a7b8c9-d0e1-2345-f012-34567890abc3",
                location="education_type_delete",
                _input=education_type,
                _entity=EducationTypeGQLModel.from_dataclass(db_row),
            ),
            OK=lambda result: None,
                allow_none=True,
        )
