import DashboardBase from './DashboardBase.jsx'

function TechnicienDashboard({ structuresFiltre = [] }) {
  return (
    <DashboardBase
      title="Tableau de bord Technicien"
      subtitle="Pannes qui vous sont affectées et suivi de vos interventions techniques."
      structuresFiltre={structuresFiltre}
      showStructureColumn
    />
  )
}

export default TechnicienDashboard
