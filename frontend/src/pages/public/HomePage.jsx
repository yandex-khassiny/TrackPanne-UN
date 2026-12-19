import { useState } from 'react'
import logoTrackPanne from '../../assets/logo-trackpanne.jpg'
import './HomePage.css'

const FONCTIONNALITES = [
  {
    titre: 'Signalement centralisé',
    description:
      'Enregistrement structuré des pannes avec référence unique, localisation, équipement concerné, catégorie, niveau de priorité et photo.',
    icone: 'alert',
  },
  {
    titre: 'Suivi et traçabilité',
    description:
      'Conservation complète de l’historique des statuts, des affectations et des comptes rendus d’intervention depuis la déclaration jusqu’à la clôture.',
    icone: 'clock',
  },
  {
    titre: 'Inventaire des locaux et équipements',
    description:
      'Organisation hiérarchique des structures, référencement des locaux et gestion des équipements grâce à un code d’inventaire unique.',
    icone: 'layers',
  },
  {
    titre: 'Notifications et indicateurs',
    description:
      'Alertes automatiques à chaque évolution, suivi des demandes d’acquisition de matériel et tableaux de bord statistiques synthétiques.',
    icone: 'chart',
  },
]

function IconeSvg({ nom, size = 18 }) {
  const props = {
    width: size,
    height: size,
    viewBox: '0 0 24 24',
    fill: 'none',
    stroke: 'currentColor',
    strokeWidth: 1.75,
    strokeLinecap: 'round',
    strokeLinejoin: 'round',
    'aria-hidden': 'true',
  }

  if (nom === 'sun') {
    return (
      <svg {...props}>
        <circle cx="12" cy="12" r="4" />
        <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41" />
      </svg>
    )
  }

  if (nom === 'moon') {
    return (
      <svg {...props}>
        <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
      </svg>
    )
  }

  if (nom === 'alert') {
    return (
      <svg {...props}>
        <path d="M12 9v4M12 17h.01" />
        <path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" />
      </svg>
    )
  }

  if (nom === 'clock') {
    return (
      <svg {...props}>
        <circle cx="12" cy="12" r="9" />
        <path d="M12 7v5l3 2" />
      </svg>
    )
  }

  if (nom === 'layers') {
    return (
      <svg {...props}>
        <path d="m12 2 10 5-10 5L2 7l10-5Z" />
        <path d="m2 12 10 5 10-5" />
        <path d="m2 17 10 5 10-5" />
      </svg>
    )
  }

  if (nom === 'chart') {
    return (
      <svg {...props}>
        <path d="M3 3v18h18" />
        <path d="M7 16v-5M12 16V8M17 16v-3" />
      </svg>
    )
  }

  if (nom === 'search') {
    return (
      <svg {...props}>
        <circle cx="11" cy="11" r="8" />
        <path d="m21 21-4.35-4.35" />
      </svg>
    )
  }

  if (nom === 'map') {
    return (
      <svg {...props}>
        <path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0Z" />
        <circle cx="12" cy="10" r="3" />
      </svg>
    )
  }

  return (
    <svg {...props}>
      <path d="M5 12h14M13 6l6 6-6 6" />
    </svg>
  )
}

