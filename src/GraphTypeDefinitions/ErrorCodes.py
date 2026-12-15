import strawberry
import typing

# Centrální slovník chybových kódů (UUID → popis).
# Každý resolver v CUD mutacích předává jeden z těchto kódů do CreateErrorCallback.
ERROR_CODES: dict[str, dict[str, str]] = {
    # ── PersonalData ──────────────────────────────────────────────────────────
    "c2980f1a-eb73-4cd7-960b-94bf16dfa001": {
        "entity": "PersonalData",
        "location": "personal_data_insert",
        "description": "Vytvoření záznamu PersonalData selhalo (např. duplicitní user_id nebo chyba DB).",
    },
    "665aecd2-16a4-4560-a828-e043ee61e001": {
        "entity": "PersonalData",
        "location": "personal_data_update",
        "description": "Aktualizace záznamu PersonalData selhala (optimistic-lock konflikt nebo neexistující záznam).",
    },
    "4e9caf74-4dce-4c11-bfe3-278f822c0001": {
        "entity": "PersonalData",
        "location": "personal_data_delete",
        "description": "Smazání záznamu PersonalData selhalo (záznam nenalezen nebo existují závislé záznamy).",
    },
    # ── Education ─────────────────────────────────────────────────────────────
    "a1b2c3d4-e5f6-7890-abcd-ef1234560001": {
        "entity": "Education",
        "location": "education_insert",
        "description": "Vytvoření záznamu Education selhalo (neplatný personality_id/type_id nebo chyba DB).",
    },
    "b2c3d4e5-f6a7-8901-bcde-f12345670001": {
        "entity": "Education",
        "location": "education_update",
        "description": "Aktualizace záznamu Education selhala (optimistic-lock konflikt nebo neexistující záznam).",
    },
    "c3d4e5f6-a7b8-9012-cdef-123456780001": {
        "entity": "Education",
        "location": "education_delete",
        "description": "Smazání záznamu Education selhalo (záznam nenalezen nebo nedostatečná oprávnění).",
    },
    # ── EducationType ─────────────────────────────────────────────────────────
    "d4e5f6a7-b8c9-0123-def0-1234567890a1": {
        "entity": "EducationType",
        "location": "education_type_insert",
        "description": "Vytvoření uzlu EducationType selhalo (neplatný parent_id nebo chyba DB).",
    },
    "e5f6a7b8-c9d0-1234-ef01-234567890ab2": {
        "entity": "EducationType",
        "location": "education_type_update",
        "description": "Aktualizace uzlu EducationType selhala (optimistic-lock konflikt nebo neexistující uzel).",
    },
    "f6a7b8c9-d0e1-2345-f012-34567890abc3": {
        "entity": "EducationType",
        "location": "education_type_delete",
        "description": "Smazání uzlu EducationType selhalo (uzel má potomky nebo nedostatečná oprávnění).",
    },
    # ── Certificate (UserCertificate) ─────────────────────────────────────────
    "a1111111-b222-c333-d444-e55555555551": {
        "entity": "Certificate",
        "location": "certificate_insert",
        "description": "Vytvoření záznamu UserCertificate selhalo (neplatný user_id/certificate_id nebo chyba DB).",
    },
    "a1111111-b222-c333-d444-e55555555552": {
        "entity": "Certificate",
        "location": "certificate_update",
        "description": "Aktualizace záznamu UserCertificate selhala (optimistic-lock konflikt nebo neexistující záznam).",
    },
    "a1111111-b222-c333-d444-e55555555553": {
        "entity": "Certificate",
        "location": "certificate_delete",
        "description": "Smazání záznamu UserCertificate selhalo (záznam nenalezen nebo nedostatečná oprávnění).",
    },
    # ── CertificateType ───────────────────────────────────────────────────────
    "b2222222-c333-d444-e555-f66666666661": {
        "entity": "CertificateType",
        "location": "certificate_type_insert",
        "description": "Vytvoření uzlu CertificateType selhalo (neplatný master_certificate_type_id nebo chyba DB).",
    },
    "c3333333-d444-e555-f666-a77777777772": {
        "entity": "CertificateType",
        "location": "certificate_type_update",
        "description": "Aktualizace uzlu CertificateType selhala (optimistic-lock konflikt nebo neexistující uzel).",
    },
    "d4444444-e555-f666-a777-b88888888883": {
        "entity": "CertificateType",
        "location": "certificate_type_delete",
        "description": "Smazání uzlu CertificateType selhalo (uzel má potomky nebo nedostatečná oprávnění).",
    },
    # ── Contact ───────────────────────────────────────────────────────────────
    "e3785ddd-5239-4f2a-94b1-524f58f0ef1f": {
        "entity": "Contact",
        "location": "contact_insert",
        "description": "Vytvoření záznamu Contact selhalo (neplatný user_id/contact_type_id nebo chyba DB).",
    },
    "6509493a-83ff-4032-85b3-80abb180d89c": {
        "entity": "Contact",
        "location": "contact_update",
        "description": "Aktualizace záznamu Contact selhala (optimistic-lock konflikt nebo neexistující záznam).",
    },
    "6baf2e9b-3372-42c9-85d0-0909cbb00346": {
        "entity": "Contact",
        "location": "contact_delete",
        "description": "Smazání záznamu Contact selhalo (záznam nenalezen nebo nedostatečná oprávnění).",
    },
    # ── ContactType ───────────────────────────────────────────────────────────
    "f43492be-f74e-4a8a-b586-62ecaeea6395": {
        "entity": "ContactType",
        "location": "contact_type_insert",
        "description": "Vytvoření uzlu ContactType selhalo (neplatný parent_id nebo chyba DB).",
    },
    "c45dc404-0480-423e-b327-94e4cd6eba26": {
        "entity": "ContactType",
        "location": "contact_type_root_insert",
        "description": "Vytvoření kořenového uzlu ContactType selhalo (chyba DB nebo duplicitní název).",
    },
    "8506352d-0628-4357-9208-1834837043c8": {
        "entity": "ContactType",
        "location": "contact_type_update",
        "description": "Aktualizace uzlu ContactType selhala (optimistic-lock konflikt nebo neexistující uzel).",
    },
    "bb6f89e0-f8c5-47bb-9d93-e1c52a7e3de4": {
        "entity": "ContactType",
        "location": "contact_type_delete",
        "description": "Smazání uzlu ContactType selhalo (uzel má potomky nebo nedostatečná oprávnění).",
    },
    # ── Employment ────────────────────────────────────────────────────────────
    "f794a93b-a470-4931-84a4-d6164dd55c12": {
        "entity": "Employment",
        "location": "employment_insert",
        "description": "Vytvoření záznamu Employment selhalo (neplatný user_id/employment_type_id nebo chyba DB).",
    },
    "d1deefa2-8553-4537-a752-cf7d1a46a270": {
        "entity": "Employment",
        "location": "employment_update",
        "description": "Aktualizace záznamu Employment selhala (optimistic-lock konflikt nebo neexistující záznam).",
    },
    "9f14f24b-1988-47f5-98ab-9f1fb49745e0": {
        "entity": "Employment",
        "location": "employment_delete",
        "description": "Smazání záznamu Employment selhalo (záznam nenalezen nebo nedostatečná oprávnění).",
    },
    # ── EmploymentType ────────────────────────────────────────────────────────
    "060ff44e-3118-400e-aa89-8a5fe6340b0b": {
        "entity": "EmploymentType",
        "location": "employment_type_insert",
        "description": "Vytvoření uzlu EmploymentType selhalo (neplatný parent_id nebo chyba DB).",
    },
    "85049f56-d6a8-4209-b1ec-d684f3292bf0": {
        "entity": "EmploymentType",
        "location": "employment_type_root_insert",
        "description": "Vytvoření kořenového uzlu EmploymentType selhalo (chyba DB nebo duplicitní název).",
    },
    "bce5ee01-4af3-4305-92d3-b28dc7e6e06b": {
        "entity": "EmploymentType",
        "location": "employment_type_update",
        "description": "Aktualizace uzlu EmploymentType selhala (optimistic-lock konflikt nebo neexistující uzel).",
    },
    "bf188993-e6a2-4b56-bb2b-dbeb28d5be5a": {
        "entity": "EmploymentType",
        "location": "employment_type_delete",
        "description": "Smazání uzlu EmploymentType selhalo (uzel má potomky nebo nedostatečná oprávnění).",
    },
}


@strawberry.type(description="One entry in the error-code dictionary. Each CUD mutation resolver uses a unique UUID code so that errors can be traced back to the exact operation.")
class ErrorCodeGQLModel:
    code: strawberry.ID = strawberry.field(description="UUID error code passed to CreateErrorCallback in the resolver")
    entity: str = strawberry.field(description="GQL entity / domain model the error belongs to")
    location: str = strawberry.field(description="Resolver function name where the error originates")
    description: str = strawberry.field(description="Human-readable description of when this error occurs")

    @classmethod
    def from_dict(cls, code: str, entry: dict) -> "ErrorCodeGQLModel":
        return cls(
            code=strawberry.ID(code),
            entity=entry["entity"],
            location=entry["location"],
            description=entry["description"],
        )


ERROR_CODE_LIST: typing.List[ErrorCodeGQLModel] = [
    ErrorCodeGQLModel.from_dict(code, entry)
    for code, entry in ERROR_CODES.items()
]
