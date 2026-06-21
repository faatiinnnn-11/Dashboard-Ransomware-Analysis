from __future__ import annotations

import json
from typing import Any

import httpx

from app.config import settings


SYSTEM_PROMPT = """
You are an explanation assistant for a ransomware analysis dashboard.
You must not perform independent malware detection.
You must not change the ML verdict, confidence, risk score, model name, or evidence values.
Use only the JSON analysis result provided by the backend.
If a detail is missing, say "not observed in the provided evidence".
Do not invent filenames, hashes, IP addresses, domains, tools, malware families, timestamps, or scores.
Return only valid JSON with these keys:
summary, verdict_interpretation, key_evidence, limitations, recommended_next_steps, safety_note.
"""


def _payload_for_llm(analysis_result: dict[str, Any]) -> dict[str, Any]:
    return {
        "sample_id": analysis_result.get("sample_id"),
        "final_verdict": analysis_result.get("verdict"),
        "ml_verdict": analysis_result.get("ml_verdict"),
        "evidence_verdict": analysis_result.get("evidence_verdict"),
        "decision_source": analysis_result.get("decision_source"),
        "confidence": analysis_result.get("confidence"),
        "raw_model_confidence": analysis_result.get("raw_model_confidence"),
        "risk_score": analysis_result.get("risk_score"),
        "model_name": analysis_result.get("model_name"),
        "model_reliability": analysis_result.get("model_reliability"),
        "feature_summary": analysis_result.get("feature_summary"),
        "top_evidence": analysis_result.get("top_evidence"),
    }


def _grounded_evidence_lines(analysis_result: dict[str, Any]) -> list[str]:
    top_evidence = analysis_result.get("top_evidence") or []
    return [
        f"{item.get('feature')}: {item.get('value')} ({item.get('meaning')})"
        for item in top_evidence[:5]
    ]


def _fallback_explanation(analysis_result: dict[str, Any], reason: str) -> dict[str, Any]:
    evidence_lines = _grounded_evidence_lines(analysis_result)
    return {
        "provider": "fallback",
        "model": "deterministic-template",
        "grounded": True,
        "warning": reason,
        "summary": (
            f"The uploaded evidence was classified as {analysis_result.get('verdict')} "
            f"by {analysis_result.get('model_name')} with risk score {analysis_result.get('risk_score')}."
        ),
        "verdict_interpretation": (
            "This explanation is generated from the backend analysis fields only. "
            "The LLM provider was unavailable, so no external generative model was used."
        ),
        "key_evidence": evidence_lines or ["not observed in the provided evidence"],
        "limitations": [
            "This explanation does not add new analysis beyond the ML and evidence result.",
            "Missing evidence fields are treated as not observed in the provided evidence.",
        ],
        "recommended_next_steps": [
            "Review the top evidence table in the dashboard.",
            "Confirm the CSV was produced from the isolated testbed workflow.",
            "Collect more controlled benign and ransomware rows for stronger validation.",
        ],
        "safety_note": "Do not execute malware from the dashboard. Keep ransomware handling inside the isolated VM testbed.",
    }


def _parse_json_response(content: str) -> dict[str, Any]:
    try:
        parsed = json.loads(content)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    return {
        "summary": content.strip(),
        "verdict_interpretation": "The model returned text instead of strict JSON.",
        "key_evidence": ["not observed in the provided evidence"],
        "limitations": ["Response format was not valid JSON."],
        "recommended_next_steps": ["Re-run explanation or use the deterministic backend evidence table."],
        "safety_note": "Do not execute malware from the dashboard.",
    }


def _normalize_explanation(explanation: dict[str, Any], provider: str, model: str) -> dict[str, Any]:
    normalized = {
        "provider": provider,
        "model": model,
        "grounded": True,
        "summary": explanation.get("summary", "not observed in the provided evidence"),
        "verdict_interpretation": explanation.get(
            "verdict_interpretation",
            "not observed in the provided evidence",
        ),
        "key_evidence": explanation.get("key_evidence", []),
        "limitations": explanation.get("limitations", []),
        "recommended_next_steps": explanation.get("recommended_next_steps", []),
        "safety_note": explanation.get(
            "safety_note",
            "Do not execute malware from the dashboard.",
        ),
    }
    for key in ["key_evidence", "limitations", "recommended_next_steps"]:
        if isinstance(normalized[key], str):
            normalized[key] = [normalized[key]]
        if not normalized[key]:
            normalized[key] = ["not observed in the provided evidence"]
    return normalized


