"""HomeSaldo: net metering, settled at home.

HomeSaldo decides which loads may run on your own solar power, leaves the
fast control loops to the devices themselves, and explains every decision.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import PLATFORMS
from .runtime import HomeSaldoRuntime

type HomeSaldoConfigEntry = ConfigEntry[HomeSaldoRuntime]


async def async_setup_entry(hass: HomeAssistant, entry: HomeSaldoConfigEntry) -> bool:
    """Set up HomeSaldo from a config entry."""
    runtime = HomeSaldoRuntime(hass, entry)
    entry.runtime_data = runtime
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await runtime.async_start()
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: HomeSaldoConfigEntry) -> None:
    """Reload when sources change or a component is added, changed or removed."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: HomeSaldoConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
