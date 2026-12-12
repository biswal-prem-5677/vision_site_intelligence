import pytest

from app.config import SESSION_INCIDENT_PENALTY
from app.schemas import SafetyEvent
from app.services.risk_engine import calculate_safety_score, count_high_severity_entries


@pytest.mark.parametrize("violations,risk", [(0, "LOW"), (1, "MODERATE"), (2, "HIGH"), (5, "HIGH")])
def test_current_risk_levels(violations, risk):
    assert calculate_safety_score(active_violations=violations)[1] == risk


def test_clean_site_scores_100():
    assert calculate_safety_score() == (100, "LOW")


def test_each_incident_and_an_active_violation_lower_the_score():
    score, _ = calculate_safety_score(active_violations=1, session_incidents=2)
    assert score == 100 - 2 * SESSION_INCIDENT_PENALTY - 20


@pytest.mark.parametrize("incidents", [0, 3, 50, 10_000])
@pytest.mark.parametrize("violations", [0, 1, 9])
def test_score_is_always_between_0_and_100(incidents, violations):
    score, _ = calculate_safety_score(active_violations=violations, session_incidents=incidents)
    assert 0 <= score <= 100


def ev(kind, sev="HIGH", zone="crane_swing"):
    return SafetyEvent(event_type=f"{kind}_{zone}", severity=sev, track_id=1, message="m", zone_id=zone)


def test_only_high_severity_entries_count_as_incidents():
    events = [ev("zone_entry"), ev("zone_entry", "MEDIUM", "equipment_operating"), ev("zone_sustained"), ev("zone_cleared", "LOW")]
    assert count_high_severity_entries(events) == 1


def test_repeated_sustained_alerts_do_not_tank_the_score():
    """Regression: every 'sustained' alert used to count as a new incident (35 s in a zone scored 0)."""
    events = [ev("zone_entry")] + [ev("zone_sustained") for _ in range(7)]
    score, _ = calculate_safety_score(active_violations=1, session_incidents=count_high_severity_entries(events))
    assert score == 100 - SESSION_INCIDENT_PENALTY - 20


def test_counts_plain_dict_events_too():
    assert count_high_severity_entries([{"event_type": "zone_entry_x", "severity": "HIGH"}, {"event_type": "x"}]) == 1
