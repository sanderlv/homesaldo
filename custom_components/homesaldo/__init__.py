"""HomeSaldo: net metering, settled at home.

HomeSaldo decides which loads may run on your own solar power, leaves the
fast control loops to the devices themselves, and explains every decision.
"""

from __future__ import annotations

from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import DOMAIN, NAME, PANEL_COMPONENT, PANEL_ICON, PANEL_URL_PATH, PLATFORMS, STATIC_URL
from .runtime import HomeSaldoRuntime
from .websocket import async_setup_websocket

type HomeSaldoConfigEntry = ConfigEntry[HomeSaldoRuntime]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

_STATIC_REGISTERED = f"{DOMAIN}_static_registered"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the parts that do not depend on a config entry."""
    async_setup_websocket(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HomeSaldoConfigEntry) -> bool:
    """Set up HomeSaldo from a config entry."""
    runtime = HomeSaldoRuntime(hass, entry)
    entry.runtime_data = runtime
    # The HomeSaldo device first: each appliance's device links to it by its device id.
    hub = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers={(DOMAIN, entry.entry_id)},
        name=NAME,
        manufacturer=NAME,
        model="Hub",
        entry_type=dr.DeviceEntryType.SERVICE,
    )
    runtime.hub_device_id = hub.id
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await runtime.async_start()
    await _async_register_panel(hass)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_register_panel(hass: HomeAssistant) -> None:
    """Put the HomeSaldo page in the sidebar."""
    if "frontend" not in hass.config.components or hass.http is None:
        return
    from homeassistant.components import panel_custom
    from homeassistant.components.frontend import async_remove_panel
    from homeassistant.components.http import StaticPathConfig

    if not hass.data.get(_STATIC_REGISTERED):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(Path(__file__).parent / "frontend"), False)]
        )
        hass.data[_STATIC_REGISTERED] = True

    integration = await async_get_integration(hass, DOMAIN)
    async_remove_panel(hass, PANEL_URL_PATH, warn_if_unknown=False)
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL_PATH,
        webcomponent_name=PANEL_COMPONENT,
        sidebar_title=NAME,
        sidebar_icon=PANEL_ICON,
        module_url=f"{STATIC_URL}/homesaldo-panel.js?v={integration.version}",
        require_admin=False,
        config={},
    )


async def _async_reload(hass: HomeAssistant, entry: HomeSaldoConfigEntry) -> None:
    """Reload when sources change or a component is added, changed or removed."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: HomeSaldoConfigEntry) -> bool:
    """Unload a config entry; keep today's kWh."""
    await entry.runtime_data.async_save_energy()
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
