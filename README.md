# Event boilerplate project

Demonstrační boilerplate pro doménu `Event / EventInvitation` podle funkčního vzoru ze `src.zip`.

## Zásady

- GQL vrstva nesmí importovat DB vrstvu ani typově odkazovat na DB modely.
- Pro decoupling mezi vrstvami se používají `Protocol` kontrakty v `src/common/protocols.py`.
- `LoaderMap`, services a GQL typy jsou explicitně definované.
- `EventInvitation` je vazba `Event - User` se stavem pozvánky/účasti.
- `UserGQLModel` je externí federovaná entita pro Apollo Federation.
- `StateGQLModel` je také externí federovaná entita, protože stav pozvánky typicky patří do UG / state-machine subgrafu.
- Page resolvery vždy používají `whereType` definovaný přes `@createInputs2`.
- Mutace používají `BaseService.ExecuteServiceMethod` a `CreateErrorCallback`, aby resolver neobsahoval lokální zpracování výjimek.
- `BaseGQLModel.from_dataclass()` zůstává kompatibilní název, ale interně volá `from_db()` a ukládá původní entitu do `_dbdata` bez `dataclasses.asdict()`.


## Závislost na `uoishelpers`

Projekt pracuje s balíkem `uoishelpers` z repozitáře:

```text
https://github.com/hrbolek/uoishelpers/archive/4e41615436d6effbe248d8503e4df373549bcec3.zip
```

Závislost je uvedená přímo v `pyproject.toml`:

```toml
'uoishelpers @ https://github.com/hrbolek/uoishelpers/archive/4e41615436d6effbe248d8503e4df373549bcec3.zip'
```

Boilerplate proto nepřidává lokální náhražky pro `uoishelpers`. Používá importy ve stejném stylu jako funkční vzor, například:

```python
from uoishelpers.dataloaders.LoaderMapBase import LoaderMapBase
from uoishelpers.dataloaders.IDLoader import IDLoader
from uoishelpers.gqlpermissions import OnlyForAuthentized
from uoishelpers.resolvers import PageResolver, createInputs2
```

Závislost je připnutá na konkrétní commit, aby instalace i CI používaly stejnou verzi.

## Vrstvy

```text
DBDefinitions/
  Domain_Events/
    EventModel.py
    EventInvitationModel.py

Dataloaders/
  __init__.py        # explicitní LoaderMap

ServiceDefinitions/
  Domain_Events/
    EventService.py
    EventInvitationService.py

GraphTypeDefinitions/
  BaseGQLModel.py    # _dbdata + LoaderName kontrakt
  Domain_Events/
    EventGQLModel.py
    EventInvitationGQLModel.py
  Domain_UG/
    UserGQLModel.py  # externí federovaná entita
    StateGQLModel.py # externí federovaná entita
```

## Studenti typicky doplní

1. DB model do `DBDefinitions/Domain_X`.
2. Explicitní položku v `LoaderMap`.
3. Service třídu do `ServiceDefinitions/Domain_X`.
4. GQL typ bez importu DB vrstvy.
5. `InputFilter` přes `@createInputs2`.
6. Query přes `PageResolver(... whereType=...)`.
7. Mutace přes `ExecuteServiceMethod`.

## Spuštění Coder

```bash
python .CoderDefinitions/main.py
```

## Spouštění ??

```bash
uvicorn main:app --port 9999 --env-file environment.txt
```
localhost:9999/gql

---

## Deníček – PersonalData část

### 2026-10-09 – DB vrstva PersonalData

Vytvořena databázová vrstva pro doménu `PersonalData` podle vzoru `Domain_Events`.

**Co bylo přidáno:**
- `src/DBDefinitions/Domain_Personalities/PersonalData` – SQLAlchemy 2.x model, tabulka `personaldata`, `UniqueConstraint` na `user_id` (max 1 záznam na uživatele), `user_id` jako soft federation FK (User žije v jiné službě)
- `src/Dataloaders/__init__.py` – doplněn `PersonalDataModel` loader do `LoaderMap`
- `src/ServiceDefinitions/Domain_Personalities/PersonalData` – CRUD service přes `BaseService`
- `src/GraphTypeDefinitions/Domain_Personalities/PersonalData` – GQL typ s query (`personal_data_by_id`, `personal_data_page`) a mutacemi (insert / update / delete), chybové kódy jako UUID
- `src/GraphTypeDefinitions/query.py` a `mutation.py` – PersonalData doména zapojena do root Query / Mutation

**Problémy / poznámky:**
- `birth_number` je citlivý údaj – zatím chráněn pouze `OnlyForAuthentized`, autorizace přes role se doplní ve 2. nebo 3. PD
- Education a Certificate modely jsou záměrně vynechány – to je část jiného člena týmu

