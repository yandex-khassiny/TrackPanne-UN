# TrackPanne-UN - Système de gestion et de suivi des pannes

Application web collaborative de l'Université de Ngaoundéré développée avec **Django / Django REST Framework** (Backend), **PostgreSQL** (Base de données) et **React.js + Vite** (Frontend), compatible **Windows**, **Ubuntu** et **Kali Linux**.

> **Slogan officiel :** *« Suivez l'évolution de vos pannes »*

## Configuration Git Multi-OS (à exécuter une seule fois)

### Sur Windows
```bash
git config --global core.autocrlf true
```

### Sur Ubuntu / Kali Linux
```bash
git config --global core.autocrlf input
```

## I. Clonage du dépôt et passage sur `develop`

### 1. Cloner le dépôt
```bash
git clone https://github.com/yandex-khassiny/TrackPanne-UN.git
cd TrackPanne-UN
```

### 2. Passage sur `develop`
```bash
git checkout develop
git pull origin develop
```

## II. Configuration de l'environnement virtuel et installation des dépendances

### A. Backend (Django / DRF / PostgreSQL)

#### 1. Se positionner dans le dossier `backend`
```bash
cd backend
```

#### 2. Créer un environnement virtuel
```bash
python3 -m venv venv
```
> *Sur **Ubuntu / Kali Linux**, si la commande échoue, installez d'abord le paquet avec `sudo apt update && sudo apt install -y python3-venv`.*

#### 3. Activer l'environnement virtuel
```bash
# Sur Windows (CMD) :
venv\Scripts\activate
# Sur Windows (PowerShell) :
.\venv\Scripts\Activate.ps1
# Sur Linux (Ubuntu / Kali Linux) :
source venv/bin/activate
```

#### 4. Installer les dépendances
```bash
pip install --upgrade pip
pip install -r requirements.txt
```
> *Inclut notamment `Django`, `djangorestframework`, `django-cors-headers`, `pillow` (gestion des images) et `psycopg[binary]` (pilote PostgreSQL). Pensez à relancer cette commande après un `git pull` si `requirements.txt` évolue.*

#### 5. Configurer PostgreSQL et votre fichier `.env`

**Créez d'abord un utilisateur et une base PostgreSQL sur votre ordinateur** (exemple sous **Ubuntu / Kali Linux**) :
```bash
sudo -u postgres psql -c "CREATE USER trackpanne_user WITH PASSWORD 'VOTRE_MOT_DE_PASSE' CREATEDB;"
sudo -u postgres psql -c "CREATE DATABASE trackpanne_un OWNER trackpanne_user;"
```
> *Sous **Windows**, créez le rôle et la base depuis **pgAdmin** ou **SQL Shell (psql)**.*

**Créez ensuite votre fichier de configuration personnel `backend/.env` :**
Le fichier `.env` contient vos mots de passe et clés secrètes. Par sécurité, il n'est **pas envoyé sur GitHub** : chaque membre de l'équipe doit créer sa propre copie à partir du modèle `.env.example` fourni dans `backend/`.

Copiez le modèle (choisissez **uniquement** la ligne qui correspond à votre système) :
```bash
# Sur Linux (Ubuntu / Kali Linux) :
cp .env.example .env
# Sur Windows (CMD) :
copy .env.example .env
# Sur Windows (PowerShell) :
Copy-Item .env.example .env
```
Ouvrez ensuite le fichier `backend/.env` créé et remplacez au minimum ces valeurs par les vôtres :
- `DB_NAME=trackpanne_un` (le nom de votre base PostgreSQL)
- `DB_USER=trackpanne_user` (le nom de votre utilisateur PostgreSQL)
- `DB_PASSWORD=...` (le mot de passe que vous avez choisi juste avant)
- `DJANGO_SECRET_KEY=...` (une longue phrase aléatoire pour la sécurité de Django)

> *Note : `backend/.env` est lu automatiquement par Django au démarrage. Pour un test rapide sans installer PostgreSQL, vous pouvez remplacer `DB_ENGINE=postgresql` par `DB_ENGINE=sqlite3` dans ce fichier.*

#### 6. Appliquer les migrations
*Crée automatiquement toutes les tables du projet dans la base de données :*
```bash
python manage.py migrate
```

#### 7. Créer un compte administrateur et initialiser les référentiels
*Crée votre compte d'accès à l'interface d'administration (l'identifiant demandé est votre adresse e-mail) :*
```bash
python manage.py createsuperuser
```

*Initialise les 8 rôles, 3 types de structures et 4 catégories de pannes par défaut (sans créer de mot de passe en dur) :*
```bash
python manage.py setup_default_users
```

*En développement local uniquement (`DEBUG=True`), vous pouvez aussi créer des structures, équipements, signalements et comptes de démonstration :*
```bash
python manage.py seed_demo --password VOTRE_MOT_DE_PASSE_LOCAL
```

#### 8. Vérifier que tout fonctionne *(optionnel)*
*Ces commandes servent à contrôler qu'il n'y a pas d'erreur après une installation ou un `git pull` (elles ne sont pas obligatoires pour lancer le site) :*
```bash
# Vérifie la configuration Django, les modèles et les URLs (sans modifier la base) :
python manage.py check

# Lance les tests automatisés des 3 modules sur une base temporaire :
python manage.py test utilisateurs structure signalements
```

#### 9. Lancer le serveur
```bash
python manage.py runserver
```
- Admin Django : `http://127.0.0.1:8000/admin/`
- API Utilisateurs : `http://127.0.0.1:8000/api/utilisateurs/`
- API Structure : `http://127.0.0.1:8000/api/structure/`
- API Signalements : `http://127.0.0.1:8000/api/signalements/`

### B. Frontend (React.js + Vite)

Dans un second terminal (depuis la racine `TrackPanne-UN`) :

#### 1. Se positionner dans le dossier `frontend`
```bash
cd frontend
```

#### 2. Installer les dépendances
*À relancer après un `git pull` si `package.json` évolue (inclut notamment `axios` et `react-router-dom`) :*
```bash
npm install
```

#### 3. Lancer le serveur
```bash
npm run dev
```
*Interface accessible sur `http://localhost:5173/` (thèmes clair et sombre conformes à la charte graphique).*

## III. Architecture des branches Git

| Branche | Rôle |
| :--- | :--- |
| **`main`** | Version stable et validée |
| **`develop`** | Branche d'intégration commune des modules |
| **`hotfix`** | Réparations rapides sur la version stable |
| **`feature/gestion-utilisateurs-autorisations`** | Module 1 : Gestion des utilisateurs et des autorisations |
| **`feature/gestion-structure`** | Module 2 : Gestion de la structure |
| **`feature/gestion-signalement-suivi`** | Module 3 : Gestion des signalements et du suivi des pannes |
