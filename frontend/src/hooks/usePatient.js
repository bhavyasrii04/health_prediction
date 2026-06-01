import { useCallback, useEffect, useState } from "react";
import { useToast } from "../context/ToastContext";
import patientService from "../services/patientService";

/**
 * Single-patient hook: fetch, create, update with loading & error state.
 */
export function usePatient(patientId = null) {
  const { showSuccess, showError } = useToast();

  const [patient, setPatient] = useState(null);
  const [remarks, setRemarks] = useState("");
  const [predictionSource, setPredictionSource] = useState(null);
  const [loading, setLoading] = useState(Boolean(patientId));
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);
  const [fieldErrors, setFieldErrors] = useState(null);

  const applyPatient = useCallback((data) => {
    setPatient(data);
    setRemarks(data?.remarks || "");
    setPredictionSource(data?.prediction?.source || null);
  }, []);

  const load = useCallback(async () => {
    if (!patientId) return null;

    setLoading(true);
    setError(null);
    try {
      const data = await patientService.getById(patientId);
      applyPatient(data);
      return data;
    } catch (err) {
      const msg = err.message || "Patient not found";
      setError(msg);
      showError(msg);
      setPatient(null);
      return null;
    } finally {
      setLoading(false);
    }
  }, [patientId, applyPatient, showError]);

  useEffect(() => {
    if (patientId) {
      load();
    }
  }, [patientId, load]);

  const create = useCallback(
    async (formData) => {
      setSaving(true);
      setError(null);
      setFieldErrors(null);
      try {
        const { patient: created, message } = await patientService.create(formData);
        applyPatient(created);
        showSuccess(message);
        return created;
      } catch (err) {
        const msg = err.message || "Failed to create patient";
        setError(msg);
        setFieldErrors(err.errors || null);
        showError(msg);
        throw err;
      } finally {
        setSaving(false);
      }
    },
    [applyPatient, showSuccess, showError]
  );

  const update = useCallback(
    async (formData) => {
      if (!patientId) {
        throw new Error("Patient ID is required for update");
      }

      setSaving(true);
      setError(null);
      setFieldErrors(null);
      try {
        const { patient: updated, message } = await patientService.update(
          patientId,
          formData
        );
        applyPatient(updated);
        showSuccess(message);
        return updated;
      } catch (err) {
        const msg = err.message || "Failed to update patient";
        setError(msg);
        setFieldErrors(err.errors || null);
        showError(msg);
        throw err;
      } finally {
        setSaving(false);
      }
    },
    [patientId, applyPatient, showSuccess, showError]
  );

  return {
    patient,
    remarks,
    predictionSource,
    loading,
    saving,
    error,
    fieldErrors,
    load,
    create,
    update,
    setRemarks,
  };
}
