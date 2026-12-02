"""Websocket command that gives the HomeSaldo panel everything it shows."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from .const import (
    CONF_CONTROL_SIGNAL,
    CONF_GRID_IMPORT_POSITIVE,
    CONF_GRID_SENSOR,
    CONF_HVAC_MODE,
    CONF_OUTSIDE_SENSOR,
    CONF_SOLAR_SENSORS,
    CONF_WINDOW_END,
    CONF_WINDOW_START,
    DOMAIN,
)


@callback
def async_setup_websocket(hass: HomeAssistant) -> None:
    """Register the websocket commands."""
    websocket_api.async_register_command(hass, ws_state)


@websocket_api.websocket_command({vol.Required("type"): "homesaldo/state"})
@callback
def ws_state(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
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
    for component in runtime.components.values():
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
                "history": list(component.history),
                "config": {
                    "window_start": component.config.get(CONF_WINDOW_START),
                    "window_end": component.config.get(CONF_WINDOW_END),
                    "hvac_mode": component.config.get(CONF_HVAC_MODE),
                    "outside_sensor": component.config.get(CONF_OUTSIDE_SENSOR),
                    "targets": component.target_entities or [component.target_entity],
                },
                "entities": {
                    "mode": entity_id("select", f"{sid}_mode"),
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
            "hub": runtime.as_dict(),
            "sources": {
                "solar": sources.get(CONF_SOLAR_SENSORS, []),
                "grid": sources.get(CONF_GRID_SENSOR),
                "import_positive": sources.get(CONF_GRID_IMPORT_POSITIVE, True),
                "control_signal": sources.get(CONF_CONTROL_SIGNAL),
            },
            "components": components,
        },
    )
