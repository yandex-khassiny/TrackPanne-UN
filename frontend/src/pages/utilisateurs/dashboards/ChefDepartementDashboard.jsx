import DashboardBase from './DashboardBase.jsx'

function ChefDepartementDashboard({ structuresFiltre = [] }) {
  return (
    <DashboardBase
      title="Tableau de bord Chef de département"
      subtitle="Gestion des signalements, des membres, des locaux et des demandes de matériel de votre département."
      structuresFiltre={structuresFiltre}
      showStructureColumn={structuresFiltre.length > 1}
      extraCards={[
        { key: 'total_membres', label: 'Membres actifs', badgeLabel: 'Département', badgeVariant: 'progress' },
        { key: 'total_locaux', label: 'Locaux', badgeLabel: 'Actifs', badgeVariant: 'resolved' },
        { key: 'demandes_en_attente', label: 'Demandes en attente', badgeLabel: 'Suivi', badgeVariant: 'pending' },
      ]}
    />
  )
}

export default ChefDepartementDashboard
