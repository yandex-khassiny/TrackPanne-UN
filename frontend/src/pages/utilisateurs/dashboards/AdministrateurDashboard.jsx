import DashboardBase from './DashboardBase.jsx'

function AdministrateurDashboard() {
  return (
    <DashboardBase
      title="Tableau de bord Administrateur"
      subtitle="Supervision globale de toutes les structures, comptes, locaux et signalements."
      showStructureColumn
      extraCards={[
        { key: 'total_utilisateurs', label: 'Utilisateurs', badgeLabel: 'Global', badgeVariant: 'progress' },
        { key: 'total_structures', label: 'Structures actives', badgeLabel: 'Actives', badgeVariant: 'resolved' },
        { key: 'total_locaux', label: 'Locaux actifs', badgeLabel: 'Parc', badgeVariant: 'pending' },
        { key: 'total_equipements', label: 'Équipements', badgeLabel: 'Inventaire', badgeVariant: 'progress' },
      ]}
    />
  )
}

export default AdministrateurDashboard
