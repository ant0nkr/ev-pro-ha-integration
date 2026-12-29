"""Tests for byd_ev_pro/const.py."""
import importlib.util
from pathlib import Path

# Load const.py directly from its file path. Importing it through the package
# (`custom_components.byd_ev_pro.const`) would execute the package __init__,
# which pulls in homeassistant — not available in a plain test environment.
# const.py has no homeassistant dependency, so loading it standalone is enough.
_CONST_PATH = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "byd_ev_pro"
    / "const.py"
)
_spec = importlib.util.spec_from_file_location("byd_ev_pro_const", _CONST_PATH)
const = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(const)

CABIN_TEMP_SOURCE_MAP = const.CABIN_TEMP_SOURCE_MAP
SUNROOF_STATE_MAP = const.SUNROOF_STATE_MAP
SUNSHADE_STATE_MAP = const.SUNSHADE_STATE_MAP
resolve_cabin_temp_source = const.resolve_cabin_temp_source
REMAINING_KWH_SOURCE_MAP = const.REMAINING_KWH_SOURCE_MAP
resolve_remaining_kwh_source = const.resolve_remaining_kwh_source
SENSOR_DEFINITIONS = const.SENSOR_DEFINITIONS


def test_sunroof_state_map_zero_means_not_equipped():
    assert SUNROOF_STATE_MAP[0] == "Not Equipped"
    assert SUNROOF_STATE_MAP[1] == "Open"


def test_sunshade_state_map_zero_means_not_equipped():
    assert SUNSHADE_STATE_MAP[0] == "Not Equipped"
    assert SUNSHADE_STATE_MAP[1] == "Open"


def test_cabin_temp_source_map_values():
    assert CABIN_TEMP_SOURCE_MAP[0] == "none"
    assert CABIN_TEMP_SOURCE_MAP[1] == "car"
    assert CABIN_TEMP_SOURCE_MAP[2] == "tbox"


def test_resolve_cabin_temp_source_present():
    assert resolve_cabin_temp_source({"cabin_temp_source": 1}) == "car"
    assert resolve_cabin_temp_source({"cabin_temp_source": 2}) == "tbox"
    assert resolve_cabin_temp_source({"cabin_temp_source": 0}) == "none"


def test_resolve_cabin_temp_source_absent_is_none():
    # Legacy payloads omit the source field entirely -> untagged -> "none".
    assert resolve_cabin_temp_source({}) == "none"
    assert resolve_cabin_temp_source({"cabin_temp_source": None}) == "none"


def test_resolve_cabin_temp_source_unknown_value_is_none():
    assert resolve_cabin_temp_source({"cabin_temp_source": 9}) == "none"
    assert resolve_cabin_temp_source({"cabin_temp_source": "bad"}) == "none"


def test_remaining_kwh_sensor_is_stored_energy():
    # Charge left in the pack goes up and down, so it is energy_storage in kWh
    # with a measurement state class - not a total_increasing energy counter.
    defs = {d[0]: d for d in SENSOR_DEFINITIONS}
    key, name, device_class, unit, state_class, _icon, precision = defs[
        "battery_remaining_kwh"
    ]
    assert name == "Battery Energy Remaining"
    assert device_class == "energy_storage"
    assert unit == "kWh"
    assert state_class == "measurement"
    assert precision == 1


def test_remaining_kwh_source_map_values():
    assert REMAINING_KWH_SOURCE_MAP[0] == "none"
    assert REMAINING_KWH_SOURCE_MAP[1] == "bms"
    assert REMAINING_KWH_SOURCE_MAP[2] == "estimated"


def test_resolve_remaining_kwh_source_present():
    assert resolve_remaining_kwh_source({"battery_remaining_kwh_source": 1}) == "bms"
    assert (
        resolve_remaining_kwh_source({"battery_remaining_kwh_source": 2}) == "estimated"
    )


def test_resolve_remaining_kwh_source_absent_is_none():
    # A car that reports the reading without saying where it came from.
    assert resolve_remaining_kwh_source({}) == "none"
    assert resolve_remaining_kwh_source({"battery_remaining_kwh_source": None}) == "none"


def test_resolve_remaining_kwh_source_unknown_value_is_none():
    assert resolve_remaining_kwh_source({"battery_remaining_kwh_source": 9}) == "none"
    assert resolve_remaining_kwh_source({"battery_remaining_kwh_source": "bad"}) == "none"


def test_grid_charging_sensors():
    defs = {d[0]: d[1:] for d in SENSOR_DEFINITIONS}
    assert defs["grid_power"] == (
        "Grid Power", "power", "kW", "measurement", "mdi:transmission-tower", 2
    )
    assert defs["charging_loss"] == (
        "Charging Loss", "power", "kW", "measurement", "mdi:heat-wave", 2
    )
    assert defs["charging_loss_pct"] == (
        "Charging Loss Percent", None, "%", "measurement", "mdi:heat-wave", 1
    )
    # Energy counters that restart with each charge, so the Energy dashboard
    # can add up the charges.
    assert defs["charge_grid_kwh"] == (
        "Charge Energy From Grid", "energy", "kWh", "total_increasing",
        "mdi:transmission-tower-import", 2,
    )
    assert defs["charge_battery_kwh"] == (
        "Charge Energy Into Battery", "energy", "kWh", "total_increasing",
        "mdi:battery-charging", 2,
    )
