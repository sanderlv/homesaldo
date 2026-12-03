"""Websocket command that gives the HomeSaldo panel everything it shows."""

from __future__ import annotations

from types import MappingProxyType
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry, ConfigEntryState, ConfigSubentry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .config_flow import SCHEMAS, _sources_schema
from .discover import async_discover, async_ignored, async_set_ignored
from .runtime import shared_store
from .tips import collect_tips
from .const import (
    CONF_BATTERY_CHARGE_POSITIVE,
    CONF_BATTERY_FIRST_SOC,
    CONF_PAUSE_ENTITY,
    CONF_NOTIFY_DEFAULT,
    CONF_NIGHT_ENABLED,
    CONF_NIGHT_FORECAST,
    CONF_NIGHT_KEEP_SOC,
    CONF_NIGHT_MINUTES,
    CONF_NIGHT_REFILL_KWH,
    CONF_BATTERY_POWER,
    CONF_BATTERY_SOC,
    CONF_COMPONENT_TYPE,
    CONF_CONTROL_SIGNAL,
    CONF_GRID_IMPORT_POSITIVE,
    CONF_GRID_SENSOR,
    CONF_HVAC_MODE,
    CONF_INITIAL_RULES,
    CONF_LANGUAGE,
    CONF_OUTSIDE_SENSOR,
    CONF_SOLAR_SENSORS,
    CONF_WINDOW_END,
    CONF_WINDOW_START,
    DOMAIN,
    LANGUAGE_AUTO,
    SUBENTRY_COMPONENT,
    TYPE_EV_LOAD,
    TYPE_NOTIFY_LOAD,
    TYPE_SWITCH_LOAD,
)


@callback
def async_setup_websocket(hass: HomeAssistant) -> None:
    """Register the websocket commands."""
    websocket_api.async_register_command(hass, ws_state)
    websocket_api.async_register_command(hass, ws_save_appliance)
    websocket_api.async_register_command(hass, ws_remove_appliance)
    websocket_api.async_register_command(hass, ws_save_sources)
    websocket_api.async_register_command(hass, ws_discover)
    websocket_api.async_register_command(hass, ws_discover_ignore)
    websocket_api.async_register_command(hass, ws_order)
    websocket_api.async_register_command(hass, ws_tip_hide)
    websocket_api.async_register_command(hass, ws_patch_appliance)
    websocket_api.async_register_command(hass, ws_patch_sources)


def _loaded_entry(hass: HomeAssistant) -> ConfigEntry | None:
    entries = [e for e in hass.config_entries.async_entries(DOMAIN) if e.state is ConfigEntryState.LOADED]
    return entries[0] if entries else None


async def _hidden_tips(hass: HomeAssistant) -> set[str]:
    """Hidden attention points, read from disk once and then kept in memory."""
    key = f"{DOMAIN}_hidden_tips"
    if key not in hass.data:
        hass.data[key] = set((await shared_store(hass, "tips").async_load() or {}).get("hidden", []))
    return hass.data[key]


