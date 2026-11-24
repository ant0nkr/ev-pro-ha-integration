"""End-to-end webhook tests for installed-feature awareness.

Runs only where the Home Assistant test harness is installed
(`pip install pytest-homeassistant-custom-component`); skipped otherwise, so
the standalone tests keep working in a plain environment.
"""
import sys
from pathlib import Path

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_ROOT))

from homeassistant.const import STATE_UNAVAILABLE  # noqa: E402
from homeassistant.helpers import entity_registry as er  # noqa: E402
from homeassistant.helpers import issue_registry as ir  # noqa: E402
from pytest_homeassistant_custom_component.common import MockConfigEntry  # noqa: E402

DOMAIN = "byd_ev_pro"
WEBHOOK_ID = "plugin-awareness-test"
ALL_FEATURES = 16383
HA_BIT = 2


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(hass, enable_custom_integrations):
    # The harness ships its own custom_components package; add this repo's
    # integrations to it so Home Assistant can find byd_ev_pro.
    import custom_components

    ours = str(_ROOT / "custom_components")
    if ours not in custom_components.__path__:
        custom_components.__path__.append(ours)
    yield


@pytest.fixture
async def setup(hass, hass_client_no_auth):
    entry = MockConfigEntry(
        domain=DOMAIN, title="Test car", data={"webhook_id": WEBHOOK_ID}
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    client = await hass_client_no_auth()

    async def push(body):
        resp = await client.post(f"/api/webhook/{WEBHOOK_ID}", json=body)
        assert resp.status == 200
        await hass.async_block_till_done()

    def state(key):
        registry = er.async_get(hass)
        platform = "device_tracker" if key == "location" else "sensor"
        entity_id = registry.async_get_entity_id(platform, DOMAIN, f"{entry.entry_id}_{key}")
        return hass.states.get(entity_id)

    def issue():
        return ir.async_get(hass).async_get_issue(
            DOMAIN, f"home_assistant_not_installed_{entry.entry_id}"
        )

    return entry, push, state, issue


def _push(mask=None):
    body = {
        "sensors": {"battery_soc": 80},
        "location": {"latitude": 50.45, "longitude": 30.52},
    }
    if mask is not None:
        body["pluginsPresent"] = mask
    return body


async def test_feature_installed_entities_available(hass, setup):
    _entry, push, state, issue = setup
    await push(_push(ALL_FEATURES))
    assert state("battery_soc").state == "80"
    assert state("location").state != STATE_UNAVAILABLE
    assert state("installed_features").state == "14"
    assert issue() is None


async def test_old_vehicle_without_key_unchanged(hass, setup):
    _entry, push, state, issue = setup
    await push(_push())
    assert state("battery_soc").state == "80"
    assert state("location").state != STATE_UNAVAILABLE
    installed = state("installed_features")
    assert installed.state == "14"
    assert installed.attributes["reported_by_vehicle"] is False
    assert issue() is None


async def test_other_feature_removed_keeps_vehicle_readings(hass, setup):
    _entry, push, state, issue = setup
    await push(_push(ALL_FEATURES & ~4))
    assert state("battery_soc").state == "80"
    installed = state("installed_features")
    assert installed.state == "13"
    assert installed.attributes["not_installed"] == ["Telegram"]
    assert issue() is None


async def test_final_push_on_uninstall_shows_not_installed(hass, setup):
    entry, push, state, issue = setup
    await push(_push(ALL_FEATURES))
    await push(_push(ALL_FEATURES & ~HA_BIT))
    assert state("battery_soc").state == STATE_UNAVAILABLE
    assert state("location").state == STATE_UNAVAILABLE
    installed = state("installed_features")
    assert installed.state == "13"
    assert installed.attributes["not_installed"] == ["Home Assistant"]
    assert issue() is not None
    # Remembered across a Home Assistant restart.
    assert entry.data["plugins_present"] == ALL_FEATURES & ~HA_BIT

    # Reinstalled: the next push brings everything back.
    await push(_push(ALL_FEATURES))
    assert state("battery_soc").state == "80"
    assert issue() is None


async def test_not_installed_survives_reload(hass, setup):
    entry, push, state, issue = setup
    await push(_push(ALL_FEATURES & ~HA_BIT))
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert state("battery_soc").state == STATE_UNAVAILABLE
    assert issue() is not None
