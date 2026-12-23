import DashboardBase from './DashboardBase.jsx'

function ChefEtablissementDashboard({ structuresFiltre = [] }) {
  return (
    <DashboardBase
      title="Tableau de bord Chef d'établissement"
      subtitle="Suivi des départements, des membres, des locaux et des pannes de votre établissement."
      structuresFiltre={structuresFiltre}
      showStructureColumn
      extraCards={[
        { key: 'total_membres', label: 'Membres actifs', badgeLabel: 'Périmètre', badgeVariant: 'progress' },
        { key: 'total_locaux', label: 'Locaux', badgeLabel: 'Actifs', badgeVariant: 'resolved' },
        { key: 'total_equipements', label: 'Équipements', badgeLabel: 'Parc', badgeVariant: 'pending' },
        { key: 'demandes_en_attente', label: 'Acquisitions en attente', badgeLabel: 'À traiter', badgeVariant: 'pending' },
      ]}
    />
  )
}

export default ChefEtablissementDashboard
