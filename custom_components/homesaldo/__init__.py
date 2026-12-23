"""HomeSaldo: net metering, settled at home.

HomeSaldo decides which loads may run on your own solar power, leaves the
fast control loops to the devices themselves, and explains every decision.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
import logging
from pathlib import Path
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import DATA_UNLOADED, DOMAIN, NAME, PANEL_COMPONENT, PANEL_ICON, PANEL_URL_PATH, PLATFORMS, STATIC_URL
from .runtime import HomeSaldoRuntime
from .websocket import async_setup_websocket

type HomeSaldoConfigEntry = ConfigEntry[HomeSaldoRuntime]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

_STATIC_REGISTERED = f"{DOMAIN}_static_registered"
_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the parts that do not depend on a config entry."""
    async_setup_websocket(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HomeSaldoConfigEntry) -> bool:
    """Set up HomeSaldo from a config entry."""
    before: HomeSaldoRuntime | None = hass.data.pop(DATA_UNLOADED, None)
    if before is not None:
        # The settings changed: an appliance that is gone, or that got another device, is put back first.
        await before.async_put_back_all(entry)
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
    entry.async_on_unload(hass.bus.async_listen(er.EVENT_ENTITY_REGISTRY_UPDATED, _follow_renames(hass, entry)))
    return True


def _renamed(data: Mapping[str, Any], old: str, new: str) -> dict[str, Any] | None:
    """The settings with one entity id swapped for another; None when it was not used."""
    changed = False
    result = dict(data)
    for key, value in data.items():
        if value == old:
            result[key] = new
            changed = True
        elif isinstance(value, list) and old in value:
            result[key] = [new if item == old else item for item in value]
            changed = True
    return result if changed else None


def _follow_renames(
    hass: HomeAssistant, entry: HomeSaldoConfigEntry
) -> Callable[[Event[er.EventEntityRegistryUpdatedData]], None]:
    """Follow a sensor or switch that gets a new entity id, so HomeSaldo does not lose it."""

    @callback
    def renamed(event: Event[er.EventEntityRegistryUpdatedData]) -> None:
        data: Mapping[str, Any] = event.data
        old, new = data.get("old_entity_id"), data.get("entity_id")
        if data.get("action") != "update" or not old or not new or old == new:
            return
        entry.runtime_data.rename(old, new)
        if (options := _renamed(entry.options, old, new)) is not None:
            hass.config_entries.async_update_entry(entry, options=options)
        if (entry_data := _renamed(entry.data, old, new)) is not None:
            hass.config_entries.async_update_entry(entry, data=entry_data)
        for subentry in list(entry.subentries.values()):
            if (sub := _renamed(subentry.data, old, new)) is not None:
                hass.config_entries.async_update_subentry(entry, subentry, data=sub)
                _LOGGER.info("%s now uses %s (was %s)", subentry.title, new, old)

    return renamed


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
    """Unload a config entry; keep today's kWh and what is running."""
    await entry.runtime_data.async_close()
    # Kept until the next start: if this unload is a removal, async_remove_entry still knows what to put back.
    hass.data[DATA_UNLOADED] = entry.runtime_data
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: HomeSaldoConfigEntry) -> None:
    """HomeSaldo removed: put back what it switched itself, and its Repairs issues go with it."""
    runtime: HomeSaldoRuntime | None = hass.data.pop(DATA_UNLOADED, None)
    if runtime is not None:
        await runtime.async_put_back_all()
    for domain, issue_id in list(ir.async_get(hass).issues):
        if domain == DOMAIN:
            ir.async_delete_issue(hass, DOMAIN, issue_id)
