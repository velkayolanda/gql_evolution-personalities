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
class CertificateTypeInputFilter:
    name: str
    master_certificate_type_id: IDType
    id: IDType


CertificateTypeGQLModelRef = typing.Annotated[
    "CertificateTypeGQLModel",
    strawberry.lazy(".CertificateTypeGQLModel"),
]


@strawberry.federation.type(
    description="Certificate type catalog node (tree). Examples: CCNA, AWS Solutions Architect.",
    keys=["id"],
)
class CertificateTypeGQLModel(BaseGQLModel):
    LoaderName = "CertificateTypeModel"

    name: typing.Optional[str] = strawberry.field(
        default=None,
        description="Name of the certificate type, e.g. CCNA",
        permission_classes=[OnlyForAuthentized],
    )
    description: typing.Optional[str] = strawberry.field(
        default=None,
        description="Description of the certificate type",
        permission_classes=[OnlyForAuthentized],
    )
    validity: typing.Optional[str] = strawberry.field(
        default=None,
        description="Standard validity period as text, e.g. '3 roky', 'neomezeně'",
        permission_classes=[OnlyForAuthentized],
    )
    path: typing.Optional[str] = strawberry.field(
        default=None,
        description="Materialized path for tree traversal",
        permission_classes=[OnlyForAuthentized],
    )
    master_certificate_type_id: typing.Optional[IDType] = strawberry.field(
        default=None,
        description="Self-referencing FK → CertificateTypeGQLModel; null = root node; use certificateTypeById(id: master_certificate_type_id) to resolve",
        permission_classes=[OnlyForAuthentized],
    )

    master_certificate_type: typing.Optional[CertificateTypeGQLModelRef] = strawberry.field(
        description="Parent certificate type node",
        permission_classes=[OnlyForAuthentized],
        resolver=ScalarResolver[CertificateTypeGQLModelRef](
            fkey_field_name="master_certificate_type_id"
        ),
    )

    sub_certificate_types: typing.List[CertificateTypeGQLModelRef] = strawberry.field(
        description="Child certificate type nodes",
        permission_classes=[OnlyForAuthentized],
        resolver=VectorResolver[CertificateTypeGQLModelRef](
            fkey_field_name="master_certificate_type_id",
            whereType=CertificateTypeInputFilter,
        ),
    )


@strawberry.interface(description="CertificateType queries")
class CertificateTypeQuery:
    certificate_type_by_id: typing.Optional[CertificateTypeGQLModel] = strawberry.field(
        description="Get a certificate type by id",
        permission_classes=[OnlyForAuthentized],
        resolver=CertificateTypeGQLModel.load_with_loader,
    )
    certificate_type_page: typing.List[CertificateTypeGQLModel] = strawberry.field(
        description="Get a page of certificate types",
        permission_classes=[OnlyForAuthentized],
        resolver=PageResolver[CertificateTypeGQLModel](whereType=CertificateTypeInputFilter),
    )


@strawberry.input(description="Input for creating a CertificateType")
class CertificateTypeInsertGQLModel(InputModelMixin):
    getLoader = CertificateTypeGQLModel.getLoader

    name: typing.Optional[str] = strawberry.field(description="Name of the certificate type", default=None)
    description: typing.Optional[str] = strawberry.field(description="Description", default=None)
    validity: typing.Optional[str] = strawberry.field(description="Standard validity period", default=None)
    master_certificate_type_id: typing.Optional[IDType] = strawberry.field(description="Parent node id", default=None)
    id: typing.Optional[IDType] = strawberry.field(description="Explicit id (optional)", default=None)
    createdby_id: strawberry.Private[IDType] = None
    rbacobject_id: strawberry.Private[IDType] = None


@strawberry.input(description="Input for updating a CertificateType")
class CertificateTypeUpdateGQLModel:
    id: IDType = strawberry.field(description="Id of the record to update")
    lastchange: datetime.datetime = strawberry.field(description="Optimistic locking timestamp")
    name: typing.Optional[str] = strawberry.field(description="Name of the certificate type", default=strawberry.UNSET)
    description: typing.Optional[str] = strawberry.field(description="Description", default=strawberry.UNSET)
    validity: typing.Optional[str] = strawberry.field(description="Standard validity period", default=strawberry.UNSET)
    master_certificate_type_id: typing.Optional[IDType] = strawberry.field(description="Parent node id", default=strawberry.UNSET)
    changedby_id: strawberry.Private[IDType] = None


