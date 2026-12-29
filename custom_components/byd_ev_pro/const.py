"""Constants for BYD EV Pro integration."""

DOMAIN = "byd_ev_pro"
MANUFACTURER = "BYD"

# Sensor definitions: (key, name, device_class, unit, state_class, icon, precision)
# device_class: https://developers.home-assistant.io/docs/core/entity/sensor/#available-device-classes
# state_class: "measurement" for instantaneous, "total_increasing" for monotonic counters
# precision: suggested_display_precision (None = HA default)
SENSOR_DEFINITIONS: list[tuple[str, str, str | None, str | None, str | None, str | None, int | None]] = [
    # Battery
    ("battery_soc", "Battery Level", "battery", "%", "measurement", None, 0),
    ("battery_health", "Battery Health", None, "%", "measurement", "mdi:battery-heart-variant", 1),
    ("battery_voltage", "HV Battery Voltage", "voltage", "V", "measurement", None, 1),
    ("battery_current", "HV Battery Current", "current", "A", "measurement", None, 1),
    ("battery_power", "Battery Power", "power", "kW", "measurement", None, 2),
    ("battery_remaining_kwh", "Battery Energy Remaining", "energy_storage", "kWh", "measurement", None, 1),
    ("aux_voltage", "12V Battery", "voltage", "V", "measurement", None, 1),
    ("cell_max_voltage", "Cell Max Voltage", "voltage", "V", "measurement", None, 3),
    ("cell_min_voltage", "Cell Min Voltage", "voltage", "V", "measurement", None, 3),
    # Temperature
    ("cabin_temp", "Cabin Temperature", "temperature", "\u00b0C", "measurement", None, 1),
    ("outside_temp", "Outside Temperature", "temperature", "\u00b0C", "measurement", None, 1),
    ("battery_max_temp", "Battery Max Temperature", "temperature", "\u00b0C", "measurement", None, 1),
    ("battery_min_temp", "Battery Min Temperature", "temperature", "\u00b0C", "measurement", None, 1),
    ("front_motor_temp", "Front Motor Temperature", "temperature", "\u00b0C", "measurement", None, 0),
    ("rear_motor_temp", "Rear Motor Temperature", "temperature", "\u00b0C", "measurement", None, 0),
    # Driving
    ("range", "EV Range", "distance", "km", "measurement", None, 0),
    ("odometer", "Odometer", "distance", "km", "total_increasing", None, 1),
    ("speed", "Speed", "speed", "km/h", "measurement", None, 0),
    ("vehicle_state", "Vehicle State", None, None, None, "mdi:car", None),
    # Charging
    ("charging_state", "Charging State", None, None, None, "mdi:ev-station", None),
    ("charging_gun", "Charging Gun", None, None, None, "mdi:ev-plug-type2", None),
    ("charging_power_dd", "Charging Power", "power", "kW", "measurement", None, 1),
    # Grid side of a measured AC charge. The live values clear when the charge
    # ends; the energy counters keep the last charge and restart with the next.
    ("grid_power", "Grid Power", "power", "kW", "measurement", "mdi:transmission-tower", 2),
    ("charging_loss", "Charging Loss", "power", "kW", "measurement", "mdi:heat-wave", 2),
    ("charging_loss_pct", "Charging Loss Percent", None, "%", "measurement", "mdi:heat-wave", 1),
    ("charge_grid_kwh", "Charge Energy From Grid", "energy", "kWh", "total_increasing", "mdi:transmission-tower-import", 2),
    ("charge_battery_kwh", "Charge Energy Into Battery", "energy", "kWh", "total_increasing", "mdi:battery-charging", 2),
    # Climate
    ("ac_power", "Climate", None, None, None, "mdi:air-conditioner", None),
    ("driver_temp_set", "Driver Temperature Setting", "temperature", "\u00b0C", "measurement", None, 1),
    ("fan_speed", "Fan Speed", None, None, None, "mdi:fan", None),
    # Access
    ("lock_lf", "Driver Door Lock", None, None, None, "mdi:car-door-lock", None),
    ("lock_rf", "Passenger Door Lock", None, None, None, "mdi:car-door-lock", None),
    ("lock_lr", "Rear Left Door Lock", None, None, None, "mdi:car-door-lock", None),
    ("lock_rr", "Rear Right Door Lock", None, None, None, "mdi:car-door-lock", None),
    ("door_lf", "Driver Door", None, None, None, "mdi:car-door", None),
    ("door_rf", "Passenger Door", None, None, None, "mdi:car-door", None),
    ("door_lr", "Rear Left Door", None, None, None, "mdi:car-door", None),
    ("door_rr", "Rear Right Door", None, None, None, "mdi:car-door", None),
    ("door_hood", "Hood", None, None, None, "mdi:car-door", None),
    ("trunk_open", "Trunk", None, None, None, "mdi:car-back", None),
    # Windows and roof
    ("window_lf_pos", "Driver Window", None, "%", "measurement", "mdi:car-door", 0),
    ("window_rf_pos", "Passenger Window", None, "%", "measurement", "mdi:car-door", 0),
    ("window_lr_pos", "Rear Left Window", None, "%", "measurement", "mdi:car-door", 0),
    ("window_rr_pos", "Rear Right Window", None, "%", "measurement", "mdi:car-door", 0),
    ("window_lf_status", "Driver Window Status", None, None, None, "mdi:window-open-variant", None),
    ("window_rf_status", "Passenger Window Status", None, None, None, "mdi:window-open-variant", None),
    ("window_lr_status", "Rear Left Window Status", None, None, None, "mdi:window-open-variant", None),
    ("window_rr_status", "Rear Right Window Status", None, None, None, "mdi:window-open-variant", None),
    ("sunroof_state", "Sunroof Status", None, None, None, "mdi:car-estate", None),
    ("sunroof_pos", "Sunroof Position", None, "%", "measurement", "mdi:car-estate", 0),
    ("sunshade_state", "Panorama Sunshade Status", None, None, None, "mdi:roller-shade", None),
    # TPMS
    ("tyre_pressure_lf", "Driver Tyre Pressure", "pressure", "bar", "measurement", None, 2),
    ("tyre_pressure_rf", "Passenger Tyre Pressure", "pressure", "bar", "measurement", None, 2),
    ("tyre_pressure_lr", "Rear Left Tyre Pressure", "pressure", "bar", "measurement", None, 2),
    ("tyre_pressure_rr", "Rear Right Tyre Pressure", "pressure", "bar", "measurement", None, 2),
    ("tyre_temp_lf", "Driver Tyre Temperature", "temperature", "\u00b0C", "measurement", None, 0),
    ("tyre_temp_rf", "Passenger Tyre Temperature", "temperature", "\u00b0C", "measurement", None, 0),
    ("tyre_temp_lr", "Rear Left Tyre Temperature", "temperature", "\u00b0C", "measurement", None, 0),
    ("tyre_temp_rr", "Rear Right Tyre Temperature", "temperature", "\u00b0C", "measurement", None, 0),
    ("tyre_state_lf", "Driver Tyre Status", None, None, None, "mdi:car-tire-alert", None),
    ("tyre_state_rf", "Passenger Tyre Status", None, None, None, "mdi:car-tire-alert", None),
    ("tyre_state_lr", "Rear Left Tyre Status", None, None, None, "mdi:car-tire-alert", None),
    ("tyre_state_rr", "Rear Right Tyre Status", None, None, None, "mdi:car-tire-alert", None),
    # Other
    ("steering_heat", "Steering Wheel Heat", None, None, None, "mdi:steering", None),
    ("driver_seat_heat", "Driver Seat Heat", None, None, None, "mdi:car-seat-heater", None),
    ("front_motor_rpm", "Front Motor Speed", None, "RPM", "measurement", "mdi:engine", 0),
]

