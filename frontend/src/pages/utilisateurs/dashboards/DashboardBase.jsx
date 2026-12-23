import { useEffect, useState } from 'react'
import StatCard from '../../../components/StatCard.jsx'
import { useAuth } from '../../../context/useAuth.js'
import { useLanguage } from '../../../context/useLanguage.js'
import { fetchDashboard } from '../../../services/utilisateursService.js'

const BADGE_PAR_STATUT = {
  en_attente: { variant: 'pending', fr: 'En attente', en: 'Pending' },
  affectee: { variant: 'progress', fr: 'Affectée', en: 'Assigned' },
  en_cours: { variant: 'progress', fr: 'En cours', en: 'In progress' },
  en_arret: { variant: 'rejected', fr: 'En arrêt', en: 'On hold' },
  refusee: { variant: 'rejected', fr: 'Refusée', en: 'Rejected' },
  resolue: { variant: 'resolved', fr: 'Résolue', en: 'Resolved' },
  cloturee: { variant: 'resolved', fr: 'Clôturée', en: 'Closed' },
}

function DashboardBase({
  title,
  subtitle,
  extraCards = [],
  structuresFiltre = [],
  showStructureColumn = false,
}) {
  const { activeContext } = useAuth()
  const { language } = useLanguage()
  const [selectedStructure, setSelectedStructure] = useState('')
  const [data, setData] = useState(null)
  const [erreur, setErreur] = useState('')

  useEffect(() => {
    let mounted = true
    fetchDashboard(selectedStructure)
      .then((res) => {
        if (mounted) {
          setErreur('')
          setData(res)
        }
      })
      .catch((error) => {
        if (mounted) {
          setErreur(
            error?.response?.data?.detail ||
              'Impossible de charger le tableau de bord.'
          )
        }
      })
    return () => {
      mounted = false
    }
  }, [activeContext?.key, selectedStructure])

  const stats = data?.stats || {}
  const pannes = data?.pannes_recentes || []

  return (
    <>
      <div className="dashboard-header">
        <div>
          <h1 className="dashboard-title">{title}</h1>
          <p className="dashboard-subtitle">{subtitle}</p>
        </div>

        {structuresFiltre.length > 1 && (
          <div className="dashboard-filter">
            <label htmlFor="structure-filter" className="form-label">
              {language === 'en' ? 'Filter by structure' : 'Filtrer par structure'}
            </label>
            <select
              id="structure-filter"
              className="form-input"
              value={selectedStructure}
              onChange={(event) => setSelectedStructure(event.target.value)}
            >
              <option value="">
                {language === 'en' ? 'All my structures' : 'Toutes mes structures'}
              </option>
              {structuresFiltre.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.nom}
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {erreur && <div className="alert-banner alert-banner--error">{erreur}</div>}

      <section className="stats-grid" aria-label="Indicateurs">
        <StatCard
          label={language === 'en' ? 'Total reports' : 'Total pannes'}
          value={stats.total_pannes}
          badgeLabel={language === 'en' ? 'Tracked' : 'Suivi'}
          badgeVariant="progress"
        />
        <StatCard
          label={language === 'en' ? 'Pending' : 'En attente'}
          value={stats.en_attente}
          badgeLabel={language === 'en' ? 'Pending' : 'En attente'}
          badgeVariant="pending"
        />
        <StatCard
          label={language === 'en' ? 'In progress' : 'En cours'}
          value={stats.en_cours}
          badgeLabel={language === 'en' ? 'Active' : 'Actif'}
          badgeVariant="progress"
        />
        <StatCard
          label={language === 'en' ? 'Resolved' : 'Résolues'}
          value={stats.resolues}
          badgeLabel={language === 'en' ? 'Closed' : 'Clôturées'}
          badgeVariant="resolved"
        />
        {extraCards.map((card) => (
          <StatCard
            key={card.key}
            label={card.label}
            value={stats[card.key]}
            badgeLabel={card.badgeLabel}
            badgeVariant={card.badgeVariant}
          />
        ))}
      </section>

      <section className="card panel-card">
        <h2 className="panel-card__title">
          {language === 'en' ? 'Recent reports' : 'Signalements récents'}
        </h2>

        {pannes.length === 0 ? (
          <div className="empty-state">
            {language === 'en'
              ? 'No report recorded in this scope.'
              : 'Aucun signalement enregistré dans ce périmètre.'}
          </div>
        ) : (
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>{language === 'en' ? 'Reference' : 'Référence'}</th>
                  <th>{language === 'en' ? 'Equipment' : 'Équipement'}</th>
                  <th>{language === 'en' ? 'Room' : 'Local'}</th>
                  {showStructureColumn && (
                    <th>{language === 'en' ? 'Structure' : 'Structure'}</th>
                  )}
                  <th>{language === 'en' ? 'Category' : 'Catégorie'}</th>
                  <th>{language === 'en' ? 'Status' : 'Statut'}</th>
                </tr>
              </thead>
              <tbody>
                {pannes.map((panne) => {
                  const badge = BADGE_PAR_STATUT[panne.statut] || {
                    variant: 'pending',
                    fr: panne.statut,
                    en: panne.statut,
                  }
                  return (
                    <tr key={panne.id}>
                      <td className="tabular-nums">{panne.reference}</td>
                      <td>{panne.equipement}</td>
                      <td>{panne.local}</td>
                      {showStructureColumn && <td>{panne.structure_nom}</td>}
                      <td>{panne.categorie}</td>
                      <td>
                        <span className={`status-badge status-badge--${badge.variant}`}>
                          {language === 'en' ? badge.en : badge.fr}
                        </span>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  )
}

export default DashboardBase
