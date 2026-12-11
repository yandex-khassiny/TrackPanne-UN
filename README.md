# TrackPanne-UN

Application web collaborative de gestion et suivi des pannes (Backend **Django / DRF**, Frontend **React.js**).

## Prérequis (Windows, Ubuntu, Kali Linux)
- Git
- Python 3.10+
- Node.js (LTS v20+) et npm

## Configuration Git Multi-OS (à faire une fois)
- **Windows :** `git config --global core.autocrlf true`
- **Ubuntu / Kali :** `git config --global core.autocrlf input`

## 1. Cloner le projet et récupérer les branches
\`\`\`bash
git clone [https://github.com/yandex-khassiny/TrackPanne-UN.git](https://github.com/yandex-khassiny/TrackPanne-UN.git)
cd TrackPanne-UN
git checkout develop
\`\`\`

## 2. Installation Backend (Django)
\`\`\`bash
cd backend
python3 -m venv venv        # Sous Windows : python -m venv venv
source venv/bin/activate    # Sous Windows PowerShell : .\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
\`\`\`

## 3. Installation Frontend (React)
Dans un second terminal :
\`\`\`bash
cd frontend
npm ci
npm run dev
\`\`\`

## Branches du projet
- `main` : version stable
- `develop` : intégration des modules
- `hotfix` : corrections urgentes
- `feature/gestion-utilisateurs-autorisations`
- `feature/gestion-structure`
- `feature/gestion-signalement-suivi`
