from uoishelpers.dataloaders.IDLoader import IDLoader

from src.DBDefinitions import UserCertificateModel
from src.ServiceDefinitions.BaseService import BaseService
from src.ServiceDefinitions.ServiceContext import ServiceContext


class UserCertificateService(BaseService[IDLoader[UserCertificateModel]]):
    dbModel = UserCertificateModel

    @classmethod
    async def getLoader(cls, ctx: ServiceContext) -> IDLoader[UserCertificateModel]:
        return ctx.loaders.UserCertificateModel