import strawberry

from .CertificateGQLModel import (
    CertificateGQLModel, CertificateInputFilter,
    CertificateQuery, CertificateMutation,
)
from .CertificateTypeGQLModel import (
    CertificateTypeGQLModel, CertificateTypeInputFilter,
    CertificateTypeQuery, CertificateTypeMutation,
)


@strawberry.interface(description='Certificate domain queries')
class Query_Domain_Certificates(CertificateQuery, CertificateTypeQuery):
    pass


@strawberry.interface(description='Certificate domain mutations')
class Mutation_Domain_Certificates(CertificateMutation, CertificateTypeMutation):
    pass


__all__ = [
    'CertificateGQLModel', 'CertificateInputFilter',
    'CertificateTypeGQLModel', 'CertificateTypeInputFilter',
    'Query_Domain_Certificates', 'Mutation_Domain_Certificates',
]