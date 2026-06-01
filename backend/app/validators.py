from datetime import date

from email_validator import EmailNotValidError, validate_email

from app.errors import APIError

GLUCOSE_MIN, GLUCOSE_MAX = 50.0, 500.0
HAEMOGLOBIN_MIN, HAEMOGLOBIN_MAX = 5.0, 20.0
CHOLESTEROL_MIN, CHOLESTEROL_MAX = 100.0, 400.0


def _require_str(value, field, max_len=120):
    if value is None or not str(value).strip():
        raise APIError(f"{field} is required", errors={field: "Required"})
    text = str(value).strip()
    if len(text) > max_len:
        raise APIError(
            f"{field} is too long",
            errors={field: f"Maximum {max_len} characters"},
        )
    return text


def _parse_date(value, field="date_of_birth"):
    if not value:
        raise APIError(f"{field} is required", errors={field: "Required"})
    try:
        parsed = value if isinstance(value, date) else date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        raise APIError(f"Invalid {field}", errors={field: "Use YYYY-MM-DD format"})
    if parsed > date.today():
        raise APIError(
            f"{field} cannot be in the future",
            errors={field: "Invalid date"},
        )
    return parsed


def _parse_float(value, field, min_val, max_val):
    if value is None or value == "":
        raise APIError(f"{field} is required", errors={field: "Required"})
    try:
        num = float(value)
    except (TypeError, ValueError):
        raise APIError(f"Invalid {field}", errors={field: "Must be a number"})
    if num < min_val or num > max_val:
        raise APIError(
            f"{field} out of range",
            errors={field: f"Must be between {min_val} and {max_val}"},
        )
    return round(num, 2)


def _validate_email(value):
    email = _require_str(value, "email", max_len=255).lower()
    try:
        return validate_email(email, check_deliverability=False).normalized
    except EmailNotValidError as exc:
        raise APIError("Invalid email address", errors={"email": str(exc)})


def _validate_remarks(value):
    if value is None:
        return None
    remarks = str(value).strip()
    if len(remarks) > 2000:
        raise APIError("Remarks too long", errors={"remarks": "Maximum 2000 characters"})
    return remarks or None


_FIELD_VALIDATORS = {
    "full_name": lambda v: _require_str(v, "full_name"),
    "date_of_birth": lambda v: _parse_date(v),
    "email": _validate_email,
    "glucose": lambda v: _parse_float(v, "glucose", GLUCOSE_MIN, GLUCOSE_MAX),
    "haemoglobin": lambda v: _parse_float(v, "haemoglobin", HAEMOGLOBIN_MIN, HAEMOGLOBIN_MAX),
    "cholesterol": lambda v: _parse_float(v, "cholesterol", CHOLESTEROL_MIN, CHOLESTEROL_MAX),
    "remarks": _validate_remarks,
}

_REQUIRED_ON_CREATE = (
    "full_name",
    "date_of_birth",
    "email",
    "glucose",
    "haemoglobin",
    "cholesterol",
)


def validate_patient_payload(data, *, partial=False):
    if data is None or not isinstance(data, dict):
        raise APIError("JSON body is required")

    result = {}
    errors = {}

    fields = _FIELD_VALIDATORS.keys() if not partial else data.keys()

    for field in fields:
        if field not in _FIELD_VALIDATORS:
            if not partial:
                errors[field] = "Unknown field"
            continue

        if not partial and field in _REQUIRED_ON_CREATE and field not in data:
            errors[field] = "Required"
            continue

        if partial and field not in data:
            continue

        try:
            result[field] = _FIELD_VALIDATORS[field](data.get(field))
        except APIError as exc:
            if exc.errors:
                errors.update(exc.errors)
            else:
                errors[field] = exc.message

    if errors:
        raise APIError("Validation failed", errors=errors)

    if not partial and len(result) < len(_REQUIRED_ON_CREATE):
        missing = [f for f in _REQUIRED_ON_CREATE if f not in result]
        raise APIError(
            "Validation failed",
            errors={f: "Required" for f in missing},
        )

    if partial and not result:
        raise APIError("No valid fields to update")

    return result
