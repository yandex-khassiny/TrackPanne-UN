import { useLanguage } from '../../context/useLanguage.js'
import './DashboardPages.css'

function ComingSoonPage({ titleFr, titleEn }) {
  const { language } = useLanguage()

  return (
    <div className="card panel-card">
      <h1 className="dashboard-title">
        {language === 'en' ? titleEn : titleFr}
      </h1>
      <p className="dashboard-subtitle">
        {language === 'en'
          ? 'This section is planned and will be implemented in a future step.'
          : 'Cette section est prévue et sera implémentée lors d’une prochaine étape.'}
      </p>
    </div>
  )
}

export default ComingSoonPage
