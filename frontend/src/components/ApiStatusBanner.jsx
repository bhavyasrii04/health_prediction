import { useApiHealth } from "../hooks/useApiHealth";

export default function ApiStatusBanner() {
  const { online, checking } = useApiHealth();

  if (checking || online) return null;

  return (
    <div className="alert alert-warning rounded-0 mb-0 text-center py-2 small" role="alert">
      <i className="bi bi-exclamation-triangle me-1" />
      Cannot reach Flask API at port 5000. Start the backend with{" "}
      <code>python run.py</code>
    </div>
  );
}
