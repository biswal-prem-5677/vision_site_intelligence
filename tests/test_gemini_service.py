import types

from app.services.gemini_service import GeminiService

METRICS = {"workers": 2, "safety_events": 3, "asset_utilisation": 80, "risk": "HIGH", "safety_score": 40}


def test_without_a_key_the_rule_based_summary_is_used():
    svc = GeminiService("")
    text = svc.generate_summary(METRICS)
    assert svc.enabled is False and svc.last_generation_source == "fallback"
    assert "3 safety event" in text and "Review operating boundaries" in text


def test_placeholder_keys_are_treated_as_missing():
    assert GeminiService("your_gemini_api_key_here").enabled is False
    assert GeminiService("short").enabled is False


def test_fallback_wording_follows_the_risk_level():
    svc = GeminiService("")
    assert "within acceptable" in svc.generate_summary({"risk": "LOW", "safety_events": 0, "asset_utilisation": 0})
    assert "Monitor the restricted zone" in svc.generate_summary({"risk": "MODERATE", "safety_events": 1, "asset_utilisation": 0})
    assert "below optimal" in svc.generate_summary({"risk": "LOW", "safety_events": 0, "asset_utilisation": 30})


def _enabled_service(client):
    svc = GeminiService("")
    svc.enabled, svc.use_new_sdk, svc.client = True, True, client
    return svc


def test_model_output_is_used_when_the_call_succeeds():
    client = types.SimpleNamespace(models=types.SimpleNamespace(
        generate_content=lambda **kw: types.SimpleNamespace(text="  All clear.  ")))
    svc = _enabled_service(client)
    assert svc.generate_summary(METRICS) == "All clear." and svc.last_generation_source == "gemini"


def test_api_failure_falls_back_instead_of_crashing():
    def boom(**kw):
        raise RuntimeError("quota exceeded")
    svc = _enabled_service(types.SimpleNamespace(models=types.SimpleNamespace(generate_content=boom)))
    assert "safety event" in svc.generate_summary(METRICS) and svc.last_generation_source == "fallback"


def test_only_aggregate_numbers_are_sent_to_the_model():
    sent = {}
    def capture(**kw):
        sent.update(kw)
        return types.SimpleNamespace(text="ok")
    svc = _enabled_service(types.SimpleNamespace(models=types.SimpleNamespace(generate_content=capture)))
    svc.generate_summary(METRICS)
    assert "Workers detected: 2" in sent["contents"] and "image" not in sent["contents"].lower()
