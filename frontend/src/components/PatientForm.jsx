import { useState } from "react";
import { hasErrors, validatePatientForm } from "../utils/validation";

const EMPTY = {
  full_name: "",
  date_of_birth: "",
  email: "",
  glucose: "",
  haemoglobin: "",
  cholesterol: "",
};

export default function PatientForm({
  initialValues,
  onSubmit,
  submitLabel = "Save",
  loading = false,
}) {
  const [values, setValues] = useState({ ...EMPTY, ...initialValues });
  const [errors, setErrors] = useState({});
  const [touched, setTouched] = useState({});

  const handleChange = (e) => {
    const { name, value } = e.target;
    setValues((v) => ({ ...v, [name]: value }));
    setErrors((e) => ({ ...e, [name]: undefined }));
  };

  const handleBlur = (e) => {
    const { name } = e.target;
    setTouched((t) => ({ ...t, [name]: true }));
    const errs = validatePatientForm(values);
    if (errs[name]) setErrors((prev) => ({ ...prev, [name]: errs[name] }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const validationErrors = validatePatientForm(values);
    setErrors(validationErrors);
    setTouched(Object.keys(EMPTY).reduce((a, k) => ({ ...a, [k]: true }), {}));
    if (hasErrors(validationErrors)) return;

    await onSubmit({
      full_name: values.full_name.trim(),
      date_of_birth: values.date_of_birth,
      email: values.email.trim().toLowerCase(),
      glucose: parseFloat(values.glucose),
      haemoglobin: parseFloat(values.haemoglobin),
      cholesterol: parseFloat(values.cholesterol),
    });
  };

  const err = (name) => touched[name] && errors[name];

  const field = (name, label, type = "text", opts = {}) => (
    <div className={opts.col || "col-md-6"}>
      <label htmlFor={name} className="form-label">
        {label} <span className="text-danger">*</span>
      </label>
      <input
        id={name}
        name={name}
        type={type}
        step={opts.step}
        placeholder={opts.placeholder}
        className={`form-control ${err(name) ? "is-invalid" : ""}`}
        value={values[name]}
        onChange={handleChange}
        onBlur={handleBlur}
        disabled={loading}
      />
      {err(name) && <div className="invalid-feedback">{errors[name]}</div>}
      {opts.hint && <div className="form-text">{opts.hint}</div>}
    </div>
  );

  return (
    <form onSubmit={handleSubmit} noValidate>
      <div className="row g-3">
        {field("full_name", "Full Name")}
        {field("date_of_birth", "DOB", "date")}
        {field("email", "Email", "email", { col: "col-12" })}
        {field("glucose", "Glucose (mg/dL)", "number", {
          step: "0.1",
          hint: "Range 50–500",
        })}
        {field("haemoglobin", "Haemoglobin (g/dL)", "number", {
          step: "0.1",
          hint: "Range 5–20",
        })}
        {field("cholesterol", "Cholesterol (mg/dL)", "number", {
          step: "0.1",
          hint: "Range 100–400",
        })}
      </div>
      <div className="mt-4">
        <button type="submit" className="btn btn-primary px-4" disabled={loading}>
          {loading ? (
            <>
              <span className="spinner-border spinner-border-sm me-2" />
              Saving…
            </>
          ) : (
            submitLabel
          )}
        </button>
      </div>
    </form>
  );
}
