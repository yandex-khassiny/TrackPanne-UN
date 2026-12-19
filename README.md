# TrackPanne-UN - Système de gestion et de suivi des pannes

Application web collaborative développée avec **Django / Django REST Framework** (Backend) et **React.js + Vite** (Frontend), compatible **Windows**, **Ubuntu** et **Kali Linux**.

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

### A. Backend (Django / DRF)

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

#### 5. Appliquer les migrations
```bash
python manage.py migrate
```

#### 6. Créer les utilisateurs / administrateur
```bash
python manage.py createsuperuser
```
> *Une fois la commande personnalisée ajoutée au projet, vous pourrez également créer les utilisateurs par défaut avec :*
```bash
python manage.py setup_default_users
```

#### 7. Lancer le serveur
```bash
python manage.py runserver
```
*API accessible sur `http://127.0.0.1:8000/`.*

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
*Interface accessible sur `http://localhost:5173/`.*

## III. Architecture des branches Git

| Branche | Rôle |
| :--- | :--- |
| **`main`** | Version stable et validée |
| **`develop`** | Branche d'intégration commune des modules |
| **`hotfix`** | Réparations rapides sur la version stable |
| **`feature/gestion-utilisateurs-autorisations`** | Module 1 : Gestion des utilisateurs et des autorisations |
| **`feature/gestion-structure`** | Module 2 : Gestion de la structure |
| **`feature/gestion-signalement-suivi`** | Module 3 : Gestion des signalements et du suivi des pannes |
