# Configuration des Agents IA - Projet TrackPanne-UN

Ce document définit le contexte général, l'architecture et les règles indispensables à respecter par les agents d'intelligence artificielle et les développeurs intervenant sur le projet **TrackPanne-UN**.

> **Avant toute modification**, consultez également les documents présents dans le dossier `docs/` (en particulier `docs/charte-graphique/` pour toute intervention sur l'interface utilisateur).

---

## 1. Contexte du Projet & Métier
**TrackPanne-UN** (Système de gestion et de suivi des pannes) est une application web collaborative permettant de signaler, qualifier, affecter et suivre la résolution des pannes au sein d'une structure organisationnelle.

L'équipe de développement travaille en environnement multi-OS : **Windows**, **Ubuntu** et **Kali Linux**.

### Modules fonctionnels (alignés sur les branches Git) :
- **Module 1 — Gestion des utilisateurs et des autorisations** (`feature/gestion-utilisateurs-autorisations`) : comptes utilisateurs, rôles, permissions et authentification.
- **Module 2 — Gestion de la structure** (`feature/gestion-structure`) : organisation interne (sites, bâtiments, locaux, services, équipements ou matériels concernés).
- **Module 3 — Gestion des signalements et du suivi** (`feature/gestion-signalement-suivi`) : déclaration des pannes, affectation, changement de statut, historique et suivi de résolution.

---

## 2. Architecture Technique & Stack
L'architecture repose sur un découpage strict entre le client (SPA) et le serveur (API REST) :

- **Backend API** : Django 6.1.4 (Python 3.14), Django REST Framework (`djangorestframework==3.18.3`), `django-cors-headers==4.9.0`.
  - *Note : `rest_framework` et `corsheaders` sont présents dans `backend/requirements.txt` mais restent à activer dans `backend/core/settings.py`. La stratégie d'authentification (ex. JWT / SimpleJWT ou sessions) est à configurer dans le Module 1.*
- **Base de données** : SQLite en développement local (`backend/db.sqlite3`) ; PostgreSQL recommandé en staging/production.
- **Frontend SPA** : React.js 19 (JavaScript / `.jsx`), compilé avec **Vite 8**, linté avec **Oxlint**.
- **Styles** : CSS global et variables CSS (`frontend/src/index.css`) alignés sur la charte graphique (`docs/charte-graphique/`).
- **Routage & requêtes API (à installer selon besoin)** : ex. `react-router-dom` pour le routage, `fetch` natif ou `axios` dans `frontend/src/services/`.

---

## 3. Structure du Projet
Le dépôt est organisé de la manière suivante :

```text
TrackPanne-UN/
├── AGENTS.md                 # Règles et contexte partagés (IA & équipe)
├── README.md                 # Guide d'installation multi-OS
├── docs/                     # Documentation partagée du projet
│   └── charte-graphique/     # Charte graphique, maquettes, palette, polices
├── backend/                  # Code source Django / DRF
│   ├── core/                 # Configuration globale (settings.py, urls.py, wsgi.py, asgi.py)
│   ├── <app_module>/         # Applications Django par module (à créer à la racine de backend/)
│   ├── manage.py
│   ├── requirements.txt
│   └── db.sqlite3            # Ignoré en production / local
└── frontend/                 # Code source React.js + Vite
    ├── public/               # Ressources statiques publiques (favicon, etc.)
    ├── src/
    │   ├── assets/           # Logos, icônes, images importés dans le code
    │   ├── components/       # Composants React réutilisables (à créer)
    │   ├── pages/            # Pages / vues principales par module (à créer)
    │   ├── services/         # Centralisation des appels API vers Django (à créer)
    │   ├── context/          # État global partagé, ex. authentification (optionnel)
    │   ├── index.css         # Styles globaux et variables CSS (:root)
    │   ├── App.jsx
    │   └── main.jsx
    ├── package.json
    └── vite.config.js
```

---

## 4. Commandes de Développement & Tests

### Backend (Django)
Les commandes backend doivent être lancées depuis le dossier **`backend/`** (où se trouvent `venv/` et `requirements.txt`) :

- **Activer l'environnement virtuel** :
  - Windows (CMD) : `venv\Scripts\activate`
  - Windows (PowerShell) : `.\venv\Scripts\Activate.ps1`
  - Ubuntu / Kali Linux : `source venv/bin/activate`
- **Installer les dépendances** : `pip install --upgrade pip && pip install -r requirements.txt`
- **Lancer le serveur local** : `python manage.py runserver` (`http://127.0.0.1:8000/`)
- **Générer des migrations** : `python manage.py makemigrations --name <nom_explicite>`
- **Appliquer des migrations** : `python manage.py migrate`
- **Exécuter les tests** : `python manage.py test` *(ou `pytest` s'il est ajouté au projet)*

### Frontend (React.js / Vite)
Toutes les commandes frontend doivent être lancées depuis le répertoire **`frontend/`** :

- **Installer les dépendances** : `npm install`
- **Lancer le serveur de dev** : `npm run dev` (`http://localhost:5173/`)
- **Compiler pour la production** : `npm run build`
- **Prévisualiser le build** : `npm run preview`
- **Lancer le linter** : `npm run lint` (`oxlint`)

---

## 5. Principes Fondamentaux pour l'IA

1. **Consultation préalable de `docs/`** : Avant toute création d'écran, de composant ou de logique métier, vérifier les documents disponibles dans `docs/` (notamment `docs/charte-graphique/`).
2. **Réflexion Transversale (Fullstack)** : Avant toute modification backend/frontend, analyser l'impact sur l'autre partie (contrat d'interface API, format JSON, gestion des erreurs, flux de données).
3. **Respect de l'existant & DRY** : Réutiliser les abstractions et configurations en place (`backend/core/`, variables CSS de `frontend/src/index.css`, client HTTP dans `frontend/src/services/`).
4. **Séparation des Préoccupations (SoC)** : Le backend porte la logique métier, la validation et la sécurité des données. Le frontend s'occupe de l'expérience utilisateur et de la présentation.
5. **Conventions Linguistiques** :
   - **Réponses IA, documentation, commentaires, docstrings et messages de commit** : exclusivement en **Français**.
   - **Code** (variables, fonctions, classes, tables, champs, routes API) : privilégier l'**Anglais** de façon cohérente (ex. `Signalement` -> `Incident` / `Report`, `Utilisateur` -> `User`, `Panne` -> `Breakdown` / `Issue`). *(Avant de créer les noms définitifs d'apps Django, vérifier ceux déjà adoptés par l'équipe sur les branches `feature/...`.)*
6. **Compatibilité Multi-OS (Windows / Ubuntu / Kali Linux)** : Ne pas introduire de scripts shell, chemins absolus ou commandes propres à un seul OS dans le projet.

---

## 6. Workflow Git & Commits

- **Branches principales du dépôt** :
  - `main` : version stable et validée.
  - `develop` : branche d'intégration commune des modules.
  - `hotfix` : réparations rapides sur la version stable.
  - `feature/gestion-utilisateurs-autorisations` : Module 1.
  - `feature/gestion-structure` : Module 2.
  - `feature/gestion-signalement-suivi` : Module 3.
- **Règle de travail** : Développer sur la branche `feature/...` ou `fix/<nom-bug>` créée à partir de `develop`. Jamais de commit direct sur `main` ou `develop`.
- **Interdiction IA (Merge / Push)** : Il est **strictement interdit** aux agents IA d'effectuer des merges (fusions) ou des push directs vers les branches `develop` et `main`.
- **Commits** : Respecter le standard **Conventional Commits** avec descriptions en français :
  - `feat(api): ajout de l'endpoint de signalement de panne`
  - `feat(ui): création de la page de suivi des pannes`
  - `fix(auth): correction de la gestion des permissions`
  - `docs: ajout de la charte graphique`
- **Fins de ligne Git** : `core.autocrlf true` sous Windows, `core.autocrlf input` sous Ubuntu / Kali Linux.

---

## 7. Avant de Soumettre du Code
- Vérifier la validité syntaxique et exécuter `npm run lint` (et respecter PEP 8 côté Python).
- Vérifier que `npm run build` passe sans erreur si le frontend est modifié.
- Vérifier qu'aucune nouvelle migration Django n'utilise de nommage automatique `auto_xxxx`.
- Ajouter/exécuter les tests unitaires correspondants (`python manage.py test` côté backend).
- Ne jamais écrire de secret, mot de passe ou clé d'API en dur dans le code (utiliser des variables d'environnement / `.env` non versionné).
- Respecter la charte graphique définie dans `docs/charte-graphique/` et les variables CSS de `frontend/src/index.css`.
