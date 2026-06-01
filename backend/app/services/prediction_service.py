"""
AI Health Prediction Service

- Hugging Face Inference API for natural-language assessments (when configured)
- Local rule-based screening as fallback
"""

from __future__ import annotations

import logging
from dataclasses import asdict, dataclass
from typing import Any

logger = logging.getLogger(__name__)

# Clinical thresholds
GLUCOSE_DIABETES_THRESHOLD = 140.0
CHOLESTEROL_HEART_THRESHOLD = 240.0
HAEMOGLOBIN_ANEMIA_THRESHOLD = 12.0

# Confidence tuning (how quickly confidence rises past threshold)
GLUCOSE_CONFIDENCE_SCALE = 100.0
CHOLESTEROL_CONFIDENCE_SCALE = 80.0
HAEMOGLOBIN_CONFIDENCE_SCALE = 8.0

BASE_CONFIDENCE = 0.55
MAX_CONFIDENCE = 0.99
HEALTHY_CONFIDENCE = 0.88

MESSAGES = {
    "diabetes": "High Risk of Diabetes",
    "heart": "Potential Heart Disease Risk",
    "anemia": "Possible Anemia",
    "healthy": "No significant risk indicators detected",
}


@dataclass(frozen=True)
class ConditionFinding:
    """Single triggered health condition."""

    condition: str
    message: str
    confidence: float
    metric: str
    value: float
    threshold: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class PredictionResult:
    """Full prediction output for API and persistence."""

    predictions: list[ConditionFinding]
    combined_prediction: str
    confidence_score: float
    risk_level: str
    remarks: str
    source: str = "local"
    ai_assessment: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "predictions": [p.to_dict() for p in self.predictions],
            "combined_prediction": self.combined_prediction,
            "confidence_score": self.confidence_score,
            "risk_level": self.risk_level,
            "remarks": self.remarks,
            "source": self.source,
            "ai_assessment": self.ai_assessment,
        }


def _clamp_confidence(value: float) -> float:
    return round(max(0.0, min(MAX_CONFIDENCE, value)), 4)


def _severity_confidence(delta: float, scale: float) -> float:
    """Map distance beyond threshold to confidence in [BASE, MAX]."""
    if delta <= 0:
        return 0.0
    raw = BASE_CONFIDENCE + (delta / scale)
    return _clamp_confidence(raw)


def check_diabetes_risk(glucose: float) -> ConditionFinding | None:
    """Glucose > 140 mg/dL → diabetes risk."""
    if glucose <= GLUCOSE_DIABETES_THRESHOLD:
        return None
    delta = glucose - GLUCOSE_DIABETES_THRESHOLD
    return ConditionFinding(
        condition="diabetes",
        message=MESSAGES["diabetes"],
        confidence=_severity_confidence(delta, GLUCOSE_CONFIDENCE_SCALE),
        metric="glucose",
        value=glucose,
        threshold=GLUCOSE_DIABETES_THRESHOLD,
    )


def check_heart_disease_risk(cholesterol: float) -> ConditionFinding | None:
    """Cholesterol > 240 mg/dL → heart disease risk."""
    if cholesterol <= CHOLESTEROL_HEART_THRESHOLD:
        return None
    delta = cholesterol - CHOLESTEROL_HEART_THRESHOLD
    return ConditionFinding(
        condition="heart",
        message=MESSAGES["heart"],
        confidence=_severity_confidence(delta, CHOLESTEROL_CONFIDENCE_SCALE),
        metric="cholesterol",
        value=cholesterol,
        threshold=CHOLESTEROL_HEART_THRESHOLD,
    )


def check_anemia_risk(haemoglobin: float) -> ConditionFinding | None:
    """Haemoglobin < 12 g/dL → anemia risk."""
    if haemoglobin >= HAEMOGLOBIN_ANEMIA_THRESHOLD:
        return None
    delta = HAEMOGLOBIN_ANEMIA_THRESHOLD - haemoglobin
    return ConditionFinding(
        condition="anemia",
        message=MESSAGES["anemia"],
        confidence=_severity_confidence(delta, HAEMOGLOBIN_CONFIDENCE_SCALE),
        metric="haemoglobin",
        value=haemoglobin,
        threshold=HAEMOGLOBIN_ANEMIA_THRESHOLD,
    )


def combine_prediction_messages(findings: list[ConditionFinding]) -> str:
    """Merge multiple condition messages into one prediction string."""
    if not findings:
        return MESSAGES["healthy"]
    if len(findings) == 1:
        return findings[0].message
    return "; ".join(f.message for f in findings)


def calculate_overall_confidence(findings: list[ConditionFinding]) -> float:
    """
    Overall confidence score:
    - No findings: high confidence in healthy assessment
    - One finding: that finding's confidence
    - Multiple: average of finding confidences (rounded)
    """
    if not findings:
        return HEALTHY_CONFIDENCE
    scores = [f.confidence for f in findings]
    return _clamp_confidence(sum(scores) / len(scores))