---

## Deníček – Education část

### 2026-10-12 – DB + Service + GQL vrstva Education

Vytvořena kompletní vrstva pro doménu `Education` podle stejného vzoru jako `PersonalData`.

**Co bylo přidáno:**
- `src/DBDefinitions/Domain_Personalities/Education` – SQLAlchemy 2.x model, tabulka `education`, bez `UniqueConstraint` (více záznamů na osobu); `user_id` jako soft FK na PersonalData
- `src/DBDefinitions/__init__.py` – doplněn import a export `EducationModel`
- `src/Dataloaders/__init__.py` – doplněn `EducationModel` loader do `LoaderMap`
- `src/ServiceDefinitions/Domain_Personalities/Education` – CRUD service přes `BaseService`
- `src/ServiceDefinitions/ServiceContext.py` – doplněna property `EducationService` do `ServiceRegistry`
- `src/GraphTypeDefinitions/Domain_Personalities/Education` – GQL typ s query (`education_by_id`, `education_page`) a mutacemi (insert / update / delete), chybové kódy jako UUID
- `src/GraphTypeDefinitions/query.py` a `mutation.py` – Education doména zapojena do root Query / Mutation

**Problémy / poznámky:**
- `started` a `finished` jsou uloženy jako `datetime.date`; pokud zadání vyžaduje jen rok, lze použít datum 1. 1. daného roku
- `user_id` je soft FK – nevynucuje referenční integritu na DB úrovni, stejně jako `user_id` v PersonalData

---

## Deníček – Certificates část

### 2026-10-14 – DB + Service + GQL vrstva Certificates (commit e7d9e0b)

Vytvořena kompletní vrstva pro doménu `Certificates` podle stejného vzoru jako `PersonalData` a `Education`.

**Co bylo přidáno:**
- `src/DBDefinitions/Domain_Personalities/Certificates` – SQLAlchemy 2.x model, tabulka `certificates`; obsahuje `user_id` s FK na `personaldata.id` (nullable=False), dále `title`, `issuer`, `certificate_number`, `issued`, `valid_to`, `level`, `description` a `certificate_type_id` (soft link na číselník v cizí službě gql_personalities)
- `src/DBDefinitions/__init__.py` – doplněn import a export `CertificateModel`
- `src/Dataloaders/__init__.py` – doplněn `CertificateModel` loader do `LoaderMap`
- `src/ServiceDefinitions/Domain_Personalities/Certificates` – CRUD service přes `BaseService`
- `src/ServiceDefinitions/ServiceContext.py` – doplněna property `CertificateService` do `ServiceRegistry`
- `src/GraphTypeDefinitions/Domain_Personalities/Certificates` – GQL typ s query (`certificate_by_id`, `certificate_page`), filtrem (`CertificateInputFilter`) a mutacemi insert / update / delete; chybové kódy jako UUID
- `src/GraphTypeDefinitions/query.py` a `mutation.py` – Certificates doména zapojena do root Query / Mutation

**Problémy / poznámky:**
- `certificate_type_id` je uloženo jako `String`, ne UUID – záměrně, protože číselník typů certifikátů žije v externí službě (`gql_personalities`), takže FK constraint na DB úrovni nedává smysl
- `user_id` je `nullable=False` na DB úrovni; GQL input ho má jako `Optional` – při vytvoření bez `user_id` dojde k NOT NULL chybě z PostgreSQL

---

### 2026-10-14 – EducationTypeModel (číselník stromového typu)

Přidán číselník pro typy vzdělání jako strom (self-referenční `parent_id`), podle vzoru `EventTypeModel`.

**Co je číselník a proč strom?**
Zadání vyžaduje číselníky implementovat jako „typy typů". Každý uzel v tabulce `educationtypes` může mít `parent_id` ukazující na jiný uzel ve stejné tabulce – tím vzniká hierarchie. Kořenové kategorie (např. „VŠ vzdělání") mají `parent_id = NULL`, jejich podtypy (Bakalářské, Magisterské, Doktorské) ukazují na ně přes `parent_id`. `EducationModel.type_id` pak FK odkazuje na konkrétní uzel v tomto stromě.

```
VŠ vzdělání  (parent_id = NULL)
 ├── Bakalářské  (parent_id → VŠ vzdělání)
 ├── Magisterské (parent_id → VŠ vzdělání)
 └── Doktorské   (parent_id → VŠ vzdělání)

SŠ vzdělání  (parent_id = NULL)
 ├── Maturitní    (parent_id → SŠ vzdělání)
 └── Učební obor  (parent_id → SŠ vzdělání)
```