@websocket_api.websocket_command({vol.Required("type"): "homesaldo/state"})
@websocket_api.async_response
async def ws_state(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Return the current state of HomeSaldo."""
    entries = [e for e in hass.config_entries.async_entries(DOMAIN) if e.state is ConfigEntryState.LOADED]
    if not entries:
        connection.send_result(msg["id"], {"configured": False})
        return

    entry = entries[0]
    runtime = entry.runtime_data
    registry = er.async_get(hass)

    def entity_id(platform: str, unique_id: str) -> str | None:
        return registry.async_get_entity_id(platform, DOMAIN, unique_id)

    components = []
    for component in runtime.ordered():
        sid = component.subentry_id
        components.append(
            {
                "id": sid,
                "name": component.name,
                "type": component.ctype,
                "mode": component.mode,
                "modes": component.modes,
                "simulation": component.simulation,
                "on": runtime.effective_on(component),
                "reason": component.reason,
                "rules": component.rules,
                "priority": component.priority,
                "claimed_before_kw": component.claimed_before_kw,
                "power_kw": component.power_kw,
                "power_measured": component.power_measured,
                "profile": runtime.profile_dict(component),
                "suggestion": runtime.suggestion(component),
                "history": list(component.history),
                "data": dict(component.config),
                "config": {
                    "window_start": component.config.get(CONF_WINDOW_START),
                    "window_end": component.config.get(CONF_WINDOW_END),
                    "hvac_mode": component.config.get(CONF_HVAC_MODE),
                    "outside_sensor": component.config.get(CONF_OUTSIDE_SENSOR),
                    "targets": component.target_entities or [component.target_entity],
                },
                "ev": {
                    "level": component.ev_level,
                    "level_age_min": int(component.ev_level_age.total_seconds() // 60) if component.ev_level_age else None,
                    "unit": component.level_unit,
                    "max": component.level_max,
                    "plugged": component.ev_plugged,
                    "forecast_kwh": component.ev_forecast,
                    "action": component.ev_action,
                }
                if component.ctype == TYPE_EV_LOAD
                else None,
                "notify": {
                    "busy": component.notify_busy,
                    "window": component.notify_window,
                    "sent_live": component.notify_memory.sent_live,
                    "sent_morning": component.notify_memory.sent_morning,
                    "ran_today": component.notify_memory.ran_today,
                    "explain": runtime.notify_explain(component)["text"],
                }
                if component.ctype == TYPE_NOTIFY_LOAD
                else None,
                "entities": {
                    "mode": entity_id("select", f"{sid}_mode")
                    or entity_id("select", f"{sid}_ev_mode")
                    or entity_id("select", f"{sid}_notify_mode"),
                    "simulation": entity_id("switch", f"{sid}_simulation"),
                    "rules": {key: entity_id("number", f"{sid}_{key}") for key in component.rules},
                },
            }
        )

    sources = runtime.sources
    connection.send_result(
        msg["id"],
        {
            "configured": True,
            "entry_id": entry.entry_id,
            "hub": {**runtime.as_dict(), "active_entity": entity_id("switch", f"{entry.entry_id}_active")},
            "energy": runtime.energy_dict(),
            "plan": runtime.plan_today(dt_util.now()),
            "night_explain": runtime.night_explain(dt_util.now()),
            "tips": collect_tips(hass, runtime, await _hidden_tips(hass)),
            "sources": {
                "solar": sources.get(CONF_SOLAR_SENSORS, []),
                "grid": sources.get(CONF_GRID_SENSOR),
                "import_positive": sources.get(CONF_GRID_IMPORT_POSITIVE, True),
                "control_signal": sources.get(CONF_CONTROL_SIGNAL),
                "battery_soc": sources.get(CONF_BATTERY_SOC),
                "battery_power": sources.get(CONF_BATTERY_POWER),
                "battery_charge_positive": sources.get(CONF_BATTERY_CHARGE_POSITIVE, True),
                "battery_first_soc": sources.get(CONF_BATTERY_FIRST_SOC, 0),
                "pause_entity": sources.get(CONF_PAUSE_ENTITY),
                "notify_default": sources.get(CONF_NOTIFY_DEFAULT, []),
                "night_remainder": sources.get(CONF_NIGHT_ENABLED, False),
                "night_keep_soc": sources.get(CONF_NIGHT_KEEP_SOC, 30),
                "night_forecast_sensor": sources.get(CONF_NIGHT_FORECAST),
                "night_refill_kwh": sources.get(CONF_NIGHT_REFILL_KWH, 10),
                "night_minutes": sources.get(CONF_NIGHT_MINUTES, 120),
                "language": sources.get(CONF_LANGUAGE, LANGUAGE_AUTO),
            },
            "components": components,
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "homesaldo/appliance/save",
        vol.Optional("subentry_id"): str,
        vol.Required("title"): str,
        vol.Required("data"): dict,
    }
)
@websocket_api.async_response
async def ws_save_appliance(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Add an appliance, or change an existing one."""
    entry = _loaded_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "HomeSaldo is not loaded")
        return
    data = dict(msg["data"])
    ctype = data.pop(CONF_COMPONENT_TYPE, TYPE_SWITCH_LOAD)
    initial = data.pop(CONF_INITIAL_RULES, None)
    if ctype not in SCHEMAS:
        connection.send_error(msg["id"], "invalid_type", f"Unknown appliance type {ctype}")
        return
    try:
        cleaned = SCHEMAS[ctype]({})(data)
    except vol.Invalid as err:
        connection.send_error(msg["id"], "invalid_data", str(err))
        return
    cleaned = {CONF_COMPONENT_TYPE: ctype, **cleaned}
    if isinstance(initial, dict) and not msg.get("subentry_id"):
        cleaned[CONF_INITIAL_RULES] = {
            str(key): float(value) for key, value in initial.items() if isinstance(value, (int, float))
        }
    title = msg["title"].strip() or ctype

    subentry_id = msg.get("subentry_id")
    if subentry_id:
        subentry = entry.subentries.get(subentry_id)
        if subentry is None:
            connection.send_error(msg["id"], "not_found", "Appliance not found")
            return
        hass.config_entries.async_update_subentry(entry, subentry, data=cleaned, title=title)
    else:
        hass.config_entries.async_add_subentry(
            entry,
            ConfigSubentry(
                data=MappingProxyType(cleaned), subentry_type=SUBENTRY_COMPONENT, title=title, unique_id=None
            ),
        )
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): "homesaldo/appliance/remove", vol.Required("subentry_id"): str}
)
@callback
def ws_remove_appliance(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Remove an appliance."""
    entry = _loaded_entry(hass)
    if entry is None or msg["subentry_id"] not in entry.subentries:
        connection.send_error(msg["id"], "not_found", "Appliance not found")
        return
    hass.config_entries.async_remove_subentry(entry, msg["subentry_id"])
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "homesaldo/sources/save", vol.Required("data"): dict})
@callback
def ws_save_sources(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Change the energy sources."""
    entry = _loaded_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "HomeSaldo is not loaded")
        return
    data = {key: value for key, value in msg["data"].items() if value not in (None, "")}
    try:
        cleaned = _sources_schema({})(data)
    except vol.Invalid as err:
        connection.send_error(msg["id"], "invalid_data", str(err))
        return
    hass.config_entries.async_update_entry(entry, options=cleaned)
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "homesaldo/discover"})
@websocket_api.async_response
async def ws_discover(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Suggest appliances that could run on solar power."""
    entry = _loaded_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "HomeSaldo is not loaded")
        return
    connection.send_result(msg["id"], await async_discover(hass, entry.runtime_data))


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "homesaldo/discover/ignore",
        vol.Optional("keys", default=[]): [str],
        vol.Optional("reset", default=False): bool,
    }
)
@websocket_api.async_response
async def ws_discover_ignore(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Never suggest these again, or show everything again with reset."""
    keys = [] if msg["reset"] else [*await async_ignored(hass), *msg["keys"]]
    await async_set_ignored(hass, keys)
    connection.send_result(msg["id"], {"ok": True, "ignored": len(set(keys))})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "homesaldo/order", vol.Required("ids"): [str]})
