import { useEffect, useState } from 'react'
import {
  creerCompteAvecAffectation,
  fetchProfilsAutorises,
  rattacherUtilisateurExistant,
  rechercherUtilisateurExistant,
} from '../../services/utilisateursService.js'
import './DashboardPages.css'

const PROFILS_AVEC_MATRICULE = new Set([
  'etudiant',
  'enseignant',
  'personnel_administratif',
])

function AccountCreatePage() {
  const [autorisations, setAutorisations] = useState({
    roles_autorises: [],
    structures_autorisees: [],
  })
  const [email, setEmail] = useState('')
  const [resultatRecherche, setResultatRecherche] = useState(null)
  const [roleCode, setRoleCode] = useState('')
  const [structureId, setStructureId] = useState('')
  const [fonction, setFonction] = useState('')
  const [nom, setNom] = useState('')
  const [prenom, setPrenom] = useState('')
  const [telephone, setTelephone] = useState('')
  const [password, setPassword] = useState('')
  const [profil, setProfil] = useState({
    matricule: '',
    niveau: '',
    grade: '',
    poste: '',
    specialite: '',
    competences: '',
  })
  const [confirmation, setConfirmation] = useState({
    nom: '',
    prenom: '',
    matricule: '',
  })
  const [message, setMessage] = useState(null)
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    fetchProfilsAutorises()
      .then((data) => {
        setAutorisations(data)
        if (data.roles_autorises?.length) {
          setRoleCode(data.roles_autorises[0].code)
        }
        if (data.structures_autorisees?.length) {
          setStructureId(String(data.structures_autorisees[0].id))
        }
      })
      .catch((error) => {
        setMessage({
          type: 'error',
          text:
            error?.response?.data?.detail ||
            'Impossible de charger les profils autorisés.',
        })
      })
  }, [])

  const roleSelectionne = autorisations.roles_autorises.find(
    (r) => r.code === roleCode
  )

  const handleRechercheEmail = async () => {
    setMessage(null)
    if (!email.trim()) {
      setMessage({ type: 'error', text: 'Veuillez saisir une adresse e-mail.' })
      return
    }
    try {
      const res = await rechercherUtilisateurExistant(email)
      setResultatRecherche(res)
      if (res.existe && res.nom) {
        setConfirmation((prev) => ({
          ...prev,
          nom: res.nom,
          prenom: res.prenom,
        }))
      }
    } catch (error) {
      setMessage({
        type: 'error',
        text: error?.response?.data?.detail || 'Erreur lors de la vérification.',
      })
    }
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    setMessage(null)
    setSubmitting(true)
    try {
      const structurePayload = roleSelectionne?.est_global
        ? null
        : structureId
          ? Number(structureId)
          : null

      if (resultatRecherche?.existe) {
        const res = await rattacherUtilisateurExistant({
          email,
          role_code: roleCode,
          structure_id: structurePayload,
          fonction,
          confirmation_nom: confirmation.nom,
          confirmation_prenom: confirmation.prenom,
          confirmation_matricule: confirmation.matricule,
          profil,
        })
        setMessage({ type: 'success', text: res.detail })
      } else {
        const res = await creerCompteAvecAffectation({
          email,
          nom,
          prenom,
          telephone,
          password,
          role_code: roleCode,
          structure_id: structurePayload,
          fonction,
          profil,
        })
        setMessage({
          type: 'success',
          text: `Compte créé pour ${res.utilisateur.email} (${res.affectations_ids.length} affectation(s)).`,
        })
        setNom('')
        setPrenom('')
        setTelephone('')
        setPassword('')
        setEmail('')
        setResultatRecherche(null)
      }
    } catch (error) {
      const detail =
        error?.response?.data?.detail ||
        JSON.stringify(error?.response?.data || 'Erreur lors de la validation.')
      setMessage({ type: 'error', text: detail })
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <>
      <div className="dashboard-header">
        <div>
          <h1 className="dashboard-title">Créer ou rattacher un utilisateur</h1>
          <p className="dashboard-subtitle">
            Vérifiez d&apos;abord l&apos;adresse e-mail pour éviter tout doublon de compte.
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

      <form className="card panel-card" onSubmit={handleSubmit}>
        <div className="inline-row">
          <div className="form-group">
            <label htmlFor="create-email" className="form-label">
              Adresse e-mail
            </label>
            <input
              id="create-email"
              type="email"
              required
              className="form-input"
              placeholder="utilisateur@univ-ndere.cm"
              value={email}
              onChange={(event) => {
                setEmail(event.target.value)
                setResultatRecherche(null)
              }}
            />
          </div>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={handleRechercheEmail}
          >
            Vérifier l&apos;existence
          </button>
        </div>

        {resultatRecherche?.existe && (
          <div className="alert-banner alert-banner--info">
            Un compte existe déjà ({resultatRecherche.identite_masquee}). Aucun nouveau
            compte ne sera créé : confirmez son identité pour le rattacher à une
            nouvelle structure.
          </div>
        )}

        <div className="form-grid-2">
          <div className="form-group">
            <label htmlFor="create-role" className="form-label">
              Profil / Rôle à attribuer
            </label>
            <select
              id="create-role"
              className="form-input"
              value={roleCode}
              onChange={(event) => setRoleCode(event.target.value)}
              required
            >
              {autorisations.roles_autorises.map((role) => (
                <option key={role.code} value={role.code}>
                  {role.libelle}
                </option>
              ))}
            </select>
          </div>

          {!roleSelectionne?.est_global && (
            <div className="form-group">
              <label htmlFor="create-structure" className="form-label">
                Structure de rattachement
              </label>
              <select
                id="create-structure"
                className="form-input"
                value={structureId}
                onChange={(event) => setStructureId(event.target.value)}
                required
              >
                {autorisations.structures_autorisees.map((structure) => (
                  <option key={structure.id} value={structure.id}>
                    {structure.nom} ({structure.type})
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>

        <div className="form-group">
          <label htmlFor="create-fonction" className="form-label">
            Fonction (optionnel)
          </label>
          <input
            id="create-fonction"
            type="text"
            className="form-input"
            placeholder="Ex. Enseignant, Chef de département…"
            value={fonction}
            onChange={(event) => setFonction(event.target.value)}
          />
        </div>

        {resultatRecherche?.existe ? (
          <div className="form-grid-2">
            <div className="form-group">
              <label htmlFor="confirm-nom" className="form-label">
                Confirmation du nom
              </label>
              <input
                id="confirm-nom"
                type="text"
                className="form-input"
                value={confirmation.nom}
                onChange={(event) =>
                  setConfirmation((prev) => ({ ...prev, nom: event.target.value }))
                }
              />
            </div>
            <div className="form-group">
              <label htmlFor="confirm-prenom" className="form-label">
                Confirmation du prénom
              </label>
              <input
                id="confirm-prenom"
                type="text"
                className="form-input"
                value={confirmation.prenom}
                onChange={(event) =>
                  setConfirmation((prev) => ({ ...prev, prenom: event.target.value }))
                }
              />
            </div>
            <div className="form-group">
              <label htmlFor="confirm-matricule" className="form-label">
                Ou confirmation par matricule
              </label>
              <input
                id="confirm-matricule"
                type="text"
                className="form-input"
                value={confirmation.matricule}
                onChange={(event) =>
                  setConfirmation((prev) => ({ ...prev, matricule: event.target.value }))
                }
              />
            </div>
          </div>
        ) : (
          <div className="form-grid-2">
            <div className="form-group">
              <label htmlFor="create-nom" className="form-label">
                Nom
              </label>
              <input
                id="create-nom"
                type="text"
                required
                className="form-input"
                value={nom}
                onChange={(event) => setNom(event.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="create-prenom" className="form-label">
                Prénom
              </label>
              <input
                id="create-prenom"
                type="text"
                required
                className="form-input"
                value={prenom}
                onChange={(event) => setPrenom(event.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="create-tel" className="form-label">
                Téléphone
              </label>
              <input
                id="create-tel"
                type="text"
                className="form-input"
                value={telephone}
                onChange={(event) => setTelephone(event.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="create-password" className="form-label">
                Mot de passe initial (8 caractères min.)
              </label>
              <input
                id="create-password"
                type="password"
                required
                minLength={8}
                className="form-input"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
              />
            </div>
          </div>
        )}

        {(PROFILS_AVEC_MATRICULE.has(roleCode) || roleCode === 'technicien') && (
          <div className="form-grid-2">
            {PROFILS_AVEC_MATRICULE.has(roleCode) && (
              <div className="form-group">
                <label htmlFor="profil-matricule" className="form-label">
                  Matricule
                </label>
                <input
                  id="profil-matricule"
                  type="text"
                  className="form-input"
                  value={profil.matricule}
                  onChange={(event) =>
                    setProfil((prev) => ({ ...prev, matricule: event.target.value }))
                  }
                />
              </div>
            )}

            {roleCode === 'etudiant' && (
              <div className="form-group">
                <label htmlFor="profil-niveau" className="form-label">
                  Niveau
                </label>
                <input
                  id="profil-niveau"
                  type="text"
                  className="form-input"
                  placeholder="Ex. Licence 3"
                  value={profil.niveau}
                  onChange={(event) =>
                    setProfil((prev) => ({ ...prev, niveau: event.target.value }))
                  }
                />
              </div>
            )}

            {roleCode === 'enseignant' && (
              <div className="form-group">
                <label htmlFor="profil-grade" className="form-label">
                  Grade
                </label>
                <input
                  id="profil-grade"
                  type="text"
                  className="form-input"
                  placeholder="Ex. Chargé de cours"
                  value={profil.grade}
                  onChange={(event) =>
                    setProfil((prev) => ({ ...prev, grade: event.target.value }))
                  }
                />
              </div>
            )}

            {roleCode === 'personnel_administratif' && (
              <div className="form-group">
                <label htmlFor="profil-poste" className="form-label">
                  Poste
                </label>
                <input
                  id="profil-poste"
                  type="text"
                  className="form-input"
                  value={profil.poste}
                  onChange={(event) =>
                    setProfil((prev) => ({ ...prev, poste: event.target.value }))
                  }
                />
              </div>
            )}

            {roleCode === 'technicien' && (
              <>
                <div className="form-group">
                  <label htmlFor="profil-specialite" className="form-label">
                    Spécialité
                  </label>
                  <input
                    id="profil-specialite"
                    type="text"
                    className="form-input"
                    value={profil.specialite}
                    onChange={(event) =>
                      setProfil((prev) => ({ ...prev, specialite: event.target.value }))
                    }
                  />
                </div>
                <div className="form-group">
                  <label htmlFor="profil-competences" className="form-label">
                    Compétences
                  </label>
                  <input
                    id="profil-competences"
                    type="text"
                    className="form-input"
                    value={profil.competences}
                    onChange={(event) =>
                      setProfil((prev) => ({ ...prev, competences: event.target.value }))
                    }
                  />
                </div>
              </>
            )}
          </div>
        )}

        <div className="modal-actions">
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {resultatRecherche?.existe
              ? 'Rattacher ce compte existant'
              : 'Créer le compte et affecter'}
          </button>
        </div>
      </form>
    </>
  )
}

export default AccountCreatePage
