"""Websocket command that gives the HomeSaldo panel everything it shows."""

from __future__ import annotations

from types import MappingProxyType
from typing import Any

try:
    import probatio as vol  # Home Assistant 2026.10 and newer validate with probatio
except ImportError:  # older Home Assistant
    import voluptuous as vol  # type: ignore[no-redef]

import logging

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry, ConfigEntryState, ConfigSubentry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .config_flow import SCHEMAS, _sources_schema, validate_appliance
from .discover import async_discover, async_ignored, async_set_ignored
from .runtime import shared_store
from .texts import language, localize, notify_text
from .tips import collect_tips, ready_for_live
from .const import (
    entry_sources,
    CONF_BATTERY_CHARGE_POSITIVE,
    CONF_BATTERY_FIRST_SOC,
    CONF_BATTERY_CAPACITY,
    CONF_BATTERY_MAX_KW,
    CONF_BATTERY_FULL_MARGIN,
    CONF_BATTERY_FULL_TODAY,
    CONF_PAUSE_ENTITY,
    CONF_SOLAR_MIN_KW,
    CONF_LATEST_START,
    CONF_NOTIFY_DEFAULT,
    CONF_NIGHT_ENABLED,
    CONF_NIGHT_FORECAST,
    CONF_NIGHT_KEEP_SOC,
    CONF_PRICE_BUY,
    CONF_PRICE_SELL,
    CONF_PRICE_SELL_SENSOR,
    CONF_PRICE_SENSOR,
    CONF_CHEAP_BELOW,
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
    NAME,
    SUBENTRY_COMPONENT,
    TYPE_CLIMATE_LOAD,
    TYPE_EV_LOAD,
    TYPE_NOTIFY_LOAD,
    TYPE_SWITCH_LOAD,
)


_LOGGER = logging.getLogger(__name__)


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
    websocket_api.async_register_command(hass, ws_visible)
    websocket_api.async_register_command(hass, ws_tip_hide)
    websocket_api.async_register_command(hass, ws_notify_test)
    websocket_api.async_register_command(hass, ws_mode)
    websocket_api.async_register_command(hass, ws_patch_appliance)
    websocket_api.async_register_command(hass, ws_patch_sources)
    websocket_api.async_register_command(hass, ws_export)
    websocket_api.async_register_command(hass, ws_import)
    websocket_api.async_register_command(hass, ws_feedback)
    websocket_api.async_register_command(hass, ws_preview)


def _loaded_entry(hass: HomeAssistant) -> ConfigEntry | None:
    entries = [e for e in hass.config_entries.async_entries(DOMAIN) if e.state is ConfigEntryState.LOADED]
    return entries[0] if entries else None


async def _hidden_tips(hass: HomeAssistant) -> set[str]:
    """Hidden attention points, read from disk once and then kept in memory."""
    key = f"{DOMAIN}_hidden_tips"
    if key not in hass.data:
        hass.data[key] = set((await shared_store(hass, "tips").async_load() or {}).get("hidden", []))
    hidden: set[str] = hass.data[key]
    return hidden


