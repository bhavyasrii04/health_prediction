export default function ErrorAlert({ error, fieldErrors, onDismiss }) {
  if (!error && !fieldErrors) return null;

  return (
    <div className="alert alert-danger alert-dismissible fade show" role="alert">
      {error && <div className="fw-medium">{error}</div>}
      {fieldErrors && (
        <ul className="mb-0 mt-2 small">
          {Object.entries(fieldErrors).map(([key, msg]) => (
            <li key={key}>
              <strong>{key}:</strong> {msg}
            </li>
          ))}
        </ul>
      )}
      {onDismiss && (
        <button
          type="button"
          className="btn-close"
          aria-label="Dismiss"
          onClick={onDismiss}
        />
      )}
    </div>
  );
}
