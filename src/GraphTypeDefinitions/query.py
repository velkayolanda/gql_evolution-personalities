import strawberry
from src.GraphTypeDefinitions.Domain_Events import Query_Domain_Events
from src.GraphTypeDefinitions.Domain_Personalities2 import Query_Domain_Personalities2
from .Domain_Personalities.PersonalData import Query_Domain_PersonalData
from .Domain_Personalities.Education import Query_Domain_Education
from .Domain_Personalities.Certificates import Query_Domain_Certificates


@strawberry.type(description='Root query')
class Query(Query_Domain_Events, Query_Domain_Personalities2, Query_Domain_PersonalData, Query_Domain_Education, Query_Domain_Certificates):
    pass
