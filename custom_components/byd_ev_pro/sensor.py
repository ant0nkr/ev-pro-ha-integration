"""Sensor platform for BYD EV Pro integration."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DOMAIN,
    MANUFACTURER,
    SENSOR_DEFINITIONS,
    resolve_cabin_temp_source,
    resolve_remaining_kwh_source,
    VEHICLE_STATE_MAP,
    CHARGING_STATE_MAP,
    GUN_STATE_MAP,
    AC_POWER_MAP,
    SEAT_HEAT_MAP,
    STEERING_HEAT_MAP,
    LOCK_STATE_MAP,
    OPEN_CLOSED_MAP,
    TYRE_STATE_MAP,
    SUNROOF_STATE_MAP,
    SUNSHADE_STATE_MAP,
)
from .plugins import (
    INSTALLED_FEATURES_KEY,
    entity_available,
    installed_features_summary,
)

_LOGGER = logging.getLogger(__name__)

# Sensors that should use human-readable text instead of raw values.
_STATE_MAP_SENSORS: dict[str, dict[int, str]] = {
    "vehicle_state": VEHICLE_STATE_MAP,
    "charging_state": CHARGING_STATE_MAP,
    "charging_gun": GUN_STATE_MAP,
    "ac_power": AC_POWER_MAP,
    "driver_seat_heat": SEAT_HEAT_MAP,
    "steering_heat": STEERING_HEAT_MAP,
    "lock_lf": LOCK_STATE_MAP,
    "lock_rf": LOCK_STATE_MAP,
    "lock_lr": LOCK_STATE_MAP,
    "lock_rr": LOCK_STATE_MAP,
    "door_lf": OPEN_CLOSED_MAP,
    "door_rf": OPEN_CLOSED_MAP,
    "door_lr": OPEN_CLOSED_MAP,
    "door_rr": OPEN_CLOSED_MAP,
    "door_hood": OPEN_CLOSED_MAP,
    "trunk_open": OPEN_CLOSED_MAP,
    "tyre_state_lf": TYRE_STATE_MAP,
    "tyre_state_rf": TYRE_STATE_MAP,
    "tyre_state_lr": TYRE_STATE_MAP,
    "tyre_state_rr": TYRE_STATE_MAP,
    "sunroof_state": SUNROOF_STATE_MAP,
    "sunshade_state": SUNSHADE_STATE_MAP,
}

# Map string names to HA enums.
_DEVICE_CLASS_MAP: dict[str, SensorDeviceClass] = {
    "battery": SensorDeviceClass.BATTERY,
    "voltage": SensorDeviceClass.VOLTAGE,
    "current": SensorDeviceClass.CURRENT,
    "power": SensorDeviceClass.POWER,
    "temperature": SensorDeviceClass.TEMPERATURE,
    "distance": SensorDeviceClass.DISTANCE,
    "speed": SensorDeviceClass.SPEED,
    "pressure": SensorDeviceClass.PRESSURE,
    "energy": SensorDeviceClass.ENERGY,
    # Stored energy, not energy consumed — this is the charge left in the pack,
    # which goes up and down, so it pairs with the measurement state class.
    "energy_storage": SensorDeviceClass.ENERGY_STORAGE,
}

_STATE_CLASS_MAP: dict[str, SensorStateClass] = {
    "measurement": SensorStateClass.MEASUREMENT,
    "total_increasing": SensorStateClass.TOTAL_INCREASING,
}


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up BYD EV Pro sensor entities."""
    entities: list[SensorEntity] = [
        BydEvProSensor(hass, entry, key, name, device_class, unit, state_class, icon, precision)
        for key, name, device_class, unit, state_class, icon, precision in SENSOR_DEFINITIONS
    ]
    entities.append(BydEvProInstalledFeaturesSensor(hass, entry))
    async_add_entities(entities)