@websocket_api.websocket_command({vol.Required("type"): "homesaldo/state", vol.Optional("language"): str})
@websocket_api.async_response
async def ws_state(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Return the current state of HomeSaldo, with its sentences in the viewer's language.

    A language chosen in HomeSaldo's settings holds for everyone. On Automatic the panel sends
    the language of whoever looks; without it, HomeSaldo's own language is used.
    """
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
                "mode_until": component.mode_until.isoformat(timespec="minutes") if component.mode_until else None,
                "holiday_temp": runtime.holiday_temp(component, "cool") if component.ctype == TYPE_CLIMATE_LOAD else None,
                "holiday_heat_temp": runtime.holiday_temp(component, "heat") if component.ctype == TYPE_CLIMATE_LOAD else None,
                "direction": component.direction,
                "revert": runtime.revert_rule(component),
                "modes": component.modes,
                "simulation": component.simulation,
                "on": runtime.effective_on(component),
                "on_simulated": runtime.shows_simulated(component),
                "on_real": runtime.real_on(component),
                "reason": component.reason,
                "note": component.note,
                "live_ready": ready_for_live(runtime, component),
                "rules": component.rules,
                "priority": component.priority,
                "hidden": component.subentry_id in runtime.hidden,
                "claimed_before_kw": component.claimed_before_kw,
                "claim_kw": component.claim_kw,
                "power_kw": component.power_kw,
                "power_measured": component.power_measured,
                "profile": runtime.profile_dict(component),
                "suggestion": runtime.suggestion(component),
                "history": list(component.history),
                "checks": component.checks,
                "trial": _trial(component),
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
                    "min_kw": round(runtime.ev_min_kw(component), 1),
                    "min_kw_own": bool(component.config.get(CONF_SOLAR_MIN_KW)),
                    "sun_day": component.ev_sun_day,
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
                    # Remote start: HomeSaldo presses start itself; ready = it may be started now.
                    "remote": component.remote,
                    "ready": component.remote_ready,
                    "latest": str(component.config.get(CONF_LATEST_START) or "")[:5] or None,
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
    hidden_tips = await _hidden_tips(hass)
    view_lang = runtime.fixed_lang or (language(msg["language"]) if msg.get("language") else runtime.lang)
    connection.send_result(
        msg["id"],
        localize({
            "configured": True,
            "entry_id": entry.entry_id,
            "hub": {
                **runtime.as_dict(),
                "lang": view_lang,
                "active_entity": entity_id("switch", f"{entry.entry_id}_active"),
                "holiday_entity": entity_id("switch", f"{entry.entry_id}_holiday"),
            },
            "energy": runtime.energy_dict(),
            "plan": runtime.plan_today(dt_util.now()),
            "plan_tomorrow": runtime.plan_today(dt_util.now(), tomorrow=True),
            "night_explain": runtime.night_explain(dt_util.now()),
            "tips": collect_tips(hass, runtime, hidden_tips),
            "welcome": "welcome" not in hidden_tips,
            "sources": {
                "solar": sources.get(CONF_SOLAR_SENSORS, []),
                "grid": sources.get(CONF_GRID_SENSOR),
                "import_positive": sources.get(CONF_GRID_IMPORT_POSITIVE, True),
                "control_signal": sources.get(CONF_CONTROL_SIGNAL),
                "battery_soc": sources.get(CONF_BATTERY_SOC),
                "battery_power": sources.get(CONF_BATTERY_POWER),
                "battery_charge_positive": sources.get(CONF_BATTERY_CHARGE_POSITIVE, True),
                "battery_first_soc": sources.get(CONF_BATTERY_FIRST_SOC, 0),
                "battery_full_today": bool(sources.get(CONF_BATTERY_FULL_TODAY, True)),
                "battery_capacity_kwh": sources.get(CONF_BATTERY_CAPACITY, 0),
                "battery_max_kw": sources.get(CONF_BATTERY_MAX_KW),
                "battery_max_learned": runtime.battery_max_learned,
                "battery_full_margin": sources.get(CONF_BATTERY_FULL_MARGIN, 70),
                "pause_entity": sources.get(CONF_PAUSE_ENTITY),
                "notify_default": sources.get(CONF_NOTIFY_DEFAULT, []),
                "night_remainder": sources.get(CONF_NIGHT_ENABLED, False),
                "night_keep_soc": sources.get(CONF_NIGHT_KEEP_SOC, 30),
                "night_forecast_sensor": sources.get(CONF_NIGHT_FORECAST),
                "night_refill_kwh": sources.get(CONF_NIGHT_REFILL_KWH, 10),
                "night_minutes": sources.get(CONF_NIGHT_MINUTES, 120),
                "language": sources.get(CONF_LANGUAGE, LANGUAGE_AUTO),
                "price_sensor": sources.get(CONF_PRICE_SENSOR),
                "price_buy": sources.get(CONF_PRICE_BUY),
                "price_sell_sensor": sources.get(CONF_PRICE_SELL_SENSOR),
                "price_sell": sources.get(CONF_PRICE_SELL),
                "cheap_below": sources.get(CONF_CHEAP_BELOW),
                "currency": hass.config.currency,
            },
            "components": components,
        }, view_lang),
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
        cleaned = validate_appliance(ctype, data)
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
@websocket_api.websocket_command(
    {vol.Required("type"): "homesaldo/appliance/visible", vol.Required("subentry_id"): str, vol.Required("visible"): bool}
)
@websocket_api.async_response
async def ws_visible(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Show or hide an appliance on the dashboard (the eye in the order list)."""
    entry = _loaded_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "HomeSaldo is not loaded")
        return
    await entry.runtime_data.async_set_hidden(msg["subentry_id"], not msg["visible"])
    connection.send_result(msg["id"], {"ok": True})


