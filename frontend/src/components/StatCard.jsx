function StatCard({ label, value, badgeLabel, badgeVariant = 'pending' }) {
  return (
    <article className="card app-stat-card">
      <div className="app-stat-card__top">
        <span className="app-stat-card__label">{label}</span>
        {badgeLabel && (
          <span className={`status-badge status-badge--${badgeVariant}`}>
            {badgeLabel}
          </span>
        )}
      </div>
      <div className="app-stat-card__value tabular-nums">{value ?? 0}</div>
    </article>
  )
}

export default StatCard
