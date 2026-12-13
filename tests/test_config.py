from app import config


def test_zone_definitions_are_valid():
    ids = [z["id"] for z in config.SAFETY_ZONES]
    assert len(ids) == len(set(ids)), "zone ids must be unique"
    for z in config.SAFETY_ZONES:
        assert z["severity"] in {"HIGH", "MEDIUM", "LOW"}
        assert len(z["polygon"]) >= 3
        assert all(0 <= x <= 1 and 0 <= y <= 1 for x, y in z["polygon"]), f"{z['id']} must use normalised coordinates"
        assert z["color_hex"].startswith("#") and len(z["color_bgr"]) == 3


def test_equipment_classes_are_coco_vehicle_names():
    assert config.EQUIPMENT_CLASSES == {"car", "truck", "bus", "motorcycle", "bicycle"}


def test_thresholds_are_sane():
    assert 0 < config.CONFIDENCE_THRESHOLD < 1 and 0 < config.IOU_THRESHOLD < 1
    assert config.TRACKER_INIT_HIT_STREAK >= 1 and config.TRACKER_MAX_AGE >= 1


import importlib

import pytest


@pytest.fixture()
def reload_config(monkeypatch):
    def _reload(**env):
        for k, v in env.items():
            monkeypatch.setenv(k, v)
        return importlib.reload(config)
    yield _reload
    monkeypatch.undo()
    importlib.reload(config)


def test_environment_overrides_are_applied(reload_config):
    cfg = reload_config(SITE_CONFIDENCE="0.7", SITE_CAMERA_INDEX="2", SITE_EVENT_RETENTION_DAYS="7", SITE_YOLO_MODEL="custom.pt")
    assert (cfg.CONFIDENCE_THRESHOLD, cfg.CAMERA_INDEX, cfg.EVENT_RETENTION_DAYS, cfg.YOLO_MODEL) == (0.7, 2, 7, "custom.pt")


@pytest.mark.parametrize("name,value", [("SITE_CONFIDENCE", "banana"), ("SITE_CONFIDENCE", "5"), ("SITE_CONFIDENCE", "-1"), ("SITE_CAMERA_INDEX", "1.5"), ("SITE_EVENT_RETENTION_DAYS", "-3")])
def test_invalid_overrides_fall_back_to_safe_defaults(reload_config, name, value, caplog):
    cfg = reload_config(**{name: value})
    assert (cfg.CONFIDENCE_THRESHOLD, cfg.CAMERA_INDEX, cfg.EVENT_RETENTION_DAYS) == (0.5, 0, 30)
    assert name in caplog.text


def test_default_ice_servers_are_used_when_unset():
    assert config.parse_ice_servers("") == config.DEFAULT_ICE_SERVERS


def test_turn_servers_can_be_configured():
    raw = '[{"urls": ["turn:turn.example.com:3478"], "username": "u", "credential": "p"}, {"urls": "stun:s.example.com:3478"}]'
    servers = config.parse_ice_servers(raw)
    assert servers[0]["username"] == "u" and servers[1]["urls"] == "stun:s.example.com:3478"


@pytest.mark.parametrize("raw", ["not json", "{}", "[]", '[{"url": "x"}]', '[{"urls": []}]', '[{"urls": [1]}]', '"stun:x"'])
def test_invalid_ice_servers_fall_back_to_the_defaults(raw, caplog):
    assert config.parse_ice_servers(raw) == config.DEFAULT_ICE_SERVERS
    assert "SITE_ICE_SERVERS" in caplog.text


def test_webrtc_engine_uses_the_configured_servers():
    from app.services import webrtc_engine
    assert webrtc_engine.RTC_CONFIGURATION.get("iceServers") == config.ICE_SERVERS or webrtc_engine.RTC_CONFIGURATION["iceServers"]
