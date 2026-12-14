# NYAMA

NYAMA est une application web qui met en relation les consommateurs et les restaurateurs. Elle permet de decouvrir des etablissements, consulter leurs menus, publier des avis et gerer les fiches depuis un espace adapte au role de chaque utilisateur.

[Depot GitHub](https://github.com/arsene5-svg/Nyama)

## Sommaire

- [Vue d'ensemble](#vue-densemble)
- [Fonctionnalites](#fonctionnalites)
- [Architecture](#architecture)
- [Technologies utilisees](#technologies-utilisees)
- [Structure du projet](#structure-du-projet)
- [Modele de donnees](#modele-de-donnees)
- [Roles et autorisations](#roles-et-autorisations)
- [Fonctionnement des modules](#fonctionnement-des-modules)
- [Routes principales](#routes-principales)
- [Installation locale](#installation-locale)
- [Configuration](#configuration)
- [Creation du compte administrateur](#creation-du-compte-administrateur)
- [Utilisation](#utilisation)
- [Securite](#securite)
- [Tests](#tests)
- [Etat actuel du projet](#etat-actuel-du-projet)
- [Evolutions possibles](#evolutions-possibles)
- [Deploiement](#deploiement)

## Vue d'ensemble

Le projet est developpe avec l'architecture Flask Application Factory. La fonction `create_app()` initialise l'application, la configuration, SQLAlchemy, les sessions, la protection CSRF, les blueprints et les commandes CLI.

SQLite est utilise en developpement et la base est creee automatiquement dans `instance/nyama.db`.

## Fonctionnalites

### Espace public

- Affichage des etablissements mis en avant.
- Affichage des etablissements recemment ajoutes.
- Recherche par nom, type de cuisine ou adresse.
- Filtrage des restaurants par cuisine.
- Consultation des informations d'un restaurant.
- Consultation des produits disponibles.
- Affichage de la note moyenne et des avis.

### Comptes utilisateur

- Inscription comme client ou restaurateur.
- Connexion avec verification du mot de passe.
- Deconnexion et nettoyage de la session.
- Mise a jour du nom et du mot de passe depuis le tableau de bord.
- Protection des mots de passe avec hachage Werkzeug.

### Gestion des restaurants

- Creation d'un ou plusieurs etablissements par un restaurateur.
- Modification des informations de l'etablissement.
- Ajout d'une image de couverture via une URL HTTP ou HTTPS.
- Gestion des produits et de leur disponibilite.
- Mise en avant possible par un administrateur.

### Gestion des avis

- Publication d'un avis note de 1 a 5.
- Mise a jour de son propre avis.
- Suppression de ses propres avis.
- Suppression des avis par un administrateur.
- Une seule review par utilisateur et par restaurant.

### Administration

- Consultation des comptes utilisateurs.
- Consultation des etablissements.
- Consultation de tous les avis.
- Modification des roles des utilisateurs.
- Protection contre le retrait volontaire de son propre role administrateur.

## Architecture

NYAMA suit une architecture modulaire MVC simplifiee :

```text
Navigateur
    |
    | HTTP / formulaires / sessions
    v
Flask routes / blueprints
    |
    | validation metier
    v
Modeles SQLAlchemy
    |
    | SQL
    v
Base SQLite
```

### Couche de presentation

- Templates Jinja2 dans `app/templates/`
- Styles CSS dans `app/static/css/`
- JavaScript dans `app/static/js/`
- Page de mise en page commune dans `base.html`

### Couche applicative

- Blueprints Flask pour separer les domaines fonctionnels.
- Decoration des routes protegees par `login_required`.
- Verification des roles directement dans les routes.
- Gestion des messages temporaires avec `flash`.

### Couche de donnees

- SQLAlchemy gere les objets et les requetes.
- Flask-SQLAlchemy initialise la session et l'acces a la base.
- Les relations sont definies avec `db.relationship()`.
- Les contraintes sont appliquees par le modele SQLAlchemy.

### Architecture de demarrage

`app/__init__.py` cree l'application par `create_app()`. Cette fonction :

1. Charge la configuration depuis `config.py`.
2. Cree le dossier `instance/`.
3. Initialise SQLAlchemy.
4. Charge les modeles.
5. Charge l'utilisateur depuis la session avant chaque requete.
6. Verifie les jetons CSRF sur les mutations HTTP.
7. Enregistre tous les blueprints.
8. Declare la commande CLI `create-admin`.
9. Cree automatiquement les tables avec `db.create_all()`.

## Technologies utilisees

| Technologie | Role |
|---|---|
| Python | Langage principal |
| Flask | Framework web |
| Flask-SQLAlchemy | Integration de SQLAlchemy |
| SQLAlchemy | ORM et gestion de la base |
| Jinja2 | Moteur de templates |
| Werkzeug | Hachage des mots de passe |
| SQLite | Base locale |
| HTML, CSS, JavaScript | Interface utilisateur |
| unittest | Tests automatises |

## Structure du projet

```text
Nyama/
|-- index.py                       # Point d'entree (Vercel / execution directe)
|-- config.py                      # Configuration Flask et SQLite
|-- requirements.txt               # Dependances Python
|-- README.md                      # Documentation du projet
|-- app/
|   |-- __init__.py                # Application Factory et configuration globale
|   |-- security.py                # Decorateurs de protection
|   |-- models/
|   |   |-- user.py                # Comptes et mots de passe
|   |   |-- restaurant.py          # Etablissements
|   |   |-- product.py             # Produits et menus
|   |   |-- review.py              # Notes et commentaires
|   |   |-- order.py               # Commandes conservees dans le modele
|   |-- routes/
|   |   |-- main.py                # Page d'accueil
|   |   |-- auth.py                # Inscription, connexion, deconnexion
|   |   |-- restaurants.py         # Recherche, fiche et avis
|   |   |-- products.py            # Administration des menus
|   |   |-- dashboard.py           # Tableaux de bord et administration
|   |-- templates/                 # Templates Jinja2
|   `-- static/
|       |-- css/style.css
|       `-- js/main.js
|-- tests/
|   |-- __init__.py
|   `-- test_workflows.py          # Tests fonctionnels des workflows
`-- instance/
    `-- nyama.db                   # Base SQLite locale
```

## Modele de donnees

```mermaid
erDiagram
    USER ||--o{ RESTAURANT : possede
    USER ||--o{ REVIEW : publie
    USER ||--o{ ORDER : passe
    RESTAURANT ||--o{ PRODUCT : propose
    RESTAURANT ||--o{ REVIEW : recoit
    RESTAURANT ||--o{ ORDER : concerne

    USER {
        integer id PK
        string name
        string email UK
        string password_hash
        string role
        datetime created_at
    }
    RESTAURANT {
        integer id PK
        integer owner_id FK
        string name
        string cuisine
        text description
        string address
        string phone
        string cover_image
        boolean is_featured
        datetime created_at
    }
    PRODUCT {
        integer id PK
        integer restaurant_id FK
        string name
        string category
        text description
        numeric price
        boolean is_available
    }
    REVIEW {
        integer id PK
        integer user_id FK
        integer restaurant_id FK
        integer rating
        text comment
        datetime created_at
        datetime updated_at
    }
    ORDER {
        integer id PK
        integer customer_id FK
        integer restaurant_id FK
        numeric total
        string status
        datetime created_at
    }
```

### Classe `User`

La classe `User` represente les comptes et contient :

- Identifiant unique.
- Nom.
- Adresse courriel unique.
- Mot de passe hache.
- Role : `customer`, `restaurateur` ou `admin`.
- Date de creation.

Ses methodes principales sont `set_password()` et `check_password()`.

### Classe `Restaurant`

Un restaurant contient son proprietaire, son nom, sa cuisine, sa description, son adresse, son telephone, son image de couverture et son statut `is_featured`.

La suppression d'un utilisateur proprietaire ou d'un restaurant est cascada jusqu'aux etablissements, produits ou avis associes.

### Classe `Product`

Chaque produit appartient a un restaurant et contient :

- Son nom.
- Sa categorie.
- Sa description.
- Son prix decimal.
- Son statut de disponibilite.

### Classe `Review`

Un avis appartient a un utilisateur et a un restaurant. Il contient une note comprise entre 1 et 5 et un commentaire.

La contrainte `uq_review_user_restaurant` empeche plusieurs avis du meme utilisateur pour le meme restaurant. Une contrainte de verification limite la note a la plage 1-5.

### Classe `Order`

La classe `Order` contient un client, un restaurant, un total, un statut et une date de creation. Elle constitue une base pour une future fonction de commande.

Les paiements et le parcours complet de commande ne sont pas actuellement exposés dans l'interface.

## Roles et autorisations

| Fonction | Client | Restaurateur | Administrateur |
|---|:---:|:---:|:---:|
| Consulter les restaurants | Oui | Oui | Oui |
| Rechercher et filtrer | Oui | Oui | Oui |
| Publier ou modifier un avis | Oui | Non | Non |
| Supprimer son propre avis | Oui | N/A | Oui |
| Creer un restaurant | Non | Oui | Non |
| Modifier ses restaurants | Non | Oui | Oui |
| Gerer les produits | Non | Ses restaurants | Les restaurants autorises |
| Mettre en avant un restaurant | Non | Non | Oui |
| Modifier les roles | Non | Non | Oui |
| Creer un compte admin par formulaire | Non | Non | CLI uniquement |

## Fonctionnement des modules

### Authentification

La connexion conserve l'identifiant de l'utilisateur dans la session. Avant chaque requete, `load_user()` charge cet utilisateur dans `g.user`.

Les mots de passe ne sont pas stockes en clair : ils sont transformes en hachages avec Werkzeug.

### Tableau de bord

Le contenu du tableau de bord depend du role :

- Client : ses avis.
- Restaurateur : ses etablissements et leurs produits.
- Administrateur : comptes, restaurants et avis.

### Restaurants

La liste peut etre recherchee par nom, cuisine ou adresse. Les resultats mis en avant sont affiches avant les autres dans certaines vues.

La fiche detaillee affiche :

- Les informations du restaurant.
- Les produits disponibles.
- Les avis publies.
- La moyenne des notes.
- Le formulaire d'avis pour un client connecte.

### Produits

Les operations de creation, modification, suppression et modification de disponibilite verifient que l'utilisateur est proprietaire du restaurant ou administrateur.

Le prix accepte un point ou une virgule decimal, puis est converti en `Decimal`.

### Avis

Un client peut creer ou modifier son avis sur un restaurant. Un avis existant est automatiquement mis a jour plutot que duplique.

### Administration

Un administrateur peut mettre un restaurant en avant, consulter tous les comptes et tous les avis, et modifier les roles autorises.

## Routes principales

| Route | Methode | Role | Description |
|---|---|---|---|
| `/` | GET | Public | Page d'accueil |
| `/restaurants/` | GET | Public | Recherche des restaurants |
| `/restaurants/<id>` | GET | Public | Fiche detaillee |
| `/auth/register` | GET, POST | Invite | Creation de compte |
| `/auth/login` | GET, POST | Invite | Connexion |
| `/auth/logout` | POST | Connecte | Deconnexion |
| `/dashboard/` | GET | Connecte | Tableau de bord adapte au role |
| `/dashboard/profile` | POST | Connecte | Mise a jour du profil |
| `/dashboard/restaurants` | POST | Restaurateur | Creation d'un restaurant |
| `/dashboard/restaurants/<id>` | POST | Proprietaire/admin | Modification d'un restaurant |
| `/dashboard/restaurants/<id>/featured` | POST | Admin | Mise en avant |
| `/dashboard/users/<id>/role` | POST | Admin | Modification du role |
| `/restaurants/<id>/reviews` | POST | Client | Creation ou mise a jour d'un avis |
| `/restaurants/reviews/<id>/delete` | POST | Auteur/admin | Suppression d'un avis |
| `/products/restaurants/<id>` | POST | Proprietaire/admin | Creation d'un produit |
| `/products/<id>/update` | POST | Proprietaire/admin | Modification d'un produit |
| `/products/<id>/availability` | POST | Proprietaire/admin | Disponibilite |
| `/products/<id>/delete` | POST | Proprietaire/admin | Suppression |

## Installation locale

### Prerequis

- Python 3.12 recommande.
- `pip`.
- Git, si vous souhaitez cloner le depot.

### Windows

Clonez le projet :

```powershell
git clone https://github.com/arsene5-svg/Nyama.git
cd Nyama
```

Crez puis activez l'environnement virtuel :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Installez les dependances :

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Lancez l'application :

```powershell
$env:SECRET_KEY = "remplacez-cette-valeur-en-developpement"
flask --app app:create_app run --debug
```

Ouvrez ensuite :

```text
http://127.0.0.1:5000
```

## Configuration

La configuration est centralisee dans `config.py`.

| Variable | Valeur par defaut | Description |
|---|---|---|
| `SECRET_KEY` | Cle de developpement | Signe les sessions Flask |
| `SQLALCHEMY_DATABASE_URI` | `sqlite:///instance/nyama.db` | Connexion SQLAlchemy |
| `SQLALCHEMY_TRACK_MODIFICATIONS` | `False` | Desactive le suivi inutile des modifications |

Pour un deploiement, definissez une vraie cle secrete :

```powershell
$env:SECRET_KEY = "cle-longue-aleatoire-a-conserver-secrete"
```

Une cle ne doit jamais etre publiee dans GitHub. Utilisez les variables d'environnement de votre plateforme.

## Creation du compte administrateur

L'inscription publique ne permet pas de creer un administrateur. Utilisez la commande Flask :

```powershell
flask --app app:create_app create-admin
```

La commande demande :

- Le nom.
- L'adresse courriel.
- Le mot de passe avec confirmation.

Le mot de passe doit contenir au moins huit caracteres.

## Utilisation

### Comme client

1. Inscrivez-vous avec le role `Client`.
2. Consultez les restaurants depuis la page de recherche.
3. Ouvrez une fiche.
4. Publiez une note de 1 a 5 avec un commentaire.
5. Retrouvez ou modifiez votre avis depuis votre tableau de bord.

### Comme restaurateur

1. Inscrivez-vous avec le role `Restaurateur`.
2. Ouvrez votre tableau de bord.
3. Creez un etablissement.
4. Renseignez le nom, la cuisine, l'adresse et les informations facultatives.
5. Ajoutez les produits du restaurant.
6. Modifiez les prix ou les disponibilites.

### Comme administrateur

1. Creez le compte avec la commande CLI.
2. Connectez-vous.
3. Consultez les comptes, les restaurants et les avis.
4. Modifiez les roles autorises.
5. Mettre ou retirer des etablissements en avant.

## Securite

Le projet comporte plusieurs protections :

- Mots de passe haches avec Werkzeug.
- Jeton CSRF pour les requetes POST, PUT, PATCH et DELETE.
- Controle des types de compte lors de l'inscription.
- Verification de connexion pour les actions protegees.
- Verification du proprietaire avant les operations sur les restaurants et produits.
- Verification des roles pour les operations administratives.
- Validation des longueurs des champs.
- Redirection securisee apres connexion.
- E-mail normalise en minuscules.
- Session effacee lors de la connexion et de la deconnexion.

Les futures versions devraient remplacer SQLite par une base adapte a la production, utiliser des cookies securises, ajouter une limitation de tentatives de connexion et adopter une gestion centralisee des erreurs.

## Tests

Les tests utilisent `unittest` avec une base SQLite en memoire.

Lancez les tests depuis la racine du projet :

```powershell
python -m unittest discover -s tests -v
```

Les tests actuels couvrent principalement :

- Le nombre d'etablissements geres par un restaurateur.
- La creation et la modification d'un produit.
- La mise a jour d'un avis unique pour un client.
- L'interdiction d'actions produit pour un client.
- La mise en avant d'un restaurant par un administrateur.
- La demande d'un jeton CSRF pour les POST non testes.

## Etat actuel du projet

Fonctionnalites actuellement implantees :

- Inscription et connexion.
- Trois roles.
- Gestion de plusieurs restaurants.
- Gestion des produits et disponibilites.
- Recherche et filtrage.
- Publication et modification des avis.
- Tableau de bord par role.
- Administration des utilisateurs et des avis.
- Protection CSRF.
- Creation automatique de la base SQLite.

Fonctionnalites non implantees :

- Paiement.
- Panier.
- Parcours complet de commande accessible depuis les routes.
- Avis avec moderation avancee.
- Televersement local d'images.
- API REST.
- Notification par courriel.
- Recuperation du mot de passe.
- Deploiement automatisé.

## Evolutions possibles

- Implementer le modele `Order` dans l'interface.
- Ajouter une API REST pour une application mobile.
- Ajouter un paiement en ligne via un prestataire externe.
- Permettre l'envoi local d'images.
- Ajouter les statistiques des restaurateurs.
- Permettre aux administrateurs de moderer les avis signales.
- Ajouter une recherche geographique.
- Migrer vers PostgreSQL en production.
- Ajouter Alembic pour gerer les migrations de schema.
- Ajouter des tests de couverture plus complete.
- Ajouter GitHub Actions pour lancer les tests automatiquement.
- Ajouter la recuperation de mot de passe.

## Deploiement

Avant un deploiement public :

1. Generer une `SECRET_KEY` longue et aleatoire.
2. L'enregistrer comme variable d'environnement.
3. Ajouter un serveur WSGI tel que Gunicorn.
4. Remplacer SQLite par PostgreSQL ou par une autre base persistance.
5. Activer HTTPS.
6. Configurer les fichiers journaux.
7. Ajouter un pipeline de tests GitHub Actions.

Exemple conceptuel de commande de production :

```text
gunicorn "app:create_app()"
```

Le serveur WSGI, Gunicorn et la base PostgreSQL devront etre ajoutes explicitement selon la plateforme choisie.