**Co bylo přidáno:**
- `src/DBDefinitions/Domain_Personalities/Education` – SQLAlchemy 2.x model, tabulka `educationtypes`, `parent_id` self-FK, vztahy `parent` / `children` / `educations`
- `src/DBDefinitions/Domain_Personalities/Education` – přidán `type_id` FK na `educationtypes.id` a `type` relationship
- `src/DBDefinitions/Domain_Personalities/Education` a `src/DBDefinitions/__init__.py` – doplněn export `EducationTypeModel`

---

### 2026-10-14 – Opravy bugů (session commit + zapojení do schématu)

Po otestování CLI (`python -m src.ServiceDefinitions.main PersonalData create ...`) se ukázaly dva problémy.

**Bug 1 – data po create zmizela (platí pro všechny domény v Service CLI)**

`IDLoader.insert()` z knihovny `uoishelpers` volá interně jen `session.flush()`, nikoliv `session.commit()`. V GQL vrstvě commit zajišťuje `SessionCommitExtension`, ale v testovacím CLI (`src/ServiceDefinitions/main.py`) taková extension neexistuje. Výsledek: session se zavřela bez commitu, transakce se odrolovala, vložená data zmizela. Oprava: přidán `await session.commit()` za každou operaci v `run_async`.

**Bug 2 – Certificate mutace a query nefungovaly vůbec**

V `src/GraphTypeDefinitions/Domain_Personalities/Certificates` chyběly wrapper třídy `Query_Domain_Certificates` a `Mutation_Domain_Certificates` (vzor: Education, PersonalData mají tyto wrappery). Zároveň `query.py` i `mutation.py` odkazovaly na tyto třídy bez importu → `NameError` při kompilaci celého GQL schématu. Oprava: doplněny wrapper třídy v `__init__.py` a importy v `query.py` / `mutation.py`.

**Soubory změněné při opravě:**
- `src/ServiceDefinitions/main.py` – `await session.commit()` po operacích
- `src/GraphTypeDefinitions/Domain_Personalities/Certificates` – přidány `Query_Domain_Certificates`, `Mutation_Domain_Certificates`
- `src/GraphTypeDefinitions/query.py` – přidán import `Query_Domain_Certificates`
- `src/GraphTypeDefinitions/mutation.py` – přidán import `Mutation_Domain_Certificates`

---

### 2026-10-22 – RBAC pole + systemdata.json rozšíření

Přidána tři povinná RBAC pole do všech DB modelů: `rbacobject_id`, `createdby_id`, `changedby_id`. Zároveň rozšířen `systemdata.json` o seed data pro všechny nové tabulky.

**Co bylo přidáno/opraveno:**
- Všechny modely (`PersonalDataModel`, `EducationModel`, `EducationTypeModel`, `CertificateTypeModel`, `UserCertificateModel`) doplněny o RBAC sloupce
- `systemdata.json` – přidány záznamy pro `education_types` (10 uzlů stromu), `certificate_types` (7 typů), `personal_data` (7 osob včetně systémového uživatele `velkayolanda`), `education` (9 záznamů), `user_certificates` (12 záznamů)
- Každý záznam má `createdby_id` a `changedby_id` ukazující na `velkayolanda`, `rbacobject_id` je unikátní per tabulka

---

### 2026-10-23 – Oprava názvů tabulek + importů + Loadery a Services

Odhaleny a opraveny zbývající bugy ve vrstvě importů a názvů tabulek. Dokončena vrstva Loaderů a Services pro všechny entity.

**Bug – špatný název tabulky `certificatetypes`**

`CertificateTypeModel` měl `__tablename__ = "certificatetypes"` místo správného `certificate_types`. `UserCertificateModel` měl `ForeignKey("certificatetypes.id")`. Opraveno v obou modelech. Stará tabulka v PostgreSQL musela být ručně dropnuta a recreatována (`create_all` existující tabulky nemění).

**Bug – absolutní importy v ServiceContext a Domain_Personalities**

`ServiceContext.py` používal `from ServiceDefinitions.Domain_Personalities...` (bez `src.` prefixu) – nefungovalo při spuštění přes `-m src.ServiceDefinitions.main`. `Domain_Personalities/__init__.py` používal bare importy `from PersonalData import ...` místo relativních. Obojí opraveno.

**Bug – špatné kódování výstupu CLI na Windows**

`print_json()` v `main.py` používal `print()` který na Windows CP1252 konzoli selhal na českých znacích. Opraveno přímým zápisem do `sys.stdout.buffer` s UTF-8 encodingem.

**Nová service – EducationTypeService**

