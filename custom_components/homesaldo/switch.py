"""Simulation switch per component. On means: decide and explain, but do not switch."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import STATE_OFF, STATE_ON, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util import dt as dt_util

from . import HomeSaldoConfigEntry
from .entity import HomeSaldoComponentEntity, HomeSaldoHubEntity

# Nothing polls: HomeSaldo pushes its own state, so no limit on parallel updates.
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomeSaldoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    runtime = entry.runtime_data
    async_add_entities([ActiveSwitch(runtime, "active"), HolidaySwitch(runtime, "holiday")])
    for component in runtime.components.values():
        async_add_entities(
            [SimulationSwitch(runtime, component, "simulation")],
            config_subentry_id=component.subentry_id,
        )


class SimulationSwitch(HomeSaldoComponentEntity, SwitchEntity, RestoreEntity):
    _attr_entity_category = EntityCategory.CONFIG
    """New components start in simulation; nothing switches until you turn this off."""

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        # Only an explicit 'off' makes a component live. Anything else stays safe.
        self.component.simulation = not (last is not None and last.state == STATE_OFF)

    @property
    def is_on(self) -> bool:
        return self.component.simulation

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._async_set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._async_set(False)

    async def _async_set(self, simulation: bool) -> None:
        # Simulation is a trial: it starts counting days and decisions afresh.
        if simulation and not self.component.simulation:
            self.component.sim_since = dt_util.now().date().isoformat()
            self.component.sim_decisions = 0
        elif not simulation:
            if self.component.simulation:
                self.runtime.take_over(self.component)
            self.component.sim_since = None
            self.component.sim_decisions = 0
        self.component.simulation = simulation
        self.component.simulated_on = None
        await self.runtime.async_evaluate()


class ActiveSwitch(HomeSaldoHubEntity, SwitchEntity, RestoreEntity):
    """HomeSaldo as a whole: off means it steps back and touches nothing."""

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        self.runtime.active = not (last is not None and last.state == STATE_OFF)

    @property
    def is_on(self) -> bool:
        return self.runtime.active

    async def async_turn_on(self, **kwargs: Any) -> None:
        self.runtime.active = True
        await self.runtime.async_evaluate()

    async def async_turn_off(self, **kwargs: Any) -> None:
        self.runtime.active = False
        await self.runtime.async_evaluate()


class HolidaySwitch(HomeSaldoHubEntity, SwitchEntity, RestoreEntity):
    """On holiday: appliances without "Keep going on holiday" are left alone."""

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        self.runtime.holiday_on = last is not None and last.state == STATE_ON

    @property
    def is_on(self) -> bool:
        return self.runtime.holiday_on

    async def async_turn_on(self, **kwargs: Any) -> None:
        self.runtime.holiday_on = True
        await self.runtime.async_evaluate()

    async def async_turn_off(self, **kwargs: Any) -> None:
        self.runtime.holiday_on = False
        await self.runtime.async_evaluate()