function HomePage({ theme, onToggleTheme }) {
  const [messageInfo, setMessageInfo] = useState('')
  const [referenceRecherche, setReferenceRecherche] = useState('')
  const [contactForm, setContactForm] = useState({
    nom: '',
    email: '',
    objet: '',
    message: '',
  })

  const notifier = (texte) => {
    setMessageInfo(texte)
  }

  const handleRecherche = (event) => {
    event.preventDefault()
    const ref = referenceRecherche.trim()
    if (!ref) {
      notifier('Veuillez saisir une référence de signalement.')
      return
    }
    notifier(
      `La consultation en direct de la référence « ${ref} » sera reliée à l'API REST Django (/api/signalements/pannes/).`
    )
  }

  const handleContactSubmit = (event) => {
    event.preventDefault()
    notifier(
      'Votre message a été préparé. L’envoi vers le backend sera connecté lors de la prochaine étape.'
    )
    setContactForm({ nom: '', email: '', objet: '', message: '' })
  }

  return (
    <div className="home-shell">
      <header className="home-header">
        <div className="container home-header__inner">
          <a href="#accueil" className="home-brand" aria-label="Accueil TrackPanne-UN">
            <span className="home-brand__logo-wrap">
              <img
                src={logoTrackPanne}
                alt="TrackPanne-UN — Suivez l'évolution de vos pannes"
                className="home-brand__logo"
              />
            </span>
          </a>

          <nav className="home-nav" aria-label="Navigation principale">
            <a href="#a-propos" className="home-nav__link">
              À propos
            </a>
            <a href="#consultez" className="home-nav__link">
              Consultez
            </a>
            <a href="#contact" className="home-nav__link">
              Contactez-nous
            </a>
            <button
              type="button"
              className="btn btn-primary home-nav__cta"
              onClick={() =>
                notifier(
                  "L'écran « Se connecter » sera relié à l'API d'authentification Django (/api/utilisateurs/)."
                )
              }
            >
              Se connecter
            </button>
            <button
              type="button"
              className="theme-toggle"
              onClick={onToggleTheme}
              aria-label={
                theme === 'dark' ? 'Passer au mode clair' : 'Passer au mode sombre'
              }
              title={theme === 'dark' ? 'Mode clair' : 'Mode sombre'}
            >
              <IconeSvg nom={theme === 'dark' ? 'sun' : 'moon'} size={18} />
            </button>
          </nav>
        </div>
      </header>

      <main>
        <section id="accueil" className="hero-section">
          <div className="container hero-single">
            <div className="hero-eyebrow">
              <span className="hero-eyebrow__dot" aria-hidden="true" />
              Université de Ngaoundéré • Maintenance &amp; Infrastructures
            </div>

            <h1 className="hero-title">
              Suivez <span>l&apos;évolution de vos pannes</span> en toute simplicité.
            </h1>

            <p className="hero-subtitle">
              TrackPanne-UN est une plateforme numérique centralisée pour signaler,
              suivre, documenter et clôturer les pannes des équipements universitaires
              avec une traçabilité complète.
            </p>

            <div className="hero-actions">
              <a href="#consultez" className="btn btn-primary">
                Consultez
                <IconeSvg nom="arrow" size={16} />
              </a>
              <a href="#a-propos" className="btn btn-secondary">
                À propos
              </a>
            </div>

            <div className="hero-statuses" aria-label="Statuts suivis">
              <span className="hero-statuses__label">Cycle de vie :</span>
              <span className="status-badge status-badge--pending">En attente</span>
              <span className="status-badge status-badge--progress">En cours</span>
              <span className="status-badge status-badge--resolved">Résolue</span>
              <span className="status-badge status-badge--rejected">En arrêt / Rejetée</span>
            </div>
          </div>
        </section>

        <section id="a-propos" className="section-block">
          <div className="container">
            <div className="section-header">
              <h2 className="section-title">À propos</h2>
              <p className="section-desc">
                TrackPanne-UN est une plateforme dédiée au signalement, à la gestion et au
                suivi numérique des pannes des équipements universitaires. Elle remplace
                les procédures informelles par un circuit centralisé allant de la
                déclaration initiale jusqu&apos;à la résolution et la clôture.
              </p>
            </div>

            <div className="features-grid">
              {FONCTIONNALITES.map((item) => (
                <article key={item.titre} className="card feature-card">
                  <div className="feature-card__icon">
                    <IconeSvg nom={item.icone} size={20} />
                  </div>
                  <h3 className="feature-card__title">{item.titre}</h3>
                  <p className="feature-card__text">{item.description}</p>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section id="consultez" className="section-block">
          <div className="container">
            <div className="card consult-card">
              <div className="consult-card__content">
                <h2 className="section-title">Consultez</h2>
                <p className="section-desc">
                  Accédez à l&apos;état d&apos;avancement d&apos;un signalement à partir de
                  sa référence unique, consultez l&apos;historique des changements de statut
                  et suivez la résolution des incidents.
                </p>
              </div>

              <form className="consult-form" onSubmit={handleRecherche}>
                <label htmlFor="reference-panne" className="sr-only">
                  Référence du signalement
                </label>
                <div className="consult-input-wrap">
                  <IconeSvg nom="search" size={16} />
                  <input
                    id="reference-panne"
                    type="text"
                    className="form-input consult-input"
                    placeholder="Saisir la référence du signalement"
                    value={referenceRecherche}
                    onChange={(event) => setReferenceRecherche(event.target.value)}
                  />
                </div>
                <button type="submit" className="btn btn-primary">
                  Rechercher
                </button>
              </form>
            </div>
          </div>
        </section>

        <section id="contact" className="section-block">
          <div className="container">
            <div className="section-header">
              <h2 className="section-title">Contactez-nous</h2>
              <p className="section-desc">
                Pour toute question relative au fonctionnement de la plateforme ou à une
                demande d&apos;assistance, transmettez un message via le formulaire
                ci-dessous.
              </p>
            </div>

            <div className="contact-wrapper">
              <div className="card contact-location">
                <span className="contact-info__icon">
                  <IconeSvg nom="map" size={18} />
                </span>
                <div>
                  <h3 className="contact-info__title">Université de Ngaoundéré</h3>
                  <p className="contact-info__text">
                    TrackPanne-UN — Gestion et suivi des pannes des équipements
                    universitaires.
                  </p>
                </div>
              </div>

              <form className="card contact-form" onSubmit={handleContactSubmit}>
                <div className="contact-form__row">
                  <div className="form-group">
                    <label htmlFor="contact-nom" className="form-label">
                      Nom complet
                    </label>
                    <input
                      id="contact-nom"
                      type="text"
                      required
                      className="form-input"
                      placeholder="Votre nom"
                      value={contactForm.nom}
                      onChange={(event) =>
                        setContactForm((prev) => ({ ...prev, nom: event.target.value }))
                      }
                    />
                  </div>
                  <div className="form-group">
                    <label htmlFor="contact-email" className="form-label">
                      Adresse e-mail
                    </label>
                    <input
                      id="contact-email"
                      type="email"
                      required
                      className="form-input"
                      placeholder="Votre adresse e-mail"
                      value={contactForm.email}
                      onChange={(event) =>
                        setContactForm((prev) => ({ ...prev, email: event.target.value }))
                      }
                    />
                  </div>
                </div>

                <div className="form-group">
                  <label htmlFor="contact-objet" className="form-label">
                    Objet
                  </label>
                  <input
                    id="contact-objet"
                    type="text"
                    required
                    className="form-input"
                    placeholder="Objet de votre message"
                    value={contactForm.objet}
                    onChange={(event) =>
                      setContactForm((prev) => ({ ...prev, objet: event.target.value }))
                    }
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="contact-message" className="form-label">
                    Message
                  </label>
                  <textarea
                    id="contact-message"
                    rows={4}
                    required
                    className="form-input form-textarea"
                    placeholder="Décrivez votre besoin ou votre question…"
                    value={contactForm.message}
                    onChange={(event) =>
                      setContactForm((prev) => ({ ...prev, message: event.target.value }))
                    }
                  />
                </div>

                <div className="contact-form__actions">
                  <button type="submit" className="btn btn-primary">
                    Envoyer le message
                    <IconeSvg nom="arrow" size={16} />
                  </button>
                </div>
              </form>
            </div>
          </div>
        </section>
      </main>

      <footer className="home-footer">
        <div className="container home-footer__inner">
          <div>
            <strong>TrackPanne-UN</strong> — Université de Ngaoundéré • « Suivez
            l&apos;évolution de vos pannes »
          </div>
          <div className="home-footer__links">
            <a href="#a-propos">À propos</a>
            <a href="#consultez">Consultez</a>
            <a href="#contact">Contactez-nous</a>
            <button
              type="button"
              className="footer-link-btn"
              onClick={() =>
                notifier(
                  "L'écran « Se connecter » sera relié à l'API d'authentification Django (/api/utilisateurs/)."
                )
              }
            >
              Se connecter
            </button>
          </div>
        </div>
      </footer>

      {messageInfo && (
        <div className="info-toast" role="status" aria-live="polite">
          <p className="info-toast__text">{messageInfo}</p>
          <button
            type="button"
            className="info-toast__close"
            onClick={() => setMessageInfo('')}
            aria-label="Fermer la notification"
          >
            ×
          </button>
        </div>
      )}
    </div>
  )
}

export default HomePage