Přidána chybějící `EducationTypeService` pro číselník typů vzdělání. Doplněn loader `EducationTypeModel` do `LoaderMap`. Přidán `dbModel` do `PersonalDataService` a `EducationService` pro konzistenci. Vše zaregistrováno v `ServiceContext`.

**CLI defaulty pro create**

`main.py` – přidány konstanty `_CLI_CREATEDBY_ID` a `_CLI_RBAC_DEFAULTS`. Při `create` se `createdby_id`, `changedby_id`, `rbacobject_id` automaticky doplní pokud nejsou v payloadu.

**Soubory změněné:**
- `src/DBDefinitions/Domain_Personalities/Certificates/CertificateTypeModel.py` – oprava `__tablename__` a self-FK
- `src/DBDefinitions/Domain_Personalities/Certificates/UserCertificateModel.py` – oprava FK na `certificate_types.id`
- `src/ServiceDefinitions/ServiceContext.py` – oprava importů + nová `EducationTypeService` property
- `src/ServiceDefinitions/Domain_Personalities/Education/EducationTypeService.py` – nový soubor
- `src/Dataloaders/__init__.py` – přidán `EducationTypeModel` loader
- `src/ServiceDefinitions/main.py` – UTF-8 output fix + CLI RBAC defaulty

---

### 2026-10-23 – Docker Hub příprava

Projekt připraven pro publikaci na Docker Hub.

- `docker-compose.yml` – přidán `image: velkayolanda/gql-personalities:latest` k `gql_personalities` službě
- Pro publikaci: `docker build -t velkayolanda/gql-personalities:latest . && docker push velkayolanda/gql-personalities:latest`

---

### 2026-10-27 – Dokumentace transakcí + aktualizace harmonogramu (commits ea6bcb1, 85f4a33)

Přidána dokumentace transakcí a rollbacků, aktualizován harmonogram projektu.

**Co bylo přidáno/opraveno:**
- `TRANSACTIONS_AND_ROLLBACK.md` – nový soubor s průvodcem transakcemi a rollbacky v SQLAlchemy kontextu projektu
- `Projekt.md` – vrstva Services označena jako hotová, aktualizován deadline
- `.devcontainer/devcontainer.json` – přidána konfigurace `GEMINI_API_KEY` env proměnné
- `.gitignore` – přidáno vyloučení `.idea` a `skills` adresářů

---

### 2026-11-05 – Oprava konfigurace pokrytí testů (commit 65d6007)

Upravena konfigurace `.coveragerc` tak, aby coverage přeskakoval schémata a agent definice.

**Co bylo změněno:**
- `.coveragerc` – přidány výjimky pro schema soubory a `AgentDefinitions`

---

### 2026-11-06 – GQLToolset pro agenty (commit 001a697)

Přidán `GQLToolset` pro správu PersonalData, Education a Certificates přes agentní vrstvu.

**Co bylo přidáno:**
- `src/AgentDefinitions/Toolsets/GQLToolset.py` – nový toolset s 236 řádky; zapouzdřuje GQL operace (insert / update / delete / query) pro všechny tři domény PersonalData, Education a Certificates
- `src/AgentDefinitions/Toolsets/__init__.py` – export nového toolsetu
- `src/AgentDefinitions/Context.py` – přepracován kontext agenta
- `src/AgentDefinitions/main.py` – aktualizován main execution context
- `docker-compose.yml` – doplněna konfigurace prostředí pro agenty

---

### 2026-11-10 – Vypnutí nefunkčních rozšíření (commit 6c02728)

Deaktivovány rozšíření (extensions), která nefungovala správně v aktuálním prostředí.

---

### 2026-11-20 – Vylepšení zpracování JSON payloadu a UUID koerce (commit 9a71dad)

Opravena vrstva CLI v `ServiceDefinitions` pro robustnější zpracování vstupních dat.

**Co bylo změněno:**
- `src/ServiceDefinitions/main.py` – vylepšena koerce UUID (automatická konverze string → UUID při sestavení instance), opraveno zpracování JSON payloadu při chybějících nebo neplatných hodnotách

---

### 2026-11-22 – Refaktoring Certificate GQL modelu + GQL testy (commit 0d57ad7)

Přepracován `CertificateGQLModel` a přidány GQL testy pro všechny tři domény.

**Co bylo přidáno/změněno:**
- `src/GraphTypeDefinitions/Domain_Personalities/Certificates/CertificateGQLModel.py` – refaktoring vstupních typů a resolveru; zmenšen z původního rozsahu o cca 40 řádků
- `tests/graphql/test_CertificateGQLModel.py` – nové GQL testy pro certifikáty (80 řádků)
- `tests/graphql/test_EducationGQLModel.py` – nové GQL testy pro vzdělání (60 řádků)
- `tests/graphql/test_PersonalDataGQLModel.py` – nové GQL testy pro osobní data (60 řádků)

