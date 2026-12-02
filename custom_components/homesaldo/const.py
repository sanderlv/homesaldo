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
CONF_BATTERY_SOC: Final = "battery_soc_sensor"
CONF_BATTERY_POWER: Final = "battery_power_sensor"
CONF_BATTERY_CHARGE_POSITIVE: Final = "battery_charge_positive"
CONF_LANGUAGE: Final = "language"
LANGUAGE_AUTO: Final = "auto"
LANGUAGES: Final = [LANGUAGE_AUTO, "en", "nl"]

SIGNAL_SOLAR_POWER: Final = "solar_power"
SIGNAL_GRID_EXPORT: Final = "grid_export"
CONTROL_SIGNALS: Final = [SIGNAL_SOLAR_POWER, SIGNAL_GRID_EXPORT]

# Sub-entries: components
SUBENTRY_COMPONENT: Final = "component"

CONF_COMPONENT_TYPE: Final = "component_type"
TYPE_SWITCH_LOAD: Final = "switch_load"
TYPE_CLIMATE_LOAD: Final = "climate_load"
COMPONENT_TYPES: Final = [TYPE_SWITCH_LOAD, TYPE_CLIMATE_LOAD]

CONF_TARGET_ENTITY: Final = "target_entity"
CONF_TARGET_ENTITIES: Final = "target_entities"
CONF_HVAC_MODE: Final = "hvac_mode"
CONF_OUTSIDE_SENSOR: Final = "outside_sensor"
HVAC_COOL: Final = "cool"
HVAC_HEAT: Final = "heat"
HVAC_OPTIONS: Final = [HVAC_COOL, HVAC_HEAT]
CONF_WINDOW_START: Final = "window_start"
CONF_WINDOW_END: Final = "window_end"
CONF_MIN_ON_MINUTES: Final = "min_on_minutes"
CONF_MIN_OFF_MINUTES: Final = "min_off_minutes"
CONF_NOMINAL_POWER_KW: Final = "nominal_power_kw"
CONF_POWER_SENSORS: Final = "power_sensors"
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
RULE_OUTSIDE_LIMIT: Final = "outside_limit"
RULE_SETPOINT: Final = "setpoint"

DEFAULT_RULES: Final = {
    TYPE_SWITCH_LOAD: {
        RULE_ON_ABOVE: 1.5,
        RULE_OFF_BELOW: 0.8,
        RULE_OFF_DELAY: 15.0,
    },
    TYPE_CLIMATE_LOAD: {
        RULE_ON_ABOVE: 3.0,
        RULE_OFF_BELOW: 1.5,
        RULE_OFF_DELAY: 15.0,
        RULE_OUTSIDE_LIMIT: 20.0,
        RULE_SETPOINT: 21.0,
    },
}

# Modes (select entity)
MODE_AUTO: Final = "auto"
MODE_ON: Final = "on"
MODE_OFF: Final = "off"
MODE_LEAVE: Final = "leave"
ALL_MODES: Final = [MODE_AUTO, MODE_ON, MODE_OFF, MODE_LEAVE]
MODES_BY_TYPE: Final = {
    TYPE_SWITCH_LOAD: [MODE_AUTO, MODE_ON, MODE_OFF],
    TYPE_CLIMATE_LOAD: [MODE_AUTO, MODE_LEAVE],
}

# Learning what appliances really use, from the recorder history
PROFILE_DAYS: Final = 14
PROFILE_FIRST_RUN: Final = timedelta(minutes=3)
RUNNING_KW: Final = 0.05

# Timing
EVALUATE_INTERVAL: Final = timedelta(seconds=30)
WARMUP: Final = timedelta(minutes=2)
HISTORY_LENGTH: Final = 20

PLATFORMS: Final = ["number", "select", "sensor", "switch"]

# Sidebar panel
PANEL_URL_PATH: Final = "homesaldo"
PANEL_COMPONENT: Final = "homesaldo-panel"
PANEL_ICON: Final = "mdi:solar-power-variant"
STATIC_URL: Final = "/homesaldo_static"
