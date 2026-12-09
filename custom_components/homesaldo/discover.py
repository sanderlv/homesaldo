"""Discover: find appliances in Home Assistant that could run on solar power.

HomeSaldo looks for air conditioners, EV chargers and switches that have a
power meter on the same device, reads their history and suggests the ones
that use the most energy. Nothing is added by itself: the user picks.
"""

from __future__ import annotations

from collections import defaultdict
import re
from datetime import timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.const import UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CONF_BUSY_SENSOR,
    CONF_READY_SENSOR,
    CONF_START_ENTITY,
    TYPE_NOTIFY_LOAD,
    CONF_CHARGE_SWITCH,
    CONF_FORECAST_TODAY,
    CONF_FORECAST_TOMORROW,
    CONF_FULL_OPTION,
    CONF_LEVEL_MAX,
    CONF_LEVEL_SENSOR,
    CONF_LEVEL_UNIT,
    CONF_MODE_SELECT,
    CONF_PLUG_SENSOR,
    CONF_POWER_SENSORS,
    CONF_SOLAR_OPTION,
    CONF_TARGET_ENTITIES,
    CONF_TARGET_ENTITY,
    DOMAIN,
    PROFILE_DAYS,
    RUNNING_KW,
    TYPE_CLIMATE_LOAD,
    TYPE_EV_LOAD,
    TYPE_SWITCH_LOAD,
)
from .engine import PowerProfile, combine_series, learn_profile

if TYPE_CHECKING:
    from .runtime import HomeSaldoRuntime

POWER_UNITS = {UnitOfPower.WATT, UnitOfPower.KILO_WATT}
# A switch is only worth suggesting when it really uses something and is not always on.
MIN_HIGH_KW = 0.15
MAX_ON_SHARE = 0.9
# Never suggest these as something to switch: they must keep running, or use almost nothing.
NEVER_WORDS = (
    "pump", "pomp", "hydrofoor", "koelkast", "fridge", "vriezer", "freezer", "server", "proxmox", "nas",
    "router", "modem", "aquarium", "alarm", "camera", "network", "netwerk", "ups",
)
# Appliances with a programme must never lose power halfway: suggest a notification instead.
PROGRAMME_WORDS = (
    "dryer", "droger", "washer", "washing", "wasmachine", "dishwasher", "vaatwasser",
    "trockner", "waschmaschine", "spulmaschine", "spülmaschine", "oven",
)


def _store(hass: HomeAssistant) -> Store[dict[str, Any]]:
    from .runtime import shared_store

    return shared_store(hass, "discover")


async def async_ignored(hass: HomeAssistant) -> list[str]:
    """Suggestions the user never wants to see again."""
    data = await _store(hass).async_load() or {}
    return list(data.get("ignore", []))


async def async_set_ignored(hass: HomeAssistant, keys: list[str]) -> None:
    await _store(hass).async_save({"ignore": sorted(set(keys))})


def _matches(label: str, words: tuple[str, ...]) -> bool:
    """Does a name contain one of the words? Long words also inside compounds
    (Dutch: vuilwaterpomp), short ones (nas, ups) only as a whole word."""
    tokens = set(re.split(r"[^a-z0-9äöüé]+", label))
    return any((word in label) if len(word) > 3 else (word in tokens) for word in words)


def _used_entities(runtime: HomeSaldoRuntime) -> set[str]:
    used: set[str] = set()
    for component in runtime.components.values():
        config = component.config
        used.update(component.target_entities)
        used.update(component.power_sensors)
        for key in (CONF_TARGET_ENTITY, CONF_MODE_SELECT, CONF_CHARGE_SWITCH, CONF_LEVEL_SENSOR, CONF_START_ENTITY, CONF_READY_SENSOR):
            if config.get(key):
                used.add(config[key])
    return used


def _same_profile(first: PowerProfile | None, second: PowerProfile | None) -> bool:
    """Two units on one outdoor unit report the same power all the time."""
    if first is None or second is None:
        return False
    pairs = (
        (first.typical_kw, second.typical_kw),
        (first.high_kw, second.high_kw),
        (first.on_share, second.on_share),
        (first.kwh_per_day, second.kwh_per_day),
    )
    return all(abs(a - b) <= max(0.02, 0.03 * max(abs(a), abs(b))) for a, b in pairs)


