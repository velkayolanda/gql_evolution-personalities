import strawberry

from .EducationGQLModel import (
    EducationGQLModel, EducationInputFilter,
    EducationMutation, EducationQuery,
)
from .EducationTypeGQLModel import (
    EducationTypeGQLModel, EducationTypeInputFilter,
    EducationTypeQuery, EducationTypeMutation,
)


@strawberry.interface(description='Education domain queries')
class Query_Domain_Education(EducationQuery, EducationTypeQuery):
    pass


@strawberry.interface(description='Education domain mutations')
class Mutation_Domain_Education(EducationMutation, EducationTypeMutation):
    pass


__all__ = [
    'EducationGQLModel', 'EducationInputFilter',
    'EducationTypeGQLModel', 'EducationTypeInputFilter',
    'Query_Domain_Education', 'Mutation_Domain_Education',
]