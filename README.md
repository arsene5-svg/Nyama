# NYAMA

NYAMA met en relation les consommateurs et les restaurateurs : découverte d'adresses, menus, avis et espaces de gestion.

## Fonctionnalités actuelles

- Pages publiques d'accueil, de recherche et de détail des restaurants.
- Inscription et connexion avec comptes client et restaurateur.
- Création et gestion d'un établissement et de ses produits par le restaurateur.
- Publication, modification et suppression des avis clients.
- Espace d'administration pour consulter les comptes et modérer les avis.
- Base SQLite créée automatiquement dans `instance/nyama.db`.

Les commandes et paiements ne sont pas inclus dans cette première version.

## Installation sous Windows

Depuis la racine du projet, activez l'environnement virtuel et installez les dépendances :

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Définissez une clé secrète pour les sessions, puis démarrez le serveur :

```powershell
$env:SECRET_KEY = "remplacer-par-une-cle-secrete-longue"
flask --app app:create_app run --debug
```

Ouvrez ensuite <http://127.0.0.1:5000>.

## Créer le premier administrateur

Les comptes administrateur ne peuvent pas être créés depuis le formulaire public. Dans le terminal du projet, exécutez :

```powershell
flask --app app:create_app create-admin
```

La commande demande le nom, l'adresse courriel et un mot de passe. Elle peut aussi être utilisée avant de démarrer le serveur.

## Rôles

- **Client** : consulter les fiches et menus, publier et gérer ses avis.
- **Restaurateur** : créer son établissement, gérer ses informations et ses produits, consulter ses avis.
- **Administrateur** : consulter les comptes et supprimer les avis signalés ou inappropriés.

Pour une mise en production, configurez une `SECRET_KEY` privée et remplacez SQLite par une base adaptée au déploiement.
