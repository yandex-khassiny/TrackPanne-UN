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

#### 5. Configurer PostgreSQL et le fichier `.env`

Créez un utilisateur et une base PostgreSQL (exemple sous **Ubuntu / Kali Linux**) :
```bash
sudo -u postgres psql -c "CREATE USER trackpanne_user WITH PASSWORD 'VOTRE_MOT_DE_PASSE' CREATEDB;"
sudo -u postgres psql -c "CREATE DATABASE trackpanne_un OWNER trackpanne_user;"
```
> *Sous **Windows**, créez le rôle et la base depuis **pgAdmin** ou **SQL Shell (psql)**.*

Copiez ensuite `backend/.env.example` en `backend/.env` (non versionné, chargé automatiquement par `core/settings.py`) et renseignez vos identifiants :
```bash
# Sur Linux (Ubuntu / Kali Linux) :
cp .env.example .env
# Sur Windows (CMD) :
copy .env.example .env
# Sur Windows (PowerShell) :
Copy-Item .env.example .env
```
> *Pour un test rapide sans PostgreSQL, vous pouvez définir `DB_ENGINE=sqlite3` dans `backend/.env`.*

#### 6. Appliquer les migrations
```bash
python manage.py migrate
```

#### 7. Créer les utilisateurs / administrateur
```bash
python manage.py createsuperuser
```
> *L'identifiant de connexion est l'adresse e-mail.*

> *Une fois la commande personnalisée ajoutée au projet, vous pourrez également créer les utilisateurs par défaut avec :*
```bash
python manage.py setup_default_users
```

#### 8. Vérifier la configuration et lancer les tests
```bash
python manage.py check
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
```bash
npm install
```

#### 3. Lancer le serveur
```bash
npm run dev
```
*Interface accessible sur `http://localhost:5173/` (thèmes clair et sombre conformes à la charte graphique).*

## III. Structure du projet

```text
TrackPanne-UN/
├── AGENTS.md                 # Règles et contexte partagés (équipe & IA)
├── README.md                 # Guide d'installation multi-OS
├── docs/
│   └── charte-graphique/     # Charte graphique UI/UX v2 (clair & sombre)
├── backend/
│   ├── core/                 # Configuration globale (settings.py, urls.py)
│   ├── utilisateurs/         # Module 1 : comptes, profils, rôles, permissions
│   ├── structure/            # Module 2 : structures, locaux, équipements
│   ├── signalements/         # Module 3 : pannes, affectations, interventions, acquisitions
│   ├── .env.example          # Modèle de configuration locale (à copier en .env)
│   ├── manage.py
│   └── requirements.txt
└── frontend/
    └── src/
        ├── assets/           # Logo officiel et ressources graphiques
        ├── pages/
        │   ├── public/       # Pages publiques (HomePage)
        │   ├── utilisateurs/ # Vues du Module 1
        │   ├── structure/    # Vues du Module 2
        │   └── signalements/ # Vues du Module 3
        ├── index.css         # Variables CSS globales (charte graphique v2)
        ├── App.jsx
        └── main.jsx
```

## IV. Architecture des branches Git

| Branche | Rôle |
| :--- | :--- |
| **`main`** | Version stable et validée |
| **`develop`** | Branche d'intégration commune des modules |
| **`hotfix`** | Réparations rapides sur la version stable |
| **`feature/gestion-utilisateurs-autorisations`** | Module 1 : Gestion des utilisateurs et des autorisations |
| **`feature/gestion-structure`** | Module 2 : Gestion de la structure |
| **`feature/gestion-signalement-suivi`** | Module 3 : Gestion des signalements et du suivi des pannes |
