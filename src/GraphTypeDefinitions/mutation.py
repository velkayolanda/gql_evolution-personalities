import strawberry
from src.GraphTypeDefinitions.Domain_Personalities2 import Mutation_Domain_Personalities2
from .Domain_Personalities.PersonalData import Mutation_Domain_PersonalData
from .Domain_Personalities.Education import Mutation_Domain_Education
from .Domain_Personalities.Certificates import Mutation_Domain_Certificates


# Events nejsou v korenovem schematu: ve federaci je poskytuje subgraf office
@strawberry.type(description='Root mutation')
class Mutation(Mutation_Domain_Personalities2, Mutation_Domain_PersonalData, Mutation_Domain_Education, Mutation_Domain_Certificates):
    pass
