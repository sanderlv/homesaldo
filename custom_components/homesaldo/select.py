"""Mode select per component: automatic, or a manual override."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from . import HomeSaldoConfigEntry
from .const import MODE_AUTO, TYPE_EV_LOAD, TYPE_NOTIFY_LOAD
from .entity import HomeSaldoComponentEntity

# Nothing polls: HomeSaldo pushes its own state, so no limit on parallel updates.
PARALLEL_UPDATES = 0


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
            until = dt_util.parse_datetime(str(last.attributes.get("until") or ""))
            if until is not None and last.state != MODE_AUTO:
                self.component.mode_until = until

    @property
    def extra_state_attributes(self) -> dict[str, str | None]:
        """When a manual mode goes back to automatic by itself, if it has its own end time."""
        until = self.component.mode_until
        return {"until": until.isoformat(timespec="minutes") if until else None}

    @property
    def current_option(self) -> str:
        return self.component.mode

    async def async_select_option(self, option: str) -> None:
        await self.runtime.async_set_mode(self.component, option)
