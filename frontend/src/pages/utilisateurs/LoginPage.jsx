import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import logoTrackPanne from '../../assets/logo-trackpannes.png'
import { useAuth } from '../../context/useAuth.js'
import { useLanguage } from '../../context/useLanguage.js'
import './DashboardPages.css'

function IconeOeil({ visible }) {
  return (
    <svg
      width="18"
      height="18"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {visible ? (
        <>
          <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94" />
          <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19" />
          <path d="M14.12 14.12a3 3 0 1 1-4.24-4.24" />
          <line x1="1" y1="1" x2="23" y2="23" />
        </>
      ) : (
        <>
          <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
          <circle cx="12" cy="12" r="3" />
        </>
      )}
    </svg>
  )
}

function LoginPage() {
  const { login } = useAuth()
  const { language } = useLanguage()
  const navigate = useNavigate()
  const redirectTimer = useRef(null)

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [afficherMotDePasse, setAfficherMotDePasse] = useState(false)
  const [erreur, setErreur] = useState('')
  const [erreurKey, setErreurKey] = useState(0)
  const [submitting, setSubmitting] = useState(false)
  const [connecte, setConnecte] = useState(false)

  useEffect(() => {
    return () => {
      if (redirectTimer.current) {
        clearTimeout(redirectTimer.current)
      }
    }
  }, [])

  const handleSubmit = async (event) => {
    event.preventDefault()
    setErreur('')
    setSubmitting(true)
    try {
      await login(email, password)
      setConnecte(true)
      redirectTimer.current = setTimeout(() => {
        navigate('/dashboard', { replace: true })
      }, 650)
    } catch (error) {
      setErreurKey((prev) => prev + 1)
      setErreur(
        error?.response?.data?.detail ||
          (language === 'en'
            ? 'Unable to sign in. Please check your credentials.'
            : 'Connexion impossible. Vérifiez vos identifiants.')
      )
      setSubmitting(false)
    }
  }

  return (
    <div className="auth-shell">
      <div className="card auth-card">
        <div className="auth-card__brand">
          <span className="home-brand__logo-wrap">
            <img
              src={logoTrackPanne}
              alt="TrackPanne-UN"
              className="auth-card__logo"
            />
          </span>
          <h1 className="auth-card__title">
            {language === 'en' ? 'Sign in' : 'Connexion'}
          </h1>
          <p className="auth-card__subtitle">
            {language === 'en'
              ? 'Access your TrackPanne-UN workspace'
              : 'Accédez à votre espace TrackPanne-UN'}
          </p>
        </div>

        {connecte ? (
          <div className="auth-success-state" role="status" aria-live="polite">
            <span className="auth-success-icon">
              <svg
                width="28"
                height="28"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2.2"
                strokeLinecap="round"
                strokeLinejoin="round"
                aria-hidden="true"
              >
                <polyline points="20 6 9 17 4 12" />
              </svg>
            </span>
            <div>
              <strong>
                {language === 'en' ? 'Sign-in successful' : 'Connexion réussie'}
              </strong>
              <p className="auth-card__subtitle">
                {language === 'en'
                  ? 'Opening your dashboard…'
                  : 'Ouverture de votre tableau de bord…'}
              </p>
            </div>
            <div className="auth-progress">
              <div className="auth-progress__bar" />
            </div>
          </div>
        ) : (
          <>
            {erreur && (
              <div key={erreurKey} className="alert-banner alert-banner--error" role="alert">
                {erreur}
              </div>
            )}

            <form className="auth-form" onSubmit={handleSubmit}>
              <div className="form-group">
                <label htmlFor="login-email" className="form-label">
                  {language === 'en' ? 'Email address' : 'Adresse e-mail'}
                </label>
                <input
                  id="login-email"
                  type="email"
                  required
                  disabled={submitting}
                  autoComplete="email"
                  className="form-input"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                />
              </div>

              <div className="form-group">
                <label htmlFor="login-password" className="form-label">
                  {language === 'en' ? 'Password' : 'Mot de passe'}
                </label>
                <div className="password-field">
                  <input
                    id="login-password"
                    type={afficherMotDePasse ? 'text' : 'password'}
                    required
                    disabled={submitting}
                    autoComplete="current-password"
                    className="form-input"
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                  />
                  <button
                    type="button"
                    className="password-toggle"
                    onClick={() => setAfficherMotDePasse((prev) => !prev)}
                    aria-label={
                      afficherMotDePasse
                        ? language === 'en'
                          ? 'Hide password'
                          : 'Masquer le mot de passe'
                        : language === 'en'
                          ? 'Show password'
                          : 'Afficher le mot de passe'
                    }
                    title={
                      afficherMotDePasse
                        ? language === 'en'
                          ? 'Hide password'
                          : 'Masquer le mot de passe'
                        : language === 'en'
                          ? 'Show password'
                          : 'Afficher le mot de passe'
                    }
                  >
                    <IconeOeil visible={afficherMotDePasse} />
                  </button>
                </div>
              </div>

              <button type="submit" className="btn btn-primary" disabled={submitting}>
                {submitting && <span className="btn-spinner" aria-hidden="true" />}
                {submitting
                  ? language === 'en'
                    ? 'Signing in…'
                    : 'Connexion en cours…'
                  : language === 'en'
                    ? 'Sign in'
                    : 'Se connecter'}
              </button>
            </form>

            <Link to="/" className="btn btn-secondary">
              {language === 'en' ? 'Back to home' : "Retour à l'accueil"}
            </Link>
          </>
        )}
      </div>
    </div>
  )
}

export default LoginPage