class BydEvProSensor(SensorEntity):
    """A sensor entity updated via webhook data."""

    _attr_has_entity_name = True

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        key: str,
        name: str,
        device_class: str | None,
        unit: str | None,
        state_class: str | None,
        icon: str | None,
        precision: int | None = None,
    ) -> None:
        self._hass = hass
        self._entry = entry
        self._key = key
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_icon = icon

        if device_class and device_class in _DEVICE_CLASS_MAP:
            self._attr_device_class = _DEVICE_CLASS_MAP[device_class]
        if unit:
            self._attr_native_unit_of_measurement = unit
        if state_class and state_class in _STATE_CLASS_MAP:
            self._attr_state_class = _STATE_CLASS_MAP[state_class]
        if precision is not None:
            self._attr_suggested_display_precision = precision

    @property
    def device_info(self) -> DeviceInfo:
        """Link this entity to the BYD EV Pro device."""
        info = self._hass.data[DOMAIN][self._entry.entry_id].get("device_info", {})
        return DeviceInfo(
            identifiers={(DOMAIN, self._entry.entry_id)},
            name=self._entry.title,
            manufacturer=MANUFACTURER,
            model=info.get("model", "BYD EV"),
            sw_version=info.get("app_version"),
            hw_version=info.get("firmware"),
        )

    @property
    def available(self) -> bool:
        """Unavailable only when the Vehicle reported the feature removed.

        A car that is off simply stops pushing: the entity stays available
        with its last-known value.
        """
        mask = self._hass.data[DOMAIN][self._entry.entry_id].get("plugins_present")
        return entity_available(mask, self._key)

    @property
    def native_value(self) -> Any:
        """Return the current sensor value."""
        sensors = self._hass.data[DOMAIN][self._entry.entry_id].get("sensors", {})
        if self._key.startswith("window_") and self._key.endswith("_status"):
            pos_key = self._key.replace("_status", "_pos")
            pos_raw = sensors.get(pos_key)
            if pos_raw is None:
                return None
            try:
                return "Open" if float(pos_raw) > 0 else "Closed"
            except (TypeError, ValueError):
                return str(pos_raw)

        raw = sensors.get(self._key)
        if raw is None:
            return None

        # Map numeric states to human-readable text.
        state_map = _STATE_MAP_SENSORS.get(self._key)
        if state_map is not None:
            try:
                int_val = int(raw)
            except (TypeError, ValueError):
                int_val = None
            if int_val is not None and int_val in state_map:
                return state_map[int_val]
            return str(raw)

        return raw

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Expose provenance for sensors that report a reading source.

        The cabin temperature sensor surfaces which device provided the
        reading (the car's own sensor or the external T-Box module) as a
        label-only attribute. The remaining energy sensor does the same for
        whether the car measured the figure or estimated it. The reading value
        itself is never altered; older vehicle software that omits the source
        resolves to "none".
        """
        if self._key == "cabin_temp":
            sensors = self._hass.data[DOMAIN][self._entry.entry_id].get("sensors", {})
            return {"cabin_temp_source": resolve_cabin_temp_source(sensors)}
        if self._key == "battery_remaining_kwh":
            sensors = self._hass.data[DOMAIN][self._entry.entry_id].get("sensors", {})
            return {
                "battery_remaining_kwh_source": resolve_remaining_kwh_source(sensors)
            }
        return None

    async def async_added_to_hass(self) -> None:
        """Register update dispatcher."""
        self.async_on_remove(
            async_dispatcher_connect(
                self._hass,
                f"{DOMAIN}_{self._entry.entry_id}_update",
                self._handle_update,
            )
        )

    @callback
    def _handle_update(self) -> None:
        """Handle updated data from webhook."""
        self.async_write_ha_state()


class BydEvProInstalledFeaturesSensor(SensorEntity):
    """Diagnostic sensor: how many app features are installed on the Vehicle.

    Always available, so it can explain why other entities are unavailable
    ("not_installed" attribute). An older Vehicle that does not report its
    features counts every feature as installed.
    """

    _attr_has_entity_name = True
    _attr_name = "Installed Features"
    _attr_icon = "mdi:puzzle"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self._hass = hass
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_{INSTALLED_FEATURES_KEY}"

    @property
    def device_info(self) -> DeviceInfo:
        """Link this entity to the BYD EV Pro device."""
        return DeviceInfo(identifiers={(DOMAIN, self._entry.entry_id)})

    def _mask(self) -> int | None:
        return self._hass.data[DOMAIN][self._entry.entry_id].get("plugins_present")

    @property
    def native_value(self) -> int:
        return installed_features_summary(self._mask())[0]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return installed_features_summary(self._mask())[1]

    async def async_added_to_hass(self) -> None:
        """Register update dispatcher."""
        self.async_on_remove(
            async_dispatcher_connect(
                self._hass,
                f"{DOMAIN}_{self._entry.entry_id}_update",
                self._handle_update,
            )
        )

    @callback
    def _handle_update(self) -> None:
        """Handle updated data from webhook."""
        self.async_write_ha_state()
