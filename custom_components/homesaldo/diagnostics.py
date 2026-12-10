"""Diagnostics: what HomeSaldo knows and decided, to attach to a bug report."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from . import HomeSaldoConfigEntry


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: HomeSaldoConfigEntry) -> dict[str, Any]:
    """Sources, appliances and their last decisions. Entity ids only, nothing personal."""
    runtime = entry.runtime_data
    return {
        "version": entry.version,
        "sources": {**entry.data, **entry.options},
        "hub": runtime.as_dict(),
        "order": runtime.order,
        "energy_today": runtime.today.summary(),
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
                "history": list(component.history)[:10],
            }
            for component in runtime.ordered()
        ],
    }
