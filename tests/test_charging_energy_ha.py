"""End-to-end webhook tests for the grid side of an AC charge.

Runs only where the Home Assistant test harness is installed; skipped
otherwise (see test_plugin_awareness_ha.py).
"""
import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant.const import STATE_UNKNOWN  # noqa: E402

from test_plugin_awareness_ha import (  # noqa: E402,F401
    auto_enable_custom_integrations,
    setup,
)

KEYS = (
    "grid_power",
    "charging_loss",
    "charging_loss_pct",
    "charge_grid_kwh",
    "charge_battery_kwh",
)


async def test_charge_then_end_clears_live_values_and_keeps_energy(hass, setup):  # noqa: F811
    _entry, push, state, _issue = setup
    await push({"sensors": {
        "grid_power": 6.65, "charging_loss": 0.45, "charging_loss_pct": 6.8,
        "charge_grid_kwh": 12.35, "charge_battery_kwh": 11.5,
    }})
    assert [state(key).state for key in KEYS] == ["6.65", "0.45", "6.8", "12.35", "11.5"]
    grid = state("charge_grid_kwh").attributes
    assert grid["device_class"] == "energy"
    assert grid["state_class"] == "total_increasing"
    assert grid["unit_of_measurement"] == "kWh"

    # The charge ended; the car could not book its totals, so it leaves them out.
    await push({"sensors": {
        "grid_power": 0, "charging_loss": 0, "charging_loss_pct": None,
    }})
    assert [state(key).state for key in KEYS] == ["0", "0", STATE_UNKNOWN, "12.35", "11.5"]


async def test_older_vehicle_leaves_the_sensors_unknown(hass, setup):  # noqa: F811
    _entry, push, state, _issue = setup
    await push({"sensors": {"battery_soc": 80}})
    assert {state(key).state for key in KEYS} == {STATE_UNKNOWN}
