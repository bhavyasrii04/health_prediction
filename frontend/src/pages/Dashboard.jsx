import { Link } from "react-router-dom";
import ErrorAlert from "../components/ErrorAlert";
import LoadingIndicator from "../components/LoadingIndicator";
import PaginationBar from "../components/PaginationBar";
import StatCard from "../components/StatCard";
import { usePatients } from "../hooks/usePatients";
import { getRiskLevel, riskBadgeClass } from "../utils/risk";

function truncate(text, max = 60) {
  if (!text) return "—";
  const line = text.split("\n")[0];
  return line.length > max ? `${line.slice(0, max)}…` : line;
}

export default function Dashboard() {
  const {
    patients,
    pagination,
    stats,
    loading,
    deletingId,
    error,
    searchInput,
    setSearchInput,
    clearSearch,
    setPage,
    refresh,
    deletePatient,
  } = usePatients();

  return (
    <div>
      <header className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-4">
        <div>
          <h1 className="h3 fw-bold mb-1">Dashboard</h1>
          <p className="text-muted mb-0">Patient records & AI health insights</p>
        </div>
        <div className="d-flex gap-2">
          <button
            type="button"
            className="btn btn-outline-secondary btn-sm"
            onClick={refresh}
            disabled={loading}
            title="Refresh table"
          >
            <i className={`bi bi-arrow-clockwise ${loading ? "spin" : ""}`} aria-hidden />
            <span className="d-none d-sm-inline ms-1">Refresh</span>
          </button>
          <Link to="/patients/add" className="btn btn-primary">
            <i className="bi bi-plus-lg me-1" aria-hidden />
            Add Patient
          </Link>
        </div>
      </header>

      <ErrorAlert error={error} onDismiss={() => refresh()} />

      <div className="row g-3 mb-4">
        <div className="col-6 col-lg-3">
          <StatCard title="Total Patients" value={pagination.total} icon="people-fill" variant="primary" />
        </div>
        <div className="col-6 col-lg-3">
          <StatCard title="Low Risk (page)" value={stats.low} icon="shield-check" variant="success" />
        </div>
        <div className="col-6 col-lg-3">
          <StatCard title="Moderate (page)" value={stats.moderate} icon="exclamation-triangle" variant="warning" />
        </div>
        <div className="col-6 col-lg-3">
          <StatCard title="High Risk (page)" value={stats.high} icon="heart-pulse-fill" variant="danger" />
        </div>
      </div>

      <div className="card shadow-sm border-0 position-relative">
        {loading && patients.length > 0 && <LoadingIndicator message="Refreshing…" overlay />}

        <div className="card-header bg-white py-3">
          <div className="row g-2 align-items-center">
            <div className="col-md-6">
              <h5 className="mb-0 fw-semibold">Patients</h5>
            </div>
            <div className="col-md-6">
              <div className="input-group">
                <span className="input-group-text bg-white">
                  <i className="bi bi-search" aria-hidden />
                </span>
                <input
                  type="search"
                  className="form-control"
                  placeholder="Search name or email…"
                  value={searchInput}
                  onChange={(e) => setSearchInput(e.target.value)}
                />
                {searchInput && (
                  <button type="button" className="btn btn-outline-secondary" onClick={clearSearch}>
                    Clear
                  </button>
                )}
              </div>
            </div>
          </div>
        </div>

        <div className="card-body p-0">
          {loading && patients.length === 0 ? (
            <LoadingIndicator message="Loading patients…" />
          ) : patients.length === 0 ? (
            <div className="text-center py-5 text-muted">
              <i className="bi bi-inbox display-6 d-block mb-2" />
              {searchInput ? "No patients match your search." : "No patients yet."}
              {!searchInput && (
                <div className="mt-2">
                  <Link to="/patients/add">Add your first patient</Link>
                </div>
              )}
            </div>
          ) : (
            <>
              <div className="table-responsive d-none d-md-block">
                <table className="table table-hover align-middle mb-0">
                  <thead className="table-light">
                    <tr>
                      <th>Name</th>
                      <th>Email</th>
                      <th>DOB</th>
                      <th>Glucose</th>
                      <th>Hb</th>
                      <th>Chol</th>
                      <th>Risk</th>
                      <th>AI Remarks</th>
                      <th className="text-end">Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {patients.map((p) => {
                      const risk = getRiskLevel(p);
                      return (
                        <tr key={p.id}>
                          <td className="fw-medium">{p.full_name}</td>
                          <td className="small">{p.email}</td>
                          <td>{p.date_of_birth}</td>
                          <td>{p.glucose}</td>
                          <td>{p.haemoglobin}</td>
                          <td>{p.cholesterol}</td>
                          <td>
                            <span className={`badge ${riskBadgeClass(risk)}`}>{risk}</span>
                          </td>
                          <td className="small text-muted" style={{ maxWidth: 180 }}>
                            {truncate(p.remarks)}
                          </td>
                          <td className="text-end text-nowrap">
                            <Link
                              to={`/patients/${p.id}/edit`}
                              className="btn btn-sm btn-outline-primary me-1"
                            >
                              Edit
                            </Link>
                            <button
                              type="button"
                              className="btn btn-sm btn-outline-danger"
                              disabled={deletingId === p.id}
                              onClick={() => deletePatient(p)}
                            >
                              {deletingId === p.id ? (
                                <span className="spinner-border spinner-border-sm" />
                              ) : (
                                <i className="bi bi-trash" />
                              )}
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              <div className="d-md-none p-3">
                {patients.map((p) => {
                  const risk = getRiskLevel(p);
                  return (
                    <div key={p.id} className="card border mb-3">
                      <div className="card-body">
                        <div className="d-flex justify-content-between mb-2">
                          <strong>{p.full_name}</strong>
                          <span className={`badge ${riskBadgeClass(risk)}`}>{risk}</span>
                        </div>
                        <p className="small text-muted mb-2">{p.email}</p>
                        <p className="small mb-2">
                          G {p.glucose} · Hb {p.haemoglobin} · Chol {p.cholesterol}
                        </p>
                        <p className="small text-muted mb-3">{truncate(p.remarks, 100)}</p>
                        <div className="d-flex gap-2">
                          <Link to={`/patients/${p.id}/edit`} className="btn btn-sm btn-outline-primary">
                            Edit
                          </Link>
                          <button
                            type="button"
                            className="btn btn-sm btn-outline-danger"
                            disabled={deletingId === p.id}
                            onClick={() => deletePatient(p)}
                          >
                            Delete
                          </button>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </>
          )}
        </div>

        {!loading && patients.length > 0 && (
          <div className="card-footer bg-white">
            <PaginationBar
              page={pagination.page}
              pages={pagination.pages}
              total={pagination.total}
              onPageChange={setPage}
            />
          </div>
        )}
      </div>
    </div>
  );
}
