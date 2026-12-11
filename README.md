# TrackPanne-UN - Système de gestion et de suivi des pannes

Application web collaborative développée avec **Django / Django REST Framework** (Backend) et **React.js** (Frontend), compatible **Windows**, **Ubuntu** et **Kali Linux**.

---

## Configuration Git Multi-OS (à exécuter une seule fois)

- **Sur Windows :**
  \`\`\`bash
  git config --global core.autocrlf true
  \`\`\`
- **Sur Ubuntu / Kali Linux :**
  \`\`\`bash
  git config --global core.autocrlf input
  \`\`\`

---

## I. Clonage du dépôt et passage sur `develop`

1. **Cloner le dépôt**
   \`\`\`bash
   git clone https://github.com/yandex-khassiny/TrackPanne-UN.git
   cd TrackPanne-UN
   \`\`\`

2. **Passer sur la branche `develop` et récupérer les dernières modifications**
   \`\`\`bash
   git checkout develop
   git pull origin develop
   \`\`\`

---

## II. Configuration de l'environnement et installation des dépendances

### A. Backend (Django / DRF)

1. **Se positionner dans le dossier `backend`**
   \`\`\`bash
   cd backend
   \`\`\`

2. **Créer l'environnement virtuel**
   \`\`\`bash
   python3 -m venv venv
   \`\`\`

3. **Activer l'environnement virtuel**
   \`\`\`bash
   # Sur Windows (CMD) :
   venv\Scripts\activate
   # Sur Windows (PowerShell) :
   .\venv\Scripts\Activate.ps1
   # Sur Linux (Ubuntu / Kali) :
   source venv/bin/activate
   \`\`\`

4. **Installer les dépendances**
   \`\`\`bash
   pip install --upgrade pip
   pip install -r requirements.txt
   \`\`\`

5. **Appliquer les migrations**
   \`\`\`bash
   python manage.py migrate
   \`\`\`

6. **Créer un administrateur (ou les utilisateurs par défaut une fois la commande ajoutée)**
   \`\`\`bash
   python manage.py createsuperuser
   \`\`\`

7. **Lancer le serveur backend**
   \`\`\`bash
   python manage.py runserver
   \`\`\`
   *API accessible sur `http://127.0.0.1:8000/`.*

---

### B. Frontend (React + Vite)

Dans un second terminal (depuis la racine `TrackPanne-UN`) :

1. **Se positionner dans le dossier `frontend`**
   \`\`\`bash
   cd frontend
   \`\`\`

2. **Installer les dépendances**
   \`\`\`bash
   npm install
   \`\`\`

3. **Lancer le serveur de développement**
   \`\`\`bash
   npm run dev
   \`\`\`
   *Interface accessible sur `http://localhost:5173/`.*

---

## III. Architecture des branches Git

| Branche | Rôle |
| :--- | :--- |
| **`main`** | Version stable et validée |
| **`develop`** | Branche d'intégration commune des modules |
| **`hotfix`** | Réparations rapides sur la version stable |
| **`feature/gestion-utilisateurs-autorisations`** | Module 1 : Gestion des utilisateurs et des autorisations |
| **`feature/gestion-structure`** | Module 2 : Gestion de la structure |
| **`feature/gestion-signalement-suivi`** | Module 3 : Gestion des signalements et du suivi des pannes |