async def async_discover(hass: HomeAssistant, runtime: HomeSaldoRuntime) -> dict[str, Any]:
    """Return suggestions, the best first."""
    registry = er.async_get(hass)
    devices = dr.async_get(hass)
    by_device: dict[str, list[er.RegistryEntry]] = defaultdict(list)
    for reg_entry in registry.entities.values():
        if reg_entry.device_id and not reg_entry.disabled_by:
            by_device[reg_entry.device_id].append(reg_entry)

    def unit(entity_id: str) -> str | None:
        state = hass.states.get(entity_id)
        return state.attributes.get("unit_of_measurement") if state else None

    def name(entity_id: str) -> str:
        state = hass.states.get(entity_id)
        return str(state.attributes.get("friendly_name") or entity_id) if state else entity_id

    def device_name(entry: er.RegistryEntry | None, fallback: str) -> str:
        device = devices.async_get(entry.device_id) if entry and entry.device_id else None
        return (device.name_by_user or device.name or fallback) if device else fallback

    def options_of(entity_id: str) -> list[str]:
        state = hass.states.get(entity_id)
        return [str(option) for option in (state.attributes.get("options") or [])] if state else []

    def power_sensors(device_id: str | None) -> list[str]:
        if not device_id:
            return []
        return sorted(
            sibling.entity_id
            for sibling in by_device[device_id]
            if sibling.domain == "sensor" and unit(sibling.entity_id) in POWER_UNITS
        )

    used = _used_entities(runtime)
    used_devices = {
        e.device_id for entity_id in used if (e := registry.async_get(entity_id)) is not None and e.device_id
    }
    ignored = set(await async_ignored(hass))
    candidates: list[dict[str, Any]] = []

    # Air conditioners and air-to-air heat pumps: they can both cool and heat.
    for state in hass.states.async_all("climate"):
        modes = state.attributes.get("hvac_modes") or []
        entry = registry.async_get(state.entity_id)
        # Air conditioners can cool, heat and dry or ventilate; a boiler thermostat cannot.
        if (
            "cool" not in modes
            or "heat" not in modes
            or not {"dry", "fan_only"} & set(modes)
            or entry is None
            or entry.platform == DOMAIN
        ):
            continue
        power = power_sensors(entry.device_id)
        if not power:
            continue
        candidates.append(
            {
                "key": state.entity_id,
                "type": TYPE_CLIMATE_LOAD,
                "name": name(state.entity_id),
                "data": {CONF_TARGET_ENTITIES: [state.entity_id], CONF_POWER_SENSORS: power[:1]},
            }
        )

    # EV chargers: a select with a solar option.
    forecast_today = next(
        (s.entity_id for s in hass.states.async_all("sensor")
         if s.entity_id.endswith("energy_production_today") and unit(s.entity_id) == "kWh"),
        None,
    )
    forecast_tomorrow = next(
        (s.entity_id for s in hass.states.async_all("sensor")
         if s.entity_id.endswith("energy_production_tomorrow") and unit(s.entity_id) == "kWh"),
        None,
    )
    car_level = next(
        (s.entity_id for s in hass.states.async_all("sensor")
         if unit(s.entity_id) == "km" and "range" in s.entity_id and "charge_rate" not in s.entity_id),
        None,
    )
    for state in hass.states.async_all("select"):
        options = options_of(state.entity_id)
        entry = registry.async_get(state.entity_id)
        solar: str | None = next((o for o in ("custom_solar", "smart_solar", "solar", "pv") if o in options), None) or next(
            (o for o in options if "solar" in o.lower()), None
        )
        if solar is None or entry is None or entry.platform == DOMAIN:
            continue
        siblings = by_device[entry.device_id] if entry.device_id else []
        switch = next(
            (e.entity_id for e in siblings if e.domain == "switch" and e.entity_id.endswith("_charge")),
            None,
        )
        plug = next(
            (e.entity_id for e in siblings if e.domain == "sensor" and "no_ev_connected" in options_of(e.entity_id)),
            None,
        )
        # Only a real charger: it has a charge switch or tells whether a car is connected.
        if switch is None and plug is None:
            continue
        full: str = next((o for o in ("default", "fast", "normal", "now") if o in options), None) or next(
            (o for o in options if o != solar), "default"
        )
        data: dict[str, Any] = {
            CONF_MODE_SELECT: state.entity_id,
            CONF_SOLAR_OPTION: solar,
            CONF_FULL_OPTION: full,
            CONF_POWER_SENSORS: power_sensors(entry.device_id)[:1],
        }
        for key, value in (
            (CONF_CHARGE_SWITCH, switch),
            (CONF_PLUG_SENSOR, plug),
            (CONF_FORECAST_TODAY, forecast_today),
            (CONF_FORECAST_TOMORROW, forecast_tomorrow),
        ):
            if value:
                data[key] = value
        if car_level:
            data[CONF_LEVEL_SENSOR] = car_level
            data[CONF_LEVEL_UNIT] = "km"
            data[CONF_LEVEL_MAX] = 450
        candidates.append(
            {"key": state.entity_id, "type": TYPE_EV_LOAD, "name": device_name(entry, name(state.entity_id)), "data": data}
        )

    # Switches with exactly one power meter on the same device.
    for state in hass.states.async_all("switch"):
        entry = registry.async_get(state.entity_id)
        if entry is None or entry.entity_category or entry.hidden_by or entry.platform == DOMAIN or not entry.device_id:
            continue
        siblings = by_device[entry.device_id]
        # A switch on an air conditioner (such as "3D Auto") is a setting, not the appliance.
        if any(e.domain in ("climate", "water_heater", "fan", "vacuum") for e in siblings):
            continue
        switches = [e for e in siblings if e.domain == "switch" and not e.entity_category]
        power = power_sensors(entry.device_id)
        if len(switches) != 1 or len(power) != 1:
            continue
        label = f"{state.entity_id} {name(state.entity_id)} {device_name(entry, '')}".lower()
        if _matches(label, NEVER_WORDS):
            continue
        if any(word in label for word in PROGRAMME_WORDS):
            # No phones here: every phone in the house (watches, tablets, the children's) is too many.
            # Empty means the phones under Settings > Notifications.
            candidates.append(
                {
                    "key": state.entity_id,
                    "type": TYPE_NOTIFY_LOAD,
                    "name": name(state.entity_id),
                    "data": {CONF_BUSY_SENSOR: power[0], CONF_POWER_SENSORS: power},
                }
            )
            continue
        candidates.append(
            {
                "key": state.entity_id,
                "type": TYPE_SWITCH_LOAD,
                "name": name(state.entity_id),
                "data": {CONF_TARGET_ENTITY: state.entity_id, CONF_POWER_SENSORS: power},
            }
        )

    # Appliances you can start from afar (Home Connect and the like): a "remote start allowed" sensor
    # and a start button on the same device. HomeSaldo then starts it itself on the sun.
    for state in hass.states.async_all("binary_sensor"):
        if "remote_start" not in state.entity_id:
            continue
        entry = registry.async_get(state.entity_id)
        if entry is None or not entry.device_id or entry.platform == DOMAIN:
            continue
        siblings = by_device[entry.device_id]
        starts = [e for e in siblings if e.domain == "button" and e.entity_id.endswith("_start")]
        if not starts:
            continue
        status = [e for e in siblings if e.domain == "sensor" and e.entity_id.endswith("operation_state")]
        remote: dict[str, Any] = {CONF_START_ENTITY: starts[0].entity_id, CONF_READY_SENSOR: state.entity_id}
        if status:
            remote[CONF_BUSY_SENSOR] = status[0].entity_id
        power = power_sensors(entry.device_id)
        if power:
            remote[CONF_POWER_SENSORS] = power
        candidates.append(
            {"key": starts[0].entity_id, "type": TYPE_NOTIFY_LOAD, "name": device_name(entry, name(starts[0].entity_id)), "data": remote}
        )

    def on_used_device(candidate: dict[str, Any]) -> bool:
        entry = registry.async_get(candidate["key"])
        return bool(entry and entry.device_id in used_devices)

    candidates = [
        c for c in candidates
        if c["key"] not in ignored and c["key"] not in used and not on_used_device(c)
        and not (set(c["data"].get(CONF_POWER_SENSORS, [])) & used and c["type"] != TYPE_EV_LOAD)
    ]

    # What they used in the last two weeks.
    sensors = sorted({s for c in candidates for s in c["data"].get(CONF_POWER_SENSORS, [])})
    end = dt_util.utcnow()
    history = await runtime._async_history(sensors, end - timedelta(days=PROFILE_DAYS), end) if sensors else {}
    for candidate in candidates:
        parts = [history[s] for s in candidate["data"].get(CONF_POWER_SENSORS, []) if history.get(s)]
        candidate["profile_obj"] = learn_profile(combine_series(parts), end.timestamp(), RUNNING_KW) if parts else None

    kept: list[dict[str, Any]] = []
    for candidate in candidates:
        profile = candidate["profile_obj"]
        if candidate["type"] in (TYPE_SWITCH_LOAD, TYPE_NOTIFY_LOAD) and not candidate["data"].get(CONF_START_ENTITY) and (
            profile is None or profile.high_kw < MIN_HIGH_KW or profile.on_share > MAX_ON_SHARE
        ):
            continue
        kept.append(candidate)

    # Air conditioners on one outdoor unit become one appliance with one power sensor.
    merged: list[dict[str, Any]] = []
    for candidate in kept:
        twin = next(
            (
                m for m in merged
                if candidate["type"] == m["type"] == TYPE_CLIMATE_LOAD
                and _same_profile(candidate["profile_obj"], m["profile_obj"])
            ),
            None,
        )
        if twin is None:
            merged.append(candidate)
            continue
        twin["data"][CONF_TARGET_ENTITIES].extend(candidate["data"][CONF_TARGET_ENTITIES])
        twin["name"] = f"{twin['name']} + {candidate['name']}"
        twin["keys"] = [*twin.get("keys", [twin["key"]]), candidate["key"]]
        twin["shared_unit"] = True

    def energy(candidate: dict[str, Any]) -> float:
        profile = candidate["profile_obj"]
        bonus = 100.0 if candidate["type"] == TYPE_EV_LOAD else 0.0
        return bonus + (profile.kwh_per_day if profile else 0.0)

    merged.sort(key=energy, reverse=True)
    result = []
    for candidate in merged[:12]:
        profile = candidate.pop("profile_obj")
        candidate["profile"] = profile.__dict__ if profile else None
        candidate.setdefault("keys", [candidate["key"]])
        candidate.setdefault("shared_unit", False)
        if profile is not None and candidate["type"] != TYPE_EV_LOAD:
            candidate["suggestion"] = runtime.suggestion_for(profile.typical_kw, profile.high_kw)
        result.append(candidate)
    return {"candidates": result, "ignored": len(ignored)}
