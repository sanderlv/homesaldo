"""Mode select per component: automatic, or a manual override."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import HomeSaldoConfigEntry
from .const import MODE_AUTO, TYPE_EV_LOAD, TYPE_NOTIFY_LOAD
from .entity import HomeSaldoComponentEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomeSaldoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    runtime = entry.runtime_data
    for component in runtime.components.values():
        key = {TYPE_EV_LOAD: "ev_mode", TYPE_NOTIFY_LOAD: "notify_mode"}.get(component.ctype, "mode")
        async_add_entities([ModeSelect(runtime, component, key)], config_subentry_id=component.subentry_id)


class ModeSelect(HomeSaldoComponentEntity, SelectEntity, RestoreEntity):
    """Automatic, or a manual mode. Manual modes always act for real."""

    @property
    def options(self) -> list[str]:
        return self.component.modes

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state in self.component.modes:
            self.component.mode = last.state

    @property
    def current_option(self) -> str:
        return self.component.mode

    async def async_select_option(self, option: str) -> None:
        self.component.mode = option if option in self.component.modes else MODE_AUTO
        await self.runtime.async_evaluate()
