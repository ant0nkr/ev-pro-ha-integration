"""Tests for byd_ev_pro/plugins.py — which Vehicle features are installed.

The Vehicle reports, in every push, which features are installed on it
(`pluginsPresent`, an integer bitmask). Entities of a feature that is not
installed become unavailable with the reason "Not installed on Vehicle".
A Vehicle that does not send the key (older app versions) keeps today's
behaviour: every feature counts as installed.
"""
import importlib.util
from pathlib import Path

# Load the modules directly from their file paths. Importing through the
# package would execute the package __init__, which pulls in homeassistant —
# not available in a plain test environment. Neither module depends on it.
_PKG = Path(__file__).resolve().parents[1] / "custom_components" / "byd_ev_pro"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"byd_ev_pro_{name}", _PKG / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


plugins = _load("plugins")
const = _load("const")

ALL_FEATURES = 16383  # every bit 1..8192 set
HA_BIT = 2


def _payload(mask=None, **extra):
    body = {"sensors": {"battery_soc": 80}}
    if mask is not None:
        body["pluginsPresent"] = mask
    body.update(extra)
    return body


# --- bit registry ---------------------------------------------------------


def test_feature_bit_registry_matches_vehicle_protocol():
    assert plugins.FEATURE_BITS == {
        "turn_signals": 1,
        "home_assistant": 2,
        "telegram": 4,
        "cluster_widget": 8,
        "cluster_projection": 16,
        "abrp": 32,
        "localization": 64,
        "companion": 128,
        "tbox": 256,
        "camera": 512,
        "nav_protection": 1024,
        "voice": 2048,
        "parked_modes": 4096,
        "energy": 8192,
    }
    assert plugins.HOME_ASSISTANT_BIT == HA_BIT
    assert plugins.PLUGINS_PRESENT_KEY == "pluginsPresent"


def test_every_feature_has_a_user_facing_name():
    assert set(plugins.FEATURE_NAMES) == set(plugins.FEATURE_BITS)
    assert plugins.FEATURE_NAMES["tbox"] == "T-Box"
    assert plugins.NOT_INSTALLED_REASON == "Not installed on Vehicle"


# --- parsing the webhook key ----------------------------------------------


def test_parse_present_mask():
    assert plugins.parse_plugins_present(_payload(ALL_FEATURES)) == ALL_FEATURES
    assert plugins.parse_plugins_present(_payload(0)) == 0


def test_parse_absent_key_is_old_vehicle():
    assert plugins.parse_plugins_present(_payload()) is None
    assert plugins.parse_plugins_present({}) is None


def test_parse_invalid_value_fails_open():
    # A malformed value must never hide entities: treat it like an old Vehicle.
    for bad in (None, "16383", -1, True, 1.5, [2]):
        assert plugins.parse_plugins_present({"pluginsPresent": bad}) is None
    assert plugins.parse_plugins_present({"pluginsPresent": 2.0}) == 2


# --- presence rule ---------------------------------------------------------


def test_feature_present_when_bit_set():
    assert plugins.feature_present(ALL_FEATURES, HA_BIT)
    assert plugins.feature_present(HA_BIT, HA_BIT)


def test_feature_absent_when_bit_cleared():
    assert not plugins.feature_present(ALL_FEATURES & ~HA_BIT, HA_BIT)
    assert not plugins.feature_present(0, 4)


def test_old_vehicle_has_every_feature():
    for bit in plugins.FEATURE_BITS.values():
        assert plugins.feature_present(None, bit)


def test_unknown_higher_bits_are_ignored():
    assert plugins.not_installed_features(ALL_FEATURES | (1 << 20)) == []


def test_not_installed_features_lists_names_in_bit_order():
    mask = ALL_FEATURES & ~4 & ~512
    assert plugins.not_installed_features(mask) == ["telegram", "camera"]
    assert plugins.not_installed_features(None) == []
    assert plugins.not_installed_features(0) == list(plugins.FEATURE_BITS)


# --- entity-to-feature mapping ----------------------------------------------


def test_every_vehicle_entity_depends_on_the_home_assistant_feature_only():
    # The Home Assistant feature on the Vehicle is what sends every reading;
    # the readings themselves are core Vehicle data, owned by no other feature.
    keys = [d[0] for d in const.SENSOR_DEFINITIONS] + ["location"]
    for key in keys:
        assert plugins.entity_feature_bits(key) == HA_BIT, key


