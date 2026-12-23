import { useEffect, useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import logoTrackPanne from '../assets/logo-trackpannes.png'
import { useAuth } from '../context/useAuth.js'
import { useLanguage } from '../context/useLanguage.js'
import { fetchNotifications } from '../services/signalementsService.js'
import './AppLayout.css'
import '../pages/utilisateurs/DashboardPages.css'

const ROLES_GESTION = new Set([
  'admin',
  'chef_etablissement',
  'chef_departement',
  'chef_service_administratif',
])

function AppLayout({ theme, onToggleTheme, children }) {
  const { user, contextInfo, activeContext, selectContextByKey, logout } = useAuth()
  const { language, toggleLanguage } = useLanguage()
  const navigate = useNavigate()
  const [nonLues, setNonLues] = useState(0)
  const [modalDeconnexionOuverte, setModalDeconnexionOuverte] = useState(false)
  const [deconnexionEnCours, setDeconnexionEnCours] = useState(false)

  const estResponsable = ROLES_GESTION.has(activeContext?.role_code) || user?.is_superuser
  const estEtudiant = activeContext?.role_code === 'etudiant'

  useEffect(() => {
    let mounted = true
    fetchNotifications()
      .then((list) => {
        if (!mounted || !Array.isArray(list)) return
        setNonLues(list.filter((n) => !n.statut_lecture).length)
      })
      .catch(() => {
        if (mounted) setNonLues(0)
      })
    return () => {
      mounted = false
    }
  }, [activeContext?.key])

  useEffect(() => {
    if (!modalDeconnexionOuverte || deconnexionEnCours) return undefined
    const handleKeyDown = (event) => {
      if (event.key === 'Escape') {
        setModalDeconnexionOuverte(false)
      }
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [modalDeconnexionOuverte, deconnexionEnCours])

  const initiales = `${user?.prenom?.[0] || ''}${user?.nom?.[0] || ''}`.toUpperCase() || 'U'

  const confirmerDeconnexion = async () => {
    setDeconnexionEnCours(true)
    await new Promise((resolve) => setTimeout(resolve, 450))
    await logout()
    navigate('/login', { replace: true })
  }

  return (
    <div className="app-layout">
      <aside className="app-sidebar">
        <div className="app-sidebar__brand">
          <span className="home-brand__logo-wrap">
            <img
              src={logoTrackPanne}
              alt="TrackPanne-UN"
              className="app-sidebar__logo"
            />
          </span>
        </div>

        <nav className="app-sidebar__nav" aria-label="Menu principal">
          {estEtudiant ? (
            <>
              <NavLink
                to="/profil"
                className={({ isActive }) =>
                  `app-nav-link ${isActive ? 'app-nav-link--active' : ''}`
                }
              >
                {language === 'en' ? 'Profile' : 'Profil'}
              </NavLink>
              <NavLink
                to="/dashboard"
                className={({ isActive }) =>
                  `app-nav-link ${isActive ? 'app-nav-link--active' : ''}`
                }
              >
                {language === 'en' ? 'Dashboard' : 'Dashboard'}
              </NavLink>
              <NavLink
                to="/mes-signalements"
                className={({ isActive }) =>
                  `app-nav-link ${isActive ? 'app-nav-link--active' : ''}`
                }
              >
                {language === 'en' ? 'My reports' : 'Mes signalements'}
              </NavLink>
              <NavLink
                to="/signaler"
                className={({ isActive }) =>
                  `app-nav-link ${isActive ? 'app-nav-link--active' : ''}`
                }
              >
                {language === 'en' ? 'Report' : 'Signaler'}
              </NavLink>
              <NavLink
                to="/locaux"
                className={({ isActive }) =>
                  `app-nav-link ${isActive ? 'app-nav-link--active' : ''}`
                }
              >
                {language === 'en' ? 'Rooms & facilities' : 'Locaux'}
              </NavLink>
              <NavLink
                to="/notifications"
                className={({ isActive }) =>
                  `app-nav-link ${isActive ? 'app-nav-link--active' : ''}`
                }
              >
                {language === 'en' ? 'Notifications' : 'Notifications'}
              </NavLink>
            </>
          ) : (
            <>
              <NavLink
                to="/dashboard"
                className={({ isActive }) =>
                  `app-nav-link ${isActive ? 'app-nav-link--active' : ''}`
                }
              >
                {language === 'en' ? 'Dashboard' : 'Tableau de bord'}
              </NavLink>

              {estResponsable && (
                <>
                  <NavLink
                    to="/utilisateurs/nouveau"
                    className={({ isActive }) =>
                      `app-nav-link ${isActive ? 'app-nav-link--active' : ''}`
                    }
                  >
                    {language === 'en' ? 'Create / Link user' : 'Créer / Rattacher'}
                  </NavLink>
                  <NavLink
                    to="/affectations"
                    className={({ isActive }) =>
                      `app-nav-link ${isActive ? 'app-nav-link--active' : ''}`
                    }
                  >
                    {language === 'en' ? 'Assignments' : 'Affectations'}
                  </NavLink>
                </>
              )}
            </>
          )}
        </nav>

        <div className="app-sidebar__footer">
          <button
            type="button"
            className="btn btn-secondary app-logout-btn"
            onClick={() => setModalDeconnexionOuverte(true)}
          >
            {language === 'en' ? 'Sign out' : 'Se déconnecter'}
          </button>
        </div>
      </aside>

      <div className="app-main">
        <header className="app-navbar">
          <div className="app-navbar__left">
            {contextInfo.selection_requise ? (
              <div className="context-switcher">
                <label htmlFor="active-context" className="context-switcher__label">
                  {language === 'en' ? 'Working context' : 'Contexte actif'}
                </label>
                <select
                  id="active-context"
                  className="form-input context-switcher__select"
                  value={activeContext?.key || ''}
                  onChange={(event) => selectContextByKey(event.target.value)}
                >
                  {contextInfo.contextes.map((ctx) => (
                    <option key={ctx.key} value={ctx.key}>
                      {ctx.role_libelle} — {ctx.structure_nom}
                    </option>
                  ))}
                </select>
              </div>
            ) : (
              activeContext && (
                <span className="status-badge status-badge--progress">
                  {activeContext.role_libelle}
                  {!activeContext.is_global && activeContext.structure_nom
                    ? ` • ${activeContext.structure_nom}`
                    : ''}
                </span>
              )
            )}
          </div>

          <div className="app-navbar__right">
            <span
              className={`status-badge ${nonLues > 0 ? 'status-badge--pending' : 'status-badge--resolved'}`}
              title={language === 'en' ? 'Unread notifications' : 'Notifications non lues'}
            >
              Notif. <strong className="tabular-nums">{nonLues}</strong>
            </span>

            <button
              type="button"
              className="lang-toggle"
              onClick={toggleLanguage}
            >
              {language === 'fr' ? 'EN' : 'FR'}
            </button>

            <button
              type="button"
              className="theme-toggle"
              onClick={onToggleTheme}
              aria-label={theme === 'dark' ? 'Passer au mode clair' : 'Passer au mode sombre'}
            >
              {theme === 'dark' ? '☀' : '☾'}
            </button>

            <div className="user-chip">
              {user?.photo_profil ? (
                <img
                  src={user.photo_profil}
                  alt={`${user.prenom} ${user.nom}`}
                  className="user-chip__avatar"
                />
              ) : (
                <span className="user-chip__initials">{initiales}</span>
              )}
              <div className="user-chip__meta">
                <strong>
                  {user?.prenom} {user?.nom}
                </strong>
                <span>{user?.email}</span>
              </div>
            </div>
          </div>
        </header>

        <main className="app-content">{children}</main>
      </div>

      {modalDeconnexionOuverte && !deconnexionEnCours && (
        <div
          className="modal-backdrop"
          role="dialog"
          aria-modal="true"
          aria-labelledby="logout-modal-title"
          onClick={() => setModalDeconnexionOuverte(false)}
        >
          <div
            className="card modal-card"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="logout-modal__head">
              <span className="logout-modal__icon" aria-hidden="true">
                <svg
                  width="22"
                  height="22"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.75"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                  <polyline points="16 17 21 12 16 7" />
                  <line x1="21" y1="12" x2="9" y2="12" />
                </svg>
              </span>
              <div>
                <h2 id="logout-modal-title" className="panel-card__title">
                  {language === 'en' ? 'Confirm sign out' : 'Confirmer la déconnexion'}
                </h2>
                <p className="dashboard-subtitle">
                  {language === 'en'
                    ? 'Are you sure you want to end your current session?'
                    : 'Voulez-vous vraiment fermer votre session en cours ?'}
                </p>
              </div>
            </div>

            <div className="modal-actions">
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setModalDeconnexionOuverte(false)}
              >
                {language === 'en' ? 'Cancel' : 'Annuler'}
              </button>
              <button
                type="button"
                className="btn btn-danger"
                onClick={confirmerDeconnexion}
              >
                {language === 'en' ? 'Sign out' : 'Se déconnecter'}
              </button>
            </div>
          </div>
        </div>
      )}

      {deconnexionEnCours && (
        <div className="logout-overlay" role="status" aria-live="polite">
          <div className="logout-overlay__spinner" aria-hidden="true" />
          <h2 className="panel-card__title">
            {language === 'en' ? 'Signing out…' : 'Déconnexion en cours…'}
          </h2>
          <p className="dashboard-subtitle">
            {language === 'en'
              ? 'Your session is being closed securely.'
              : 'Votre session se ferme en toute sécurité.'}
          </p>
        </div>
      )}
    </div>
  )
}

export default AppLayout
