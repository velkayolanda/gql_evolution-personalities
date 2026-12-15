import typing
import strawberry
from src.GraphTypeDefinitions.Domain_Personalities2 import Query_Domain_Personalities2
from .Domain_Personalities.PersonalData import Query_Domain_PersonalData
from .Domain_Personalities.Education import Query_Domain_Education
from .Domain_Personalities.Certificates import Query_Domain_Certificates
from .ErrorCodes import ErrorCodeGQLModel, ERROR_CODE_LIST


# Events nejsou v korenovem schematu: ve federaci je poskytuje subgraf office
@strawberry.type(description='Root query')
class Query(Query_Domain_Personalities2, Query_Domain_PersonalData, Query_Domain_Education, Query_Domain_Certificates):

    @strawberry.field(description='Returns the full error-code dictionary for this service. Each entry maps a UUID (used in resolver CreateErrorCallback calls) to the entity, location and human-readable description of the error.')
    def error_code_page(self) -> typing.List[ErrorCodeGQLModel]:
        return ERROR_CODE_LIST
