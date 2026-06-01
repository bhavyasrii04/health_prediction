import { useCallback, useEffect, useMemo, useState } from "react";
import { useToast } from "../context/ToastContext";
import patientService from "../services/patientService";
import { getRiskLevel } from "../utils/risk";

const DEFAULT_PER_PAGE = 8;

/**
 * Dashboard hook: list patients with pagination, search, delete, auto-refresh.
 */
export function usePatients(perPage = DEFAULT_PER_PAGE) {
  const { showSuccess, showError } = useToast();

  const [patients, setPatients] = useState([]);
  const [pagination, setPagination] = useState({
    page: 1,
    pages: 1,
    total: 0,
    per_page: perPage,
  });
  const [searchInput, setSearchInput] = useState("");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [deletingId, setDeletingId] = useState(null);
  const [error, setError] = useState(null);

  const stats = useMemo(() => {
    let low = 0,
      moderate = 0,
      high = 0;
    patients.forEach((p) => {
      const r = getRiskLevel(p);
      if (r === "Low") low++;
      else if (r === "Moderate") moderate++;
      else high++;
    });
    return { low, moderate, high };
  }, [patients]);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const { items, pagination: pag } = await patientService.getAll({
        page: pagination.page,
        perPage,
        search,
      });
      setPatients(items);
      setPagination(pag);
    } catch (err) {
      const msg = err.message || "Failed to load patients";
      setError(msg);
      showError(msg);
    } finally {
      setLoading(false);
    }
  }, [pagination.page, perPage, search, showError]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  useEffect(() => {
    const timer = setTimeout(() => {
      setSearch(searchInput.trim());
      setPagination((p) => ({ ...p, page: 1 }));
    }, 400);
    return () => clearTimeout(timer);
  }, [searchInput]);

  const setPage = useCallback((page) => {
    setPagination((p) => ({ ...p, page }));
  }, []);

  const deletePatient = useCallback(
    async (patient) => {
      if (!window.confirm(`Delete "${patient.full_name}"?`)) {
        return false;
      }

      setDeletingId(patient.id);
      setError(null);
      try {
        const { message } = await patientService.remove(patient.id);
        showSuccess(message || `${patient.full_name} deleted`);

        if (patients.length === 1 && pagination.page > 1) {
          setPagination((p) => ({ ...p, page: p.page - 1 }));
        } else {
          await refresh();
        }
        return true;
      } catch (err) {
        const msg = err.message || "Delete failed";
        setError(msg);
        showError(msg);
        return false;
      } finally {
        setDeletingId(null);
      }
    },
    [patients.length, pagination.page, refresh, showSuccess, showError]
  );

  const clearSearch = useCallback(() => {
    setSearchInput("");
    setSearch("");
    setPagination((p) => ({ ...p, page: 1 }));
  }, []);

  return {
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
  };
}
