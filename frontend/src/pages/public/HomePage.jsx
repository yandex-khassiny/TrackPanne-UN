import { useState } from 'react'
import logoTrackPanne from '../../assets/logo-trackpanne.jpg'
import { useLanguage } from '../../context/useLanguage.js'
import './HomePage.css'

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
  const { language, toggleLanguage, t } = useLanguage()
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

  const handleToggleLanguage = () => {
    setMessageInfo('')
    toggleLanguage()
  }

  const handleRecherche = (event) => {
    event.preventDefault()
    const ref = referenceRecherche.trim()
    if (!ref) {
      notifier(t.consult.emptyRefMessage)
      return
    }
    notifier(t.consult.connectedLaterMessage(ref))
  }

  const handleContactSubmit = (event) => {
    event.preventDefault()
    notifier(t.contact.submittedMessage)
    setContactForm({ nom: '', email: '', objet: '', message: '' })
  }

  return (
    <div className="home-shell">
      <header className="home-header">
        <div className="container home-header__inner">
          <a href="#accueil" className="home-brand" aria-label={t.brand.homeAria}>
            <span className="home-brand__logo-wrap">
              <img
                src={logoTrackPanne}
                alt={t.brand.logoAlt}
                className="home-brand__logo"
              />
            </span>
          </a>

          <nav className="home-nav" aria-label={t.nav.ariaLabel}>
            <a href="#a-propos" className="home-nav__link">
              {t.nav.about}
            </a>
            <a href="#consultez" className="home-nav__link">
              {t.nav.consult}
            </a>
            <a href="#contact" className="home-nav__link">
              {t.nav.contact}
            </a>
            <button
              type="button"
              className="btn btn-primary home-nav__cta"
              onClick={() => notifier(t.notifications.loginSoon)}
            >
              {t.nav.login}
            </button>
            <button
              type="button"
              className="lang-toggle"
              onClick={handleToggleLanguage}
              aria-label={t.nav.langToggleAria}
              title={t.nav.langToggleTitle}
            >
              {language === 'fr' ? 'EN' : 'FR'}
            </button>
            <button
              type="button"
              className="theme-toggle"
              onClick={onToggleTheme}
              aria-label={
                theme === 'dark' ? t.nav.switchToLight : t.nav.switchToDark
              }
              title={theme === 'dark' ? t.nav.lightTitle : t.nav.darkTitle}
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
              {t.hero.eyebrow}
            </div>

            <h1 className="hero-title">
              {t.hero.titleBefore}
              <span>{t.hero.titleHighlight}</span>
              {t.hero.titleAfter}
            </h1>

            <p className="hero-subtitle">{t.hero.subtitle}</p>

            <div className="hero-actions">
              <a href="#consultez" className="btn btn-primary">
                {t.hero.primaryCta}
                <IconeSvg nom="arrow" size={16} />
              </a>
              <a href="#a-propos" className="btn btn-secondary">
                {t.hero.secondaryCta}
              </a>
            </div>

            <div className="hero-statuses" aria-label={t.statuses.ariaLabel}>
              <span className="hero-statuses__label">{t.statuses.label}</span>
              <span className="status-badge status-badge--pending">
                {t.statuses.pending}
              </span>
              <span className="status-badge status-badge--progress">
                {t.statuses.inProgress}
              </span>
              <span className="status-badge status-badge--resolved">
                {t.statuses.resolved}
              </span>
              <span className="status-badge status-badge--rejected">
                {t.statuses.stoppedOrRejected}
              </span>
            </div>
          </div>
        </section>

        <section id="a-propos" className="section-block">
          <div className="container">
            <div className="section-header">
              <h2 className="section-title">{t.about.title}</h2>
              <p className="section-desc">{t.about.description}</p>
            </div>

            <div className="features-grid">
              {t.about.features.map((item) => (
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
                <h2 className="section-title">{t.consult.title}</h2>
                <p className="section-desc">{t.consult.description}</p>
              </div>

              <form className="consult-form" onSubmit={handleRecherche}>
                <label htmlFor="reference-panne" className="sr-only">
                  {t.consult.inputLabel}
                </label>
                <div className="consult-input-wrap">
                  <IconeSvg nom="search" size={16} />
                  <input
                    id="reference-panne"
                    type="text"
                    className="form-input consult-input"
                    placeholder={t.consult.placeholder}
                    value={referenceRecherche}
                    onChange={(event) => setReferenceRecherche(event.target.value)}
                  />
                </div>
                <button type="submit" className="btn btn-primary">
                  {t.consult.submit}
                </button>
              </form>
            </div>
          </div>
        </section>

        <section id="contact" className="section-block">
          <div className="container">
            <div className="section-header">
              <h2 className="section-title">{t.contact.title}</h2>
              <p className="section-desc">{t.contact.description}</p>
            </div>

            <div className="contact-wrapper">
              <div className="card contact-location">
                <span className="contact-info__icon">
                  <IconeSvg nom="map" size={18} />
                </span>
                <div>
                  <h3 className="contact-info__title">{t.contact.locationTitle}</h3>
                  <p className="contact-info__text">{t.contact.locationText}</p>
                </div>
              </div>

              <form className="card contact-form" onSubmit={handleContactSubmit}>
                <div className="contact-form__row">
                  <div className="form-group">
                    <label htmlFor="contact-nom" className="form-label">
                      {t.contact.nameLabel}
                    </label>
                    <input
                      id="contact-nom"
                      type="text"
                      required
                      className="form-input"
                      placeholder={t.contact.namePlaceholder}
                      value={contactForm.nom}
                      onChange={(event) =>
                        setContactForm((prev) => ({ ...prev, nom: event.target.value }))
                      }
                    />
                  </div>
                  <div className="form-group">
                    <label htmlFor="contact-email" className="form-label">
                      {t.contact.emailLabel}
                    </label>
                    <input
                      id="contact-email"
                      type="email"
                      required
                      className="form-input"
                      placeholder={t.contact.emailPlaceholder}
                      value={contactForm.email}
                      onChange={(event) =>
                        setContactForm((prev) => ({ ...prev, email: event.target.value }))
                      }
                    />
                  </div>
                </div>

                <div className="form-group">
                  <label htmlFor="contact-objet" className="form-label">
                    {t.contact.subjectLabel}
                  </label>
                  <input
                    id="contact-objet"
                    type="text"
                    required
                    className="form-input"
                    placeholder={t.contact.subjectPlaceholder}
                    value={contactForm.objet}
                    onChange={(event) =>
                      setContactForm((prev) => ({ ...prev, objet: event.target.value }))
                    }
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="contact-message" className="form-label">
                    {t.contact.messageLabel}
                  </label>
                  <textarea
                    id="contact-message"
                    rows={4}
                    required
                    className="form-input form-textarea"
                    placeholder={t.contact.messagePlaceholder}
                    value={contactForm.message}
                    onChange={(event) =>
                      setContactForm((prev) => ({ ...prev, message: event.target.value }))
                    }
                  />
                </div>

                <div className="contact-form__actions">
                  <button type="submit" className="btn btn-primary">
                    {t.contact.submit}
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
            <strong>{t.brand.name}</strong> — {t.brand.university} • « {t.brand.slogan} »
          </div>
          <div className="home-footer__links">
            <a href="#a-propos">{t.nav.about}</a>
            <a href="#consultez">{t.nav.consult}</a>
            <a href="#contact">{t.nav.contact}</a>
            <button
              type="button"
              className="footer-link-btn"
              onClick={() => notifier(t.notifications.loginSoon)}
            >
              {t.nav.login}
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
            aria-label={t.notifications.closeAria}
          >
            ×
          </button>
        </div>
      )}
    </div>
  )
}

export default HomePage
