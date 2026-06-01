import api, { unwrapResponse } from "./api";

/**
 * Patient CRUD service — all Flask /patients endpoints.
 */
const patientService = {
  async getAll({ page = 1, perPage = 8, search = "" } = {}) {
    const response = await api.get("/patients", {
      params: {
        page,
        per_page: perPage,
        ...(search ? { q: search } : {}),
      },
    });
    const body = unwrapResponse(response);
    return {
      items: body.data.items,
      pagination: body.data.pagination,
      message: body.message,
    };
  },

  async getById(id) {
    const response = await api.get(`/patients/${id}`);
    const body = unwrapResponse(response);
    return body.data;
  },

  async create(patientData) {
    const response = await api.post("/patients", patientData);
    const body = unwrapResponse(response);
    return {
      patient: body.data,
      message: body.message || "Patient created",
    };
  },

  async update(id, patientData) {
    const response = await api.put(`/patients/${id}`, patientData);
    const body = unwrapResponse(response);
    return {
      patient: body.data,
      message: body.message || "Patient updated",
    };
  },

  async remove(id) {
    const response = await api.delete(`/patients/${id}`);
    const body = unwrapResponse(response);
    return { message: body.message || "Patient deleted" };
  },

  async predict(id) {
    const response = await api.post(`/patients/${id}/predict`);
    const body = unwrapResponse(response);
    return body.data;
  },
};

export default patientService;
