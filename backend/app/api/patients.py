from flask import Blueprint, request
from sqlalchemy import or_

from app.errors import APIError
from app.extensions import db
from app.models import Patient
from app.services.prediction_service import predict_health_with_ai
from app.utils.responses import success_response
from app.validators import validate_patient_payload


def _apply_ai_remarks(patient: Patient) -> None:
    result = predict_health_with_ai(
        patient.glucose, patient.haemoglobin, patient.cholesterol
    )
    patient.remarks = result.remarks

patients_bp = Blueprint("patients", __name__)


def _get_patient_or_404(patient_id):
    patient = db.session.get(Patient, patient_id)
    if not patient:
        raise APIError("Patient not found", status_code=404)
    return patient


def _check_duplicate_email(email, exclude_id=None):
    query = Patient.query.filter_by(email=email)
    if exclude_id is not None:
        query = query.filter(Patient.id != exclude_id)
    if query.first():
        raise APIError(
            "Email already registered",
            status_code=409,
            errors={"email": "This email is already in use"},
        )


@patients_bp.route("/patients", methods=["GET"])
def list_patients():
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 10, type=int), 100)
    search = request.args.get("q", "", type=str).strip()

    query = Patient.query
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Patient.full_name.ilike(pattern),
                Patient.email.ilike(pattern),
            )
        )

    pagination = query.order_by(Patient.id.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return success_response(
        {
            "items": [p.to_dict() for p in pagination.items],
            "pagination": {
                "page": pagination.page,
                "per_page": pagination.per_page,
                "total": pagination.total,
                "pages": pagination.pages,
            },
        }
    )


@patients_bp.route("/patients/<int:patient_id>", methods=["GET"])
def get_patient(patient_id):
    patient = _get_patient_or_404(patient_id)
    return success_response(patient.to_dict())


@patients_bp.route("/patients", methods=["POST"])
def create_patient():
    payload = request.get_json(silent=True)
    validated = validate_patient_payload(payload, partial=False)
    _check_duplicate_email(validated["email"])

    patient = Patient(**validated)
    db.session.add(patient)
    _apply_ai_remarks(patient)
    db.session.commit()

    data = patient.to_dict()
    data["prediction"] = predict_health_with_ai(
        patient.glucose, patient.haemoglobin, patient.cholesterol
    ).to_dict()
    return success_response(data, message="Patient created", status=201)


@patients_bp.route("/patients/<int:patient_id>", methods=["PUT"])
def update_patient(patient_id):
    patient = _get_patient_or_404(patient_id)
    payload = request.get_json(silent=True)
    validated = validate_patient_payload(payload, partial=True)

    if "email" in validated:
        _check_duplicate_email(validated["email"], exclude_id=patient_id)

    vitals_changed = any(
        k in validated for k in ("glucose", "haemoglobin", "cholesterol")
    )

    for key, value in validated.items():
        setattr(patient, key, value)

    if vitals_changed or "remarks" not in validated:
        _apply_ai_remarks(patient)

    db.session.commit()

    data = patient.to_dict()
    data["prediction"] = predict_health_with_ai(
        patient.glucose, patient.haemoglobin, patient.cholesterol
    ).to_dict()
    return success_response(data, message="Patient updated")


@patients_bp.route("/patients/<int:patient_id>", methods=["DELETE"])
def delete_patient(patient_id):
    patient = _get_patient_or_404(patient_id)
    db.session.delete(patient)
    db.session.commit()
    return success_response(message="Patient deleted")
