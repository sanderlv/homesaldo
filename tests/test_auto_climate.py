"""Automatic: the same air conditioners heat a cold room and cool a warm one."""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from custom_components.homesaldo.runtime import HomeSaldoRuntime

from .test_init import _setup
from .test_paths import _add, _record

UNIT = "climate.office"
DATA = {
    "component_type": "climate_load", "target_entities": [UNIT], "hvac_mode": "auto",
    "min_on_minutes": 0, "min_off_minutes": 0,
}


def _unit(hass: HomeAssistant, room: float | None, state: str = "off", temperature: float = 21) -> None:
    hass.states.async_set(UNIT, state, {
        "temperature": temperature, "current_temperature": room, "hvac_modes": ["off", "cool", "heat"],
    })


async def _live(hass: HomeAssistant, room: float | None, **extra: Any):
    _unit(hass, room)
    entry = await _setup(hass, solar_w="4000")
    runtime, airco = await _add(hass, entry, "Office", {**DATA, **extra})
    calls: list[tuple[str, dict[str, Any]]] = []
    _record(hass, "climate", "set_temperature", calls)
    _record(hass, "climate", "set_hvac_mode", calls)
    airco.simulation = False
    return runtime, airco, calls, entry


async def test_a_cold_room_is_heated(hass: HomeAssistant) -> None:
    runtime, airco, calls, _ = await _live(hass, 17.0)
    await runtime.async_evaluate()
    assert airco.direction == "heat" and airco.active
    assert ("climate.set_hvac_mode", {"entity_id": UNIT, "hvac_mode": "heat"}) in calls
    assert ("climate.set_temperature", {"entity_id": UNIT, "temperature": 20.0, "hvac_mode": "heat"}) in calls
    assert airco.reason.endswith("Heating to 20.0 °C.") or "Heating to 20" in airco.reason


async def test_a_warm_room_is_cooled(hass: HomeAssistant) -> None:
    runtime, airco, calls, _ = await _live(hass, 26.0)
    await runtime.async_evaluate()
    assert airco.direction == "cool" and airco.active
    assert ("climate.set_temperature", {"entity_id": UNIT, "temperature": 23.0, "hvac_mode": "cool"}) in calls


async def test_in_between_or_unknown_nothing_happens(hass: HomeAssistant) -> None:
    runtime, airco, calls, _ = await _live(hass, 22.0)
    await runtime.async_evaluate()
    assert not calls and airco.last_decision.reason == "inside_between"
    _unit(hass, None)
    await runtime.async_evaluate()
    assert not calls and airco.last_decision.reason == "room_unknown"


async def test_the_two_setpoints_never_cross(hass: HomeAssistant) -> None:
    runtime, airco, calls, _ = await _live(hass, 17.0)
    airco.rules["heat_setpoint"] = 28.0
    await runtime.async_evaluate()
    assert ("climate.set_temperature", {"entity_id": UNIT, "temperature": 24.0, "hvac_mode": "heat"}) in calls


async def test_on_holiday_only_against_a_cold_or_hot_house(hass: HomeAssistant) -> None:
    runtime, airco, calls, entry = await _live(hass, 18.0, holiday_keep=True)
    hass.states.async_set("switch.homesaldo_holiday", "on")
    runtime.holiday_on = True
    await runtime.async_evaluate()
    assert not calls and airco.last_decision.reason == "inside_between"
    _unit(hass, 14.0)
    await runtime.async_evaluate()
    assert airco.direction == "heat"
    assert ("climate.set_temperature", {"entity_id": UNIT, "temperature": 16.0, "hvac_mode": "heat"}) in calls
    assert "On holiday: heats below 16.0 °C" in airco.reason


async def test_direction_survives_a_restart(hass: HomeAssistant) -> None:
    runtime, airco, _, _ = await _live(hass, 17.0)
    await runtime.async_evaluate()
    stored = runtime._running_state()
    airco.auto_direction, airco.active, airco.snapshot = "cool", False, {}
    runtime._restore_running(stored)
    assert airco.direction == "heat" and airco.active


async def test_changing_over_leaves_no_cooling_numbers_behind(hass: HomeAssistant) -> None:
    runtime, airco, _, _ = await _live(hass, 22.0, hvac_mode="heat", holiday_temp=27.0)
    assert runtime.holiday_temp(airco) == airco.rules["setpoint"]  # not the 27 of cooling
    airco.rules["inside_limit"] = 24.0
    runtime._restore_running({airco.subentry_id: {"hvac": "cool"}})
    assert airco.rules["inside_limit"] == 19.0


async def test_old_low_holiday_temperature_still_counts_for_heating(hass: HomeAssistant) -> None:
    runtime, airco, _, _ = await _live(hass, 22.0, hvac_mode="heat", holiday_temp=15.0)
    assert runtime.holiday_temp(airco) == 15.0


async def test_the_numbers_follow_the_setting(hass: HomeAssistant) -> None:
    runtime, airco, _, entry = await _live(hass, 22.0)
    registry = er.async_get(hass)

    def number(key: str, sid: str) -> str | None:
        return registry.async_get_entity_id("number", "homesaldo", f"{sid}_{key}")

    assert number("heat_limit", airco.subentry_id) and not number("setpoint", airco.subentry_id)
    subentry = entry.subentries[airco.subentry_id]
    hass.config_entries.async_update_subentry(entry, subentry, data={**subentry.data, "hvac_mode": "cool"})
    await hass.async_block_till_done()
    assert number("setpoint", airco.subentry_id) and not number("heat_limit", airco.subentry_id)


async def test_going_live_takes_over_a_switch_that_is_already_on(hass: HomeAssistant) -> None:
    hass.states.async_set("switch.plug", "on")
    entry = await _setup(hass, solar_w="0")
    runtime, boiler = await _add(hass, entry, "Plug", {"component_type": "switch_load", "target_entity": "switch.plug"})
    switch = er.async_get(hass).async_get_entity_id("switch", "homesaldo", f"{boiler.subentry_id}_simulation")
    await hass.services.async_call("switch", "turn_off", {"entity_id": switch}, blocking=True)
    assert boiler.switched_on and boiler.last_decision.reason != "someone_else_on"
    calls: list[tuple[str, dict[str, Any]]] = []
    _record(hass, "switch", "turn_off", calls)
    boiler.rules["off_delay"] = 0
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert ("switch.turn_off", {"entity_id": "switch.plug"}) in calls


async def test_a_switch_turned_on_later_is_still_left_alone(hass: HomeAssistant) -> None:
    hass.states.async_set("switch.plug", "off")
    entry = await _setup(hass, solar_w="0")
    runtime, boiler = await _add(hass, entry, "Plug", {"component_type": "switch_load", "target_entity": "switch.plug"})
    boiler.simulation = False
    hass.states.async_set("switch.plug", "on")
    await runtime.async_evaluate()
    assert boiler.last_decision.reason == "someone_else_on"
