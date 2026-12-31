"""Constants for HomeSaldo."""

from __future__ import annotations

from datetime import timedelta
from typing import Any, Final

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
CONF_BATTERY_FIRST_SOC: Final = "battery_first_soc"
# Battery full today: Battery first steps aside when the sun still fills the battery today anyway.
CONF_BATTERY_FULL_TODAY: Final = "battery_full_today"
CONF_BATTERY_CAPACITY: Final = "battery_capacity_kwh"
# The most the home battery charges with; empty: learned from its power sensor.
CONF_BATTERY_MAX_KW: Final = "battery_max_kw"
CONF_BATTERY_FULL_MARGIN: Final = "battery_full_margin"
# On holiday while this entity is on (the key keeps its old name, so existing setups keep working).
CONF_PAUSE_ENTITY: Final = "pause_entity"
# Per appliance: keep going on holiday, and for air conditioners the holiday temperature.
CONF_HOLIDAY_KEEP: Final = "holiday_keep"
CONF_HOLIDAY_TEMP: Final = "holiday_temp"
# Heating on holiday, apart from cooling, so that changing over never carries 27 °C into heating.
CONF_HOLIDAY_HEAT_TEMP: Final = "holiday_heat_temp"
# Cooling on holiday: only so the empty house does not get too warm.
DEFAULT_HOLIDAY_COOL: Final = 27.0
# Automatic heating and cooling on holiday: only against a cold house.
DEFAULT_HOLIDAY_HEAT: Final = 16.0
CONF_NOTIFY_DEFAULT: Final = "notify_default"
# Room for the sun (internally "night remainder"): before sunrise, chosen appliances run on what is left in the battery.
CONF_NIGHT_ENABLED: Final = "night_remainder"
CONF_NIGHT_KEEP_SOC: Final = "night_keep_soc"
CONF_NIGHT_FORECAST: Final = "night_forecast_sensor"
CONF_NIGHT_REFILL_KWH: Final = "night_refill_kwh"
CONF_NIGHT_MINUTES: Final = "night_minutes"
CONF_USE_NIGHT: Final = "use_night_remainder"
# Solar buffer: with a lot of sun, air conditioners go a little further and then back.
CONF_BUFFER_DEGREES: Final = "buffer_degrees"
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
TYPE_EV_LOAD: Final = "ev_load"
TYPE_NOTIFY_LOAD: Final = "notify_load"
# The thermostat of a heat pump: a little warmer (or cooler) on the sun, then back.
TYPE_HEATPUMP_LOAD: Final = "heatpump_load"
COMPONENT_TYPES: Final = [TYPE_SWITCH_LOAD, TYPE_CLIMATE_LOAD, TYPE_HEATPUMP_LOAD, TYPE_EV_LOAD, TYPE_NOTIFY_LOAD]

CONF_TARGET_ENTITY: Final = "target_entity"
CONF_TARGET_ENTITIES: Final = "target_entities"
CONF_HVAC_MODE: Final = "hvac_mode"
CONF_OUTSIDE_SENSOR: Final = "outside_sensor"
HVAC_COOL: Final = "cool"
HVAC_HEAT: Final = "heat"
HVAC_AUTO: Final = "auto"  # heat or cool, by what the room needs
HVAC_OPTIONS: Final = [HVAC_COOL, HVAC_HEAT, HVAC_AUTO]
CONF_WINDOW_START: Final = "window_start"
CONF_WINDOW_END: Final = "window_end"
CONF_MIN_ON_MINUTES: Final = "min_on_minutes"
CONF_MIN_OFF_MINUTES: Final = "min_off_minutes"
CONF_NOMINAL_POWER_KW: Final = "nominal_power_kw"
CONF_POWER_SENSORS: Final = "power_sensors"
CONF_INITIAL_RULES: Final = "initial_rules"
CONF_REVERT: Final = "revert"

# EV charger: the charger does the fast solar following itself; HomeSaldo
# only chooses its mode (solar or full) and whether it may charge at all.
CONF_MODE_SELECT: Final = "mode_select"
CONF_SOLAR_OPTION: Final = "solar_option"
CONF_FULL_OPTION: Final = "full_option"
CONF_CHARGE_SWITCH: Final = "charge_switch"
CONF_LEVEL_SENSOR: Final = "level_sensor"
CONF_LEVEL_UNIT: Final = "level_unit"
CONF_LEVEL_MAX: Final = "level_max"
# Optional: the least the charger charges with on sun (kW). Empty: learned from its measured power.
CONF_SOLAR_MIN_KW: Final = "solar_min_kw"
CONF_PLUG_SENSOR: Final = "plug_sensor"
CONF_FORECAST_TODAY: Final = "forecast_today"
CONF_FORECAST_TOMORROW: Final = "forecast_tomorrow"
DEFAULT_SOLAR_OPTION: Final = "solar"
DEFAULT_FULL_OPTION: Final = "default"
DEFAULT_NIGHT_START: Final = "23:00:00"
DEFAULT_NIGHT_END: Final = "07:00:00"

