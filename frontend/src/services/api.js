import axios from "axios";

/**
 * Axios instance — talks to Flask backend.
 * Dev: Vite proxy forwards /patients, /predict, /health → localhost:5000
 * Prod: set VITE_API_URL=http://localhost:5000
 */
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "",
  headers: { "Content-Type": "application/json" },
  timeout: Number(import.meta.env.VITE_API_TIMEOUT) || 30000,
});

/** Normalize Flask JSON envelope { success, data, message, errors } */
export function unwrapResponse(response) {
  const body = response?.data;

  if (body && body.success === false) {
    const err = new Error(body.message || "Request failed");
    err.errors = body.errors || null;
    err.status = response.status;
    throw err;
  }

  return body;
}

/** Normalize axios / network failures */
export function normalizeApiError(error) {
  if (error?.message && error?.errors !== undefined) {
    return {
      message: error.message,
      errors: error.errors,
      status: error.status,
    };
  }

  const body = error?.response?.data;
  return {
    message: body?.message || error?.message || "Network error — is the backend running?",
    errors: body?.errors || null,
    status: error?.response?.status,
  };
}

api.interceptors.response.use(
  (response) => response,
  (error) => Promise.reject(normalizeApiError(error))
);

export async function checkApiHealth() {
  const response = await api.get("/health");
  return unwrapResponse(response);
}

export default api;
