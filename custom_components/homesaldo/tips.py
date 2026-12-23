"""Attention points: what HomeSaldo notices about your setup, with a fix where it can.

Every tip has an id (so it can be hidden for good), a text in the user's
language and, where possible, an action the panel can do in one click.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .const import (
    CONF_BATTERY_CAPACITY,
    CONF_BATTERY_FIRST_SOC,
    CONF_BATTERY_FULL_TODAY,
    CONF_BATTERY_POWER,
    CONF_BATTERY_SOC,
    CONF_BUSY_SENSOR,
    CONF_FORECAST_TODAY,
    CONF_FORECAST_TOMORROW,
    CONF_GRID_SENSOR,
    CONF_LEVEL_SENSOR,
    CONF_NIGHT_ENABLED,
    CONF_NIGHT_FORECAST,
    CONF_NOTIFY_DEFAULT,
    CONF_NOTIFY_SERVICES,
    CONF_OUTSIDE_SENSOR,
    CONF_POWER_SENSORS,
    CONF_SOLAR_SENSORS,
    CONF_TARGET_ENTITIES,
    CONF_TARGET_ENTITY,
    TYPE_CLIMATE_LOAD,
    TYPE_HEATPUMP_LOAD,
    TYPE_EV_LOAD,
    TYPE_NOTIFY_LOAD,
    TYPE_SWITCH_LOAD,
)
from .engine import reading
from .forecast import day_forecast_sensors
from .texts import tip_text

if TYPE_CHECKING:
    from .runtime import HomeSaldoRuntime

POWER_UNITS = ("W", "kW")
# Domains of the entities HomeSaldo reads or switches (phones are services, not entities).
ENTITY_DOMAINS = ("sensor", "binary_sensor", "switch", "select", "climate", "button", "input_button",
                  "input_boolean", "number", "script", "light", "fan", "water_heater")
TEMPERATURE_UNITS = ("°C", "°F")
# How long before a sensor counts as stuck: the grid meter reports every few seconds, a home
# battery at least every few hours, and solar power changes all the time while the sun is up.
AWAY = timedelta(minutes=15)
STUCK_GRID = timedelta(minutes=30)
STUCK_BATTERY = timedelta(hours=6)
STUCK_SOLAR = timedelta(hours=1)
STUCK_SUN_ELEVATION = 15.0


def missing_entities(hass: HomeAssistant, settings: Mapping[str, Any]) -> list[str]:
    """Entities in the settings that Home Assistant does not know (any more): renamed or removed."""
    registry = er.async_get(hass)
    found: list[str] = []
    for value in settings.values():
        for item in value if isinstance(value, list) else [value]:
            if (isinstance(item, str) and "." in item and item.split(".", 1)[0] in ENTITY_DOMAINS
                    and hass.states.get(item) is None and registry.async_get(item) is None):
                found.append(item)
    return found


def collect_tips(hass: HomeAssistant, runtime: HomeSaldoRuntime, hidden: set[str]) -> list[dict[str, Any]]:
    """All attention points that are not hidden, the most useful first."""
    registry = er.async_get(hass)
    lang = runtime.lang
    sources = runtime.sources
    tips: list[dict[str, Any]] = []

    def unit(entity_id: str) -> str | None:
        state = hass.states.get(entity_id)
        return state.attributes.get("unit_of_measurement") if state else None

    def siblings(entity_id: str) -> list[str]:
        entry = registry.async_get(entity_id)
        if entry is None or not entry.device_id:
            return []
        return [e.entity_id for e in er.async_entries_for_device(registry, entry.device_id)]

    def add(tip_id: str, key: str, level: str, args: dict[str, Any], action: dict[str, Any] | None = None) -> None:
        if tip_id in hidden:
            return
        tips.append({"id": tip_id, "level": level, "text": tip_text(lang, key, **args), "action": action,
                     "action_label": tip_text(lang, f"action_{action['type']}") if action else None})

    if not runtime.components:
        add("discover", "discover_first", "info", {}, {"type": "discover"})

    for c in runtime.ordered():
        if gone := missing_entities(hass, c.config):
            add(f"missing:{c.subentry_id}:{gone[0]}", "entity_missing", "warn",
                {"name": c.name, "entity": ", ".join(gone[:3])}, {"type": "edit", "id": c.subentry_id})
    if gone := missing_entities(hass, sources):
        add(f"missing:sources:{gone[0]}", "entity_missing", "warn",
            {"name": tip_text(lang, "settings_name"), "entity": ", ".join(gone[:3])}, {"type": "settings"})

    def named(entity_id: str | None) -> str:
        """How people know it: its name in Home Assistant, not its entity id."""
        state = hass.states.get(entity_id) if entity_id else None
        return str(state.attributes.get("friendly_name") or entity_id) if state else (entity_id or "–")

    # A sensor that stopped reporting: HomeSaldo would decide on old numbers without anyone noticing.
    now = dt_util.utcnow()

    def since_text(moment: datetime) -> str:
        return dt_util.as_local(moment).strftime("%H:%M" if now - moment < timedelta(hours=20) else "%d-%m %H:%M")

    sun = hass.states.get("sun.sun")
    sun_up = sun is not None and float(sun.attributes.get("elevation") or 0) >= STUCK_SUN_ELEVATION
    watched = [(sources.get(CONF_GRID_SENSOR), STUCK_GRID, False), (sources.get(CONF_BATTERY_SOC), STUCK_BATTERY, False)]
    watched += [(sensor, STUCK_SOLAR, True) for sensor in sources.get(CONF_SOLAR_SENSORS) or []]
    for sensor, after, needs_sun in watched:
        state = hass.states.get(sensor) if sensor else None
        if state is None or (needs_sun and not sun_up):
            continue
        if reading(state.state) is None:
            if now - state.last_changed >= AWAY:
                add(f"away:{sensor}", "sensor_away", "warn",
                    {"sensor": named(sensor), "since": since_text(state.last_changed)}, {"type": "settings"})
            continue
        # The grid and the battery must keep reporting; the sun must keep changing while it shines.
        since = state.last_changed if needs_sun else getattr(state, "last_reported", state.last_updated)
        if now - since >= after:
            add(f"stuck:{sensor}", "sensor_stuck", "warn",
                {"sensor": named(sensor), "since": since_text(since)},
                {"type": "settings"})

    today_forecast = next(iter(day_forecast_sensors(hass)), None)
    tomorrow_forecast = next(iter(day_forecast_sensors(hass, tomorrow=True)), None)

    for c in runtime.ordered():
        config = c.config
        # A power meter on the same device as the appliance.
        # A heat pump without its own power measurement: HomeSaldo cannot see whether it runs by itself.
        if not c.power_sensors and c.ctype == TYPE_HEATPUMP_LOAD:
            add(f"hppower:{c.subentry_id}", "heatpump_no_power", "warn", {"name": c.name},
                {"type": "edit", "id": c.subentry_id})
        if not c.power_sensors and c.ctype in (TYPE_SWITCH_LOAD, TYPE_CLIMATE_LOAD, TYPE_NOTIFY_LOAD):
            targets = [config.get(CONF_TARGET_ENTITY)] if c.ctype == TYPE_SWITCH_LOAD else config.get(CONF_TARGET_ENTITIES, [])
            if c.ctype == TYPE_NOTIFY_LOAD:
                targets = [config.get(CONF_BUSY_SENSOR)]
            found = sorted({
                sibling for target in targets if target for sibling in siblings(target)
                if sibling.startswith("sensor.") and unit(sibling) in POWER_UNITS
            })
            if found:
                add(f"power:{c.subentry_id}", "power_available", "info",
                    {"name": c.name, "sensor": ", ".join(named(f) for f in found[:2])},
                    {"type": "patch_appliance", "id": c.subentry_id, "data": {CONF_POWER_SENSORS: found[:1] if c.ctype != TYPE_CLIMATE_LOAD else found}})
        # An outside temperature on the air conditioner itself.
        if c.ctype == TYPE_CLIMATE_LOAD and not config.get(CONF_OUTSIDE_SENSOR):
            outside = next(
                (s for t in config.get(CONF_TARGET_ENTITIES, []) for s in siblings(t)
                 if s.startswith("sensor.") and "outdoor_temperature" in s and unit(s) in TEMPERATURE_UNITS),
                None,
            )
            if outside:
                add(f"outside:{c.subentry_id}", "outside_available", "info", {"name": c.name, "sensor": named(outside)},
                    {"type": "patch_appliance", "id": c.subentry_id, "data": {CONF_OUTSIDE_SENSOR: outside}})
        if c.ctype == TYPE_EV_LOAD:
            sensor = config.get(CONF_LEVEL_SENSOR)
            state = hass.states.get(sensor) if sensor else None
            if c.ev_level is None:
                add(f"level:{c.subentry_id}", "ev_level_unknown", "warn",
                    {"name": c.name, "sensor": named(sensor), "state": state.state if state else "–"},
                    {"type": "edit", "id": c.subentry_id})
            if not config.get(CONF_FORECAST_TODAY) and not config.get(CONF_FORECAST_TOMORROW) and today_forecast:
                add(f"evforecast:{c.subentry_id}", "ev_forecast_available", "info", {"name": c.name},
                    {"type": "patch_appliance", "id": c.subentry_id,
                     "data": {CONF_FORECAST_TODAY: today_forecast, **({CONF_FORECAST_TOMORROW: tomorrow_forecast} if tomorrow_forecast else {})}})
        if c.ctype == TYPE_NOTIFY_LOAD:
            if not config.get(CONF_NOTIFY_SERVICES) and not sources.get(CONF_NOTIFY_DEFAULT):
                add(f"phones:{c.subentry_id}", "notify_no_phones", "warn", {"name": c.name}, {"type": "settings"})
            if not config.get(CONF_FORECAST_TODAY) and today_forecast:
                add(f"nforecast:{c.subentry_id}", "notify_forecast_available", "info", {"name": c.name},
                    {"type": "patch_appliance", "id": c.subentry_id, "data": {CONF_FORECAST_TODAY: today_forecast}})
        # Ready to go live: in simulation it would have used a good amount of own sun.
        doubted = any(row.get("feedback") == "down" for row in c.history if row.get("simulated"))
        if c.simulation and not doubted and c.ctype in (TYPE_SWITCH_LOAD, TYPE_CLIMATE_LOAD, TYPE_HEATPUMP_LOAD):
            # Over the days of its trial (at most the last 7), the same days its window counts.
            days = [day for day in [runtime.today, *runtime.days[:6]] if not c.sim_since or day.day >= c.sim_since]
            extra = sum(day.simulated.get(c.subentry_id, {}).get("sun", 0.0) for day in days)
            if extra >= 1.0:
                add(f"live:{c.subentry_id}", "ready_live" if len(days) > 1 else "ready_live_today", "info",
                    {"name": c.name, "kwh": round(extra, 1), "days": len(days)},
                    {"type": "go_live", "id": c.subentry_id})

    if not sources.get(CONF_BATTERY_SOC) and not sources.get(CONF_BATTERY_POWER):
        add("battery", "no_battery", "info", {}, {"type": "settings"})
    # Battery full today works by itself (on grey days the battery still goes first), but it needs the capacity.
    if (sources.get(CONF_BATTERY_SOC) and float(sources.get(CONF_BATTERY_FIRST_SOC) or 0) > 0
            and sources.get(CONF_BATTERY_FULL_TODAY, True) and float(sources.get(CONF_BATTERY_CAPACITY) or 0) <= 0):
        add("battcap", "battery_capacity", "info", {}, {"type": "settings"})
    if sources.get(CONF_NIGHT_ENABLED) and not sources.get(CONF_NIGHT_FORECAST):
        if today_forecast:
            add("nightforecast", "night_forecast_available", "warn", {"sensor": named(today_forecast)},
                {"type": "patch_sources", "data": {CONF_NIGHT_FORECAST: today_forecast}})
        else:
            add("nightforecast", "night_no_forecast", "warn", {}, {"type": "settings"})
    if sources.get(CONF_NIGHT_ENABLED) and not any(c.config.get("use_night_remainder") for c in runtime.components.values()):
        add("nightnone", "night_no_appliance", "info", {}, None)

    order = {"warn": 0, "info": 1}
    tips.sort(key=lambda tip: order.get(tip["level"], 2))
    return tips
