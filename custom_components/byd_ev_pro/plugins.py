"""Which features are installed on the Vehicle.

From app version 3.0 on, features of the BYD EV Pro car app can be installed
and removed one by one. Every push from the Vehicle carries `pluginsPresent`:
an integer with one bit per feature, set when that feature is installed.

Rules:

- Key present: authoritative. A cleared bit means the feature is not installed
  on this Vehicle, and the entities of that feature become unavailable with the
  reason "Not installed on Vehicle".
- Key absent (older app versions) or malformed: every feature counts as
  installed, exactly as before.
- No push at all (car off, no network): nothing changes. Entities keep their
  last-known values; silence never means "not installed".

The Home Assistant feature itself sends these pushes. When it is removed from
the Vehicle, the car sends one final push with the Home Assistant bit cleared,
so every entity can show why updates stopped.

Entity-to-feature mapping: every reading this integration exposes (all sensors
and the location tracker) is core Vehicle data owned by no other feature, so
each depends on the Home Assistant feature only. Readings owned by another
feature would list its bit in ENTITY_FEATURE_BITS. The "Installed Features"
diagnostic sensor depends on nothing: it carries the reason.

This module has no Home Assistant imports so it can be tested standalone.
"""

from __future__ import annotations

from typing import Any

# Webhook JSON key (top level, sibling of "sensors").
PLUGINS_PRESENT_KEY = "pluginsPresent"

# Bit registry. Frozen: a bit is never reused for another feature.
FEATURE_BITS: dict[str, int] = {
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

FEATURE_NAMES: dict[str, str] = {
    "turn_signals": "Turn signals",
    "home_assistant": "Home Assistant",
    "telegram": "Telegram",
    "cluster_widget": "Cluster widget",
    "cluster_projection": "Cluster projection",
    "abrp": "ABRP",
    "localization": "Localization",
    "companion": "Companion app",
    "tbox": "T-Box",
    "camera": "Camera",
    "nav_protection": "Navigation protection",
    "voice": "Voice",
    "parked_modes": "Parked modes",
    "energy": "Energy",
}

HOME_ASSISTANT_BIT = FEATURE_BITS["home_assistant"]

NOT_INSTALLED_REASON = "Not installed on Vehicle"

# Key of the diagnostic sensor that lists the installed features.
INSTALLED_FEATURES_KEY = "installed_features"

# Entities that depend on something other than the Home Assistant feature.
# Every other entity key depends on HOME_ASSISTANT_BIT only (see module doc).
ENTITY_FEATURE_BITS: dict[str, int] = {
    INSTALLED_FEATURES_KEY: 0,
}


def parse_plugins_present(payload: dict[str, Any]) -> int | None:
    """Return the mask from a push, or None when absent or malformed.

    None means "older Vehicle": every feature counts as installed.
    """
    raw = payload.get(PLUGINS_PRESENT_KEY)
    if isinstance(raw, bool):
        return None
    if isinstance(raw, float) and raw.is_integer():
        raw = int(raw)
    if isinstance(raw, int) and raw >= 0:
        return raw
    return None


def feature_present(mask: int | None, bit: int) -> bool:
    """True when the feature is installed; always True for an older Vehicle."""
    if mask is None:
        return True
    return mask & bit == bit


def not_installed_features(mask: int | None) -> list[str]:
    """Feature ids that are not installed, in bit order. Unknown bits ignored."""
    return [
        feature
        for feature, bit in FEATURE_BITS.items()
        if not feature_present(mask, bit)
    ]


def home_assistant_not_installed(mask: int | None) -> bool:
    """True only after a push that reported the Home Assistant bit cleared."""
    return not feature_present(mask, HOME_ASSISTANT_BIT)


def entity_feature_bits(key: str) -> int:
    """Feature bits an entity needs installed to be available."""
    return ENTITY_FEATURE_BITS.get(key, HOME_ASSISTANT_BIT)


def entity_available(mask: int | None, key: str) -> bool:
    """Whether the entity's features are installed on the Vehicle."""
    return feature_present(mask, entity_feature_bits(key))


def apply_plugins_present(data: dict[str, Any], payload: dict[str, Any]) -> bool:
    """Store the mask from a received push. Returns True when it changed."""
    mask = parse_plugins_present(payload)
    if data.get("plugins_present") == mask:
        return False
    data["plugins_present"] = mask
    return True


def installed_features_summary(mask: int | None) -> tuple[int, dict[str, Any]]:
    """State and attributes of the "Installed Features" diagnostic sensor."""
    missing = not_installed_features(mask)
    features = {feature: feature not in missing for feature in FEATURE_BITS}
    return len(FEATURE_BITS) - len(missing), {
        "reported_by_vehicle": mask is not None,
        "not_installed": [FEATURE_NAMES[feature] for feature in missing],
        "features": features,
    }
