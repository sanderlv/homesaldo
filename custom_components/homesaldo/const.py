"""Constants for HomeSaldo."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "homesaldo"
NAME: Final = "HomeSaldo"

# Main entry: energy sources
CONF_SOLAR_SENSORS: Final = "solar_sensors"
CONF_GRID_SENSOR: Final = "grid_sensor"
CONF_GRID_IMPORT_POSITIVE: Final = "grid_import_positive"
CONF_CONTROL_SIGNAL: Final = "control_signal"

SIGNAL_SOLAR_POWER: Final = "solar_power"
SIGNAL_GRID_EXPORT: Final = "grid_export"
CONTROL_SIGNALS: Final = [SIGNAL_SOLAR_POWER, SIGNAL_GRID_EXPORT]

# Sub-entries: components
SUBENTRY_COMPONENT: Final = "component"

CONF_COMPONENT_TYPE: Final = "component_type"
TYPE_SWITCH_LOAD: Final = "switch_load"
COMPONENT_TYPES: Final = [TYPE_SWITCH_LOAD]

CONF_TARGET_ENTITY: Final = "target_entity"
CONF_WINDOW_START: Final = "window_start"
CONF_WINDOW_END: Final = "window_end"
CONF_MIN_ON_MINUTES: Final = "min_on_minutes"
CONF_MIN_OFF_MINUTES: Final = "min_off_minutes"
CONF_NOMINAL_POWER_KW: Final = "nominal_power_kw"
CONF_REVERT: Final = "revert"

REVERT_MIDNIGHT: Final = "midnight"
REVERT_NEVER: Final = "never"
REVERT_OPTIONS: Final = [REVERT_MIDNIGHT, REVERT_NEVER]

DEFAULT_WINDOW_START: Final = "08:00:00"
DEFAULT_WINDOW_END: Final = "20:00:00"
DEFAULT_MIN_ON_MINUTES: Final = 5
DEFAULT_MIN_OFF_MINUTES: Final = 5
DEFAULT_NOMINAL_POWER_KW: Final = 0.4

# Rule numbers (number entities) and their defaults
RULE_ON_ABOVE: Final = "on_above"
RULE_OFF_BELOW: Final = "off_below"
RULE_OFF_DELAY: Final = "off_delay"

DEFAULT_RULES: Final = {
    RULE_ON_ABOVE: 1.5,
    RULE_OFF_BELOW: 0.8,
    RULE_OFF_DELAY: 15.0,
}

# Modes (select entity)
MODE_AUTO: Final = "auto"
MODE_ON: Final = "on"
MODE_OFF: Final = "off"
SWITCH_LOAD_MODES: Final = [MODE_AUTO, MODE_ON, MODE_OFF]

# Timing
EVALUATE_INTERVAL: Final = timedelta(seconds=30)
WARMUP: Final = timedelta(minutes=2)
HISTORY_LENGTH: Final = 20

PLATFORMS: Final = ["number", "select", "sensor", "switch"]