# Not admin-only: anyone in the house may say "on now" or "Start now", just as with the mode entity itself.
@websocket_api.websocket_command(
    {
        vol.Required("type"): "homesaldo/appliance/mode",
        vol.Required("subentry_id"): str,
        vol.Required("mode"): str,
        vol.Optional("minutes"): vol.All(int, vol.Range(min=1, max=1440)),
    }
)
@websocket_api.async_response
async def ws_mode(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Set a mode, optionally for a while: after that it goes back to automatic by itself."""
    entry = _loaded_entry(hass)
    component = entry.runtime_data.components.get(msg["subentry_id"]) if entry else None
    if entry is None or component is None:
        connection.send_error(msg["id"], "not_found", "Unknown appliance")
        return
    await entry.runtime_data.async_set_mode(component, msg["mode"], msg.get("minutes"))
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
@websocket_api.websocket_command({vol.Required("type"): "homesaldo/notify/test", vol.Required("services"): [str]})
@websocket_api.async_response
async def ws_notify_test(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Send a test notification, so you know the phones are right."""
    entry = _loaded_entry(hass)
    message = notify_text(entry.runtime_data.lang if entry else "en", "test")
    sent: list[str] = []
    failed: list[str] = []
    for service in msg["services"]:
        domain, _, name = service.partition(".")
        if domain != "notify" or not name or not hass.services.has_service("notify", name):
            failed.append(service)
            continue
        try:
            await hass.services.async_call("notify", name, {"title": NAME, "message": str(message)}, blocking=True)
        except Exception:  # noqa: BLE001 - one phone that is away must not hide the others
            _LOGGER.exception("Could not send a test to %s", service)
            failed.append(service)
        else:
            sent.append(service)
    connection.send_result(msg["id"], {"sent": sent, "failed": failed})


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
        cleaned = validate_appliance(ctype, data)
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
    current = entry_sources(entry)
    try:
        cleaned = _sources_schema({})({**current, **msg["data"]})
    except vol.Invalid as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    hass.config_entries.async_update_entry(entry, options=cleaned)
    connection.send_result(msg["id"], {"ok": True})


EXPORT_FORMAT = "homesaldo-config"


@websocket_api.require_admin
@websocket_api.websocket_command({vol.Required("type"): "homesaldo/config/export"})
@callback
def ws_export(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """The whole setup as plain JSON: energy sources and every appliance with its numbers.

    Readable on purpose, so it can be shared, kept as a backup or edited by hand.
    """
    entry = _loaded_entry(hass)
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "HomeSaldo is not loaded")
        return
    runtime = entry.runtime_data
    appliances = []
    for component in runtime.ordered():
        data = dict(component.config)
        data.pop(CONF_INITIAL_RULES, None)
        appliances.append(
            {
                "title": component.name,
                "type": data.pop(CONF_COMPONENT_TYPE, component.ctype),
                "settings": data,
                "rules": dict(component.rules),
            }
        )
    connection.send_result(
        msg["id"],
        {
            "format": EXPORT_FORMAT,
            "version": 1,
            "exported": dt_util.now().isoformat(timespec="seconds"),
            "sources": entry_sources(entry),
            "appliances": appliances,
            "note": "Appliances are listed in priority order. Imported appliances always start in simulation.",
        },
    )


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "homesaldo/config/import",
        vol.Required("config"): dict,
        vol.Optional("replace", default=False): bool,
        vol.Optional("sources", default=True): bool,
    }
)
@websocket_api.async_response
async def ws_import(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Add (or replace) appliances and settings from an exported file. Everything starts in simulation."""
    entry = _loaded_entry(hass)
    config = msg["config"]
    if entry is None:
        connection.send_error(msg["id"], "not_loaded", "HomeSaldo is not loaded")
        return
    if config.get("format") != EXPORT_FORMAT:
        connection.send_error(msg["id"], "invalid", "This is not a HomeSaldo configuration file")
        return
    # Check everything first: nothing changes when one part is wrong.
    checked: list[tuple[str, dict[str, Any]]] = []
    for index, appliance in enumerate(config.get("appliances") or []):
        ctype = appliance.get("type", TYPE_SWITCH_LOAD)
        if ctype not in SCHEMAS:
            connection.send_error(msg["id"], "invalid", f"Appliance {index + 1}: unknown type {ctype}")
            return
        try:
            data = validate_appliance(ctype, dict(appliance.get("settings") or {}))
        except vol.Invalid as err:
            connection.send_error(msg["id"], "invalid", f"{appliance.get('title') or index + 1}: {err}")
            return
        rules = {k: float(v) for k, v in (appliance.get("rules") or {}).items() if isinstance(v, (int, float))}
        data = {CONF_COMPONENT_TYPE: ctype, **data, **({CONF_INITIAL_RULES: rules} if rules else {})}
        checked.append((str(appliance.get("title") or ctype), data))
    sources = None
    if msg["sources"] and config.get("sources"):
        try:
            sources = _sources_schema({})(dict(config["sources"]))
        except vol.Invalid as err:
            connection.send_error(msg["id"], "invalid", f"Energy sources: {err}")
            return

    subentries = [
        ConfigSubentry(data=MappingProxyType(data), subentry_type=SUBENTRY_COMPONENT, title=title, unique_id=None)
        for title, data in checked
    ]
    new_ids = [subentry.subentry_id for subentry in subentries]
    # The order of the file, after the appliances that stay; saved first, so every reload finds it.
    keep = [] if msg["replace"] else [sid for sid in entry.runtime_data.order if sid in entry.subentries]
    hidden = [] if msg["replace"] else sorted(entry.runtime_data.hidden)
    await shared_store(hass, "order").async_save({"order": [*keep, *new_ids], "hidden": hidden})
    removed = 0
    if msg["replace"]:
        for subentry_id in list(entry.subentries):
            hass.config_entries.async_remove_subentry(entry, subentry_id)
            removed += 1
    for subentry in subentries:
        hass.config_entries.async_add_subentry(entry, subentry)
    if sources is not None:
        hass.config_entries.async_update_entry(entry, options=sources)
    connection.send_result(msg["id"], {"ok": True, "added": len(new_ids), "removed": removed, "sources": sources is not None})


def _trial(component: Any) -> dict[str, Any] | None:
    """Simulation as a trial: which day, how many decisions, and what you thought of them."""
    if not component.simulation or not component.sim_since:
        return None
    since = dt_util.parse_date(component.sim_since)
    days = (dt_util.now().date() - since).days + 1 if since else 1
    marks = [row.get("feedback") for row in component.history if row.get("simulated")]
    return {"since": component.sim_since, "days": max(1, days), "decisions": component.sim_decisions,
            "up": marks.count("up"), "down": marks.count("down")}


@websocket_api.require_admin
@websocket_api.websocket_command(
    {
        vol.Required("type"): "homesaldo/feedback",
        vol.Required("subentry_id"): str,
        vol.Required("time"): str,
        vol.Required("value"): vol.Any("up", "down", None),
    }
)
@websocket_api.async_response
async def ws_feedback(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Would you have wanted this? A thumb on a simulated decision in the logbook."""
    entry = _loaded_entry(hass)
    component = entry.runtime_data.components.get(msg["subentry_id"]) if entry is not None else None
    row = next((r for r in component.history if r.get("time") == msg["time"]), None) if component is not None else None
    if entry is None or row is None:
        connection.send_error(msg["id"], "not_found", "Logbook line not found")
        return
    if msg["value"] is None:
        row.pop("feedback", None)
    else:
        row["feedback"] = msg["value"]
    await entry.runtime_data._async_save_running()
    connection.send_result(msg["id"], {"ok": True})


@websocket_api.websocket_command(
    {vol.Required("type"): "homesaldo/preview", vol.Required("subentry_id"): str, vol.Required("changes"): dict}
)
@callback
def ws_preview(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """What other numbers would do today, from the forecast: for the window while you change them."""
    entry = _loaded_entry(hass)
    component = entry.runtime_data.components.get(msg["subentry_id"]) if entry is not None else None
    if entry is None or component is None:
        connection.send_error(msg["id"], "not_found", "Appliance not found")
        return
    try:
        result = entry.runtime_data.preview(component, msg["changes"], dt_util.now())
    except (TypeError, ValueError):
        connection.send_error(msg["id"], "invalid", "Not a number")
        return
    connection.send_result(msg["id"], result)