def determine_risk_level(findings: list[ConditionFinding]) -> str:
    """Map number and severity of findings to Low / Moderate / High."""
    if not findings:
        return "Low"
    if len(findings) >= 2:
        return "High"
    return "Moderate"


def format_local_remarks(result: PredictionResult) -> str:
    """Human-readable remarks for storage and display."""
    lines = [
        f"AI Health Prediction (confidence: {result.confidence_score:.0%})",
        f"Risk Level: {result.risk_level}",
        "",
        f"Assessment: {result.combined_prediction}",
        "",
    ]

    if result.predictions:
        lines.append("Condition details:")
        for finding in result.predictions:
            lines.append(
                f"• {finding.message} — {finding.metric}={finding.value} "
                f"(threshold: {finding.threshold}, confidence: {finding.confidence:.0%})"
            )
    else:
        lines.append("All vitals are within configured safe thresholds.")

    lines.extend(
        [
            "",
            "Disclaimer: Educational screening only. Not a substitute for professional medical advice.",
        ]
    )
    return "\n".join(lines)


def format_huggingface_remarks(
    ai_assessment: str,
    local: PredictionResult,
) -> str:
    """Concise medical remarks from Hugging Face + brief local screening summary."""
    lines = [
        ai_assessment,
        "",
        f"Screening flags: {local.combined_prediction}",
        f"Risk level: {local.risk_level} · Confidence: {local.confidence_score:.0%}",
        "",
        "Disclaimer: Educational use only. Not a substitute for professional medical advice.",
    ]
    return "\n".join(lines)


def format_fallback_remarks(local: PredictionResult, error_message: str) -> str:
    """Local remarks when Hugging Face API is unavailable."""
    base = format_local_remarks(local)
    return (
        f"{base}\n\n"
        f"(Note: Cloud AI unavailable — using local rules. Reason: {error_message})"
    )


def predict_health(
    glucose: float,
    haemoglobin: float,
    cholesterol: float,
) -> PredictionResult:
    """
    Run full health prediction pipeline.

    Args:
        glucose: mg/dL
        haemoglobin: g/dL
        cholesterol: mg/dL

    Returns:
        PredictionResult with combined prediction and confidence score
    """
    glucose = float(glucose)
    haemoglobin = float(haemoglobin)
    cholesterol = float(cholesterol)

    findings: list[ConditionFinding] = []

    for checker, value in (
        (check_diabetes_risk, glucose),
        (check_heart_disease_risk, cholesterol),
        (check_anemia_risk, haemoglobin),
    ):
        finding = checker(value)
        if finding is not None:
            findings.append(finding)

    combined = combine_prediction_messages(findings)
    confidence = calculate_overall_confidence(findings)
    risk_level = determine_risk_level(findings)

    result = PredictionResult(
        predictions=findings,
        combined_prediction=combined,
        confidence_score=confidence,
        risk_level=risk_level,
        remarks="",
        source="local",
    )
    remarks = format_local_remarks(result)
    return PredictionResult(
        predictions=result.predictions,
        combined_prediction=result.combined_prediction,
        confidence_score=result.confidence_score,
        risk_level=result.risk_level,
        remarks=remarks,
        source="local",
    )


def predict_health_with_ai(
    glucose: float,
    haemoglobin: float,
    cholesterol: float,
) -> PredictionResult:
    """
    Primary prediction entry point.
    Uses Hugging Face Inference API when configured; falls back to local rules.
    """
    local = predict_health(glucose, haemoglobin, cholesterol)

    try:
        from app.services.huggingface_service import (
            fetch_health_assessment,
            is_huggingface_configured,
        )

        if not is_huggingface_configured():
            from app.services.huggingface_service import HuggingFaceError

            raise HuggingFaceError("HUGGINGFACE_API_KEY not set")

        ai_text, _meta = fetch_health_assessment(glucose, haemoglobin, cholesterol)
        remarks = format_huggingface_remarks(ai_text, local)

        return PredictionResult(
            predictions=local.predictions,
            combined_prediction=local.combined_prediction,
            confidence_score=local.confidence_score,
            risk_level=local.risk_level,
            remarks=remarks,
            source="huggingface",
            ai_assessment=ai_text,
        )

    except Exception as exc:
        logger.warning("Hugging Face prediction failed, using local fallback: %s", exc)
        remarks = format_fallback_remarks(local, str(exc))
        return PredictionResult(
            predictions=local.predictions,
            combined_prediction=local.combined_prediction,
            confidence_score=local.confidence_score,
            risk_level=local.risk_level,
            remarks=remarks,
            source="local_fallback",
            ai_assessment=None,
        )


def predict_from_vitals_dict(vitals: dict[str, float]) -> PredictionResult:
    """Convenience wrapper accepting a dict with glucose, haemoglobin, cholesterol keys."""
    return predict_health(
        glucose=vitals["glucose"],
        haemoglobin=vitals["haemoglobin"],
        cholesterol=vitals["cholesterol"],
    )
