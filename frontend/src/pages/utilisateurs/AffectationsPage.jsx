import { useCallback, useEffect, useState } from 'react'
import { cloturerAffectation, fetchAffectations } from '../../services/structureService.js'
import './DashboardPages.css'

function AffectationsPage() {
  const [affectations, setAffectations] = useState([])
  const [cibleCloture, setCibleCloture] = useState(null)
  const [motif, setMotif] = useState('')
  const [message, setMessage] = useState(null)

  const charger = useCallback(() => {
    fetchAffectations()
      .then((data) => setAffectations(data))
      .catch((error) =>
        setMessage({
          type: 'error',
          text:
            error?.response?.data?.detail ||
            'Impossible de charger les affectations.',
        })
      )
  }, [])

  useEffect(() => {
    charger()
  }, [charger])

  const confirmerCloture = async () => {
    if (!cibleCloture) return
    setMessage(null)
    try {
      const res = await cloturerAffectation(cibleCloture.id, motif)
      setMessage({
        type: 'success',
        text: `${res.detail} (${res.roles_revoques} rôle(s) révoqué(s)).`,
      })
      setCibleCloture(null)
      setMotif('')
      charger()
    } catch (error) {
      setMessage({
        type: 'error',
        text: error?.response?.data?.detail || 'Clôture impossible.',
      })
    }
  }

  return (
    <>
      <div className="dashboard-header">
        <div>
          <h1 className="dashboard-title">Affectations aux structures</h1>
          <p className="dashboard-subtitle">
            Retirez un utilisateur d&apos;une structure sans supprimer son compte ni ses
            autres rattachements.
          </p>
        </div>
      </div>

      {message && (
        <div
          className={`alert-banner ${
            message.type === 'success' ? 'alert-banner--success' : 'alert-banner--error'
          }`}
        >
          {message.text}
        </div>
      )}

      <section className="card panel-card">
        <div className="table-scroll">
          <table className="data-table">
            <thead>
              <tr>
                <th>Utilisateur</th>
                <th>Structure</th>
                <th>Fonction</th>
                <th>Rôles associés</th>
                <th>Statut</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {affectations.map((aff) => (
                <tr key={aff.id}>
                  <td>
                    <strong>{aff.utilisateur_nom}</strong>
                    <br />
                    <span className="dashboard-subtitle">{aff.utilisateur_email}</span>
                  </td>
                  <td>{aff.structure_nom}</td>
                  <td>{aff.fonction}</td>
                  <td>
                    {aff.roles_associes?.length
                      ? aff.roles_associes.map((r) => `${r.libelle} (${r.statut})`).join(', ')
                      : '—'}
                  </td>
                  <td>
                    <span
                      className={`status-badge ${
                        aff.statut === 'active'
                          ? 'status-badge--resolved'
                          : aff.statut === 'suspendue'
                            ? 'status-badge--pending'
                            : 'status-badge--rejected'
                      }`}
                    >
                      {aff.statut}
                    </span>
                  </td>
                  <td>
                    {aff.statut === 'active' ? (
                      <button
                        type="button"
                        className="btn btn-secondary"
                        onClick={() => {
                          setCibleCloture(aff)
                          setMotif('')
                        }}
                      >
                        Clôturer
                      </button>
                    ) : (
                      <span className="dashboard-subtitle">Clôturée</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {cibleCloture && (
        <div className="modal-backdrop" role="dialog" aria-modal="true">
          <div className="card modal-card">
            <h2 className="panel-card__title">Clôturer l&apos;affectation</h2>
            <p className="dashboard-subtitle">
              <strong>{cibleCloture.utilisateur_nom}</strong> sera retiré de{' '}
              <strong>{cibleCloture.structure_nom}</strong>. Son compte et ses autres
              affectations resteront intacts.
            </p>
            <div className="form-group">
              <label htmlFor="motif-retrait" className="form-label">
                Motif du retrait (optionnel)
              </label>
              <textarea
                id="motif-retrait"
                rows={3}
                className="form-input form-textarea"
                value={motif}
                onChange={(event) => setMotif(event.target.value)}
              />
            </div>
            <div className="modal-actions">
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setCibleCloture(null)}
              >
                Annuler
              </button>
              <button type="button" className="btn btn-primary" onClick={confirmerCloture}>
                Confirmer la clôture
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  )
}

export default AffectationsPage
