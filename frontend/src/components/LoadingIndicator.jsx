export default function LoadingIndicator({
  message = "Loading...",
  size = "default",
  centered = true,
  overlay = false,
}) {
  const spinnerClass =
    size === "sm" ? "spinner-border-sm" : size === "lg" ? "" : "";

  const content = (
    <div className={`${centered ? "text-center" : ""} ${overlay ? "" : "py-5"}`}>
      <div
        className={`spinner-border text-primary ${spinnerClass}`}
        role="status"
        aria-live="polite"
      >
        <span className="visually-hidden">{message}</span>
      </div>
      {message && <p className="text-muted small mt-2 mb-0">{message}</p>}
    </div>
  );

  if (overlay) {
    return (
      <div
        className="position-absolute top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center bg-white bg-opacity-75"
        style={{ zIndex: 10 }}
      >
        {content}
      </div>
    );
  }

  return content;
}
