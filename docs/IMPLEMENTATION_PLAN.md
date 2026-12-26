# Plan d’implémentation SmartLogi SDMS

## Audit initial

Périmètre inspecté : 85 sources Python, les huit routers, les modèles et leurs repositories, les schémas Pydantic, la configuration, les guides techniques dans `docs/` et les fixtures. Aucun README, brief indépendant, manifeste de dépendances, frontend ou script de migration n’est présent au départ. Les exigences du message de mission gouvernent les décisions en l’absence d’un autre brief.

Vérifications initiales sur une configuration SQLite éphémère avec des paramètres de test générés : les 85 sources sont syntaxiquement valides, l’application exporte 16 chemins OpenAPI et les mappers SQLAlchemy se configurent. Pytest termine la collecte avec zéro cas et le code de sortie 5. `tests/conftest.py` avait déjà une modification locale et la fixture de client ne fournissait aucune instance. Aucun test contre une base existante n’a été lancé.

| Fonctionnalité | État initial | Constat |
| --- | --- | --- |
| Composition FastAPI, OpenAPI | Terminée sur la base auditée | Import de l’application et génération du schéma vérifiés |
| Zones, livreurs, expéditeurs, destinataires | Partiellement implémentée | Routes CRUD présentes, contrôles de rôle incomplets, recherche et comptages absents |
| Authentification | Partiellement implémentée | Hash, émission JWT et compte courant présents. Enrôlement basé sur un ID de profil fourni et normalisation incohérente de l’e-mail |
| RBAC et ABAC | Implémentée avec défauts | Plusieurs actions n’exigent que l’authentification. Le périmètre objet du chatbot est local et dissocié du CRUD |
| Colis, cycle, affectation | Partiellement implémentée | Création avec numéro et statut fournis, zone du livreur non comparée, historique modifiable via un second parcours divergent |
| Journal et atomicité | Implémentée avec défauts | Le dépôt groupe le colis et l’événement dans certains parcours. Le POST d’historique utilise des attributs inexistants |
| Justificatifs | Manquante | Contrôle d’une extension de chemin uniquement, sans upload ni stockage |
| Recherche, filtres, tri | Partiellement implémentée | Pagination par offset et limite, sans tri garanti sur la liste des colis |
| Groq | Partiellement implémentée | Client HTTP et prompt présents. Accès, contexte et erreurs à consolider. Service distant non joint pendant l’audit |
| Gestion globale des erreurs, migrations, tests exécutables, frontend | Manquante | Stubs ou fichiers absents |
| Suivi public | Manquante, conditionnelle | Le dépôt et le brief ne prévoient pas de contrat public établi. Activer explicitement une réponse réduite si l’opérateur le souhaite |

## Ordre de livraison

1. Restaurer un environnement reproductible, séparer les tests des données métier et poser la migration initiale puis les évolutions de schéma.
2. Exiger un rôle pour l’administration et centraliser le contrôle objet des colis, de l’historique, de l’IA et des preuves. Provisionner les comptes par un gestionnaire et le premier gestionnaire par une commande locale.
3. Générer les numéros au serveur, imposer CREE à l’entrée, contrôler l’affectation à la zone, appliquer un seul cas d’usage de transition et écrire l’événement dans la même transaction. Garder un PDF, JPEG ou PNG privé, accessible à un demandeur autorisé.
4. Ajouter recherche, filtres, tri stable et comptages. Garder les listes JSON et fournir le total en en-tête. Utiliser un endpoint de statistiques gestionnaire pour les agrégats.
5. Exposer les données de référentiel utiles à chaque rôle. Les clients administrent leurs propres destinataires. Les destinataires historiques restent consultables via les colis déjà autorisés.
6. Ajouter les tests unitaires et HTTP sur une base jetable, avec Groq simulé au niveau HTTP. Vérifier aussi les migrations sur PostgreSQL si un environnement isolé peut être démarré.
7. Construire l’interface française et vérifier les parcours des rôles, le build et les dispositions responsive. Documenter démarrage, preuves et limites dans le rapport.

Les corrections d’authentification et d’upload suivent les recommandations OWASP de contrôle au niveau de la ressource et de stockage hors accès public. [Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) · [File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html).