def test_installed_features_sensor_is_never_gated():
    # It carries the reason, so it must stay available.
    assert plugins.entity_feature_bits(plugins.INSTALLED_FEATURES_KEY) == 0
    assert plugins.entity_available(0, plugins.INSTALLED_FEATURES_KEY)


def test_entity_available_when_feature_installed():
    assert plugins.entity_available(ALL_FEATURES, "battery_soc")
    # Other features missing does not affect core readings.
    assert plugins.entity_available(HA_BIT, "battery_soc")
    assert plugins.entity_available(HA_BIT, "location")


def test_entity_unavailable_when_feature_not_installed():
    assert not plugins.entity_available(ALL_FEATURES & ~HA_BIT, "battery_soc")
    assert not plugins.entity_available(0, "location")


def test_entity_available_on_old_vehicle():
    assert plugins.entity_available(None, "battery_soc")
    assert plugins.entity_available(None, "location")


# --- applying a push to the stored state --------------------------------------


def test_apply_stores_mask_and_reports_change():
    data = {"plugins_present": None}
    assert plugins.apply_plugins_present(data, _payload(ALL_FEATURES)) is True
    assert data["plugins_present"] == ALL_FEATURES
    # Same mask again: nothing changed.
    assert plugins.apply_plugins_present(data, _payload(ALL_FEATURES)) is False


def test_apply_old_vehicle_push_keeps_every_feature():
    data = {"plugins_present": None}
    assert plugins.apply_plugins_present(data, _payload()) is False
    assert data["plugins_present"] is None
    assert plugins.entity_available(data["plugins_present"], "battery_soc")


def test_apply_old_vehicle_push_after_new_one_restores_every_feature():
    # A Vehicle moved back to an older app version stops sending the key.
    data = {"plugins_present": ALL_FEATURES & ~HA_BIT}
    assert plugins.apply_plugins_present(data, _payload()) is True
    assert data["plugins_present"] is None


def test_final_push_on_home_assistant_uninstall_marks_entities_not_installed():
    data = {"plugins_present": ALL_FEATURES}
    final_push = _payload(ALL_FEATURES & ~HA_BIT)
    assert plugins.apply_plugins_present(data, final_push) is True
    assert not plugins.entity_available(data["plugins_present"], "battery_soc")
    assert not plugins.entity_available(data["plugins_present"], "location")
    assert plugins.home_assistant_not_installed(data["plugins_present"])
    assert plugins.not_installed_features(data["plugins_present"]) == ["home_assistant"]


def test_reinstall_push_makes_entities_available_again():
    data = {"plugins_present": ALL_FEATURES & ~HA_BIT}
    assert plugins.apply_plugins_present(data, _payload(ALL_FEATURES)) is True
    assert plugins.entity_available(data["plugins_present"], "battery_soc")
    assert not plugins.home_assistant_not_installed(data["plugins_present"])


def test_car_off_silence_keeps_last_known_availability():
    # Car off = no pushes. Nothing is applied, so entities stay available and
    # keep their last values; only a received cleared bit means "not installed".
    data = {"plugins_present": ALL_FEATURES}
    assert plugins.entity_available(data["plugins_present"], "battery_soc")
    assert not plugins.home_assistant_not_installed(None)
    assert not plugins.home_assistant_not_installed(ALL_FEATURES)


# --- diagnostic sensor --------------------------------------------------------


def test_installed_features_summary_new_vehicle():
    count, attrs = plugins.installed_features_summary(ALL_FEATURES & ~4)
    assert count == 13
    assert attrs["reported_by_vehicle"] is True
    assert attrs["not_installed"] == ["Telegram"]
    assert attrs["features"]["telegram"] is False
    assert attrs["features"]["home_assistant"] is True


def test_installed_features_summary_old_vehicle():
    count, attrs = plugins.installed_features_summary(None)
    assert count == 14
    assert attrs["reported_by_vehicle"] is False
    assert attrs["not_installed"] == []
    assert all(attrs["features"].values())


def test_not_installed_notice_names_the_settings_path():
    import json

    texts = [
        json.loads((_PKG / name).read_text(encoding="utf-8"))["issues"][
            "home_assistant_not_installed"
        ]
        for name in ("strings.json", "translations/en.json")
    ]
    assert texts[0] == texts[1]
    assert "Settings → Plugins → Home Assistant" in texts[0]["description"]
