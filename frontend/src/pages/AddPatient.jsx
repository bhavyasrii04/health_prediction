import { Link, useNavigate } from "react-router-dom";
import ErrorAlert from "../components/ErrorAlert";
import PatientForm from "../components/PatientForm";
import RemarksPanel from "../components/RemarksPanel";
import { usePatient } from "../hooks/usePatient";

export default function AddPatient() {
  const navigate = useNavigate();
  const { remarks, predictionSource, saving, error, fieldErrors, create } = usePatient();

  const handleSubmit = async (formData) => {
    try {
      await create(formData);
      setTimeout(() => navigate("/"), 800);
    } catch {
      /* toast + fieldErrors handled in hook */
    }
  };

  return (
    <div>
      <nav aria-label="breadcrumb" className="mb-3">
        <ol className="breadcrumb">
          <li className="breadcrumb-item">
            <Link to="/">Dashboard</Link>
          </li>
          <li className="breadcrumb-item active">Add Patient</li>
        </ol>
      </nav>

      <h1 className="h3 fw-bold mb-4">Add Patient</h1>

      <ErrorAlert error={error} fieldErrors={fieldErrors} />

      <div className="row g-4">
        <div className="col-lg-7">
          <div className="card shadow-sm border-0">
            <div className="card-header bg-white fw-semibold">Patient Details</div>
            <div className="card-body">
              <PatientForm
                onSubmit={handleSubmit}
                submitLabel="Create Patient"
                loading={saving}
              />
            </div>
          </div>
        </div>
        <div className="col-lg-5">
          <RemarksPanel remarks={remarks} loading={saving && !remarks} source={predictionSource} />
          <div className="card shadow-sm border-0 mt-3">
            <div className="card-body small text-muted">
              <i className="bi bi-info-circle me-1 text-info" />
              Remarks are auto-filled by the Flask backend (Hugging Face AI + local fallback).
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
