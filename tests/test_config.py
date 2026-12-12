from app import config


def test_zone_definitions_are_valid():
    ids = [z["id"] for z in config.SAFETY_ZONES]
    assert len(ids) == len(set(ids)), "zone ids must be unique"
    for z in config.SAFETY_ZONES:
        assert z["severity"] in {"HIGH", "MEDIUM", "LOW"}
        assert len(z["polygon"]) >= 3
        assert all(0 <= x <= 1 and 0 <= y <= 1 for x, y in z["polygon"]), f"{z['id']} must use normalised coordinates"
        assert z["color_hex"].startswith("#") and len(z["color_bgr"]) == 3


def test_equipment_class_names_and_ids_agree():
    assert len(config.EQUIPMENT_CLASSES) == len(config.EQUIPMENT_CLASS_IDS)


def test_thresholds_are_sane():
    assert 0 < config.CONFIDENCE_THRESHOLD < 1 and 0 < config.IOU_THRESHOLD < 1
    assert config.RISK_LOW_MIN > config.RISK_MODERATE_MIN
    assert config.TRACKER_INIT_HIT_STREAK >= 1 and config.TRACKER_MAX_AGE >= 1
