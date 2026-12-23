"""Base entities for HomeSaldo."""

from __future__ import annotations

from typing import Any

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .const import DOMAIN, NAME
from .runtime import ComponentRuntime, HomeSaldoRuntime, update_signal

# Newer Home Assistant links a device to its hub by the hub's device id (via_device_id);
# older versions only know the hub's identifiers (via_device).
_VIA_DEVICE_ID = "via_device_id" in getattr(DeviceInfo, "__annotations__", {})


class HomeSaldoEntity(Entity):
    """Entity that refreshes when the HomeSaldo loop has run."""

    _attr_has_entity_name = True

    @callback
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Nothing here depends on our own entity id, so a rename can happen in place (HA 2026.11+)."""
        parent = getattr(super(), "async_entity_id_changed", None)
        if parent is not None:
            parent(old_entity_id)
    _attr_should_poll = False

    def __init__(self, runtime: HomeSaldoRuntime, key: str) -> None:
        self.runtime = runtime
        self._attr_translation_key = key

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, update_signal(self.runtime.entry.entry_id), self.async_write_ha_state
            )
        )


class HomeSaldoHubEntity(HomeSaldoEntity):
    """Entity of the central HomeSaldo device."""

    def __init__(self, runtime: HomeSaldoRuntime, key: str) -> None:
        super().__init__(runtime, key)
        entry_id = runtime.entry.entry_id
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name=NAME,
            manufacturer=NAME,
            model="Hub",
            entry_type=DeviceEntryType.SERVICE,
        )


class HomeSaldoComponentEntity(HomeSaldoEntity):
    """Entity of one component, shown as its own device."""

    def __init__(self, runtime: HomeSaldoRuntime, component: ComponentRuntime, key: str) -> None:
        super().__init__(runtime, key)
        self.component = component
        self._attr_unique_id = f"{component.subentry_id}_{key}"
        model = {"climate_load": "Air conditioner", "heatpump_load": "Heat pump", "ev_load": "EV charger", "notify_load": "Notification"}.get(
            component.ctype, "Switch"
        )
        identifiers = {(DOMAIN, component.subentry_id)}
        name = f"{NAME} {component.name}"
        # Built in one go: from 2026.12 a DeviceInfo is a dataclass, and setting it like a dict is deprecated.
        if _VIA_DEVICE_ID and runtime.hub_device_id:
            self._attr_device_info = DeviceInfo(
                identifiers=identifiers, name=name, manufacturer=NAME, model=model,
                entry_type=DeviceEntryType.SERVICE, via_device_id=runtime.hub_device_id,
            )
        elif _VIA_DEVICE_ID:
            self._attr_device_info = DeviceInfo(
                identifiers=identifiers, name=name, manufacturer=NAME, model=model, entry_type=DeviceEntryType.SERVICE
            )
        else:
            # Home Assistant before via_device_id: link to the hub by its identifiers.
            legacy: Any = DeviceInfo
            self._attr_device_info = legacy(
                identifiers=identifiers, name=name, manufacturer=NAME, model=model,
                entry_type=DeviceEntryType.SERVICE, via_device=(DOMAIN, runtime.entry.entry_id),
            )
