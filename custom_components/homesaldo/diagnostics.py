"""Diagnostics: what HomeSaldo knows and decided, to attach to a bug report."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from . import HomeSaldoConfigEntry
from .const import CONF_NOTIFY_DEFAULT, CONF_NOTIFY_SERVICES, entry_sources
from .tips import collect_tips

# Notify actions carry the names of phones, and so of people.
TO_REDACT = {CONF_NOTIFY_DEFAULT, CONF_NOTIFY_SERVICES}


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: HomeSaldoConfigEntry) -> dict[str, Any]:
    """Sources, appliances and their last decisions. Entity ids and settings; phone names are left out."""
    runtime = entry.runtime_data
    return async_redact_data({
        "version": entry.version,
        "sources": entry_sources(entry),
        "hub": runtime.as_dict(),
        "order": runtime.order,
        "energy_today": runtime.today.summary(),
        # What the dashboard shows as attention points right now (hidden ones included).
        "attention_points": [{"id": tip["id"], "level": tip["level"]} for tip in collect_tips(hass, runtime, set())],
        "appliances": [
            {
                "type": component.ctype,
                "priority": component.priority,
                "mode": component.mode,
                "simulation": component.simulation,
                "config": component.config,
                "rules": component.rules,
                "power_kw": component.power_kw,
                "profile": runtime.profile_dict(component),
                "reason": str(component.reason),
                "last_decision": component.last_decision.reason if component.last_decision else None,
                "history": list(component.history),
            }
            for component in runtime.ordered()
        ],
    }, TO_REDACT)