@websocket_api.async_response
async def ws_order(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Save who gets the sun first."""
    entry = _loaded_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "HomeSaldo is not loaded")
        return
    await entry.runtime_data.async_set_order(msg["ids"])
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "homesaldo/tips/hide", vol.Required("tip"): str})
@websocket_api.async_response
async def ws_tip_hide(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Never show this attention point again."""
    hidden = await _hidden_tips(hass)
    hidden.add(msg["tip"])
    await shared_store(hass, "tips").async_save({"hidden": sorted(hidden)})
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command(
    {vol.Required("type"): "homesaldo/appliance/patch", vol.Required("subentry_id"): str, vol.Required("data"): dict}
)
@websocket_api.async_response
async def ws_patch_appliance(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Change a few settings of an appliance, for example from an attention point."""
    entry = _loaded_entry(hass)
    subentry = entry.subentries.get(msg["subentry_id"]) if entry else None
    if entry is None or subentry is None:
        connection.send_error(msg["id"], "not_found", "Appliance not found")
        return
    data = {**subentry.data, **msg["data"]}
    ctype = data.pop(CONF_COMPONENT_TYPE, TYPE_SWITCH_LOAD)
    initial = data.pop(CONF_INITIAL_RULES, None)
    try:
        cleaned = SCHEMAS[ctype]({})(data)
    except (vol.Invalid, KeyError) as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    cleaned = {CONF_COMPONENT_TYPE: ctype, **cleaned, **({CONF_INITIAL_RULES: initial} if initial else {})}
    hass.config_entries.async_update_subentry(entry, subentry, data=cleaned)
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "homesaldo/sources/patch", vol.Required("data"): dict})
@websocket_api.async_response
async def ws_patch_sources(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Change a few energy-source settings."""
    entry = _loaded_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "HomeSaldo is not loaded")
        return
    current = {**entry.data, **entry.options}
    try:
        cleaned = _sources_schema({})({**current, **msg["data"]})
    except vol.Invalid as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    hass.config_entries.async_update_entry(entry, options=cleaned)
    connection.send_result(msg["id"], {"ok": True})
