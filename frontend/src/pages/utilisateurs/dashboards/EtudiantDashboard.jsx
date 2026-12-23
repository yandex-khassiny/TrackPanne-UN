import DashboardBase from './DashboardBase.jsx'

function EtudiantDashboard({ structuresFiltre = [] }) {
  return (
    <DashboardBase
      title="Tableau de bord Étudiant"
      subtitle="Consultez vos signalements et suivez l'avancement de leur prise en charge."
      structuresFiltre={structuresFiltre}
    />
  )
}

export default EtudiantDashboard
