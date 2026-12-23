import DashboardBase from './DashboardBase.jsx'

function EnseignantDashboard({ structuresFiltre = [] }) {
  return (
    <DashboardBase
      title="Tableau de bord Enseignant"
      subtitle="Suivi centralisé de vos signalements à travers toutes vos structures de rattachement."
      structuresFiltre={structuresFiltre}
      showStructureColumn={structuresFiltre.length > 1}
    />
  )
}

export default EnseignantDashboard