---

## Deníček – Contact a Employment část

### 2026-10-15 – DB vrstva Contact a Employment (commit 2e23156)

Podle zadání `gql_personalities/2` vznikly první modely. Entita `Address` je v zadání škrtnutá, proto se neimplementuje.

**Co bylo přidáno:**
- `ContactModel` (tabulka `contacts`) – osoba, typ kontaktu, hodnota, příznak preferovaného kontaktu
- `EmploymentModel` (tabulka `employments`) – osoba, zaměstnavatel, pozice, oddělení, začátek, konec, popis

---

### 2026-10-16 – Úprava tabulek (commit 360c017)

Zjednodušené modely, doplněný export z `src/DBDefinitions/__init__.py` a úprava DB CLI.

---

### 2026-10-22 – Úklid modelů a demo data (commit 282c3b2)

**Co bylo přidáno / opraveno:**
- `systemdata.json` – první demo kontakty a zaměstnání navázané na skutečné uživatele z UG
- z `ContactModel` odstraněny zbytky stromových atributů bez odpovídajících sloupců, z obou modelů nepoužité importy
- z `__all__` odstraněna neexistující položka `EventTypeModelContactModel`, kvůli které padal `from src.DBDefinitions import *`
- `requirements-dev.txt` – doplněn `prometheus_client`, který `uoishelpers` potřebuje při importu

**Problémy a řešení:**
- `readJsonFile` převádí na datum jen `startdate`, `enddate`, `lastchange` a `created`. Hodnoty `started` a `finished` zůstávaly text a `asyncpg` je odmítl. Seed teď převádí texty podle typu sloupce `DateTime`.
- Seed padal s chybou `A transaction is already begun`, protože `ImportModels` na jedné session volá `execute()` a pak `begin()`. Dokud byl JSON prázdný, chyba se neprojevila. Otevřená transakce se teď před předáním session commitne.

---

### 2026-10-23 – Stromový číselník typů kontaktů (commit 812430c)