@strawberry.input(description="Input for deleting a CertificateType")
class CertificateTypeDeleteGQLModel:
    id: IDType = strawberry.field(description="Id of the record to delete")
    lastchange: datetime.datetime = strawberry.field(description="Optimistic locking timestamp")


@strawberry.interface(description="CertificateType mutations")
class CertificateTypeMutation:

    @strawberry.mutation(
        description="Create a new CertificateType node",
        permission_classes=[OnlyForAuthentized],
        extensions=[
            UserAccessControlExtension[InsertError, CertificateTypeGQLModel](roles=["administrátor"]),
            UserRoleProviderExtension[InsertError, CertificateTypeGQLModel](),
            RbacProviderExtension[InsertError, CertificateTypeGQLModel](),
        ],
    )
    async def certificate_type_insert(
        self,
        info: ApplicationInfo,
        certificate_type: CertificateTypeInsertGQLModel,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[CertificateTypeGQLModel, InsertError[CertificateTypeGQLModel]]:
        certificate_type.rbacobject_id = rbacobject_id
        service = info.ServiceCtx.Services.CertificateTypeService
        return await service.ExecuteServiceMethod(
            service.Create(ctx=info.ServiceCtx, entity=certificate_type),
            Error=service.CreateErrorCallback(
                ErrorClass=InsertError[CertificateTypeGQLModel],
                code="b2222222-c333-d444-e555-f66666666661",
                location="certificate_type_insert",
                _input=certificate_type,
            ),
            OK=CertificateTypeGQLModel.from_dataclass,
        )

    @strawberry.mutation(
        description="Update an existing CertificateType node",
        permission_classes=[OnlyForAuthentized],
        extensions=[
            UserAccessControlExtension[UpdateError, CertificateTypeGQLModel](roles=["administrátor"]),
            UserRoleProviderExtension[UpdateError, CertificateTypeGQLModel](),
            RbacProviderExtension[UpdateError, CertificateTypeGQLModel](),
            LoadDataExtension[UpdateError, CertificateTypeGQLModel](),
        ],
    )
    async def certificate_type_update(
        self,
        info: ApplicationInfo,
        certificate_type: CertificateTypeUpdateGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Union[CertificateTypeGQLModel, UpdateError[CertificateTypeGQLModel]]:
        service = info.ServiceCtx.Services.CertificateTypeService
        return await service.ExecuteServiceMethod(
            service.Update(ctx=info.ServiceCtx, entity=certificate_type),
            Error=service.CreateErrorCallback(
                ErrorClass=UpdateError[CertificateTypeGQLModel],
                code="c3333333-d444-e555-f666-a77777777772",
                location="certificate_type_update",
                _input=certificate_type,
                _entity=CertificateTypeGQLModel.from_dataclass(db_row),
            ),
            OK=CertificateTypeGQLModel.from_dataclass,
        )

    @strawberry.mutation(
        description="Delete a CertificateType node",
        permission_classes=[OnlyForAuthentized],
        extensions=[
            UserAccessControlExtension[DeleteError, CertificateTypeGQLModel](roles=["administrátor"]),
            UserRoleProviderExtension[DeleteError, CertificateTypeGQLModel](),
            RbacProviderExtension[DeleteError, CertificateTypeGQLModel](),
            LoadDataExtension[DeleteError, CertificateTypeGQLModel](),
        ],
    )
    async def certificate_type_delete(
        self,
        info: ApplicationInfo,
        certificate_type: CertificateTypeDeleteGQLModel,
        db_row: typing.Any,
        rbacobject_id: IDType,
        user_roles: typing.List[dict],
    ) -> typing.Optional[DeleteError[CertificateTypeGQLModel]]:
        service = info.ServiceCtx.Services.CertificateTypeService
        return await service.ExecuteServiceMethod(
            service.Delete(ctx=info.ServiceCtx, entity=certificate_type),
            Error=service.CreateErrorCallback(
                ErrorClass=DeleteError[CertificateTypeGQLModel],
                code="d4444444-e555-f666-a777-b88888888883",
                location="certificate_type_delete",
                _input=certificate_type,
                _entity=CertificateTypeGQLModel.from_dataclass(db_row),
            ),
            OK=lambda result: None,
                allow_none=True,
        )
