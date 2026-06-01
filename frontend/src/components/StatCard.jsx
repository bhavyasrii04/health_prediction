export default function StatCard({ title, value, icon, variant = "primary", subtitle }) {
  const border = {
    primary: "border-primary",
    success: "border-success",
    warning: "border-warning",
    danger: "border-danger",
  }[variant];

  return (
    <div className={`card shadow-sm border-0 border-start border-4 ${border} h-100`}>
      <div className="card-body">
        <div className="d-flex justify-content-between align-items-start">
          <div>
            <p className="text-muted small text-uppercase mb-1">{title}</p>
            <h3 className="mb-0 fw-bold">{value}</h3>
            {subtitle && <p className="small text-muted mb-0 mt-1">{subtitle}</p>}
          </div>
          {icon && (
            <span className={`fs-3 text-${variant} opacity-75`}>
              <i className={`bi bi-${icon}`} aria-hidden />
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