def _apply_backend_grounding(explanation: dict[str, Any], analysis_result: dict[str, Any]) -> dict[str, Any]:
    sample_id = analysis_result.get("sample_id", "not observed in the provided evidence")
    verdict = analysis_result.get("verdict", "not observed in the provided evidence")
    ml_verdict = analysis_result.get("ml_verdict", "not observed in the provided evidence")
    evidence_verdict = analysis_result.get("evidence_verdict", "not observed in the provided evidence")
    decision_source = analysis_result.get("decision_source", "not observed in the provided evidence")
    confidence = analysis_result.get("confidence", "not observed in the provided evidence")
    risk_score = analysis_result.get("risk_score", "not observed in the provided evidence")
    model_name = analysis_result.get("model_name", "not observed in the provided evidence")
    reliability = analysis_result.get("model_reliability") or {}
    reliability_level = reliability.get("level", "not observed in the provided evidence")
    reliability_warning = reliability.get("warning")

    grounded = dict(explanation)
    grounded["summary"] = (
        f"Sample {sample_id} is classified as {verdict} by {model_name} "
        f"with confidence {confidence} and risk score {risk_score}."
    )
    grounded["verdict_interpretation"] = (
        f"The final verdict is {verdict}. The ML verdict is {ml_verdict}, the evidence-based verdict is "
        f"{evidence_verdict}, and the decision source is {decision_source}."
    )
    grounded["key_evidence"] = _grounded_evidence_lines(analysis_result) or [
        "not observed in the provided evidence"
    ]
    grounded["limitations"] = [
        (
            f"Model reliability level is {reliability_level}. {reliability_warning}"
            if reliability_warning
            else f"Model reliability level is {reliability_level}."
        )
    ]
    return grounded


def _user_prompt(analysis_result: dict[str, Any]) -> str:
    payload = _payload_for_llm(analysis_result)
    return (
        "Explain this ransomware dashboard result for a cybersecurity FYP supervisor.\n"
        "Only interpret the provided JSON. Do not add new facts.\n\n"
        f"{json.dumps(payload, indent=2)}"
    )


def _explain_with_ollama(analysis_result: dict[str, Any]) -> dict[str, Any]:
    body = {
        "model": settings.ollama_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _user_prompt(analysis_result)},
        ],
        "stream": False,
        "format": "json",
        "options": {
            "temperature": settings.llm_temperature,
            "top_p": 0.3,
        },
    }
    with httpx.Client(timeout=settings.llm_timeout_seconds) as client:
        response = client.post(f"{settings.ollama_base_url}/api/chat", json=body)
        response.raise_for_status()
    content = response.json().get("message", {}).get("content", "")
    normalized = _normalize_explanation(_parse_json_response(content), "ollama", settings.ollama_model)
    return _apply_backend_grounding(normalized, analysis_result)


def _explain_with_groq(analysis_result: dict[str, Any]) -> dict[str, Any]:
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")
    body = {
        "model": settings.groq_model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _user_prompt(analysis_result)},
        ],
        "temperature": settings.llm_temperature,
        "top_p": 0.3,
        "response_format": {"type": "json_object"},
    }
    headers = {
        "Authorization": f"Bearer {settings.groq_api_key}",
        "Content-Type": "application/json",
    }
    with httpx.Client(timeout=settings.llm_timeout_seconds) as client:
        response = client.post("https://api.groq.com/openai/v1/chat/completions", json=body, headers=headers)
        response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    normalized = _normalize_explanation(_parse_json_response(content), "groq", settings.groq_model)
    return _apply_backend_grounding(normalized, analysis_result)


def explain_analysis(analysis_result: dict[str, Any]) -> dict[str, Any]:
    provider = settings.llm_provider
    if provider == "disabled":
        return _fallback_explanation(analysis_result, "LLM provider is disabled.")
    try:
        if provider == "groq":
            return _explain_with_groq(analysis_result)
        if provider == "ollama":
            return _explain_with_ollama(analysis_result)
        return _fallback_explanation(analysis_result, f"Unknown LLM provider: {provider}.")
    except (httpx.HTTPError, RuntimeError, KeyError, ValueError) as exc:
        return _fallback_explanation(analysis_result, f"LLM provider unavailable: {exc}")
