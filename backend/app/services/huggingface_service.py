"""
Hugging Face Inference API client for blood-test health assessments.
https://huggingface.co/docs/api-inference/index
"""

from __future__ import annotations

import logging
import os
import time
from typing import Any

import requests

logger = logging.getLogger(__name__)

INFERENCE_API_BASE = "https://api-inference.huggingface.co/models"
DEFAULT_MODEL_ID = "google/flan-t5-base"
MAX_REMARKS_LENGTH = 800
MODEL_LOAD_RETRIES = 2
MODEL_LOAD_WAIT_SECONDS = 15

HEALTH_ASSESSMENT_PROMPT = (
    "Analyze the blood test values and provide a brief health assessment."
)


class HuggingFaceError(Exception):
    """Raised when the Hugging Face API cannot return a valid assessment."""

    def __init__(self, message: str, *, retryable: bool = False):
        super().__init__(message)
        self.retryable = retryable


def build_health_prompt(glucose: float, haemoglobin: float, cholesterol: float) -> str:
    return (
        f"{HEALTH_ASSESSMENT_PROMPT}\n\n"
        f"Glucose: {glucose} mg/dL (reference fasting ~70–99)\n"
        f"Haemoglobin: {haemoglobin} g/dL (reference adult ~12–16)\n"
        f"Cholesterol: {cholesterol} mg/dL (reference desirable <200)\n\n"
        "Provide a concise assessment in 2–4 sentences. Educational only, not a diagnosis.\n"
        "Assessment:"
    )


def _get_api_key() -> str | None:
    return os.getenv("HUGGINGFACE_API_KEY") or os.getenv("HF_API_TOKEN") or None


def _get_model_id() -> str:
    return os.getenv("HF_MODEL_ID", DEFAULT_MODEL_ID)


def _get_timeout() -> int:
    return int(os.getenv("HF_API_TIMEOUT", "30"))


def is_huggingface_configured() -> bool:
    return bool(_get_api_key())


def _parse_generated_text(payload: Any) -> str:
    """Extract text from common Hugging Face inference response shapes."""
    if isinstance(payload, str):
        return payload.strip()

    if isinstance(payload, list) and payload:
        first = payload[0]
        if isinstance(first, dict):
            if "generated_text" in first:
                return str(first["generated_text"]).strip()
            if "summary_text" in first:
                return str(first["summary_text"]).strip()
        if isinstance(first, str):
            return first.strip()

    if isinstance(payload, dict):
        if "generated_text" in payload:
            return str(payload["generated_text"]).strip()
        if "summary_text" in payload:
            return str(payload["summary_text"]).strip()
        if "error" in payload:
            raise HuggingFaceError(str(payload["error"]))

    raise HuggingFaceError("Unexpected response format from Hugging Face API")


def _concise_remarks(text: str) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) > MAX_REMARKS_LENGTH:
        cleaned = cleaned[: MAX_REMARKS_LENGTH - 3].rstrip() + "..."
    return cleaned


def _post_inference(prompt: str, api_key: str, model_id: str, timeout: int) -> Any:
    url = f"{INFERENCE_API_BASE}/{model_id}"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    body = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 180,
            "temperature": 0.3,
            "return_full_text": False,
        },
        "options": {"wait_for_model": True},
    }

    response = requests.post(url, headers=headers, json=body, timeout=timeout)

    if response.status_code == 401:
        raise HuggingFaceError("Invalid Hugging Face API key")
    if response.status_code == 403:
        raise HuggingFaceError("Hugging Face API access denied for this model")
    if response.status_code == 429:
        raise HuggingFaceError("Hugging Face API rate limit exceeded")

    if response.status_code == 503:
        try:
            err_body = response.json()
        except ValueError:
            err_body = {}
        if "loading" in str(err_body.get("error", "")).lower():
            raise HuggingFaceError("Model is loading", retryable=True)  # noqa: B904
        raise HuggingFaceError(response.text or "Service unavailable")

    if not response.ok:
        raise HuggingFaceError(
            f"Hugging Face API error {response.status_code}: {response.text[:200]}"
        )

    return response.json()


def fetch_health_assessment(
    glucose: float,
    haemoglobin: float,
    cholesterol: float,
) -> tuple[str, dict[str, Any]]:
    """
    Call Hugging Face Inference API and return concise assessment text + metadata.

    Raises:
        HuggingFaceError: On configuration, network, or parse failures
    """
    api_key = _get_api_key()
    if not api_key:
        raise HuggingFaceError("HUGGINGFACE_API_KEY is not configured")

    model_id = _get_model_id()
    timeout = _get_timeout()
    prompt = build_health_prompt(glucose, haemoglobin, cholesterol)

    last_error: Exception | None = None

    for attempt in range(MODEL_LOAD_RETRIES):
        try:
            payload = _post_inference(prompt, api_key, model_id, timeout)
            raw_text = _parse_generated_text(payload)
            assessment = _concise_remarks(raw_text)
            if not assessment:
                raise HuggingFaceError("Empty assessment returned by model")

            meta = {
                "provider": "huggingface",
                "model_id": model_id,
                "prompt": HEALTH_ASSESSMENT_PROMPT,
            }
            logger.info("Hugging Face assessment OK (model=%s)", model_id)
            return assessment, meta

        except HuggingFaceError as exc:
            last_error = exc
            if exc.retryable and attempt < MODEL_LOAD_RETRIES - 1:
                logger.warning(
                    "Model loading, retrying in %ss...", MODEL_LOAD_WAIT_SECONDS
                )
                time.sleep(MODEL_LOAD_WAIT_SECONDS)
                continue
            raise
        except requests.Timeout as exc:
            raise HuggingFaceError("Hugging Face API request timed out") from exc
        except requests.RequestException as exc:
            raise HuggingFaceError(f"Network error: {exc}") from exc

    raise last_error or HuggingFaceError("Hugging Face API failed")
