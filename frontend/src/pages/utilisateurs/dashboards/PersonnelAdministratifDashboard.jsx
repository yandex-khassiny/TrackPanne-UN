import DashboardBase from './DashboardBase.jsx'

function PersonnelAdministratifDashboard({ structuresFiltre = [] }) {
  return (
    <DashboardBase
      title="Tableau de bord Personnel administratif"
      subtitle="Suivi de vos déclarations de pannes et notifications associées."
      structuresFiltre={structuresFiltre}
      showStructureColumn={structuresFiltre.length > 1}
    />
  )
}

export default PersonnelAdministratifDashboard
