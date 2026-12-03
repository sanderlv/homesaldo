"""Base entities for HomeSaldo."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .const import DOMAIN, NAME
from .runtime import ComponentRuntime, HomeSaldoRuntime, update_signal


class HomeSaldoEntity(Entity):
    """Entity that refreshes when the HomeSaldo loop has run."""

    _attr_has_entity_name = True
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
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, component.subentry_id)},
            name=f"{NAME} {component.name}",
            manufacturer=NAME,
            model={"climate_load": "Climate", "heatpump_load": "Heat pump", "ev_load": "EV charger", "notify_load": "Notification"}.get(
                component.ctype, "Switch"
            ),
            entry_type=DeviceEntryType.SERVICE,
            via_device=(DOMAIN, runtime.entry.entry_id),
        )
