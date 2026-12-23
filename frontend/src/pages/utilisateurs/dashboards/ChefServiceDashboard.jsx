import DashboardBase from './DashboardBase.jsx'

function ChefServiceDashboard({ structuresFiltre = [] }) {
  return (
    <DashboardBase
      title="Tableau de bord Chef de service administratif"
      subtitle="Pilotage du personnel, des locaux et des pannes rattachés à votre service."
      structuresFiltre={structuresFiltre}
      showStructureColumn={structuresFiltre.length > 1}
      extraCards={[
        { key: 'total_membres', label: 'Personnel actif', badgeLabel: 'Service', badgeVariant: 'progress' },
        { key: 'total_locaux', label: 'Locaux', badgeLabel: 'Actifs', badgeVariant: 'resolved' },
        { key: 'total_equipements', label: 'Équipements', badgeLabel: 'Parc', badgeVariant: 'pending' },
      ]}
    />
  )
}

export default ChefServiceDashboard
