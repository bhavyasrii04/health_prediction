import api, { unwrapResponse } from "./api";

const predictionService = {
  async predictVitals(vitals) {
    const response = await api.post("/predict", vitals);
    const body = unwrapResponse(response);
    return body.data;
  },
};

export default predictionService;
