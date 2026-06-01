from flask import Blueprint, request

from app.errors import APIError
from app.extensions import db
from app.models import Patient
from app.services.huggingface_service import is_huggingface_configured
from app.services.prediction_service import predict_health_with_ai
from app.utils.responses import success_response
from app.validators import (
    CHOLESTEROL_MAX,
    CHOLESTEROL_MIN,
    GLUCOSE_MAX,
    GLUCOSE_MIN,
    HAEMOGLOBIN_MAX,
    HAEMOGLOBIN_MIN,
    _parse_float,
)

prediction_bp = Blueprint("prediction", __name__)


def _validate_vitals_body(data):
    if not data or not isinstance(data, dict):
        raise APIError("JSON body with glucose, haemoglobin, and cholesterol is required")

    errors = {}
    result = {}

    for field, min_v, max_v in (
        ("glucose", GLUCOSE_MIN, GLUCOSE_MAX),
        ("haemoglobin", HAEMOGLOBIN_MIN, HAEMOGLOBIN_MAX),
        ("cholesterol", CHOLESTEROL_MIN, CHOLESTEROL_MAX),
    ):
        try:
            result[field] = _parse_float(data.get(field), field, min_v, max_v)
        except APIError as exc:
            if exc.errors:
                errors.update(exc.errors)

    if errors:
        raise APIError("Validation failed", errors=errors)

    return result


@prediction_bp.route("/predict", methods=["POST"])
def predict():
    """Run AI health prediction from vitals without persisting a patient."""
    vitals = _validate_vitals_body(request.get_json(silent=True))
    result = predict_health_with_ai(**vitals)
    payload = result.to_dict()
    payload["huggingface_configured"] = is_huggingface_configured()
    return success_response(payload)


@prediction_bp.route("/patients/<int:patient_id>/predict", methods=["POST"])
def predict_patient(patient_id):
    """Run prediction for an existing patient and update remarks."""
    patient = db.session.get(Patient, patient_id)
    if not patient:
        raise APIError("Patient not found", status_code=404)
    result = predict_health_with_ai(
        patient.glucose, patient.haemoglobin, patient.cholesterol
    )
    patient.remarks = result.remarks
    db.session.commit()

    payload = patient.to_dict()
    payload["prediction"] = result.to_dict()
    return success_response(payload)