# Human-readable state mappings
VEHICLE_STATE_MAP = {
    0: "OFF",
    1: "ON",
    2: "ON",
    3: "REMOTE ON",
    4: "SMART CHARGE",
    5: "PRESS STARTUP",
    6: "BT ON",
    7: "HIGH TEMP DISINFECT",
    8: "EXHIBITION MODE",
    9: "OUTDOOR EXHIBITION MODE",
}
CHARGING_STATE_MAP = {0: "Not Charging", 1: "Charging", 2: "Charge Complete"}
# gun_state=1 is a phantom value on BYD — only ≥2 means physically connected.
GUN_STATE_MAP = {0: "Disconnected", 1: "Disconnected", 2: "AC", 3: "DC"}
AC_POWER_MAP = {0: "Off", 1: "On"}
# BYD seat heat: 1=Off, 2=Level 1, 3=Level 2 (NOT 0-based).
SEAT_HEAT_MAP = {0: "Off", 1: "Off", 2: "Level 1", 3: "Level 2"}
# BYD steering wheel heat: 1=Off, 2=On (inverted).
STEERING_HEAT_MAP = {0: "Off", 1: "Off", 2: "On"}
LOCK_STATE_MAP = {0: "Unknown", 1: "Unlocked", 2: "Locked"}
OPEN_CLOSED_MAP = {0: "Closed", 1: "Open"}
TYRE_STATE_MAP = {0: "Normal", 1: "Low", 2: "High"}
# Sunroof / sunshade state mappings.
#
# `0` is reported by vehicles that do not have the optional sunroof package
# (e.g. base-trim Song Plus EV). The companion app treats state 0 as "not
# equipped" by hiding the tap zone entirely; here we surface that same
# semantic as a human-readable label. Vehicles that legitimately report
# 0 = closed will display the same label — this is intentional until we
# have telemetry that distinguishes the two cases. See spec
# byd-ev-pro-doc/specs/2026-05-05-companion-vehicle-screen-polish-design.md.
SUNROOF_STATE_MAP = {0: "Not Equipped", 1: "Open", 2: "Closing", 3: "Opening"}
SUNSHADE_STATE_MAP = {0: "Not Equipped", 1: "Open", 2: "Closing", 3: "Opening"}