# Notification: for appliances you start yourself, such as a washing machine or dryer.
CONF_NOTIFY_SERVICES: Final = "notify_services"
CONF_BUSY_SENSOR: Final = "busy_sensor"
CONF_RUN_HOURS: Final = "run_hours"
CONF_MORNING: Final = "morning"
CONF_MORNING_TIME: Final = "morning_time"
# Remote start: a washer (dryer, dishwasher) that HomeSaldo itself starts on the sun.
CONF_START_ENTITY: Final = "start_entity"
CONF_READY_SENSOR: Final = "ready_sensor"
CONF_LATEST_START: Final = "latest_start"
START_DOMAINS: Final = ["button", "input_button", "script", "switch"]
DEFAULT_MORNING_TIME: Final = "08:30:00"

REVERT_MIDNIGHT: Final = "midnight"
REVERT_NEVER: Final = "never"
REVERT_UNPLUG: Final = "unplug"
REVERT_OPTIONS: Final = [REVERT_MIDNIGHT, REVERT_NEVER, REVERT_UNPLUG]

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
# Air conditioner: only start when the room itself is warm (or cold) enough, as the unit measures it.
RULE_INSIDE_LIMIT: Final = "inside_limit"
RULE_SETPOINT: Final = "setpoint"
# Automatic: its own numbers for both sides, so nothing carries over from cooling to heating.
RULE_COOL_LIMIT: Final = "cool_limit"
RULE_COOL_SETPOINT: Final = "cool_setpoint"
RULE_HEAT_LIMIT: Final = "heat_limit"
RULE_HEAT_SETPOINT: Final = "heat_setpoint"
RULE_MIN_LEVEL: Final = "min_level"
RULE_SUNNY_LEVEL: Final = "sunny_night_level"
# Higher at night when the coming day probably has no sun for the car.
RULE_GREY_LEVEL: Final = "grey_night_level"
RULE_SOLAR_MAX: Final = "solar_max"
RULE_SUNNY_KWH: Final = "sunny_kwh"
RULE_STEADY: Final = "steady_minutes"
RULE_BUFFER_ABOVE: Final = "buffer_above"
RULE_BOOST: Final = "boost"
RULE_HP_MIN: Final = "hp_min_kw"
LEVEL_RULES: Final = (RULE_MIN_LEVEL, RULE_SUNNY_LEVEL, RULE_GREY_LEVEL, RULE_SOLAR_MAX)

DEFAULT_RULES: Final = {
    TYPE_SWITCH_LOAD: {
        RULE_ON_ABOVE: 1.5,
        RULE_OFF_BELOW: 0.8,
        RULE_OFF_DELAY: 15.0,
    },
    # Cooling: only when the room is above 24 °C (and, with an outside sensor, a warm day), to a comfortable 23 °C.
    TYPE_CLIMATE_LOAD: {
        RULE_ON_ABOVE: 3.0,
        RULE_OFF_BELOW: 1.5,
        RULE_OFF_DELAY: 15.0,
        RULE_INSIDE_LIMIT: 24.0,
        RULE_OUTSIDE_LIMIT: 23.0,
        RULE_SETPOINT: 23.0,
        RULE_BUFFER_ABOVE: 5.0,
    },
    TYPE_HEATPUMP_LOAD: {
        RULE_ON_ABOVE: 2.0,
        RULE_OFF_BELOW: 1.0,
        RULE_OFF_DELAY: 15.0,
        RULE_BOOST: 1.0,
        RULE_HP_MIN: 0.3,
    },
    # Levels as a share of the slider maximum; runtime turns them into % or km.
    TYPE_NOTIFY_LOAD: {
        RULE_ON_ABOVE: 2.5,
        RULE_STEADY: 10.0,
    },
    TYPE_EV_LOAD: {
        RULE_MIN_LEVEL: 0.5,
        RULE_SUNNY_LEVEL: 0.4,
        # Same as the minimum: it only does something once you raise it.
        RULE_GREY_LEVEL: 0.5,
        RULE_SOLAR_MAX: 0.9,
        RULE_SUNNY_KWH: 10.0,
    },
}

# Heating with an air conditioner: when the room is below 19 °C (and below 15 °C outside), to 20 °C.
CLIMATE_HEAT_RULES: Final = {
    RULE_INSIDE_LIMIT: 19.0,
    RULE_OUTSIDE_LIMIT: 15.0,
    RULE_SETPOINT: 20.0,
}

