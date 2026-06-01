import { Link, useNavigate, useParams } from "react-router-dom";
import ErrorAlert from "../components/ErrorAlert";
import LoadingIndicator from "../components/LoadingIndicator";
import PatientForm from "../components/PatientForm";
import RemarksPanel from "../components/RemarksPanel";
import { usePatient } from "../hooks/usePatient";

export default function EditPatient() {
  const { id } = useParams();
  const navigate = useNavigate();
  const {
    patient,
    remarks,
    predictionSource,
    loading,
    saving,
    error,
    fieldErrors,
    update,
  } = usePatient(id);

  const handleSubmit = async (formData) => {
    try {
      await update(formData);
      setTimeout(() => navigate("/"), 800);
    } catch {
      /* handled in hook */
    }
  };

  if (loading) {
    return <LoadingIndicator message="Loading patient from API…" />;
  }

  if (!patient) {
    return (
      <div className="alert alert-danger">
        {error || "Patient not found."}{" "}
        <Link to="/">Back to Dashboard</Link>
      </div>
    );
  }

  const initialValues = {
    full_name: patient.full_name,
    date_of_birth: patient.date_of_birth,
    email: patient.email,
    glucose: String(patient.glucose),
    haemoglobin: String(patient.haemoglobin),
    cholesterol: String(patient.cholesterol),
  };

  return (
    <div>
      <nav aria-label="breadcrumb" className="mb-3">
        <ol className="breadcrumb">
          <li className="breadcrumb-item">
            <Link to="/">Dashboard</Link>
          </li>
          <li className="breadcrumb-item active">Edit Patient</li>
        </ol>
      </nav>

      <h1 className="h3 fw-bold mb-1">Edit Patient</h1>
      <p className="text-muted mb-4">{patient.full_name}</p>

      <ErrorAlert error={error} fieldErrors={fieldErrors} />

      <div className="row g-4">
        <div className="col-lg-7">
          <div className="card shadow-sm border-0">
            <div className="card-header bg-white fw-semibold">Update Details</div>
            <div className="card-body">
              <PatientForm
                initialValues={initialValues}
                onSubmit={handleSubmit}
                submitLabel="Update Patient"
                loading={saving}
              />
            </div>
          </div>
        </div>
        <div className="col-lg-5">
          <RemarksPanel remarks={remarks} loading={saving} source={predictionSource} />
        </div>
      </div>
    </div>
  );
}
