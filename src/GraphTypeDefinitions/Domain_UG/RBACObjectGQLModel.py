import uuid
import strawberry

IDType = uuid.UUID


@strawberry.federation.type(
    extend=True,
    keys=['id'],
)
class RBACObjectGQLModel:
    id: IDType = strawberry.federation.field(external=True)

    @classmethod
    async def resolve_reference(cls, info=None, id: IDType | None = None, **otherData):
        if id is None:
            return None
        _id = IDType(id) if isinstance(id, str) else id
        return cls(id=_id)