CLIMATE_AUTO_RULES: Final = {
    RULE_COOL_LIMIT: 24.0,
    RULE_COOL_SETPOINT: 23.0,
    RULE_HEAT_LIMIT: 19.0,
    RULE_HEAT_SETPOINT: 20.0,
}
# Used by one fixed direction only.
CLIMATE_FIXED_RULES: Final = (RULE_INSIDE_LIMIT, RULE_OUTSIDE_LIMIT, RULE_SETPOINT)

# Modes (select entity)
MODE_AUTO: Final = "auto"
MODE_ON: Final = "on"
MODE_OFF: Final = "off"
MODE_LEAVE: Final = "leave"
MODE_FULL: Final = "full"
MODE_SOLAR: Final = "solar"
ALL_MODES: Final = [MODE_AUTO, MODE_ON, MODE_OFF, MODE_LEAVE, MODE_FULL, MODE_SOLAR]
MODES_BY_TYPE: Final = {
    TYPE_SWITCH_LOAD: [MODE_AUTO, MODE_ON, MODE_OFF],
    TYPE_CLIMATE_LOAD: [MODE_AUTO, MODE_LEAVE],
    TYPE_HEATPUMP_LOAD: [MODE_AUTO, MODE_LEAVE],
    TYPE_EV_LOAD: [MODE_AUTO, MODE_FULL, MODE_SOLAR, MODE_OFF, MODE_LEAVE],
    TYPE_NOTIFY_LOAD: [MODE_AUTO, MODE_OFF],
}

# What HomeSaldo asks of a charger
EV_FULL: Final = "full"
EV_SOLAR: Final = "solar"
EV_STOP: Final = "stop"

# Learning what appliances really use, from the recorder history
PROFILE_DAYS: Final = 14
PROFILE_FIRST_RUN: Final = timedelta(minutes=3)
# How long a missing one of several solar sensors holds the decisions, before the rest counts alone.
SOLAR_GAP_HOLD: Final = timedelta(minutes=10)
# Entities that no longer exist: first looked for 5 minutes after a start, then every 10 minutes.
MISSING_CHECK_AFTER: Final = timedelta(minutes=5)
MISSING_CHECK_EVERY: Final = timedelta(minutes=10)
RUNNING_KW: Final = 0.05

# Who gets the sun first when no order was saved: the car, then switches, then climate.
TYPE_RANK: Final = {"ev_load": 0, "switch_load": 1, "climate_load": 2, "heatpump_load": 3, "notify_load": 4}

# Timing
EVALUATE_INTERVAL: Final = timedelta(seconds=30)
# How long one device may take to answer, before HomeSaldo goes on with the others (seconds).
DEVICE_TIMEOUT: Final = 20
# Today's kWh go to disk this often, so a power cut costs minutes and not the day.
ENERGY_SAVE_EVERY: Final = timedelta(minutes=10)
# Decisions that mean "off, waiting until the sun has enough": the dashboard names the first one as next.
WAITING_FOR_SUN: Final = ("off_too_little_sun", "rs_wait_sun", "rs_wait_sun_latest", "notify_not_yet")
# Prices, optional: only for the indication of what it saves, and for "cheap power counts as sun".
CONF_PRICE_SENSOR: Final = "price_sensor"
CONF_PRICE_BUY: Final = "price_buy"
CONF_PRICE_SELL: Final = "price_sell"
CONF_PRICE_SELL_SENSOR: Final = "price_sell_sensor"
CONF_CHEAP_BELOW: Final = "cheap_below"



def entry_sources(entry: Any) -> dict[str, Any]:
    """The energy sources and settings of HomeSaldo.

    Saved once under Settings, the options are complete and stand on their own. Mixed with what was filled in
    when HomeSaldo was added, a sensor you took out (a battery you sold, say) would come back every time.
    """
    if CONF_SOLAR_SENSORS in entry.options:
        return dict(entry.options)
    return {**entry.data, **entry.options}


# The runtime of an unloaded HomeSaldo, so a removal can still put back what it switched.
DATA_UNLOADED: Final = "homesaldo_unloaded"
WARMUP: Final = timedelta(minutes=2)
HISTORY_LENGTH: Final = 20

PLATFORMS: Final = ["number", "select", "sensor", "switch"]

# Sidebar panel
PANEL_URL_PATH: Final = "homesaldo"
PANEL_COMPONENT: Final = "homesaldo-panel"
PANEL_ICON: Final = "mdi:solar-power-variant"
STATIC_URL: Final = "/homesaldo_static"