# Cabin temperature reading source.
#
# The vehicle reports which device provided the cabin temperature reading:
# the car's own sensor or the external T-Box module. This is a label only —
# the integration never merges or re-derives readings, it just surfaces the
# source the vehicle already decided. Older vehicle software omits the source
# entirely; in that case the reading is untagged and the source is "none".
CABIN_TEMP_SOURCE_MAP = {0: "none", 1: "car", 2: "tbox"}

# Webhook key carrying the cabin-temperature source (sibling of "cabin_temp").
CABIN_TEMP_SOURCE_KEY = "cabin_temp_source"

# Remaining pack energy reading source.
#
# The car reports remaining energy either from the battery management system
# itself, or — when the vehicle's software does not report that figure — as an
# estimate from state of charge and the pack capacity the car is working with.
# This is a label only: the integration never re-derives the value, it surfaces
# the source the car already decided so an automation can require a measured
# reading. Older vehicle software omits the source, which resolves to "none".
REMAINING_KWH_SOURCE_MAP = {0: "none", 1: "bms", 2: "estimated"}

# Webhook key carrying the remaining-energy source (sibling of
# "battery_remaining_kwh").
REMAINING_KWH_SOURCE_KEY = "battery_remaining_kwh_source"


def resolve_cabin_temp_source(sensors: dict) -> str:
    """Return the cabin-temperature source label from a sensor mapping.

    Absent, null, or unrecognised values resolve to "none" so the cabin
    temperature sensor keeps working with older vehicle software that does
    not report a source.
    """
    raw = sensors.get(CABIN_TEMP_SOURCE_KEY)
    if raw is None:
        return "none"
    try:
        return CABIN_TEMP_SOURCE_MAP.get(int(raw), "none")
    except (TypeError, ValueError):
        return "none"


def resolve_remaining_kwh_source(sensors: dict) -> str:
    """Return the remaining-energy source label from a sensor mapping.

    Absent, null, or unrecognised values resolve to "none" so the remaining
    energy sensor keeps working with vehicle software that reports the reading
    without saying where it came from.
    """
    raw = sensors.get(REMAINING_KWH_SOURCE_KEY)
    if raw is None:
        return "none"
    try:
        return REMAINING_KWH_SOURCE_MAP.get(int(raw), "none")
    except (TypeError, ValueError):
        return "none"
