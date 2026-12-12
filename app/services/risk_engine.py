"""
Safety score and current risk level.

Two separate signals:

  * Current risk (right now): from the number of workers inside a zone at this moment.
        0 workers -> LOW, 1 -> MODERATE, 2 or more -> HIGH
  * Session safety score (0-100): starts at 100 and drops by SESSION_INCIDENT_PENALTY for every
    high-severity zone entry recorded this session, minus PENALTY_DANGER_ZONE while a worker is
    currently inside a zone. The result is clamped to [0, 100].

Repeated "sustained violation" alerts for the same worker do not count as new incidents.
Helmet / vest penalties are placeholders: the stock COCO model cannot detect PPE.
"""

from app.config import (
    SAFETY_BASE_SCORE,
    PENALTY_DANGER_ZONE,
    PENALTY_NO_HELMET,
    PENALTY_NO_VEST,
    PENALTY_REPEATED_VIOLATION,
    RISK_LOW_MIN,
    RISK_MODERATE_MIN,
    SESSION_INCIDENT_PENALTY,
)


def calculate_safety_score(
    active_violations: int = 0,
    session_incidents: int = 0,
    no_helmet_count: int = 0,
    no_vest_count: int = 0,
    worker_count: int = 0,
) -> tuple:
    """
    Calculate safety metrics separating Current Safety Status from Session Safety Score.

    Args:
        active_violations: Workers currently in the danger zone
        session_incidents: Total safety incidents recorded in the current session
        no_helmet_count: Workers missing helmets (stub, future)
        no_vest_count: Workers missing safety vests (stub, future)
        worker_count: Total workers detected

    Returns:
        (session_score, current_risk)
    """
    # Current status reflects real-time active violations
    if active_violations == 0:
        current_risk = "LOW"
    elif active_violations == 1:
        current_risk = "MODERATE"
    else:
        current_risk = "HIGH"

    # Session score retains recorded safety incidents over time
    score = SAFETY_BASE_SCORE - (session_incidents * SESSION_INCIDENT_PENALTY)
    if active_violations > 0:
        score -= PENALTY_DANGER_ZONE

    # Clamp to [0, 100]
    score = max(0, min(100, score))

    return score, current_risk


def count_high_severity_entries(events) -> int:
    """Number of distinct high-severity zone entries in a list of SafetyEvent objects or dicts."""
    total = 0
    for e in events:
        get = e.get if isinstance(e, dict) else (lambda k, d="": getattr(e, k, d))
        if str(get("event_type", "")).startswith("zone_entry_") and get("severity", "") == "HIGH":
            total += 1
    return total
