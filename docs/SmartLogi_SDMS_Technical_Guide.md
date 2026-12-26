# SmartLogi SDMS

**Guide technique pour la soutenance**

Révision `101cd6a` et état local de `tests/conftest.py`.

Chaque extrait renvoie à un fichier du dépôt. Les diagrammes utilisent Mermaid.

## Table des matières

01. [Introduction et contexte métier](#chap-01)

02. [Technologies et responsabilités](#chap-02)

03. [Architecture globale](#chap-03)

04. [Structure du dépôt et fichiers](#chap-04)

05. [Clean Architecture et SOLID](#chap-05)

06. [Modélisation de la base et SQLAlchemy](#chap-06)

07. [Règles métier et cycle du colis](#chap-07)

08. [FastAPI et API REST](#chap-08)

09. [Authentification, JWT et bcrypt](#chap-09)

10. [Autorisation, RBAC et ABAC](#chap-10)

11. [Intelligence artificielle et Groq](#chap-11)

12. [Pytest et stratégies de test](#chap-12)

13. [Décisions et améliorations](#chap-13)

14. [Questions techniques et réponses détaillées](#chap-14)

15. [Glossaire des concepts](#chap-15)

<a id="chap-01"></a>

## 01 · Introduction et contexte métier
### Du colis à une information vérifiable

SmartLogi SDMS est un backend de gestion de livraison. Il relie les acteurs, les colis et les zones à des événements horodatés. Il répond à deux questions opérationnelles. Où en est le colis et quels événements ont établi cet état ?

| Acteur ou ressource | Rôle dans le projet | Exemple |
| --- | --- | --- |
| Client expéditeur | Profil de la personne ou de l’organisation qui expédie | Associé à chaque colis et éventuellement à un compte |
| Destinataire | Profil de la personne qui reçoit | Requis par l’API de création du colis |
| Livreur | Profil opérationnel, rattaché à une zone | Son affectation au colis peut rester vide |
| Gestionnaire | Rôle applicatif prévu dans `UserRole` | Accès au chatbot sans condition de rattachement au colis |
| Zone et historique | Territoire opérationnel et journal de livraison | La zone regroupe des colis et des livreurs. Chaque événement référence un colis. |

**Source.** [app/core/Enums.py](../app/core/Enums.py), lignes 18-21.

```python
class UserRole(str, enum.Enum):
    CLIENT = "client"
    LIVREUR = "livreur"
    GESTIONNAIRE = "gestionnaire"
```

1. `UserRole` fournit trois valeurs de rôle que les schémas et les contrôles réutilisent.
2. Le rôle `client` désigne un **compte**. `ClientExpediteur` désigne un **profil métier**. L’association est portée par `users.client_expediteur_id`.
3. Le destinataire est une entité métier. Il ne figure pas dans cette énumération de rôles.

**Périmètre.** Révision `101cd6a` et état local de `tests/conftest.py` au moment de l’analyse. Les constats portent sur les sources, les modèles, les routes et les fixtures. Aucun frontend ou flux d’envoi physique n’est livré dans le dépôt.

**Parcours de lecture.** Suivre le trajet d’un POST de création, puis le même colis lors d’une livraison et lors d’une question au chatbot. Pour défendre un choix, retrouver la règle, son emplacement et son effet observable.

> **Jury. Quel est le résultat métier principal ?** Un colis a une identité de suivi, un état courant et des événements liés. L’assistant explique les données enregistrées d’un colis auquel l’utilisateur a accès.



<a id="chap-02"></a>

## 02 · Technologies et responsabilités
### La pile applicative, de Python à SQL

Une pile technique répartit les responsabilités entre outils spécialisés. Elle permet de faire évoluer le contrat HTTP, les règles métier et la persistance à des rythmes différents.

| Technologie | Définition et problème résolu | Ancrage dans SmartLogi |
| --- | --- | --- |
| Python | Langage qui exprime les règles, types, classes et interfaces | `app/core/Enums.py` définit les valeurs du métier. |
| FastAPI | Framework ASGI qui associe des requêtes HTTP à des fonctions | `app/main.py` compose les routers. Les handlers sont principalement synchrones. |
| Pydantic | Validation, conversion et sérialisation des données typées | `app/modules/colis/schemas.py` impose un poids décimal positif et borne des longueurs. |
| SQLAlchemy | ORM et toolkit SQL qui relient les objets aux tables et gèrent les transactions | `app/core/database.py` construit le moteur et les sessions. |
| Base relationnelle | Tables, clés et contraintes partagées entre opérations | Le dialecte et la connexion sont sélectionnés par `DATABASE_URL`. |

**Source.** [app/core/database.py](../app/core/database.py), lignes 6-14.

```python
engine = create_engine(settings.DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
```

1. `create_engine` construit le moteur à partir de la configuration. Une session exploite ensuite ce moteur pour accéder à la base.
2. `sessionmaker` configure une fabrique de sessions. `autoflush=False` limite les flush automatiques. Le commit peut toujours déclencher le flush des modifications en attente.
3. `declarative_base` définit la base commune à partir de laquelle SQLAlchemy collecte la métadonnée des modèles.

**Entretien.** Aucun manifeste de dépendances versionné dans le dépôt ne permet de déduire l’ensemble des versions installées, le serveur ASGI utilisé ou le pilote sélectionné au déploiement.

> **Jury. Pourquoi un ORM en plus de Pydantic ?** L’ORM suit les objets persistants, leurs relations et leurs écritures. Pydantic impose un contrat aux données échangées. Les deux contrôles se complètent.



### Configuration, sécurité et services externes

La configuration rassemble les paramètres qui dépendent du déploiement. Elle permet de modifier une adresse de base, un modèle distant ou une durée de session sans changer le workflow métier.

| Outil | Comment il intervient | Source |
| --- | --- | --- |
| Pydantic Settings | Lit et valide les paramètres. Le projet déclare la lecture de `.env`. | `app/core/config.py` |
| PyJWT | Encode et valide les JWT grâce aux paramètres déclarés | `app/core/security.py` |
| pwdlib | Fournit le hasher recommandé et la vérification des mots de passe | `app/core/security.py` |
| HTTPX | Exécute le POST sortant dans un temps borné par la configuration | `app/modules/ai/groq_client.py` |
| Groq | Fournit l’inférence distante du modèle sélectionné | `app/modules/ai/groq_client.py` |
| Pytest et TestClient | Préparent des fixtures et des tests de requêtes | `tests/conftest.py` et `tests/pytest.ini` |

**Source.** [app/core/config.py](../app/core/config.py), lignes 19-23.

```python
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
```

1. `env_file` désigne le fichier local attendu par les settings. Les variables d’environnement permettent aussi d’alimenter la configuration.
2. `env_file_encoding` règle le décodage du fichier. `extra="ignore"` permet d’ignorer les entrées supplémentaires dans ce mode de chargement.
3. `settings = Settings()` est évalué à l’import du module. Une configuration requise absente ou invalide peut arrêter l’application avant tout appel HTTP.

**Paramètres à reconnaître.** `DATABASE_URL` et `TEST_DATABASE_URL` isolent les connexions. `JWT_SECRET_KEY`, `JWT_ALGORITHM` et `ACCESS_TOKEN_EXPIRE_MINUTES` sont utilisés dans la sécurité. `GROQ_API_KEY`, `GROQ_MODEL`, `GROQ_BASE_URL` et `GROQ_TIMEOUT` pilotent l’intégration IA.

> **Jury. Changer le modèle Groq demande-t-il de modifier le router ?** Le client HTTP prend le modèle dans `settings.GROQ_MODEL`. On peut modifier la configuration, puis valider le nouveau modèle sur des cas représentatifs.



<a id="chap-03"></a>

## 03 · Architecture globale
### Un monolithe modulaire avec une API distante

Un monolithe modulaire assemble plusieurs domaines dans une même application déployable. Ici le point d’entrée FastAPI rassemble huit routers. Il fournit un contrat HTTP commun tout en gardant les opérations dans des modules métier distincts.

**Figure 01. Architecture globale du système**

```mermaid
flowchart TD
    client["Consommateur HTTP<br/>Client de l’API"]
    app["Application FastAPI<br/>app/main.py"]
    metier["Modules métier<br/>Colis, historique, référentiels"]
    auth["Authentification<br/>Comptes, JWT, rôles"]
    ia["Assistant IA<br/>Contexte et GroqClient"]
    db["SQLAlchemy · Base SQL"]
    groq["API Groq · LLM"]
    client --> app
    app --> metier
    app --> auth
    app --> ia
    metier --> db
    auth --> db
    ia --> db
    ia --> groq
```

Les routers partagent une application FastAPI et une base relationnelle. Seule la branche IA appelle Groq.

**Source.** [app/main.py](../app/main.py), lignes 26-32.

```python
app.include_router(colis_router, prefix="/api")

app.include_router(historique_router, prefix="/api")

app.include_router(auth_router)

app.include_router(ai_router)
```

1. Les routers métier utilisent `prefix="/api"` au montage. Le router colis ajoute ensuite `/colis`.
2. Les routers d’authentification et d’IA portent déjà leurs préfixes `/api/auth` et `/api/ai`.
3. Les lectures et écritures métier passent par SQLAlchemy. Groq intervient sur la route d’assistance, après lecture autorisée des données.

**Pourquoi ce choix ?** Les modules peuvent partager la même session et les mêmes transactions. La frontière réseau vers Groq est localisée dans un adaptateur HTTP. Les opérations CRUD suivent un chemin indépendant de Groq.

> **Jury. Où est la composition du système ?** Dans `app/main.py` pour le montage des routers, dans les fichiers `dependencies.py` pour plusieurs constructions de services et dans les routers pour certaines constructions d’auth et d’IA.



### Router → Service → Repository → Database

Le router traite le contrat de transport. Le service organise le cas d’usage. Le repository encapsule l’accès aux données. La base impose les contraintes et conserve les résultats. Cette séparation indique où lire et où apporter une modification.

**Figure 02. Router → Service → Repository → Database**

```mermaid
flowchart LR
    router["Router<br/>GET + colis_id"]
    service["Service<br/>Cherche ou lève 404"]
    repo["Repository<br/>Filtre par clé primaire"]
    db["Database<br/>Exécute le SELECT"]
    router --> service
    service --> repo
    repo --> db
    db -.->|Réponse| router
```

Exemple de consultation. Le modèle est converti en ColisResponse puis sérialisé par FastAPI.

**Source.** [app/modules/colis/router.py](../app/modules/colis/router.py), lignes 49-51.

```python
    ])
def get_colis(colis_id: int,service: ColisServiceImpl = Depends(get_colis_service)):
    return service.get_colis(colis_id)
```
**Source.** [app/modules/colis/service_impl.py](../app/modules/colis/service_impl.py), lignes 169-173.

```python
    def get_colis(self, colis_id: int) -> ColisResponse:

        colis = self._get_colis_or_404(colis_id)

        return ColisResponse.model_validate(colis)
```
**Source.** [app/modules/colis/repository.py](../app/modules/colis/repository.py), lignes 45-50.

```python
    def get_by_id(self, colis_id: int) -> Colis | None:
        return (
            self.db.query(Colis)
            .filter(Colis.id == colis_id)
            .first()
        )
```

1. Le handler reçoit un `colis_id` entier après résolution des dépendances. Le contrôle de rôle est déclaré sur la route.
2. Le service appelle son helper de recherche. Celui-ci transforme l’absence de colis en 404 et le service convertit le modèle trouvé en schéma de sortie.
3. Le repository filtre par clé primaire. La session exécute la requête SQL lors de `first()` et rend l’objet ORM ou `None`.

> **Jury. Où ajouter une règle d’affectation de livreur ?** Dans le cas d’usage d’affectation, avec l’accès aux données encapsulé dans les repositories. Le router traduit la requête et la réponse HTTP.



### Dependency injection et durée de vie d’une session

La dependency injection (DI) fournit à une fonction ou à un objet les ressources dont il a besoin. FastAPI résout ici un graphe de fonctions, ce qui centralise la durée de vie de la session et crée un point de remplacement pour les tests.

**Figure 03. Graphe des dépendances FastAPI**

```mermaid
flowchart LR
    handler["Handler colis<br/>Dépend du fournisseur"]
    provider["get_colis_service<br/>Dépend de get_db"]
    db["get_db<br/>Ouvre et ferme la session"]
    impl["ColisServiceImpl<br/>Construit les repositories"]
    session["SessionLocal()<br/>Générateur avec yield"]
    handler --> provider
    provider --> db
    provider --> impl
    db --> session
    session -.-> impl
```

Les flèches pleines montrent les dépendances demandées. Les pointillés indiquent la session transmise à la construction.

**Source.** [app/modules/colis/dependencies.py](../app/modules/colis/dependencies.py), lignes 9-10.

```python
def get_colis_service(db: Session = Depends(get_db)):
    return ColisServiceImpl(db)
```
**Source.** [app/core/database.py](../app/core/database.py), lignes 17-22.

```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

1. Le handler déclare `Depends(get_colis_service)`. FastAPI inspecte ce fournisseur et trouve sa propre dépendance `Depends(get_db)`.
2. `get_db` crée une `SessionLocal`, l’expose via `yield` et la ferme dans `finally`. La dépendance identique peut être réutilisée par FastAPI dans une requête avec le cache par défaut.
3. `get_colis_service` construit l’implémentation avec cette session. Le service réutilise la session pour construire ses repositories concrets.

**DI et DIP.** La DI règle ici l’assemblage. Le Dependency Inversion Principle concerne la direction des dépendances dans le code. Les services qui construisent leurs repositories restent directement liés à ces classes.

> **Jury. Fermer la session suffit-il à persister les écritures ?** Session et commit sont distincts. Dans le flux colis, le repository appelle explicitement `commit()`.



<a id="chap-04"></a>

## 04 · Structure du dépôt et fichiers
### Repérer le bon fichier avant de modifier le code

Le découpage par fonctionnalité regroupe le contrat, la logique et l’accès aux données d’un même domaine sous `app/modules/`. Les fichiers transverses vivent dans `app/core/`. Les sources Python analysées sont au nombre de 85 dans `app/` et `tests/`.

| Emplacement | Rôle concret |
| --- | --- |
| `app/main.py` | Composition de l’application et montage des huit routers |
| `app/core/config.py` | Settings de base, JWT et Groq, lus à l’import |
| `app/core/database.py` | Engine, session factory, `Base` et `get_db` |
| `app/core/Enums.py` | Valeurs partagées des statuts, priorités et rôles |
| `app/core/security.py` | Hash et vérification, création et lecture du JWT |
| `app/core/exception_handlers.py`, `app/core/exceptions.py`, `app/core/logging.py` | Fichiers présents et vides. Les erreurs HTTP sont levées dans les modules. |
| `tests/conftest.py` et `tests/pytest.ini` | Fixtures et règles de découverte Pytest |
| `__init__.py` et `__pycache__/` | Marqueurs de package et bytecode généré. La référence reste le fichier `.py`. |

**Source.** [app/main.py](../app/main.py), lignes 16-26.

```python
app = FastAPI(title="SmartLogi API")

app.include_router(zones_router,prefix="/api")

app.include_router(livreurs_router, prefix="/api")

app.include_router(clients_router, prefix="/api")

app.include_router(destinataires_router, prefix="/api")

app.include_router(colis_router, prefix="/api")
```

1. L’objet `app` est créé avec un titre. 2. Chaque `include_router` ajoute les endpoints d’un domaine. 3. Le préfixe au montage est combiné avec celui du module et le chemin du décorateur.

> **Jury. Où se décide un 404 sur un colis ?** Je pars de `app/modules/colis/router.py`, puis cherche `_get_colis_or_404` dans `app/modules/colis/service_impl.py`. Le repository constate l’absence de ligne. Le service décide quoi en faire.



### Lire un module en suivant ses responsabilités

Les six modules métier partagent une trame de fichiers. Les chemins ci-dessous donnent le dossier exact. Pour retrouver un fichier, ajouter par exemple `/service_impl.py` au chemin de sa ligne.

| Dossier exact | Responsabilité principale |
| --- | --- |
| `app/modules/zones` | Zones, unicité du nom et du code postal |
| `app/modules/livreurs` | Livreurs, rattachement à une zone existante |
| `app/modules/expediteurs` | Profils expéditeurs et contrôle d’unicité de leur e-mail |
| `app/modules/destinataires` | Profils destinataires, données de contact, CRUD |
| `app/modules/colis` | Création, suivi, changement de statut, contrôle de suppression |
| `app/modules/Historique` | Événements de livraison et consultation chronologique |
| `app/modules/auth` | Comptes, inscription, connexion, identité courante |
| `app/modules/ai` | Question sur un colis, contexte et appel à Groq |

**Trame commune.** `router.py` expose HTTP. `schemas.py` définit les entrées et les sorties. `dependencies.py` assemble les services. `service.py` décrit le contrat et `service_impl.py` exécute les règles. `mapper.py` construit un modèle depuis l’entrée. `models.py` déclare les tables. `repository.py` centralise les accès SQL. Les `exceptions.py` de ces six modules sont vides.

**Variantes.** Auth utilise `services.py` et `services_impl.py`, un `repository.py` pour `User` et `dependencies.py` pour l’identité et les rôles. IA utilise `services_impl.py`, `groq_client.py` et `prompts.py`, réemploie `ColisRepository` et possède un `services.py` vide.

**Source.** [app/modules/Historique/mapper.py](../app/modules/Historique/mapper.py), lignes 14-18.

```python
        return HistoriqueLivraison(
            statut=data.statut,
            commentaire=data.commentaire,
            colis_id=colis_id
        )
```

1. Le mapper reçoit un schéma validé et l’identifiant de l’URL. 2. Il copie le statut et le commentaire. 3. L’instance ORM attend d’être ajoutée à la session.

> **Jury. Où changer la longueur d’un commentaire ?** Dans `app/modules/Historique/schemas.py` et, si le stockage change, dans `app/modules/Historique/models.py` avec la migration correspondante.



<a id="chap-05"></a>

## 05 · Clean Architecture et SOLID
### Séparer les règles du transport et de la persistance

La Clean Architecture cherche à protéger les règles métier des détails techniques. Dans le modèle théorique, les dépendances vont vers les cas d’usage et le domaine, qui définissent les contrats dont ils ont besoin. Un adaptateur concret implémente ces contrats en bordure.

**Source.** [app/modules/colis/service.py](../app/modules/colis/service.py), lignes 12-16.

```python
class ColisService(ABC):

    @abstractmethod
    def create_colis(self, data: ColisCreate) -> ColisResponse:
        pass
```
**Source.** [app/modules/colis/service_impl.py](../app/modules/colis/service_impl.py), lignes 27-34.

```python
class ColisServiceImpl(ColisService):

    def __init__(self, db):
        self.repository = ColisRepository(db)

        self.client_repository = ClientExpediteurRepository(db)
        self.destinataire_repository = DestinataireRepository(db)
        self.zone_repository = ZoneRepository(db)
```

1. `ColisService` déclare les opérations. `@abstractmethod` impose leur implémentation dans une classe concrète.
2. `ColisServiceImpl` réalise ce contrat et orchestre d’autres modules pour valider les références locales.
3. Le constructeur reçoit `db` puis instancie `ColisRepository` et quatre repositories concrets. Remplacer la session est possible à l’assemblage. Remplacer individuellement les repositories demanderait une construction différente.

| Principe architectural | Observation dans SmartLogi |
| --- | --- |
| Isoler les règles des handlers | Les contrôles du cycle et de la preuve sont dans le service colis. |
| Dépendre de ports côté métier | Contrat de service présent. Ports repository injectés absents sur ce flux. |
| Domaine indépendant du framework | Couplage via `HTTPException`, les schémas Pydantic et les objets ORM. |
| Point de composition | FastAPI résout `Depends`. Certaines classes sont construites dans les services ou handlers. |

**Niveau atteint.** Le dépôt applique une architecture en couches inspirée de Clean Architecture. Une évolution serait d’exprimer les violations par des exceptions métier, puis de les mapper en codes HTTP dans l’adaptateur de transport.

> **Jury. Une classe abstraite suffit-elle pour rendre le domaine indépendant ?** Il faut aussi suivre les imports. Ici le service colis connaît FastAPI, des types de transport et des implémentations SQLAlchemy via ses repositories.



### Évaluer les cinq principes SOLID sur le code

SOLID regroupe cinq règles de conception pour limiter les effets d’un changement. On les évalue sur les dépendances, les contrats et les raisons de modifier chaque classe.

| Principe | Définition et problème visé | Exemple réel ou limite |
| --- | --- | --- |
| SRP · Single Responsibility | Une raison principale de changer par composant | Le mapper traduit les champs. Le service décide du cycle et le repository commit. |
| OCP · Open/Closed | Étendre un comportement derrière un contrat stable | `ColisService` offre un contrat. Les constructions concrètes limitent le remplacement. |
| LSP · Liskov Substitution | Une implémentation remplaçable respecte les garanties du contrat | Une autre implémentation devrait garder les résultats et effets attendus. L’héritage seul ne le vérifie pas. |
| ISP · Interface Segregation | Les appelants dépendent des opérations dont ils ont besoin | Auth expose inscription et login. Le contrat colis couvre le CRUD. |
| DIP · Dependency Inversion | La politique métier s’appuie sur des abstractions | `AIServiceImpl` reçoit son repository mais construit `GroqClient`. |

**Source.** [app/modules/ai/services_impl.py](../app/modules/ai/services_impl.py), lignes 14-19.

```python
class AIServiceImpl:

    def __init__(self,colis_repository):

        self.colis_repository = colis_repository
        self.groq_client = GroqClient()
```

1. L’appelant apporte `colis_repository`. Un fake avec `get_by_id` permet d’exercer la lecture du contexte.
2. `GroqClient()` est créé dans le constructeur. Il faut remplacer cette dépendance pour tester la génération sans réseau.
3. Une évolution serait de recevoir un port de génération et de fournir l’adaptateur HTTP dans le point de composition.

**Repères.** `app/modules/colis/mapper.py` illustre SRP. `app/modules/colis/service.py` et `app/modules/colis/service_impl.py` illustrent les contrats. `app/modules/auth/services.py` montre une interface courte.

> **Jury. Le LSP est-il prouvé par les annotations ?** Les annotations expriment la forme. Des tests de contrat comparent les résultats, les erreurs et les effets sur des entrées identiques.



<a id="chap-06"></a>

## 06 · Modélisation de la base et SQLAlchemy
### Sept tables et leurs cardinalités

Un modèle relationnel décrit les tables, les identifiants et les liens. Une clé primaire identifie une ligne. Une clé étrangère référence une ligne d’une autre table. Une contrainte d’unicité empêche plusieurs lignes de partager une même valeur non nulle dans les liens représentés.

**Figure 04. Relations déclarées entre les tables**

```mermaid
erDiagram
    ZONES ||--o{ COLIS : zone_id
    ZONES ||--o{ LIVREURS : zone_id
    CLIENTS_EXPEDITEURS ||--o{ COLIS : expediteur_id
    DESTINATAIRES o|--o{ COLIS : destinataire_id
    LIVREURS o|--o{ COLIS : livreur_id
    COLIS ||--o{ HISTORIQUE : colis_id
    CLIENTS_EXPEDITEURS o|--o| USERS : client_expediteur_id
    LIVREURS o|--o| USERS : livreur_id
```

Cardinalités parent → enfant. 1:N = un-à-plusieurs. 0..1 → N = parent optionnel pour l’enfant. Les deux liens de profil vers users sont optionnels et uniques.

**Source.** [app/modules/auth/models.py](../app/modules/auth/models.py), lignes 44-48.

```python
    client_expediteur_id: Mapped[int | None] = mapped_column(
        ForeignKey("clientsExpediteurs.id"),
        unique=True,
        nullable=True
    )
```

1. Les deux colonnes de profil pointent vers des tables différentes. `nullable=True` permet un compte sans tel profil.
2. `unique=True` impose au plus un compte par profil pour chacun des deux liens.
3. La règle exigeant le bon profil selon le rôle est dans `app/modules/auth/services_impl.py`. Les deux contraintes FK ne suffisent pas à l’exprimer.

**Sources du diagramme.** Les sept `models.py` de `app/modules/colis`, `app/modules/Historique`, `app/modules/auth`, `app/modules/expediteurs`, `app/modules/destinataires`, `app/modules/livreurs` et `app/modules/zones`. Les cardinalités représentent le modèle ORM déclaré.

> **Jury. Un destinataire est-il obligatoire ?** Le schéma API de colis exige un identifiant positif et le service confirme son existence. La colonne `colis.destinataire_id` est déclarée nullable. Il faut préciser la couche dont on parle.



### Mapper, contraintes et relations ORM

L’ORM convertit des lignes SQL en objets et maintient leurs relations. `mapped_column` définit les champs persistés. `relationship` expose la navigation Python et `back_populates` relie les deux côtés déclarés.

**Source.** [app/modules/colis/models.py](../app/modules/colis/models.py), lignes 12-18.

```python
    NumeroSuivi : Mapped[String] = mapped_column(String,unique=True)

    Description : Mapped[String] = mapped_column(String(150),nullable=True)

    poids: Mapped[DECIMAL] = mapped_column(Numeric(10, 2),nullable=False)

    Status = mapped_column(SQLAlchemyEnum(Statut, name="statut_enum"), nullable=False)
```
**Source.** [app/modules/colis/models.py](../app/modules/colis/models.py), lignes 30-34.

```python
    zone_id: Mapped[int] = mapped_column(ForeignKey("zones.id"))

    historique : Mapped[list["HistoriqueLivraison"]] = relationship(back_populates='colis')

    zone: Mapped["Zone"] = relationship(back_populates="colis")
```

1. `id` sert à référencer un colis. `NumeroSuivi` est le numéro métier unique, contrôlé aussi dans le service de création.
2. `Numeric(10, 2)` représente un nombre à précision fixe. `ColisCreate` et `ColisUpdate` utilisent `Decimal` pour contrôler le poids.
3. `Status` et `Priorite` emploient des types Enum. Les valeurs sérialisées par l’API viennent de `Statut` et `Priorite` dans `app/core/Enums.py`. Le format SQL exact dépend de la configuration ORM et du dialecte.
4. `zone_id` stocke la clé. `zone` expose l’objet associé. Accéder à une relation peut déclencher une lecture SQL selon sa stratégie de chargement.

| Règle | Couche d’application réelle |
| --- | --- |
| Nom et code postal de zone uniques | `app/modules/zones/models.py` et service zone, avec gestion d’`IntegrityError` |
| Existence du livreur lors d’une affectation | FK côté base et contrôle préalable dans `app/modules/colis/service_impl.py` lorsque l’ID est fourni |
| Description et destinataire | Champs nullable côté modèle colis, requis dans les schémas d’entrée et de sortie |
| Commentaire d’historique | `schemas.py` du module Historique accepte 500 caractères. `models.py` déclare `String(150)`. |

> **Jury. Pourquoi faire une vérification d’unicité avant le commit ?** Elle permet un message métier clair. La contrainte SQL est la garde finale, notamment si deux opérations passent le contrôle préalable en même temps.



### Transaction SQLAlchemy et rollback

Une transaction regroupe des opérations dans une seule unité de travail. Pour SmartLogi, le colis et sa première ligne d’historique doivent être enregistrés ensemble lors de la création.

**Figure 05. Transaction de création et rollback**

```mermaid
flowchart LR
    add["add(colis)<br/>Objet en attente"]
    flush["flush()<br/>INSERT et ID obtenu"]
    event["add(historique)<br/>FK liée au colis"]
    commit["commit()<br/>Valide les écritures"]
    rollback["rollback() + raise<br/>Annule le travail non validé"]
    refresh["refresh(colis)<br/>Relit après le commit"]
    add --> flush
    flush --> event
    event --> commit
    flush -.->|échec avant validation| rollback
    commit --> refresh
```

Colis et événement sont écrits dans la même transaction. Un échec du refresh après commit n’annule pas les données validées.

**Source.** [app/modules/colis/repository.py](../app/modules/colis/repository.py), lignes 18-31.

```python
        try:
            self.db.add(colis)
            self.db.flush()

            historique.colis_id = colis.id
            self.db.add(historique)

            self.db.commit()
            self.db.refresh(colis)

            return colis
        except Exception:
            self.db.rollback()
            raise
```

1. `add(colis)` rend le colis en attente. `flush()` synchronise l’INSERT dans la transaction ouverte et obtient l’ID, sans le rendre durable.
2. Le repository rattache l’événement à cet ID et l’ajoute à la même session. `commit()` valide l’ensemble.
3. `refresh(colis)` relit l’état persisté. En cas d’échec avant le succès du commit, `rollback()` annule la transaction active et l’exception remonte. Si le refresh échoue après le commit, le rollback n’efface pas les écritures déjà validées.

**Heures et relations.** `Datecreation` et `date_changement` utilisent `server_default=func.now()` dans leurs modèles. Les relations `historique` et `historique_livraison` visent les mêmes événements. La seconde déclare `cascade="all, delete-orphan"` et `overlaps="historique"`. Leur coexistence complique les écritures et les tests de mapping.

> **Jury. Pourquoi flush avant le commit ?** L’ID du colis est disponible pour renseigner la FK de l’événement, tout en conservant une transaction unique.



<a id="chap-07"></a>

## 07 · Règles métier et cycle du colis
### Une transition autorisée à la fois

Une machine à états définit un ensemble d’états et les passages permis entre eux. Elle maintient un suivi cohérent. Dans SmartLogi, le service de modification du colis applique la table suivante quand le statut demandé change.

**Figure 06. Cycle du colis lors d’un changement de statut**

```mermaid
flowchart LR
    cree["CREE<br/>Créé"]
    collecte["COLLECTE<br/>Collecté"]
    stock["ENSTOCK<br/>En stock"]
    transit["ENTRANSIT<br/>En transit"]
    livre["LIVRE<br/>Livré"]
    cree --> collecte
    collecte --> stock
    stock --> transit
    transit --> livre
```

CREE est le défaut de création. Les flèches valent pour le contrôle appliqué par le PUT de colis. LIVRE est terminal.

**Source.** [app/modules/colis/service_impl.py](../app/modules/colis/service_impl.py), lignes 20-25.

```python
VALID_TRANSITIONS = {
    Statut.CREE: Statut.COLLECTE,
    Statut.COLLECTE: Statut.ENSTOCK,
    Statut.ENSTOCK: Statut.ENTRANSIT,
    Statut.ENTRANSIT: Statut.LIVRE,
}
```
**Source.** [app/modules/colis/service_impl.py](../app/modules/colis/service_impl.py), lignes 197-204.

```python
        # 3. Validate status transition
        old_status = colis.Status

        if old_status != data.statut:
            self.validate_status_transition(
                old_status,
                data.statut
            )
```

1. Le dictionnaire associe à chaque état non final son successeur. `LIVRE` n’a pas de successeur déclaré.
2. Le service compare `colis.Status` et `data.statut`. En cas de changement, il exige l’état attendu et renvoie 400 si le passage est refusé.
3. Une modification qui conserve le statut peut passer après validation des autres champs. Elle ne crée pas l’événement de changement.
4. La création a un défaut `CREE` dans `ColisCreate`. Le service accepte la valeur d’Enum demandée et ne force pas `CREE`.

**Exemple de soutenance.** Un colis `collecte` peut devenir `enstock` par ce PUT. Le passage direct à `livre` est refusé. La route de création d’historique constitue un chemin distinct et doit être examinée séparément.

> **Jury. Pourquoi un Enum et une table de transitions ?** L’Enum détermine quels états existent. La table détermine lequel peut suivre l’état courant. Les deux validations répondent à des questions différentes.



### Création, affectation et premier événement

Une règle métier décide si une opération est cohérente avec les données et le processus. À la création, le service vérifie les références avant d’insérer, exige un numéro de suivi inédit et enregistre un premier événement.

**Source.** [app/modules/colis/service_impl.py](../app/modules/colis/service_impl.py), lignes 129-133.

```python
        if self.repository.get_by_numero_suivi(data.numero_suivi):
            raise HTTPException(
                status_code=409,
                detail="Tracking number already exists"
            )
```
**Source.** [app/modules/colis/service_impl.py](../app/modules/colis/service_impl.py), lignes 147-156.

```python
        colis = ColisMapper.to_model(data)

        historique = HistoriqueLivraison(
            statut=data.status,
            commentaire="Initial package status"
        )

        created = self.repository.create(colis, historique)

        return ColisResponse.model_validate(created)
```
**Source.** [app/modules/colis/mapper.py](../app/modules/colis/mapper.py), lignes 11-15.

```python
            NumeroSuivi=data.numero_suivi,
            Description=data.description,
            poids=data.poids,
            Status=data.status,
            Priorite=data.priorite,
```

1. Un doublon détecté par `get_by_numero_suivi` donne 409. La base possède aussi une contrainte `unique=True` sur `NumeroSuivi`.
2. Le service cherche l’expéditeur, le destinataire et la zone. Il cherche le livreur seulement si un ID est fourni. Une référence manquante entraîne 404.
3. Le contrôle sur la preuve utilise le statut fourni. Le mapper convertit les noms d’entrée, par exemple `numero_suivi` vers `NumeroSuivi` et `status` vers `Status`.
4. L’événement initial reprend `data.status`. Le repository reçoit les deux objets et effectue le commit commun. La réponse provient de `ColisResponse.model_validate`.

**Différence entre vérifications.** Le flux vérifie que le livreur et la zone existent. Il ne vérifie pas que `livreur.zone_id` correspond à celle du colis. Lier les deux constitue une règle supplémentaire seulement si le métier l’exige.

> **Jury. Un colis peut-il être créé sans livreur ?** Oui. `livreur_id` vaut `None` par défaut, la recherche du livreur est conditionnelle et le modèle SQL accepte une FK nulle.



### Livraison, preuve et suppression

La preuve est une chaîne représentant un chemin de livraison. Elle permet de référencer un justificatif dans les données. Le code ne transfère et ne vérifie aucun fichier à cet emplacement.

**Source.** [app/modules/colis/service_impl.py](../app/modules/colis/service_impl.py), lignes 120-125.

```python
    def _check_proof(self, statut: Statut, chemin: str | None):
        if chemin is not None and statut != Statut.LIVRE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Delivery proof can only be provided when the package is delivered"
            )
```
**Source.** [app/modules/colis/schemas.py](../app/modules/colis/schemas.py), lignes 48-62.

```python
    @field_validator("chemin_preuve_livraison")
    @classmethod
    def validate_proof_extension(cls, value):

        if value is None or value == "":
            return value

        extension = Path(value).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise ValueError(
                "Invalid proof extension. Allowed extensions: JPEG, PNG and PDF."
            )

        return value
```
**Source.** [app/modules/colis/service_impl.py](../app/modules/colis/service_impl.py), lignes 221-226.

```python
        if old_status != data.statut:
            historique = HistoriqueLivraison(
                statut=data.statut,
                commentaire="Package status changed",
                colis=colis
            )
```

1. `_check_proof` autorise un chemin non nul uniquement avec `Statut.LIVRE`. Le statut livré peut être enregistré sans preuve fournie.
2. `ColisUpdate` filtre les suffixes `.jpeg`, `.jpg`, `.png` et `.pdf`. Une chaîne vide franchit le validateur de format, mais reste non nulle pour le service. `ColisCreate` ne déclare pas ce validateur.
3. Sur changement de statut, le service crée un événement et le donne à `repository.update` avec le colis. Le repository écrit les changements dans la même transaction.

**Suppression.** `app/modules/colis/service_impl.py` lignes 234-244 renvoie 409 si `has_history` trouve un événement. Un colis créé par le flux normal possède déjà le premier événement. Un futur archivage permettrait de retirer le colis des usages actifs tout en conservant son suivi.

> **Jury. Est-ce une preuve de la présence du fichier ?** Le service impose le bon état, et le validateur de mise à jour inspecte le suffixe de la chaîne. La présence, le contenu et la provenance du fichier restent à traiter si le métier les exige.



### Historique de livraison et cohérence du statut

L’historique est un journal d’événements liés au colis, avec statut, date et éventuellement commentaire. Il permet de reconstruire les étapes enregistrées et d’expliciter une livraison à la fois dans l’API et dans le chatbot.

**Source.** [app/modules/Historique/repository.py](../app/modules/Historique/repository.py), lignes 28-33.

```python
        return (
            self.db.query(HistoriqueLivraison)
            .filter(HistoriqueLivraison.colis_id == colis_id)
            .order_by(HistoriqueLivraison.date_changement.asc())
            .all()
        )
```
**Source.** [app/modules/Historique/service_impl.py](../app/modules/Historique/service_impl.py), lignes 36-42.

```python
        if colis.status == data.status:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="The package already has this status"
            )

        historique = HistoriqueLivraisonMapper.to_model(
```
**Source.** [app/modules/Historique/schemas.py](../app/modules/Historique/schemas.py), lignes 9-14.

```python
class HistoriqueLivraisonCreate(BaseModel):
    statut: Statut
    commentaire: str | None = Field(
        default=None,
        max_length=500
    )
```

1. La lecture par colis filtre sur `colis_id` puis trie les événements par date croissante.
2. Le POST d’historique cherche d’abord le colis et renvoie 404 s’il est absent. Sa première comparaison utilise `colis.status` et `data.status`.
3. Le modèle colis expose `Status` et le schéma historique expose `statut`. Sur les classes déclarées, cet accès peut lever `AttributeError` avant le bloc `try`. Le mapper emploie, lui, `data.statut`.
4. Le code de ce POST tente un commit local et ne réutilise pas `validate_status_transition` ou `_check_proof`. Corriger les noms doit aller de pair avec l’unification des règles d’écriture.

**Références.** `app/modules/Historique/router.py` expose les GET et le POST. `app/modules/colis/models.py` déclare `Status`. `app/modules/colis/service_impl.py` contient le flux de mise à jour cohérent avec la table de transitions.

> **Jury. L’historique est-il un event store complet ?** Le projet conserve un état courant et un journal associé. Il ne reconstruit pas l’état du colis par rejeu systématique d’événements. C’est une trace opérationnelle, avec un chemin d’écriture à fiabiliser.



<a id="chap-08"></a>

## 08 · FastAPI et API REST
### Ressources, verbes HTTP et routes réellement montées

REST structure une API autour de ressources identifiées par une URI et de verbes HTTP. FastAPI relie ces routes à des fonctions, valide leurs paramètres typés et expose le contrat de réponse déclaré.

| Groupe | Routes ou opérations | Router concerné |
| --- | --- | --- |
| Référentiels | `/api/zones/`, `/api/livreurs/`, `/api/clients/`, `/api/destinataires/`. POST et GET collection, GET, PUT et DELETE par ID. | `app/modules/zones/router.py`, `app/modules/livreurs/router.py`, `app/modules/expediteurs/router.py`, `app/modules/destinataires/router.py` |
| Colis | `/api/colis/`. POST, GET liste et GET, PUT, DELETE par ID. | `app/modules/colis/router.py` |
| Historique | GET et POST `/api/colis/{colis_id}/historique`, GET `/api/historique/{historique_id}` | `app/modules/Historique/router.py` |
| Compte | POST `/api/auth/register`, POST `/api/auth/login`, GET `/api/auth/me` | `app/modules/auth/router.py` |
| Assistant | POST `/api/ai/colis/{colis_id}/ask` | `app/modules/ai/router.py` |

**Source.** [app/modules/colis/router.py](../app/modules/colis/router.py), lignes 54-67.

```python
@router.put("/{colis_id}",response_model=ColisResponse,status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_roles(UserRole.LIVREUR))])
def update_colis(
    colis_id: int,
    data: ColisUpdate,
    service: ColisServiceImpl = Depends(get_colis_service),
):
    return service.update_colis(colis_id, data)


@router.delete("/{colis_id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_colis(colis_id: int,service: ColisServiceImpl = Depends(get_colis_service)):
    service.delete_colis(colis_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
```

1. Le PUT récupère l’ID dans l’URL et le schéma dans le corps. Le rôle livreur est requis. Le service remplace les champs modifiables définis par `ColisUpdate`.
2. Le DELETE renvoie une réponse vide `204` s’il réussit. Il hérite de l’authentification du router. Le service peut renvoyer 409 selon l’historique.
3. Les routes montées dans `app/main.py` sont le point de départ pour lire le schéma OpenAPI que FastAPI génère par défaut.

> **Jury. Pourquoi un PUT de colis est-il plus contraignant qu’un PATCH ?** Ici `ColisUpdate` contient des champs obligatoires et le service réaffecte l’ensemble des champs modifiables. Un PATCH demanderait un contrat partiel et une politique pour les champs absents.



### Validation, pagination et codes de réponse

La validation distingue les données mal formées des demandes cohérentes qui enfreignent une règle métier. Le modèle de sortie rend également explicites les données renvoyées au demandeur.

**Source.** [app/modules/colis/router.py](../app/modules/colis/router.py), lignes 37-42.

```python
def get_colis_list(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    service: ColisServiceImpl = Depends(get_colis_service)
):
    return service.get_colis_list(skip, limit)
```
**Source.** [app/modules/colis/repository.py](../app/modules/colis/repository.py), lignes 38-43.

```python
        return (
            self.db.query(Colis)
            .offset(skip)
            .limit(limit)
            .all()
        )
```
**Source.** [app/modules/colis/schemas.py](../app/modules/colis/schemas.py), ligne 81.

```python
    model_config = ConfigDict(from_attributes=True)
```

1. `Query` borne `skip` à zéro au minimum, `limit` de 1 à 100. Les valeurs sont injectées dans le handler après validation.
2. `offset(skip)` saute des lignes et `limit(limit)` borne le résultat. Le code ne déclare pas d’`order_by` pour cette liste, donc l’ordre n’est pas garanti.
3. `response_model` utilise le schéma de sortie. `from_attributes=True` permet de lire les attributs SQLAlchemy dans `model_validate`.

| Code | Interprétation | Exemple réel |
| --- | --- | --- |
| 200, 201, 204 | Lecture ou réponse, création, succès sans corps | GET colis, POST colis, DELETE réussi |
| 400, 409, 422 | Règle métier, conflit, validation du contrat | Transition invalide, suivi déjà pris, `limit=0` |
| 401, 403 | Authentification requise ou invalide, action non autorisée | JWT expiré, rôle refusé |
| 404, 503 | Ressource indisponible pour le demandeur, service temporairement indisponible | Colis absent ou hors périmètre IA, erreur Groq |

> **Jury. Si `limit=0`, le repository est-il responsable du refus ?** La contrainte `ge=1` est déclarée dans le router. FastAPI renvoie une erreur de validation avant l’exécution du handler.



<a id="chap-09"></a>

## 09 · Authentification, JWT et bcrypt
### Inscription et connexion

L’authentification établit l’identité d’un demandeur. SmartLogi distingue la création d’un compte, la vérification du mot de passe à la connexion et la résolution de l’identité pour les requêtes suivantes.

**Source.** [app/modules/auth/services_impl.py](../app/modules/auth/services_impl.py), lignes 51-61.

```python
        # 4. Hash password
        hashed_password = hash_password(data.password)

        # 5. Create User
        user = User(
            email=str(data.email),
            hashed_password=hashed_password,
            role=data.role,
            client_expediteur_id=data.client_expediteur_id,
            livreur_id=data.livreur_id
        )
```
**Source.** [app/modules/auth/services_impl.py](../app/modules/auth/services_impl.py), lignes 72-82.

```python
        user = self.repository.get_by_email(
            data.email.lower().strip()
        )

        if user is None or not verify_password(
            data.password,
            user.hashed_password
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
```

1. `POST /api/auth/register` accepte client ou livreur. `UserCreate` vérifie l’e-mail, le mot de passe et le format des IDs. Le service vérifie l’unicité de l’e-mail et la combinaison rôle/profil.
2. Il calcule le hash, le stocke dans `User.hashed_password` et renvoie `UserResponse`. Le schéma de sortie n’inclut pas le hash.
3. `POST /api/auth/login` normalise l’e-mail avec `lower().strip()` et cherche le compte. Une absence ou une vérification de mot de passe négative donnent la même réponse 401.
4. Si la vérification réussit, le service renvoie `TokenResponse` avec `access_token` et `token_type="bearer"`. `GET /api/auth/me` renvoie le compte résolu à partir du jeton.

**Point d’entretien.** L’inscription utilise `str(data.email)` et la connexion normalise explicitement en minuscules. Aligner les deux pratiques avec une migration validée sur les comptes existants réduirait les divergences. L’inscription contrôle la forme du lien de profil. Un enrôlement approuvé reste à définir pour établir la légitimité de cette association.

**Sources.** `app/modules/auth/router.py`, `app/modules/auth/schemas.py`, `app/modules/auth/services_impl.py`, `app/modules/auth/repository.py` et `app/modules/auth/models.py`.

> **Jury. Où vérifiez-vous qu’un hash n’est pas renvoyé après inscription ?** Dans `UserResponse`, puis dans le `response_model` du router. Le modèle SQL, lui, possède bien un champ `hashed_password`.



### JWT de bout en bout

Un JWT signé transporte des claims d’identité. SmartLogi remet un jeton Bearer à la connexion, puis le valide et recharge le compte sur les requêtes protégées.

**Figure 07. Émission d’un JWT et authentification d’une requête**

```mermaid
flowchart TD
    login["POST /login<br/>E-mail et mot de passe"]
    password["pwdlib.verify<br/>Compte + hash stocké"]
    sign["jwt.encode<br/>sub, role, exp, iat"]
    token["TokenResponse<br/>Jeton Bearer"]
    req["Route protégée<br/>Authorization: Bearer"]
    decode["jwt.decode<br/>Valide le jeton"]
    user["UserRepository<br/>Recherche par sub"]
    result["User courant<br/>Identité en base"]
    login --> password --> sign --> token
    token -. Jeton présenté .-> req
    req --> decode --> user --> result
```

Le compte courant est rechargé en base. Un jeton absent, invalide ou sans compte correspondant produit une réponse 401.

**Source.** [app/core/security.py](../app/core/security.py), lignes 53-58.

```python
    payload = {
        "sub": str(user_id),
        "role": role,
        "exp": expire,
        "iat": datetime.now(timezone.utc)
    }
```
**Source.** [app/core/security.py](../app/core/security.py), lignes 72-79.

```python
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={
                "require": ["sub", "exp", "iat"]
            }
        )
```

1. `sub` est l’identifiant converti en chaîne. `role` est informatif pour l’identité présentée. `iat` et `exp` indiquent émission et expiration en UTC.
2. `jwt.encode` signe selon la configuration. `jwt.decode` utilise la clé configurée, borne les algorithmes acceptés et exige `sub`, `exp` et `iat`.
3. `get_current_user` convertit `sub` en entier et charge le compte. Jeton absent ou invalide, ou compte introuvable : 401 avec `WWW-Authenticate: Bearer`.

**Périmètre.** Les claims signés restent lisibles. `app/modules/auth/router.py` n’expose aucune route de renouvellement ou de révocation.

> **Jury. Un changement de rôle en base peut-il agir avec un JWT déjà émis ?** Oui, aux endroits qui s’appuient sur le `User` rechargé en base à chaque requête protégée. Le claim `role` n’y pilote pas la décision.



### Hash de mot de passe et place de bcrypt

Un password hasher produit une empreinte vérifiable et irréversible. Le sel différencie normalement les empreintes de deux mots de passe identiques. Un coût de calcul réglable ralentit la vérification. SmartLogi délègue le choix du hasher et le travail de vérification à `pwdlib`.

**Source.** [app/core/security.py](../app/core/security.py), lignes 4-7.

```python
from pwdlib import PasswordHash
from app.core.config import settings

password_hash = PasswordHash.recommended()
```
**Source.** [app/core/security.py](../app/core/security.py), lignes 30-41.

```python
def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(
    plain_password: str,
    hashed_password: str
) -> bool:
    return password_hash.verify(
        plain_password,
        hashed_password
    )
```

1. `PasswordHash.recommended()` sélectionne le hasher recommandé par la version installée. La documentation de `pwdlib` indique Argon2 pour ce profil de recommandation.
2. `hash_password` reçoit le mot de passe fourni à l’inscription et renvoie une empreinte à stocker. `verify_password` compare la saisie de connexion à l’empreinte via la bibliothèque.
3. Les wrappers apparaissent deux fois dans ce fichier. Les dernières définitions sont celles liées aux noms importés par le service.

| Notion | Fonctionnement | Statut dans SmartLogi |
| --- | --- | --- |
| bcrypt | Hachage adaptatif salé de mots de passe avec facteur de coût | Théorie. Le dépôt ne sélectionne pas `BcryptHasher`. |
| Argon2 | Famille conçue avec coûts de mémoire et de calcul | Recommandation documentée de pwdlib. Version installée et algorithme effectif non attestés par le dépôt. |
| Signature du JWT | Vérifie intégrité et origine selon la clé configurée | Implémentée avec PyJWT. Elle intervient sur des jetons, avec une finalité différente du hash du mot de passe. |

**Références théoriques.** [Documentation pwdlib](https://frankie567.github.io/pwdlib/reference/pwdlib/) et [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).

> **Jury. Peut-on affirmer que le projet utilise bcrypt ?** L’appel observé est `PasswordHash.recommended()`. Je présenterais la délégation à pwdlib, la recommandation documentée et les éléments à vérifier dans l’environnement pour connaître le backend effectif.



<a id="chap-10"></a>

## 10 · Autorisation, RBAC et ABAC
### RBAC et contrôles par route

L’autorisation décide si une identité peut effectuer une action. Le RBAC, Role-Based Access Control, accorde l’action selon le rôle. Le guard `require_roles` fabrique une dépendance paramétrée par les rôles admis.

**Source.** [app/modules/auth/dependencies.py](../app/modules/auth/dependencies.py), lignes 64-78.

```python
def require_roles(*allowed_roles: UserRole) -> Callable:

    def role_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:

        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action"
            )

        return current_user

    return role_checker
```

1. `require_roles(...)` capture la liste de rôles du décorateur.
2. `role_checker` dépend de `get_current_user` et utilise donc le compte chargé en base.
3. Le guard renvoie 403 si le rôle est absent de la liste. Une route peut exiger uniquement l’authentification sans utiliser ce guard.

| Surface | Règle exacte observée |
| --- | --- |
| `app/modules/colis/router.py` | POST, GET liste et GET détail pour `CLIENT`. PUT pour `LIVREUR`. DELETE sous authentification seule. |
| `app/modules/zones/router.py` | GET liste pour `CLIENT`. Autres routes zones sous authentification seule. |
| `app/modules/destinataires/router.py` | POST pour `CLIENT`. Autres routes sous authentification seule. |
| `app/modules/expediteurs/router.py`, `app/modules/livreurs/router.py`, `app/modules/Historique/router.py` | Authentification au niveau du router. Aucun guard de rôle supplémentaire déclaré sur ces routes. |
| `app/modules/ai/router.py` | Les trois rôles sont admis par le router. Le service filtre ensuite l’objet. |

**Couverture.** Les GET colis du client n’ajoutent aucun filtre de propriété dans `app/modules/colis/service_impl.py` et `app/modules/colis/repository.py`. Le PUT ne vérifie pas ici le rattachement du livreur au colis. Les contrôles objet du chatbot ont donc une portée limitée à ce flux.

> **Jury. Un JWT valide suffit-il pour le PUT du colis ?** Il permet d’identifier le compte. La route exige en plus le rôle `LIVREUR`. Le contrôle de rattachement à l’objet est un niveau supplémentaire à décider.



### ABAC et contrôle par objet du chatbot

L’ABAC, Attribute-Based Access Control, évalue des attributs du sujet, de la ressource ou du contexte. SmartLogi met en œuvre une règle locale de type ABAC dans le chatbot. Elle combine le rôle et le rattachement au colis.

**Figure 08. RBAC de route et ABAC local du chatbot**

```mermaid
flowchart TD
    user["Compte authentifié"]
    rbac["RBAC · rôle autorisé ?<br/>require_roles ou router IA"]
    deny["Rôle refusé · 403"]
    abac["ABAC · rattachement ?<br/>Client, livreur ou gestionnaire"]
    scope["Contexte ou 404<br/>Projection si accès accordé"]
    user --> rbac
    rbac -->|non| deny
    rbac -->|branche IA| abac
    abac --> scope
```

L’identité vient de get_current_user. Hors chatbot, l’application des contrôles de rôle dépend du router.

**Source.** [app/modules/ai/services_impl.py](../app/modules/ai/services_impl.py), lignes 66-75.

```python
        if user.role == UserRole.CLIENT:
            if colis.expediteur_id != user.client_expediteur_id:
                raise HTTPException(status_code=404, detail="Package not found")

        elif user.role == UserRole.LIVREUR:
            if colis.livreur_id != user.livreur_id:
                raise HTTPException(status_code=404, detail="Package not found")

        elif user.role != UserRole.GESTIONNAIRE:
            raise HTTPException(status_code=403, detail="Access forbidden")
```

1. Le service a déjà recherché le colis. Pour `CLIENT`, il compare l’expéditeur du colis au profil du compte.
2. Pour `LIVREUR`, il compare l’affectation du colis au profil du compte. Les deux branches renvoient 404 en cas de différence.
3. Le gestionnaire accède à l’objet existant. Un rôle inattendu est refusé par 403. La projection du contexte se fait après ces vérifications.

**Cas de données à couvrir.** Les comparaisons testent l’égalité directement. Pour un compte livreur sans profil et un colis non affecté, deux identifiants `None` seraient égaux. L’inscription normale exige le profil. Un guard explicite et un test sur les données incohérentes renforceraient cette garantie.

> **Jury. Pourquoi renvoyer 404 quand le colis existe ?** La même réponse pour un colis absent et un colis hors périmètre évite de confirmer son existence dans ce flux. Un refus de rôle à l’entrée est exprimé séparément par 403.



<a id="chap-11"></a>

## 11 · Intelligence artificielle et Groq
### LLM, adaptateur HTTP et limites d’inférence

Un LLM est un modèle qui produit du texte à partir d’un contexte. L’inférence est l’utilisation du modèle pour générer une réponse. SmartLogi s’appuie sur Groq pour cette étape et garde les données et les décisions d’accès côté backend.

**Figure 09. Architecture d’inférence Groq et LLM**

```mermaid
flowchart LR
    ai["AIServiceImpl<br/>Contextualise"]
    http["GroqClient<br/>httpx.post"]
    api["API Groq<br/>Chat completions"]
    model["LLM<br/>Génération distante"]
    ai --> http
    http --> api
    api --> model
    model -.->|Réponse| ai
```

Le trafic sortant transporte le modèle, le prompt et le contexte autorisé. Le résultat revient sous forme de texte.

**Source.** [app/modules/ai/groq_client.py](../app/modules/ai/groq_client.py), lignes 19-32.

```python
        payload = {
            "model": settings.GROQ_MODEL,
            "messages": messages,
            "temperature": 0.3,
            "max_completion_tokens": 800
        }

        try:
            response = httpx.post(
                settings.GROQ_BASE_URL,
                headers=headers,
                json=payload,
                timeout=settings.GROQ_TIMEOUT
            )
```

1. Le payload envoie le modèle configuré et les messages. `temperature=0.3` règle la variation de génération. `max_completion_tokens=800` borne la génération demandée.
2. `httpx.post` exécute l’appel synchrone avec un timeout configuré. L’authentification de l’appel sortant utilise la clé Groq configurée, distincte du JWT de l’utilisateur.
3. `raise_for_status()` vérifie le résultat HTTP. Le client lit `choices[0]["message"]["content"]` et traite une réponse vide comme un échec.

**Périmètre.** Le dépôt montre un client HTTP, un prompt et une projection SQL du colis. La température basse vise à limiter la variation. La fidélité au contexte demeure à vérifier sur les sorties du modèle.

> **Jury. Quel composant possède la vérité métier ?** La base et le service de livraison. Le modèle reçoit une projection autorisée de leurs données et en produit une explication textuelle.



### Le chatbot, de la question à la réponse

Le chatbot est un cas d’usage de consultation assistée. Il associe un colis à une question courte, contrôle l’identité et l’accès à ce colis, puis compose un appel au modèle.

**Figure 10. Requête et réponse complètes du chatbot**

```mermaid
flowchart LR
    in["1 · POST ask<br/>ID + question + Bearer"]
    validate["2 · API FastAPI<br/>Validation et rôle"]
    read["3 · Lecture SQL<br/>Repository colis"]
    check["4 · Filtre objet<br/>Rôle et association"]
    context["5 · Contexte<br/>Colis et événements"]
    prompt["6 · Messages<br/>Prompt + JSON + question"]
    api["7 · Appel Groq<br/>Texte généré ou 503"]
    out["8 · AIResponse<br/>answer et colis_id"]
    in --> validate
    validate --> read
    read --> check
    check --> context
    context --> prompt
    prompt --> api
    api --> out
```

Lire les étapes 1 à 8. Les contrôles d’entrée et d’accès précèdent l’appel Groq. L’échec du fournisseur est traduit en 503.

**Source.** [app/modules/ai/router.py](../app/modules/ai/router.py), lignes 43-51.

```python
    repository = ColisRepository(db)

    service = AIServiceImpl(repository)

    answer = service.ask_about_colis(
        colis_id=colis_id,
        question=data.question,
        user=current_user
    )
```
**Source.** [app/modules/ai/services_impl.py](../app/modules/ai/services_impl.py), lignes 37-44.

```python
                "content": (
                    "Package context:\n"
                    + json.dumps(context, ensure_ascii=False)
                    + "\n\nUser question:\n"
                    + question
                )
            }
        ]
```

1. La route `POST /api/ai/colis/{colis_id}/ask` valide le corps `AIQuestion`, de 3 à 2000 caractères, et résout le compte. Le router vérifie le rôle.
2. Le repository charge le colis. Le service applique les conditions d’accès, construit un dictionnaire de contexte et l’insère dans le message utilisateur avec la question.
3. Le service appelle Groq et renvoie le texte au router. `AIResponse` contient `answer` et `colis_id`. Si une autorisation ou une validation échoue, le modèle n’a pas à être sollicité.

> **Jury. Est-ce une conversation persistante ?** Le code construit deux messages par requête et renvoie une réponse liée au colis. Il ne conserve pas de session de conversation dans les modèles du dépôt.



### Grounding, confidentialité et erreurs du fournisseur

Le grounding consiste à fournir des données de référence au modèle. Ici le contexte est une projection relationnelle ciblée sur un colis, enrichie de ses événements. Le system prompt demande une réponse fondée sur ces données.

**Source.** [app/modules/ai/services_impl.py](../app/modules/ai/services_impl.py), lignes 77-90.

```python
        return {
            "numero_suivi": colis.NumeroSuivi,
            "description": colis.Description,
            "statut": colis.Status.value,
            "priorite": colis.Priorite.value,
            "ville_destination": colis.Villedestination,
            "historique": [
                {
                    "statut": history.statut.value,
                    "commentaire": history.commentaire
                }
                for history in colis.historique_livraison
            ]
        }
```
**Source.** [app/modules/ai/services_impl.py](../app/modules/ai/services_impl.py), lignes 49-53.

```python
        except GroqUnavailableError:
            raise HTTPException(
                status_code=503,
                detail="AI service is temporarily unavailable"
            )
```

1. Contexte transmis : numéro de suivi, description, statut et priorité sous forme de valeurs d’Enum, ville, statuts et commentaires d’historique.
2. Les dates, adresses, identifiants de comptes et preuves ne figurent pas dans cette projection. La relation `historique_livraison` ne déclare pas de tri explicite. Promettre un dernier événement exact ou une date serait donc excessif.
3. Le service sérialise le dictionnaire en JSON, le joint à la question, puis ajoute le `SYSTEM_PROMPT`. Celui-ci demande d’indiquer les informations manquantes, de traiter description et commentaires comme des données et de ne pas modifier de colis.
4. Le client normalise les timeouts, certains échecs HTTP/réseau, certains retours mal formés et la réponse vide. Le service transforme `GroqUnavailableError` en 503.

**Frontière de confiance.** La description, les commentaires et la question peuvent contenir du texte libre. Le prompt aide à cadrer la réponse. La politique d’accès reste dans le backend. Les tests d’IA devraient couvrir la minimisation du contexte, les réponses non étayées et les erreurs du fournisseur. Sources : `app/modules/ai/prompts.py`, `app/modules/ai/services_impl.py`, `app/modules/ai/groq_client.py`.

> **Jury. Est-ce du RAG ?** Au sens large, l’application récupère des données avant génération. Le code montre une lecture SQL par ID et du contexte JSON. Il n’y a ni recherche vectorielle, ni embeddings, ni index documentaire.



<a id="chap-12"></a>

## 12 · Pytest et stratégies de test
### Fixtures, transaction externe et savepoint

Une fixture Pytest prépare les ressources à réutiliser par les tests. Ici l’engine de test est partagé pendant la session Pytest et chaque test peut recevoir une session SQL isolée.

**Source.** [tests/conftest.py](../tests/conftest.py), lignes 34-39.

```python
    database_name = make_url(database_url).database

    if not database_name or "test" not in database_name.lower():
        raise RuntimeError(
            "TEST_DATABASE_URL must point to a test database!"
        )
```
**Source.** [tests/conftest.py](../tests/conftest.py), lignes 61-72.

```python
    connection = test_engine.connect()

    transaction = connection.begin()

    session = Session(
        bind=connection,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint"
    )

    yield session
```

1. `test_engine` lit `TEST_DATABASE_URL` et vérifie que le nom de base contient `test`. Il prépare le schéma avec `create_all` puis `drop_all` et `dispose` au nettoyage. La condition sur le nom doit s’accompagner d’une base réellement dédiée.
2. `db_session` ouvre une connexion et une transaction externe pour un seul test.
3. `join_transaction_mode="create_savepoint"` raccorde la session à la transaction externe avec un savepoint sur un dialecte compatible. Les commits du code testé restent isolables par le rollback de la transaction externe.
4. Après le `yield`, la fixture ferme la session, annule la transaction externe et ferme la connexion. Un `try/finally` explicite rendrait le nettoyage plus robuste si une préparation échouait.

**Configuration.** `tests/pytest.ini` définit la découverte des fichiers `test_*.py`, classes `Test*`, fonctions `test_*`, et marqueurs `unit`, `integration`, `auth`. Ce fichier se trouve sous `tests/`. La sélection de racine se vérifie au lancement depuis la racine du projet.

> **Jury. Pourquoi un savepoint et un rollback final ?** L’application appelle des commits dans ses repositories. Le savepoint aide à tester ce comportement tout en gardant la transaction externe annulable à la fin du test.



### Couverture réelle et scénarios à écrire

Un test unitaire vérifie une règle isolée. Un test d’intégration vérifie la coopération de composants réels. Un test de contrat vérifie la forme, les codes et les garanties échangées entre deux frontières.

**Source.** [tests/conftest.py](../tests/conftest.py), lignes 83-85.

```python
@pytest.fixture(scope="function")
def client(db_session):
    get_db()
```

1. L’état local définit `client(db_session)` et appelle `get_db()`. Comme `get_db` est une fonction génératrice, l’appel seul crée un générateur sans parcourir son corps.
2. La fixture ne renvoie aucun `TestClient` et n’installe aucun `dependency_overrides`. Le commit `101cd6a` montre une version qui installe un override. Le guide retient le fichier de travail.
3. Aucun fichier `test_*.py` n’apparaît dans l’arbre analysé. Les fixtures et la configuration constituent une préparation de tests. La couverture et le comportement à l’exécution n’ont donc pas été attestés par une suite.

| Niveau proposé | Cas représentatif | Résultat à vérifier |
| --- | --- | --- |
| Unitaire | `validate_status_transition`, preuve et `get_colis_context` avec un fake | Successeur valide, saut refusé, objet hors périmètre renvoie 404 sans appel IA |
| Intégration SQL | Création de colis puis erreur d’écriture avant commit | Deux lignes persistent ensemble ou aucune |
| Intégration HTTP | Créer, consulter, modifier via `TestClient` avec une base dédiée | Codes 201, 200, 400, 401, 403, 404, 409 et 422 aux bons endroits |
| Contrat IA | Doubler l’appel HTTPX et simuler réponse vide, timeout ou succès | 503 sur échec, `AIResponse` sur succès, contexte minimal vérifié |

**Réparation proposée.** Restaurer la fixture de client avec override de `get_db`, fournir `TestClient(app)` via `yield` et retirer l’override en fin de test. Garder le fournisseur Groq simulé pour les tests automatisés.

> **Jury. Quand peut-on annoncer que les tests passent ?** Après avoir restauré la suite, collecté des cas effectifs et exécuté ces tests dans une configuration isolée avec les dépendances installées.



<a id="chap-13"></a>

## 13 · Décisions et améliorations
### Améliorer d’abord les garanties métier

Une décision d’architecture traduit un compromis entre complexité, fiabilité et coût de maintenance. Les propositions suivantes répondent à des écarts identifiables dans le code et se valident par un résultat observable.

| Priorité | Décision proposée et raison | Critère de validation |
| --- | --- | --- |
| 1 · Accès | Politique commune par rôle, action et colis. Scope des listes et contrôle des affectations. Lier une inscription à un profil dont l’enrôlement est vérifié. | Un utilisateur légitime voit ses colis. Un objet hors périmètre est refusé. Le flux de compte ne dépend pas du seul ID soumis. |
| 1 · Écriture du statut | Faire converger les deux chemins d’écriture vers un cas d’usage transactionnel, avec champs cohérents et transitions communes. | Une écriture valide produit exactement l’événement attendu. Un refus laisse état et journal inchangés. |
| 1 · Tests | Rétablir la fixture HTTP, ajouter les cas de régression sur accès, transactions et IA. | Une suite collectée contrôle les comportements et isole la base de test. |
| 2 · Modèle | Aligner nullabilité, tailles et noms d’API, gérer les contraintes par migrations versionnées. | Les entrées acceptées sont stockables, les anciennes données restent lisibles. |
| 2 · Concurrence | Gérer les conflits d’unicité et décider du verrouillage ou du contrôle de version sur le statut. | Deux mises à jour concurrentes sur le même état ne créent pas un journal incohérent. |

**Source.** [app/modules/zones/service_impl.py](../app/modules/zones/service_impl.py), lignes 55-62.

```python
        try:
            created_zone = self.repository.create(zone)
        except IntegrityError:
            self.repository.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Zone name or postal code already exists"
            )
```

1. Le service zone tente la création après son contrôle préalable. 2. Il intercepte `IntegrityError` et annule la transaction. 3. Il rend le conflit lisible en 409. C’est un repère existant pour concevoir une gestion ciblée des conflits sur colis et comptes.

> **Jury. Quel correctif livrer en premier ?** Je sécuriserais les droits sur les objets et j’ajouterais les tests de régression correspondants. Je regrouperais ensuite l’écriture du statut pour préserver la fidélité de l’historique.



### Maintenir l’architecture sans élargir le périmètre

La maintenabilité se mesure lors d’un changement précis. Le monolithe modulaire et ses transactions communes sont adaptés au suivi de colis. L’injection et les contrats ciblés sont utiles aux frontières qui rendent aujourd’hui des comportements difficiles à vérifier.

**Source.** [app/modules/colis/repository.py](../app/modules/colis/repository.py), lignes 64-69.

```python
        try:
            if historique is not None:
                colis.historique.append(historique)

            self.db.commit()
            self.db.refresh(colis)
```
**Source.** [app/modules/ai/router.py](../app/modules/ai/router.py), lignes 43-45.

```python
    repository = ColisRepository(db)

    service = AIServiceImpl(repository)
```

1. Le repository de colis attache l’événement, commit et refresh. Une future unité de travail partagée permettrait d’englober plusieurs repositories dans un cas d’usage, avec une seule politique de commit.
2. Le router IA assemble aujourd’hui repository et service. Extraire l’assemblage dans un fournisseur permet d’injecter un client Groq simulé et de garder le handler centré sur HTTP.
3. La liste de colis devrait s’appuyer sur un tri déterministe, puis sur un curseur si le volume justifie une pagination différente.

| Intervention | Points du dépôt | Vérification attendue |
| --- | --- | --- |
| Déploiement reproductible | `app/core/config.py`, manifeste et migrations à ajouter | Démarrage reproductible à partir d’une configuration documentée et d’une base vide |
| Journalisation technique | `app/core/logging.py`, erreurs FastAPI, `app/modules/ai/groq_client.py` | Mesurer durée et échecs sans journaliser clés, jetons ou données inutiles |
| Fiabilité du chatbot | `app/modules/ai/services_impl.py` et `groq_client.py` du même dossier | Borner et ordonner les événements, mesurer la qualité des réponses, gérer les temps d’attente |
| Stabilité du contrat | `app/modules/colis/schemas.py` et `app/modules/Historique/schemas.py` | Clarifier `status`, `statut` et `Status` avec compatibilité contrôlée |

> **Jury. Pourquoi conserver le monolithe à ce stade ?** Une base et une application communes simplifient la cohérence du colis et de son journal. Les premières améliorations portent sur les cas d’usage, les permissions et les tests.



<a id="chap-14"></a>

## 14 · Questions techniques et réponses détaillées
### Architecture, modèles et persistance

**01 · Racontez le trajet complet d’une création de colis.** Le POST dans `app/modules/colis/router.py` valide le schéma et exige le rôle client. `get_colis_service` obtient une session. Le service contrôle le numéro, les références et la preuve, puis construit le colis et son événement initial. `app/modules/colis/repository.py` les enregistre ensemble. Le `response_model` rend le contrat public.

**02 · Où placer un changement de règle métier ?** Partir de `app/modules/colis/service_impl.py` pour la règle de transition. Mettre à jour `app/core/Enums.py` si le vocabulaire d’états évolue et organiser la migration SQL selon le type réellement déployé. Protéger par des tests les transitions existantes, le nouveau passage et l’historique.

**03 · Quelle est la différence entre clé primaire, clé étrangère et contrainte unique ?** Dans `app/modules/colis/models.py`, `id` identifie la ligne. `zone_id` référence la table zones. `NumeroSuivi` est une clé métier unique. Deux lignes ont des identités SQL distinctes mais ne doivent pas partager le même suivi.

**04 · Que se passe-t-il si l’écriture d’historique échoue à la création ?** Si l’erreur survient avant validation de la transaction, `rollback()` annule aussi l’insertion du colis effectuée par `flush()`. Si le commit a déjà réussi et seul le refresh échoue, les deux lignes ont été validées. Le point de commit est la frontière qui explique ces deux résultats.

**05 · Un contrôle applicatif d’unicité suffit-il en concurrence ?** Deux requêtes peuvent toutes deux observer l’absence du numéro de suivi. La contrainte SQL départage les écritures. Le flux colis réalise un rollback en cas d’exception mais ne transforme pas spécifiquement ce conflit concurrent en 409 comme le fait le service zone pour son cas d’unicité.

**06 · Comment démontrer le couplage résiduel ?** Ouvrir `app/modules/colis/service_impl.py`. Le service hérite du contrat, mais importe FastAPI, construit des repositories concrets et manipule des champs ORM. Cela explique la différence entre séparation des responsabilités et inversion complète des dépendances.

**Source.** [app/modules/colis/repository.py](../app/modules/colis/repository.py), lignes 19-26.

```python
            self.db.add(colis)
            self.db.flush()

            historique.colis_id = colis.id
            self.db.add(historique)

            self.db.commit()
            self.db.refresh(colis)
```

**Repère de démonstration.** Suivre l’ID produit par `flush()` jusqu’à la clé étrangère. Montrer ensuite dans le diagramme comment la transaction relie deux tables.



### Cycle, API et sécurité

**07 · Pourquoi une modification sans changement de statut ne crée-t-elle pas un nouvel événement ?** Dans `app/modules/colis/service_impl.py`, les champs sont réassignés, puis le service ne crée l’événement que si `old_status != data.statut`. Le journal décrit les changements d’état, même si d’autres attributs sont corrigés.

**08 · Où se trouve la limite de la preuve de livraison ?** La preuve est une chaîne de chemin. Le service autorise cette chaîne avec l’état `LIVRE`, et le schéma PUT vérifie une extension. Aucun stockage de fichier, vérification de contenu ou obligation générale de preuve n’est montré à cette étape.

**09 · Comment expliquer un 422 plutôt qu’un 400 ?** Le poids non positif échoue à la validation `Field(gt=0)` dans `app/modules/colis/schemas.py`, d’où 422. Un passage d’un état valide à un autre état valide mais interdit atteint le service, d’où 400.

**10 · Comment distinguer 401, 403 et 404 sur le chatbot ?** 401 vient de l’identité absente ou invalide. 403 est utilisé pour le rôle non admis. 404 indique le colis absent ou hors périmètre de propriété ou d’affectation pour les rôles concernés. Ces réponses sont émises avant l’appel au fournisseur.

**11 · Qui choisit le rôle utilisé en autorisation ?** `app/modules/auth/dependencies.py` décode le token, convertit `sub` et charge le compte. `require_roles` compare le rôle de cet objet aux rôles déclarés pour la route. La signature du token n’établit pas à elle seule les droits sur un colis.

**12 · Quel piège éviter en décrivant la sécurité du CRUD ?** Ne pas généraliser ce que fait le chatbot. `app/modules/colis/router.py` pose certains contrôles de rôle. Le service CRUD ne restreint pas les lectures à l’expéditeur courant et ne vérifie pas le rattachement du livreur lors du PUT. Les contrôles par objet du chatbot sont dans son propre service.

**Source.** [app/modules/auth/dependencies.py](../app/modules/auth/dependencies.py), lignes 50-59.

```python
    # 4. Retrieve the user from the database
    repository = UserRepository(db)
    user = repository.get_by_id(user_id)

    # 5. Ensure the user still exists
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"}
```

**Repère de démonstration.** La ligne de lecture en base sépare la validation d’un jeton de la résolution d’un compte réellement présent.



### IA, tests et choix d’évolution

**13 · Que se passe-t-il si Groq dépasse le timeout ?** `app/modules/ai/groq_client.py` intercepte `httpx.TimeoutException` et l’enveloppe dans `GroqUnavailableError`. `app/modules/ai/services_impl.py` transforme cette erreur en 503 avec un message générique. Le colis n’est pas modifié pendant ce flux de lecture.

**14 · Pourquoi préparer le contexte avant l’appel réseau ?** Le backend connaît l’identité, les droits et les données SQL. Il applique le filtre d’accès et projette les champs nécessaires. Le fournisseur reçoit une question et un contexte autorisés. Cela réduit le volume transmis et limite l’exposition des données.

**15 · Peut-on garantir que la réponse mentionne le dernier événement ?** Le contexte IA contient des statuts et commentaires sans dates. Sa relation ne fixe pas de tri. Je vérifierais un ordre explicite sur date et identifiant, puis testerais les réponses sur un historique contenant plusieurs événements.

**16 · Comment tester sans appeler Groq ni la base de développement ?** Remplacer l’adaptateur HTTP par un fake pour les cas IA. Rétablir l’override de `get_db` de `TestClient` et connecter l’intégration à une base dédiée. Tester les codes HTTP, les appels autorisés au client et l’état de la base après rollback.

**17 · Comment vérifier qu’un correctif du POST d’historique est complet ?** Couvrir le nom des champs, les succès avec transition valide, le refus d’un saut, l’absence de doublon si le statut est identique et la cohérence état-événement sur erreur avant commit. Le test doit passer par `app/modules/Historique/router.py`, en plus des tests unitaires de la règle.

**18 · Quel compromis expliquer devant le jury entre démonstration et production ?** Démontrer les parcours stables de création, consultation authentifiée et réponse assistée. Présenter les écarts du POST d’historique, les droits par objet et la couverture Pytest comme du travail identifié, avec le fichier et un test de validation pour chacun.

**Source.** [app/modules/ai/services_impl.py](../app/modules/ai/services_impl.py), lignes 46-53.

```python
        try:
            return self.groq_client.generate_response(messages)

        except GroqUnavailableError:
            raise HTTPException(
                status_code=503,
                detail="AI service is temporarily unavailable"
            )
```

**Repère de démonstration.** Ce `try/except` définit le contrat d’indisponibilité du fournisseur. Les cas de timeout et de réponse vide peuvent être montrés avec un test simulé.



<a id="chap-15"></a>

## 15 · Glossaire des concepts
### De ABAC à JWT

Le chapitre indiqué contient l’extrait exact, la lecture pas à pas et une question de jury associée au concept.

| Terme | Définition appliquée au projet | Où le retrouver |
| --- | --- | --- |
| ABAC | Autorisation fondée sur des attributs. Le chatbot compare profil et affectation au colis. | Ch. 10 · `app/modules/ai/services_impl.py` |
| API et REST | Interface de requêtes structurée autour de ressources, d’URI et de verbes HTTP | Ch. 08 · `app/modules/colis/router.py` |
| Authentification | Établir l’identité à partir d’un secret de connexion ou d’un jeton valide | Ch. 09 · `app/modules/auth/dependencies.py` |
| Autorisation | Évaluer si une identité peut réaliser une action donnée | Ch. 10 · `app/modules/auth/dependencies.py` |
| bcrypt et salt | Hachage de mots de passe à coût réglable et sel par empreinte. bcrypt est étudié comme notion. | Ch. 09 · `app/core/security.py` |
| Claim | Donnée dans le payload du JWT. `sub` identifie le sujet, `exp` borne sa validité. | Ch. 09 · `app/core/security.py` |
| Clean Architecture | Dépendances orientées vers le métier. Le dépôt en reprend la séparation par couches. | Ch. 05 · `app/modules/colis/service_impl.py` |
| CRUD | Opérations de création, lecture, modification et suppression | Ch. 08 · `app/modules/colis/router.py` |
| Dependency injection | Fournir une ressource à son consommateur, comme la session au service | Ch. 03 · `app/modules/colis/dependencies.py` |
| Enum | Ensemble de valeurs nommées, pour limiter statuts, priorités et rôles | Ch. 07 · `app/core/Enums.py` |
| FK | Clé étrangère qui référence une ligne d’une autre table | Ch. 06 · `app/modules/colis/models.py` |
| Fixture | Ressource préparée avec une portée, par exemple une transaction par test | Ch. 12 · `tests/conftest.py` |
| Grounding | Joindre au prompt des données de référence récupérées pour le colis | Ch. 11 · `app/modules/ai/services_impl.py` |
| JWT / Bearer | Jeton signé présenté comme preuve d’identité dans l’en-tête d’autorisation | Ch. 09 · `app/core/security.py` |

> **Jury. Résumez authentification et autorisation sur le chatbot.** FastAPI résout le compte depuis son Bearer. L’application décide ensuite si son rôle et son rattachement l’autorisent à consulter ce colis.



### De LLM à transaction

| Terme | Définition appliquée au projet | Où le retrouver |
| --- | --- | --- |
| LLM et inférence | Modèle de langage et exécution de sa génération de texte | Ch. 11 · `app/modules/ai/groq_client.py` |
| Machine à états | Ensemble d’états et graphe des passages autorisés | Ch. 07 · `app/modules/colis/service_impl.py` |
| Mapper | Convertit les noms et types d’une entrée en objet à persister | Ch. 07 · `app/modules/colis/mapper.py` |
| OpenAPI | Description du contrat HTTP fournie par FastAPI selon les routes et schémas | Ch. 08 · `app/main.py` |
| ORM et modèle | Mapping des lignes SQL vers des objets avec champs et relations | Ch. 06 · `app/modules/colis/models.py` |
| Pagination | Lecture par fenêtres. `skip` est le décalage et `limit` la taille maximale. | Ch. 08 · `app/modules/colis/repository.py` |
| Prompt système | Instructions et limites de la réponse envoyées au LLM | Ch. 11 · `app/modules/ai/prompts.py` |
| RBAC | Autorisation selon un rôle, vérifié par `require_roles` ou par le router IA | Ch. 10 · `app/modules/auth/dependencies.py` |
| Repository | Encapsule requêtes et opérations de persistance | Ch. 03 · `app/modules/colis/repository.py` |
| Rollback et savepoint | Annulation d’une transaction et point d’isolation interne à une transaction | Ch. 06 et 12 · `tests/conftest.py` |
| Schema Pydantic | Valide les entrées et décrit les réponses sérialisées | Ch. 08 · `app/modules/colis/schemas.py` |
| Session | Unité de suivi d’objets et interface avec les transactions SQL | Ch. 03 et 06 · `app/core/database.py` |
| SOLID | Cinq principes sur la responsabilité, l’extension, les contrats et les dépendances | Ch. 05 · `app/modules/colis/service.py` |
| Transaction, flush et commit | Le flush synchronise en cours de transaction. Le commit valide l’unité de travail. | Ch. 06 · `app/modules/colis/repository.py` |

> **Jury. Quel fichier ouvrir en premier pour expliquer SmartLogi ?** `app/main.py` donne la carte d’ensemble. Le parcours d’une requête de colis permet ensuite de relier cette carte aux schémas, aux règles et à la transaction.
