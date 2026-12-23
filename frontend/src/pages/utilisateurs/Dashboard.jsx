import { useAuth } from '../../context/useAuth.js'
import AdministrateurDashboard from './dashboards/AdministrateurDashboard.jsx'
import ChefDepartementDashboard from './dashboards/ChefDepartementDashboard.jsx'
import ChefEtablissementDashboard from './dashboards/ChefEtablissementDashboard.jsx'
import ChefServiceDashboard from './dashboards/ChefServiceDashboard.jsx'
import EnseignantDashboard from './dashboards/EnseignantDashboard.jsx'
import EtudiantDashboard from './dashboards/EtudiantDashboard.jsx'
import PersonnelAdministratifDashboard from './dashboards/PersonnelAdministratifDashboard.jsx'
import TechnicienDashboard from './dashboards/TechnicienDashboard.jsx'
import './DashboardPages.css'

function Dashboard() {
  const { contextInfo, activeContext } = useAuth()

  if (!activeContext) {
    return (
      <div className="card panel-card">
        <h1 className="dashboard-title">Aucun contexte actif</h1>
        <p className="dashboard-subtitle">
          Votre compte ne possède actuellement aucun rôle ou affectation active non expirée.
        </p>
      </div>
    )
  }

  const roleResume = (contextInfo.roles || []).find(
    (item) => item.code === activeContext.role_code
  )
  // Cas 1 : même rôle dans plusieurs structures -> dashboard unique avec filtre par structure
  const structuresFiltre = roleResume?.structures || []

  switch (activeContext.role_code) {
    case 'admin':
      return <AdministrateurDashboard />
    case 'chef_etablissement':
      return <ChefEtablissementDashboard structuresFiltre={structuresFiltre} />
    case 'chef_departement':
      return <ChefDepartementDashboard structuresFiltre={structuresFiltre} />
    case 'chef_service_administratif':
      return <ChefServiceDashboard structuresFiltre={structuresFiltre} />
    case 'enseignant':
      return <EnseignantDashboard structuresFiltre={structuresFiltre} />
    case 'etudiant':
      return <EtudiantDashboard structuresFiltre={structuresFiltre} />
    case 'technicien':
      return <TechnicienDashboard structuresFiltre={structuresFiltre} />
    case 'personnel_administratif':
      return <PersonnelAdministratifDashboard structuresFiltre={structuresFiltre} />
    default:
      return (
        <div className="card panel-card">
          <h1 className="dashboard-title">Rôle non reconnu</h1>
          <p className="dashboard-subtitle">
            Aucun tableau de bord n&apos;est configuré pour ce rôle.
          </p>
        </div>
      )
  }
}

export default Dashboard