Zadání vyžaduje číselníky jako stromy („typy typů"), proto textové `contact_type` nahradil odkaz na katalog.

```
Kontakt
├── E-mail (Soukromý e-mail, Pracovní e-mail)
├── Telefon (Soukromý telefon, Pracovní telefon)
└── Nouzový kontakt
```

**Co bylo přidáno / změněno:**
- `ContactTypeModel` (tabulka `contacttypes`) – `parent_id` na sebe sama, vazby `parent` a `children`, materializovaná cesta `path`
- `ContactModel.contact_type_id` – cizí klíč na katalog
- balíček přejmenován na `Domain_Personalities2`, sloupec `personality_id` na `user_id`
- DB CLI převádí hodnoty z JSONu podle typu sloupce (`coerce_column_value`)
- seed nahrává tabulky v pořadí podle cizích klíčů (`metadata.sorted_tables`)

**Poznámky:**
- Na tabulku `users` záměrně není cizí klíč ani `relationship()`. Uživatele vlastní subgraf UG, vazba 1:N se vyjádří až v GQL vrstvě přes federaci.
- `create_all` existující tabulky nemění, takže přejmenování a nové sloupce bylo v běžící databázi nutné provést ručně přes `ALTER TABLE`.

---

### 2026-11-09 – Vrstva služeb, atomické mutace a typy zaměstnání (commit d7c8e87)

**Co bylo přidáno:**
- `LoaderMap` – typové dataloadery pro `ContactModel`, `ContactTypeModel`, `EmploymentModel` a `EmploymentTypeModel`
- `src/ServiceDefinitions/Domain_Personalities2` – služby `ContactService`, `ContactTypeService`, `EmploymentService`, `EmploymentTypeService`, registrované v `ServiceRegistry`
- `EmploymentTypeModel` (tabulka `employmenttypes`) – strom forem zaměstnání (pracovní poměr, dohody DPP a DPČ, OSVČ) a `EmploymentModel.employment_type_id`
- `systemdata.json` – RBAC u všech záznamů a dalších 20 kontaktů a 20 zaměstnání; celkem 28 kontaktů, 27 zaměstnání a 14 uživatelů
- RBAC: kontakty a zaměstnání mají `rbacobject_id = user_id`, katalogy používají skupinu `rbacobject` jako ostatní číselníky

**Problémy a řešení:**
- **Mutace nebyly atomické.** `ExecuteServiceMethod` převedl chybu služby na typovou chybu, ale `SessionCommitExtension` o ní nevěděl a částečný zápis commitnul. Chyby se teď přes `ContextVar` `operation_errors` zapisují do chyb operace a celá mutace se vrátí.
- **Service CLI nic neukládalo**, protože loadery dělají jen `flush`. Po úspěšné operaci se teď volá `commit`.
- **`update` v CLI vždy vrátil `null`**, protože `lastchange` přišel jako text a porovnání s `datetime` nikdy neprošlo.
- **`get` v CLI nikdy nic nenašel**, protože loader páruje výsledky podle `UUID` a `id` přicházelo jako text.

---

### 2026-11-23 – Testy domény Personalities2

Přidán `tests/services/test_personalities2_services.py` (31 testů). Běží nad vlastní SQLite v paměti, takže nepotřebuje Docker a nezapisuje do sdílené databáze. Pokrytí modelů a služeb `Domain_Personalities2` je 100 %.

**Co testy hlídají:**
- registraci služeb a loaderů, CRUD všech čtyř služeb a odmítnutí zastaralého `lastchange`
- stromy číselníků včetně dotazu na podstrom přes `path` a odmítnutí neexistujícího rodiče nebo typu
- commit úspěšné mutace a rollback při selhání služby po částečném zápisu
- idempotentní seed s `DEMODATA` i bez něj
- konzistenci demo dat (cesty ve stromech, listové typy, RBAC, jeden preferovaný kontakt, data začátku a konce)
- převod hodnot v `coerce_column_value`

---

### 2026-11-27 – Oprava update v servisním CLI (commit 41b3769)

**Problém:** `update` přes servisní CLI smazal všechna pole, která nebyla v payloadu. CLI sestavovalo celou instanci modelu, takže nevyplněná pole měla hodnotu `None`, a funkce `update` z `uoishelpers` přeskakuje jen `strawberry.UNSET`, ne `None`.

**Řešení:** `op_update` posílá službě jen pole z payloadu. Hlídá to test `test_cli_update_changes_only_fields_from_payload`.

---

### 2026-12-02 – GQL vrstva Contact a Employment

**Co bylo přidáno:**
- `src/GraphTypeDefinitions/Domain_Personalities2` – GQL typy `ContactTypeGQLModel`, `ContactGQLModel`, `EmploymentTypeGQLModel`, `EmploymentGQLModel` (federované, `keys=["id"]`), filtry `*InputFilter`, query `*_by_id` a `*_page` a mutace insert / update / delete
- vazby: `parent`, `children` a `contacts` / `employments` u typů, `user` a `contact_type` / `employment_type` u záznamů; `UserGQLModel` má nově `contacts` a `employments` (vazba 1:N přes federaci, údaje o uživateli se nekopírují)
- direktiva `@relation` u všech cizích klíčů (`user_id`, `parent_id`, `contact_type_id`, `employment_type_id`) v typech i ve vstupech
- doména zapojena do kořenových `Query` a `Mutation` přes `Query_Domain_Personalities2` a `Mutation_Domain_Personalities2`
- role mutací jsou na jednom místě v `roles.py`: číselníky smí měnit `administrátor`, kontakty a zaměstnání `administrátor` nebo `já` (uživatel nad vlastním záznamem)
- `TypeTreeService` – společná služba obou číselníků, která při vložení dopočítá `path` z rodiče

**Insert s kontextem a bez kontextu:**
- **s kontextem** (`contactTypeInsert`, `employmentTypeInsert`): nový podtyp se vkládá pod existujícího rodiče. `LoadDataExtension(primary_key_name="parent_id")` načte rodiče a `RbacProviderExtension` z něj převezme RBAC objekt, takže podstrom dědí oprávnění.
- **bez kontextu** (`contactTypeRootInsert`, `employmentTypeRootInsert`): nový kořen katalogu nemá rodiče, RBAC objekt posílá klient ve vstupu a čte ho `RbacInsertProviderExtension`.
- `contactInsert` a `employmentInsert` jsou bez kontextu, protože rodičem je uživatel z jiného subgrafu, ke kterému tu není loader. `RbacInsertProviderExtension(rbac_key_name="user_id")` použije jako RBAC objekt přímo `user_id`.

**Problémy a řešení (týkaly se celého repa, včetně Eventů):**
- **`ScalarResolver` vracel `null`.** Čte cizí klíč přímo z instance GQL objektu, ale `BaseGQLModel.from_db` ukládal jen `id` a zbytek nechával v `_dbdata`. `from_db` teď kopíruje jednoduchá pole (vztahy zůstávají jen v `_dbdata`). Stejně byly rozbité `EventInvitation.event`, `.user` a `.state`.
- **`UserGQLModel` neměl `resolve_reference`**, takže pole `user` padalo. Doplněna asynchronní verze, která vrací stub s `id`.
- **Zastaralý update končil chybou „Cannot return null"** místo typové `UpdateError`, protože `IDLoader.update` při nesouhlasu `lastchange` vrací `None`. `BaseService.Update` z toho teď dělá chybu služby.
- **`BaseService.Delete` nekontroloval `lastchange`.** Teď smazání se zastaralým `lastchange` odmítne. Vstup bez `lastchange` (servisní CLI) se nekontroluje.

**Testy:** `tests/graphql/test_personalities2_gql.py` běží přes skutečné schéma s falešným WhoAmI a oprávněními nad SQLite v paměti. Hlídá oba druhy insertu, dědění RBAC, strom, CRUD s optimistickým zámkem, oprávnění, filtry, federaci uživatele a popisy a direktivy ve schématu. Spolu s testy služeb je to 47 testů a pokrytí `Domain_Personalities2` (DB, služby, GQL) je 100 %.

---

### 2026-12-02 – Oprava commitu u dotazů a testy na Postgresu

**Problém:** `SessionCommitExtension` commitovala každou operaci, i dotazy. Typ operace četla z `execution_context.operation`, ale `ExecutionContext` ve Strawberry 0.336 má typ operace v `operation_type`. Funkce proto vždy vrátila `None` a extension pak použila výchozí `'mutation'`. Unit testy chybu nezachytily, protože jejich falešný kontext modeloval stejný neexistující atribut. Data se zatím nezměnila, protože dotazy nic nezapisují. Kdyby ale nějaký resolver při čtení něco změnil, uložilo by se to.

**Řešení:**
- typ operace se čte z `execution_context.operation_type`
- commit nastane jen u rozpoznané mutace; dotaz nebo neznámý typ (dokument se nezpracoval, takže žádný resolver neběžel) končí rollbackem
- nový test `test_real_schema_commits_only_mutations` ověřuje chování přes skutečné schéma: dotaz s názvem i bez něj → rollback, mutace → commit
- falešné kontexty ve stávajících testech převedeny na skutečný atribut `operation_type`

**Testy na Postgresu:** celá sada běžela proti samostatné dočasné databázi `gql_evolution_test` na Postgresu v Dockeru (211 testů prošlo, selhávají jen dva starší testy `BaseService`). Testy Personalities2 jdou na Postgresu pustit přes proměnnou `PERSONALITIES2_TEST_DATABASE_URL`. Bez ní běží nad SQLite v paměti. S ní se pro každý test tabulky smažou a vytvoří znovu, proto ji nikdy nenastavuj na databázi s daty. GraphQL dotazy jen pro čtení nad skutečnými demo daty fungují a končí rollbackem. Filtr `parent_id: {_eq: null}` (kořeny katalogu) `uoishelpers` nepodporuje.

---

### 2026-12-07 – Rollback při chybě v resolveru, graphql-core a federace

**Rollback při chybě v resolveru**
- **Problém:** výjimku vyhozenou v resolveru Strawberry zachytí a zapíše jen do `errors` odpovědi, do `SessionCommitExtension` se nedostane. Extension kontrolovala jen `context['errors']`, kam zapisují oprávňovací extensions a služby, a mutaci s takovou chybou commitla. Projevilo se to při mutaci `contactInsert` bez přihlášení (`KeyError: 'id'` v `UserRoleProviderExtension`). Kdyby resolver spadl až po zápisu, částečná změna by zůstala v databázi.
- **Řešení:** extension po provedení operace kontroluje i chyby ve výsledku (`execution_context.result.errors`) a při jakékoli chybě dělá rollback. Mutace se tak vrátí i tehdy, když selže jen vedlejší pole v odpovědi.
- **Testy:** `test_real_schema_rolls_back_mutation_when_resolver_raises` (chyba v resolveru, falešná session) a `test_contact_insert_is_rolled_back_when_result_resolver_fails` (kontakt zapsaný do SQLite se po chybě v poli `user` vrátí).

**Mutace padaly na verzi graphql-core**
- **Problém:** po přihlášení mutace spadla v `uoishelpers` (`RolePermissionSchemaExtension`) na `TypeError: Invalid AST Node`. Knihovna skládá dotaz na role ze seznamů a `print_ast` v graphql-core 3.3.0 to odmítne. Ve verzi 3.3.2, kterou má kontejner, to funguje.
- **Řešení:** `graphql-core>=3.3.2` v `requirements.txt` i `requirements-dev.txt`. Do `requirements-dev.txt` přibylo i vše z `requirements.txt` a `uoishelpers` je teď v obou připnutý na stejný commit. `requirements.txt` zůstává, protože z něj instaluje týmový Dockerfile.

**Federace a lokální spuštění**
- `StateGQLModel` převzat z týmového repa bez pole `name`: pole `@external`, které nepoužívá žádný `@key`, `@requires` ani `@provides`, Apollo gateway odmítla složit. `name` dodává UG jako vlastník stavu.
- `GQLUG_ENDPOINT_URL` v `environment.txt` ukazuje na `http://localhost:33003/gql`, kde v Dockeru běží UG. Původní `33007/api/gql` neexistuje. Bez správné adresy nefunguje přihlášení, a tedy ani mutace.

**Testy:** celá sada proti samostatné testovací databázi na Postgresu: 213 testů prošlo, selhávají jen dva starší testy `BaseService`.

---

### Co zbývá (stav k 2026-12-07)

- autorizace jednotlivých atributů (kdo smí číst které pole)
- oprava dvou starších selhávajících testů `BaseService` (`test_execute_service_method_maps_sqlalchemy_errors` a `test_execute_service_method_maps_unexpected_exception_with_origin` v duplicitním `tests/test_base_service_unit.py`)
- kořeny katalogu nejdou vyfiltrovat přes `parent_id: {_eq: null}`, protože filtr na `null` `uoishelpers` nepodporuje
- `uoishelpers` při nepřihlášeném uživateli padá na `KeyError: 'id'` místo typové chyby „you are not authorized"; díky rollbacku se nic neuloží, ale hláška pro klienta je nesrozumitelná

---

## Slovník chybových kódů – Personalities2

| Kód | Kde | Význam |
|---|---|---|
| `f43492be-f74e-4a8a-b586-62ecaeea6395` | `contactTypeInsert` | vložení typu kontaktu pod rodiče selhalo |
| `c45dc404-0480-423e-b327-94e4cd6eba26` | `contactTypeRootInsert` | vložení kořene katalogu typů kontaktů selhalo |
| `8506352d-0628-4357-9208-1834837043c8` | `contactTypeUpdate` | úprava typu kontaktu selhala |
| `bb6f89e0-f8c5-47bb-9d93-e1c52a7e3de4` | `contactTypeDelete` | smazání typu kontaktu selhalo (např. má podtypy nebo kontakty) |
| `e3785ddd-5239-4f2a-94b1-524f58f0ef1f` | `contactInsert` | vložení kontaktu selhalo |
| `6509493a-83ff-4032-85b3-80abb180d89c` | `contactUpdate` | úprava kontaktu selhala |
| `6baf2e9b-3372-42c9-85d0-0909cbb00346` | `contactDelete` | smazání kontaktu selhalo |
| `060ff44e-3118-400e-aa89-8a5fe6340b0b` | `employmentTypeInsert` | vložení typu zaměstnání pod rodiče selhalo |
| `85049f56-d6a8-4209-b1ec-d684f3292bf0` | `employmentTypeRootInsert` | vložení kořene katalogu typů zaměstnání selhalo |
| `bce5ee01-4af3-4305-92d3-b28dc7e6e06b` | `employmentTypeUpdate` | úprava typu zaměstnání selhala |
| `bf188993-e6a2-4b56-bb2b-dbeb28d5be5a` | `employmentTypeDelete` | smazání typu zaměstnání selhalo (např. má podtypy nebo zaměstnání) |
| `f794a93b-a470-4931-84a4-d6164dd55c12` | `employmentInsert` | vložení zaměstnání selhalo |
| `d1deefa2-8553-4537-a752-cf7d1a46a270` | `employmentUpdate` | úprava zaměstnání selhala |
| `9f14f24b-1988-47f5-98ab-9f1fb49745e0` | `employmentDelete` | smazání zaměstnání selhalo |
| `cb30622e-9cfb-48b9-bda9-3099eb458311` | `BaseService.Update` | záznam mezitím změnil někdo jiný (`lastchange` nesouhlasí) nebo neexistuje |
| `2d42b4fb-302f-4280-8e75-cc08eddfe9a2` | `BaseService.Delete` | záznam mezitím změnil někdo jiný (`lastchange` nesouhlasí) |
| `c075c6f0-61ab-49aa-9d5f-2d13379db46c` | `BaseService.Delete` | mazaný záznam neexistuje |
| `bb7b17e2-df54-49f9-a089-5ad40e86ac15` | `TypeTreeService.Create` | rodič vkládaného typu neexistuje |

Kód chyby služby (poslední čtyři řádky) má v odpovědi přednost před kódem resolveru. Chyby oprávnění a načítání dat vrací `uoishelpers` s vlastními kódy, například `468e8391-06a7-468e-a659-3d07bb83c977` (chybí role) nebo `a8c2c427-681b-4d46-8d9f-4b833f0c0051` (rodič pro insert s kontextem neexistuje).
