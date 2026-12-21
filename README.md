# Smart Delivery

Smart Delivery est une API REST de gestion des livraisons de colis. Un expéditeur crée une demande, le gestionnaire affecte un livreur de la bonne zone, le livreur fait avancer la livraison et le destinataire peut suivre le colis avec son numéro de suivi.

L’API utilise FastAPI, Pydantic, SQLAlchemy synchrone, PostgreSQL, Alembic et pytest. Le projet cible Python 3.13.

## Installation

Créer une base PostgreSQL `sdms` et un rôle local qui peut s’y connecter et y créer les tables. Copier `.env.example` vers `.env` et renseigner le rôle, le mot de passe, l’hôte, le port et le nom de la base dans `DATABASE_URL`. Ne pas versionner `.env`.

Avec uv, depuis la racine du dépôt.

```bash
uv sync --locked
uv run alembic upgrade head
uv run smart-delivery
```

Avec pip, créer et activer un environnement virtuel Python 3.13, puis exécuter les commandes suivantes.

```bash
python -m pip install -e .
alembic upgrade head
smart-delivery
```

Le point d’entrée peut aussi être exécuté par `uvicorn app.main:app --reload`.

| Variable | Usage |
|---|---|
| `DATABASE_URL` | URL PostgreSQL pour psycopg, de la forme `postgresql+psycopg://...` |
| `APP_NAME` | Titre de l’application dans Swagger |
| `DEBUG` | Active les journaux SQL en développement |
| `MAX_FILE_SIZE` | Limite de preuve en octets, jusqu’à 5 Mio (5 242 880 octets) |
| `UPLOAD_DIR` | Répertoire local privé des preuves, `uploads/` par défaut |

`alembic current` affiche la révision appliquée. `alembic heads` affiche la dernière révision disponible. Après migration, `alembic check` vérifie les écarts détectables entre les modèles et la base. La première révision est l’ancienne révision vide. La suivante crée les six tables. Sur un environnement partagé ayant déjà un schéma créé manuellement, comparer ce schéma aux migrations avant de les appliquer.

## API et Swagger

Ouvrir [Swagger UI](http://127.0.0.1:8000/docs), [ReDoc](http://127.0.0.1:8000/redoc) ou le [schéma OpenAPI](http://127.0.0.1:8000/openapi.json).

![Swagger — opérations des référentiels](docs/swagger-referentiels.png)

![Swagger — opérations Colis et Historique](docs/swagger-colis.png)

| Acteur | Opérations |
|---|---|
| Gestionnaire | CRUD sous `/zones/`, `/clients-expediteurs/`, `/destinataires/` et `/livreurs/`. Liste `GET /colis/`, détail `GET /colis/{colis_id}`, modification `PATCH` et suppression `DELETE` sur ce même chemin. Affectation `PATCH /colis/{colis_id}/affectation`. |
| Client expéditeur | Création `POST` et liste `GET /clients-expediteurs/{client_id}/colis`. |
| Livreur | `GET /livreurs/{livreur_id}/colis`. Transition `PATCH /livreurs/{livreur_id}/colis/{colis_id}/statut`. Dépôt `POST /livreurs/{livreur_id}/colis/{colis_id}/preuve` avec le champ multipart `fichier`. |
| Suivi et historique | Suivi public `GET /suivi/{numero_suivi}`. Historique de gestion `GET /colis/{colis_id}/historique`. |

Les identifiants dans les URLs représentent les acteurs pour l’exercice. L’API vérifie que le livreur indiqué est celui du colis pour les opérations de statut et de preuve.

Les listes utilisent `page`, `size`, `q` et `sort=asc|desc`. Les colis acceptent aussi `statut`, `id_zone`, `ville`, `priorite` et `id_livreur`. La réponse expose `items`, `total`, `page`, `size` et `pages`.

### Démonstration

1. Créer deux zones et un livreur dans chaque zone. Créer un expéditeur et un destinataire.
2. Créer un colis via l’URL de l’expéditeur. Envoyer `description`, `poids` (par exemple `"1.25"`), `ville_destination`, `id_zone`, `id_destinataire` et éventuellement `priorite`.
3. Affecter le colis avec `{"id_livreur": 1}` en utilisant l’identifiant d’un livreur de la bonne zone.
4. Faire avancer le statut dans l’ordre `CREE → COLLECTE → EN_STOCK → EN_TRANSIT → LIVRE`. Envoyer le statut cible, par exemple `{"statut": "COLLECTE"}`.
5. En transit, déposer une preuve JPEG, PNG ou PDF valide. En cas de remplacement, le nouveau fichier reçoit un nom généré et l’ancien est nettoyé après validation SQL.
6. Consulter le suivi avec le numéro renvoyé à la création, puis comparer avec l’historique de gestion.

Les erreurs les plus utiles à montrer sont `404` pour une ressource absente, `403` pour un autre livreur, `409` pour un doublon ou une transition impossible et `422` pour un livreur hors zone ou une preuve manquante ou invalide.

Les erreurs utilisent le format `{"error":{"code":"NOT_FOUND","message":"Colis introuvable"}}`. Le code est destiné aux clients de l’API. Le message est lisible par l’utilisateur. Une erreur technique `500` renvoie un message générique.

## Architecture

Les routers définissent le contrat HTTP et injectent un service par requête. Les schémas Pydantic valident les données. Les mappers convertissent les données d’entrée et de sortie. Les repositories exécutent les requêtes SQLAlchemy. Le service vérifie les règles métier et possède le commit. Pour une opération sur un colis, ses écritures et celles de l’historique utilisent la même session.

Les modules métier se trouvent sous `src/app/modules/`. Le module `core` fournit la configuration, les sessions, la pagination, les transactions et les handlers d’erreur. Le [diagramme PlantUML](docs/sdms.puml) décrit les six entités et leurs relations.

## Tests

Définir `SDMS_TEST_DATABASE_URL` avec l’URL d’une instance PostgreSQL dédiée aux tests. Le rôle doit pouvoir créer un schéma. La suite crée un schéma isolé, applique Alembic, vérifie le schéma et nettoie ce schéma après exécution.

```bash
uv run pytest -q
```

La suite couvre les référentiels, les règles de création et de modification, les refus métier, les trois formats de preuve, le remplacement, le suivi public, la cascade d’historique, le rollback et deux écritures concurrentes.
