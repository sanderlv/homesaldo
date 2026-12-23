"""What could go wrong in a real house: sensors that go away, slow or lost commands, people, and restarts.

HomeSaldo switches real appliances, so each of these must end with nothing left on because of it.
"""

from __future__ import annotations

import asyncio
from datetime import timedelta
from typing import Any
from unittest.mock import patch

import pytest
from homeassistant.config_entries import ConfigSubentryData
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.homesaldo.const import DOMAIN, SUBENTRY_COMPONENT

W = {"unit_of_measurement": "W"}
ALL_DAY = {"window_start": "00:00:00", "window_end": "00:00:00"}


class House:
    """A small house with switches and climate units that really change state (or not, when told so)."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.calls: list[tuple[str, str, Any]] = []
        self.deaf: set[str] = set()  # these get the command, but never change
        self.wait: asyncio.Event | None = None

        async def switch(call: Any) -> None:
            entity_id = call.data["entity_id"]
            entity_id = entity_id if isinstance(entity_id, str) else entity_id[0]
            self.calls.append((entity_id, call.service, None))
            if entity_id not in self.deaf:
                hass.states.async_set(entity_id, "on" if call.service == "turn_on" else "off")

        async def climate(call: Any) -> None:
            entity_id = call.data["entity_id"]
            value = call.data.get("hvac_mode") if call.service == "set_hvac_mode" else call.data.get("temperature")
            self.calls.append((entity_id, call.service, value))
            if self.wait is not None:
                await self.wait.wait()
            state = hass.states.get(entity_id)
            attributes = dict(state.attributes)
            mode = call.data.get("hvac_mode") or state.state
            if call.service == "set_temperature":
                attributes["temperature"] = call.data["temperature"]
            if entity_id not in self.deaf:
                hass.states.async_set(entity_id, mode, attributes)

        for service in ("turn_on", "turn_off"):
            hass.services.async_register("input_boolean", service, switch)
        for service in ("set_temperature", "set_hvac_mode"):
            hass.services.async_register("climate", service, climate)

    def last(self, entity_id: str) -> tuple[str, Any] | None:
        return next(((s, v) for e, s, v in reversed(self.calls) if e == entity_id), None)


async def start(hass: HomeAssistant, parts: list[tuple[str, dict[str, Any]]], solar: str = "4000", grid: str = "0", **sources: Any) -> Any:
    """HomeSaldo with these appliances, live and past its first two minutes."""
    hass.states.async_set("sensor.solar", solar, W)
    hass.states.async_set("sensor.grid", grid, W)
    entry = MockConfigEntry(
        domain=DOMAIN, title="HomeSaldo", unique_id=DOMAIN,
        data={"solar_sensors": ["sensor.solar"], "grid_sensor": "sensor.grid", "grid_import_positive": True,
              "control_signal": "solar_power", **sources},
        subentries_data=[
            ConfigSubentryData(data={**ALL_DAY, **data}, subentry_type=SUBENTRY_COMPONENT, title=title, unique_id=None)
            for title, data in parts
        ],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    live(entry)
    return entry


def live(entry: Any) -> None:
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=30)
    for component in runtime.components.values():
        component.simulation = False


def part(entry: Any, name: str) -> Any:
    return next(c for c in entry.runtime_data.components.values() if c.name == name)


def later(component: Any, minutes: float = 60) -> None:
    """As if the last change was this long ago."""
    then = dt_util.now() - timedelta(minutes=minutes)
    if component.memory.last_change:
        component.memory.last_change = then
    if component.asked_at:
        component.asked_at = then


BOILER = ("Boiler", {"target_entity": "input_boolean.boiler", "nominal_power_kw": 1.5})
AIRCOS = ("Aircos", {"component_type": "climate_load", "target_entities": ["climate.one", "climate.two"], "hvac_mode": "cool"})


def aircos(hass: HomeAssistant, mode: str = "off", temperature: float = 25) -> None:
    for name in ("one", "two"):
        hass.states.async_set(f"climate.{name}", mode, {"temperature": temperature, "current_temperature": 28, "min_temp": 18, "max_temp": 30})


async def test_sun_sensor_gone_does_not_leave_it_on(hass: HomeAssistant) -> None:
    house = House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    await runtime.async_evaluate()
    assert house.last("input_boolean.boiler") == ("turn_on", None)
    hass.states.async_set("sensor.solar", "unavailable")
    await runtime.async_evaluate()
    assert hass.states.get("input_boolean.boiler").state == "on"  # a short gap changes nothing
    later(boiler)
    boiler.memory.below_since = dt_util.now() - timedelta(hours=1)
    await runtime.async_evaluate()
    assert hass.states.get("input_boolean.boiler").state == "off"


async def test_end_of_the_window_counts_without_a_sun_sensor(hass: HomeAssistant) -> None:
    House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    await runtime.async_evaluate()
    now = dt_util.now()
    boiler.config["window_start"] = f"{now + timedelta(hours=1):%H:%M:%S}"
    boiler.config["window_end"] = f"{now + timedelta(hours=2):%H:%M:%S}"
    hass.states.async_set("sensor.solar", "unavailable")
    later(boiler)
    await runtime.async_evaluate()
    assert hass.states.get("input_boolean.boiler").state == "off"


async def test_two_rounds_at_once_do_not_forget_how_it_was(hass: HomeAssistant) -> None:
    house = House(hass)
    aircos(hass)
    entry = await start(hass, [AIRCOS])
    runtime, group = entry.runtime_data, part(entry, "Aircos")
    house.wait = asyncio.Event()
    first = hass.async_create_task(runtime.async_evaluate())
    await asyncio.sleep(0)
    second = hass.async_create_task(runtime.async_evaluate())
    await asyncio.sleep(0.01)
    house.wait.set()
    await asyncio.gather(first, second)
    assert {before["hvac_mode"] for before in group.snapshot.values()} == {"off"}


async def test_one_air_conditioner_changed_leaves_the_others_in_hand(hass: HomeAssistant) -> None:
    house = House(hass)
    aircos(hass)
    entry = await start(hass, [AIRCOS])
    runtime, group = entry.runtime_data, part(entry, "Aircos")
    await runtime.async_evaluate()
    assert hass.states.get("climate.two").state == "cool"
    await runtime.async_evaluate()
    later(group)
    state = hass.states.get("climate.one")
    hass.states.async_set("climate.one", "off", state.attributes)  # someone turns one off
    await runtime.async_evaluate()
    # The sun goes: the other one goes off too, and the first is not touched again.
    house.calls.clear()
    hass.states.async_set("sensor.solar", "0", W)
    group.memory.below_since = dt_util.now() - timedelta(hours=1)
    later(group)
    await runtime.async_evaluate()
    assert hass.states.get("climate.two").state == "off"
    assert house.last("climate.one") is None
    # Sun again today: only the other one starts.
    hass.states.async_set("sensor.solar", "4000", W)
    later(group)
    await runtime.async_evaluate()
    assert hass.states.get("climate.two").state == "cool" and hass.states.get("climate.one").state == "off"


async def test_export_signal_after_a_restart_keeps_its_own_power(hass: HomeAssistant) -> None:
    House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER], grid="-2000", control_signal="grid_export")
    runtime = entry.runtime_data
    await runtime.async_evaluate()
    hass.states.async_set("sensor.grid", "-500", W)
    await runtime.async_evaluate()
    assert runtime.signal_kw == 2.0
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    live(entry)
    await entry.runtime_data.async_evaluate()
    assert entry.runtime_data.signal_kw == 2.0


async def test_export_signal_does_not_count_the_washer_twice(hass: HomeAssistant) -> None:
    House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    hass.states.async_set("sensor.washer", "2000", W)
    washer = ("Washer", {"component_type": "notify_load", "power_sensors": ["sensor.washer"]})
    entry = await start(hass, [BOILER, washer], grid="-1800", control_signal="grid_export")
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    runtime.order = [part(entry, "Washer").subentry_id, boiler.subentry_id]
    await runtime.async_evaluate()
    # 1.8 kW still goes to the grid with the washer running, so all of it is there for the boiler.
    assert hass.states.get("input_boolean.boiler").state == "on"


async def test_removing_an_appliance_switches_it_off(hass: HomeAssistant) -> None:
    House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    await entry.runtime_data.async_evaluate()
    assert hass.states.get("input_boolean.boiler").state == "on"
    hass.config_entries.async_remove_subentry(entry, part(entry, "Boiler").subentry_id)
    await hass.async_block_till_done()
    assert hass.states.get("input_boolean.boiler").state == "off"


async def test_another_switch_for_an_appliance_puts_the_old_one_off(hass: HomeAssistant) -> None:
    House(hass)
    for name in ("boiler", "other"):
        hass.states.async_set(f"input_boolean.{name}", "off")
    entry = await start(hass, [BOILER])
    await entry.runtime_data.async_evaluate()
    subentry = next(iter(entry.subentries.values()))
    hass.config_entries.async_update_subentry(entry, subentry, data={**subentry.data, "target_entity": "input_boolean.other"})
    await hass.async_block_till_done()
    assert hass.states.get("input_boolean.boiler").state == "off"
    # The new one starts afresh: on, because there is sun, and HomeSaldo's own.
    assert part(entry, "Boiler").switched_on is (hass.states.get("input_boolean.other").state == "on")


async def test_back_to_simulation_switches_it_off(hass: HomeAssistant) -> None:
    House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    await entry.runtime_data.async_evaluate()
    simulation = next(s.entity_id for s in hass.states.async_all("switch") if s.entity_id.endswith("boiler_simulation"))
    await hass.services.async_call("switch", "turn_on", {"entity_id": simulation}, blocking=True)
    assert hass.states.get("input_boolean.boiler").state == "off"


async def test_homesaldo_off_puts_back_first(hass: HomeAssistant) -> None:
    house = House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime = entry.runtime_data
    await runtime.async_evaluate()
    await hass.services.async_call("switch", "turn_off", {"entity_id": "switch.homesaldo_active"}, blocking=True)
    assert hass.states.get("input_boolean.boiler").state == "off"
    house.calls.clear()
    hass.states.async_set("input_boolean.boiler", "on")  # yours from now on
    await runtime.async_evaluate()
    assert house.calls == []


async def test_a_slow_switch_is_not_someone_else(hass: HomeAssistant) -> None:
    house = House(hass)
    house.deaf = {"input_boolean.boiler"}
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    await runtime.async_evaluate()
    await runtime.async_evaluate()  # its state still says off
    assert boiler.hands_off_day is None and boiler.switched_on
    # It never came on: the command got lost, so it is simply tried again.
    later(boiler)
    await runtime.async_evaluate()
    assert boiler.hands_off_day is None
    assert [c[1] for c in house.calls] == ["turn_on", "turn_on"]


async def test_a_lost_off_is_tried_again(hass: HomeAssistant) -> None:
    house = House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    house.deaf = {"input_boolean.boiler"}
    hass.states.async_set("sensor.solar", "0", W)
    boiler.memory.below_since = dt_util.now() - timedelta(hours=1)
    later(boiler)
    await runtime.async_evaluate()
    assert house.last("input_boolean.boiler") == ("turn_off", None)
    house.deaf = set()
    for _ in range(3):
        later(boiler)
        await runtime.async_evaluate()
    assert hass.states.get("input_boolean.boiler").state == "off"


async def test_night_without_inverter_is_no_sun(hass: HomeAssistant) -> None:
    """An inverter that sleeps at night: that is no sun, not an unknown amount."""
    House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER], solar="unavailable", grid="400")
    runtime = entry.runtime_data
    await runtime.async_evaluate()
    assert runtime.solar_kw is None and runtime.house_kw is None
    with patch("custom_components.homesaldo.runtime.is_up", return_value=False):
        await runtime.async_evaluate()
    assert runtime.solar_kw == 0 and runtime.house_kw == 0.4
    assert part(entry, "Boiler").last_decision.reason == "off_too_little_sun"


async def test_power_cut_is_not_someone_else(hass: HomeAssistant) -> None:
    House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    hass.states.async_set("input_boolean.boiler", "unavailable")
    hass.states.async_set("input_boolean.boiler", "off")
    await hass.async_block_till_done()
    later(boiler)
    await runtime.async_evaluate()
    assert boiler.hands_off_day is None and hass.states.get("input_boolean.boiler").state == "on"


async def test_a_slow_thermostat_is_not_someone_else(hass: HomeAssistant) -> None:
    house = House(hass)
    house.deaf = {"climate.one"}
    hass.states.async_set("climate.one", "heat", {"temperature": 20, "current_temperature": 20})
    entry = await start(hass, [("Heat pump", {"component_type": "heatpump_load", "target_entities": ["climate.one"]})])
    runtime, pump = entry.runtime_data, part(entry, "Heat pump")
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert pump.active and pump.hands_off_day is None


async def test_no_second_start_without_a_ready_sensor(hass: HomeAssistant) -> None:
    House(hass)
    hass.states.async_set("input_boolean.washer", "off")
    presses: list[Any] = []
    hass.services.async_register("script", "turn_on", lambda call: presses.append(call))
    hass.states.async_set("binary_sensor.washer", "off")
    washer = ("Washer", {"component_type": "notify_load", "start_entity": "script.washer", "busy_sensor": "binary_sensor.washer"})
    entry = await start(hass, [washer])
    runtime, machine = entry.runtime_data, part(entry, "Washer")
    machine.rules["steady_minutes"] = 0
    await runtime.async_evaluate()
    assert len(presses) == 1
    # Home Assistant restarts before the machine says it runs: not pressed again.
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    live(entry)
    runtime, machine = entry.runtime_data, part(entry, "Washer")
    machine.rules["steady_minutes"] = 0
    await runtime.async_evaluate()
    assert len(presses) == 1
    hass.states.async_set("binary_sensor.washer", "on")
    await runtime.async_evaluate()
    hass.states.async_set("binary_sensor.washer", "off")
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert len(presses) == 1  # it ran today


async def test_full_charge_ends_when_the_car_leaves_during_a_gap(hass: HomeAssistant) -> None:
    House(hass)
    hass.states.async_set("sensor.level", "50", {"unit_of_measurement": "%"})
    hass.states.async_set("select.mode", "solar", {"options": ["solar", "default"]})
    hass.states.async_set("binary_sensor.plug", "on")
    hass.services.async_register("select", "select_option", lambda call: None)
    car = ("Car", {"component_type": "ev_load", "level_sensor": "sensor.level", "mode_select": "select.mode", "plug_sensor": "binary_sensor.plug"})
    entry = await start(hass, [car])
    runtime, auto = entry.runtime_data, part(entry, "Car")
    await runtime.async_evaluate()
    auto.mode = "full"
    assert not runtime._revert_midnight_modes()  # until the car leaves, not until midnight
    for state in ("unavailable", "off"):
        hass.states.async_set("binary_sensor.plug", state)
        await runtime.async_evaluate()
    assert auto.mode == "auto"


async def test_simulation_adds_nothing_when_it_really_runs(hass: HomeAssistant) -> None:
    House(hass)
    hass.states.async_set("input_boolean.boiler", "on")
    entry = await start(hass, [BOILER], grid="-2000")
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    boiler.simulation = True
    boiler.simulated_on = True
    runtime._last_account = dt_util.now() - timedelta(minutes=5)
    await runtime.async_evaluate()
    assert runtime.today.appliances[boiler.subentry_id]["kwh"] > 0
    assert runtime.today.simulated.get(boiler.subentry_id, {}).get("sun", 0) == 0


async def test_grid_meter_gone_does_not_count_wrong_energy(hass: HomeAssistant) -> None:
    House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime = entry.runtime_data
    before = dict(runtime.today.totals)
    hass.states.async_set("sensor.grid", "unavailable")
    runtime._last_account = dt_util.now() - timedelta(minutes=5)
    await runtime.async_evaluate()
    assert runtime.today.totals == before


async def test_setpoint_stays_within_what_the_unit_can(hass: HomeAssistant) -> None:
    house = House(hass)
    aircos(hass)
    entry = await start(hass, [("Aircos", {**AIRCOS[1], "buffer_degrees": 3})], solar="8000")
    runtime, group = entry.runtime_data, part(entry, "Aircos")
    group.rules["setpoint"] = 19.0
    await runtime.async_evaluate()
    group.buffer_since = dt_util.now() - timedelta(hours=1)
    await runtime.async_evaluate()
    assert group.buffer_on and house.last("climate.one") == ("set_temperature", 18)
    later(group)
    await runtime.async_evaluate()
    assert group.active and group.hands_off_day is None


async def test_nothing_to_start_when_the_units_are_away(hass: HomeAssistant) -> None:
    House(hass)
    aircos(hass)
    for name in ("one", "two"):
        hass.states.async_set(f"climate.{name}", "unavailable")
    entry = await start(hass, [AIRCOS])
    runtime, group = entry.runtime_data, part(entry, "Aircos")
    await runtime.async_evaluate()
    assert not group.active and not group.history
    aircos(hass)
    await runtime.async_evaluate()
    assert group.active and hass.states.get("climate.one").state == "cool"


async def test_units_that_were_off_get_their_own_temperature_back(hass: HomeAssistant) -> None:
    House(hass)
    aircos(hass, temperature=25)
    entry = await start(hass, [AIRCOS])
    runtime, group = entry.runtime_data, part(entry, "Aircos")
    await runtime.async_evaluate()
    assert hass.states.get("climate.one").attributes["temperature"] == 23
    hass.states.async_set("sensor.solar", "0", W)
    group.memory.below_since = dt_util.now() - timedelta(hours=1)
    later(group)
    await runtime.async_evaluate()
    state = hass.states.get("climate.one")
    assert state.state == "off" and state.attributes["temperature"] == 25


async def test_night_does_not_cool_a_cool_room_or_call_a_dead_switch(hass: HomeAssistant) -> None:
    house = House(hass)
    aircos(hass)
    for name in ("one", "two"):
        hass.states.async_set(f"climate.{name}", "off", {"temperature": 25, "current_temperature": 19})
    hass.states.async_set("input_boolean.boiler", "unavailable")
    entry = await start(
        hass, [("Aircos", {**AIRCOS[1], "use_night_remainder": True}), ("Boiler", {**BOILER[1], "use_night_remainder": True})], solar="0"
    )
    runtime = entry.runtime_data
    runtime._read_night = lambda now: None
    runtime.night = (True, "night_active", {"start": dt_util.now().time(), "sunrise": dt_util.now().time(), "soc": 70, "keep": 30})
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert house.calls == []
    assert not part(entry, "Boiler").history


@pytest.mark.parametrize("state, unit, busy", [("60", "min", None), ("0.2", "kW", True), ("20", "W", False), ("0.3", None, True)])
async def test_busy_only_from_a_power(state: str, unit: str | None, busy: bool | None) -> None:
    from custom_components.homesaldo.engine import busy_from

    assert busy_from(state, unit) is busy


async def test_energy_is_saved_while_running(hass: HomeAssistant, hass_storage: dict[str, Any], freezer: Any) -> None:
    from pytest_homeassistant_custom_component.common import async_fire_time_changed

    House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    del entry
    hass_storage.pop("homesaldo.energy", None)
    for _ in range(40):
        freezer.tick(30)
        async_fire_time_changed(hass)
        await hass.async_block_till_done()
    assert "homesaldo.energy" in hass_storage  # a power cut loses minutes, not the day


# ---------- slow and unreachable devices ----------


async def test_a_device_that_never_answers_does_not_stop_the_rest(hass: HomeAssistant) -> None:
    """The boiler's cloud hangs: the heater still gets its turn, and a late answer is still HomeSaldo's."""
    house = House(hass)
    for name in ("boiler", "heater"):
        hass.states.async_set(f"input_boolean.{name}", "off")
    answer = asyncio.Event()

    async def hang(call: Any) -> None:
        await answer.wait()
        hass.states.async_set("cover.slow", "on")

    hass.services.async_register("cover", "turn_on", hang)
    hass.states.async_set("cover.slow", "off")
    entry = await start(hass, [("Slow", {"target_entity": "cover.slow", "nominal_power_kw": 1}),
                               ("Heater", {"target_entity": "input_boolean.heater", "nominal_power_kw": 1})])
    runtime, slow = entry.runtime_data, part(entry, "Slow")
    with patch("custom_components.homesaldo.runtime.DEVICE_TIMEOUT", 0.01):
        await runtime.async_evaluate()
    assert house.last("input_boolean.heater") == ("turn_on", None)
    assert slow.failing and "no answer" in slow.reason
    answer.set()
    await hass.async_block_till_done()
    await runtime.async_evaluate()
    assert slow.switched_on and slow.seen_on and slow.last_decision.reason != "someone_else_on"


async def test_the_timer_skips_a_round_that_still_runs(hass: HomeAssistant) -> None:
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime = entry.runtime_data
    async with runtime._lock:
        with patch.object(runtime, "_async_round") as again:
            await runtime._async_tick(dt_util.utcnow())
    again.assert_not_called()


async def test_a_switch_that_is_away_gets_no_commands(hass: HomeAssistant) -> None:
    house = House(hass)
    hass.states.async_set("input_boolean.boiler", "unavailable")
    entry = await start(hass, [BOILER])
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    await runtime.async_set_mode(boiler, "on")
    await runtime.async_evaluate()
    assert house.calls == [] and not boiler.history
    assert boiler.reason == "The device cannot be reached."


async def test_back_on_after_a_lost_off_when_the_sun_returns(hass: HomeAssistant) -> None:
    """The off got lost and the sun is back: it simply stays on, and off by hand still counts as yours."""
    house = House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    await runtime.async_evaluate()
    house.deaf = {"input_boolean.boiler"}
    hass.states.async_set("sensor.solar", "0", W)
    boiler.memory.below_since = dt_util.now() - timedelta(hours=1)
    later(boiler)
    await runtime.async_evaluate()
    assert boiler.off_pending and runtime._running_state()[boiler.subentry_id]["off_pending"]
    hass.states.async_set("sensor.solar", "4000", W)
    later(boiler)
    await runtime.async_evaluate()
    assert boiler.switched_on and not boiler.off_pending
    hass.states.async_set("input_boolean.boiler", "off")
    await runtime.async_evaluate()
    assert boiler.last_decision.reason == "hands_off"


async def test_you_switch_it_on_right_after_homesaldo_put_it_off(hass: HomeAssistant) -> None:
    house = House(hass)
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    await runtime.async_evaluate()
    hass.states.async_set("sensor.solar", "0", W)
    boiler.memory.below_since = dt_util.now() - timedelta(hours=1)
    later(boiler)
    await runtime.async_evaluate()
    assert house.last("input_boolean.boiler") == ("turn_off", None)
    hass.states.async_set("input_boolean.boiler", "on")  # before the next round
    later(boiler)
    await runtime.async_evaluate()
    assert boiler.last_decision.reason == "someone_else_on"
    assert hass.states.get("input_boolean.boiler").state == "on"


async def test_holiday_waits_for_a_switch_that_is_away(hass: HomeAssistant) -> None:
    from homeassistant.helpers import entity_registry as er

    house = House(hass)
    registered = er.async_get(hass).async_get_or_create("input_boolean", "test", "boiler", suggested_object_id="boiler")
    assert registered.entity_id == "input_boolean.boiler"
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    await runtime.async_evaluate()
    house.calls.clear()
    hass.states.async_set("input_boolean.boiler", "unavailable")
    runtime.holiday_on = True
    await runtime.async_evaluate()
    assert house.calls == [] and boiler.switched_on
    hass.states.async_set("input_boolean.boiler", "on")
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert house.calls == [("input_boolean.boiler", "turn_off", None)]
    # Asked, lost, and asked once more after a while; one line in the logbook.
    hass.states.async_set("input_boolean.boiler", "on")
    boiler.off_pending = True
    house.deaf = {"input_boolean.boiler"}
    later(boiler)
    lines = len(boiler.history)
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert len(house.calls) == 2 and len(boiler.history) == lines
    hass.states.async_set("input_boolean.boiler", "off")
    await runtime.async_evaluate()
    assert not runtime._in_hand(boiler)


async def test_putting_back_an_air_conditioner_waits_until_it_is_there(hass: HomeAssistant) -> None:
    from homeassistant.helpers import entity_registry as er

    House(hass)
    er.async_get(hass).async_get_or_create("climate", "test", "one", suggested_object_id="one")
    aircos(hass)
    entry = await start(hass, [AIRCOS])
    runtime, group = entry.runtime_data, part(entry, "Aircos")
    await runtime.async_evaluate()
    cooling = hass.states.get("climate.one")
    hass.states.async_set("climate.one", "unavailable")
    runtime.active = False
    await runtime.async_evaluate()
    assert list(group.snapshot) == ["climate.one"] and hass.states.get("climate.two").state == "off"
    hass.states.async_set("climate.one", cooling.state, cooling.attributes)
    await runtime.async_evaluate()
    assert hass.states.get("climate.one").state == "off" and not group.active
    assert "HomeSaldo off" in group.history[0]["reason"]


async def test_a_unit_that_never_started_is_tried_again(hass: HomeAssistant) -> None:
    """One unit ignores the start, one runs at a temperature of its own: neither counts as someone else."""
    house = House(hass)
    house.deaf = {"climate.one", "climate.two"}
    aircos(hass)
    entry = await start(hass, [AIRCOS])
    runtime, group = entry.runtime_data, part(entry, "Aircos")
    await runtime.async_evaluate()
    hass.states.async_set("climate.two", "cool", hass.states.get("climate.two").attributes)
    later(group, 5)
    await runtime.async_evaluate()
    assert set(group.snapshot) == {"climate.one", "climate.two"}  # some ask their cloud every few minutes
    later(group, 11)
    await runtime.async_evaluate()
    assert set(group.snapshot) == {"climate.two"} and group.snapshot["climate.two"]["kept"] == 25
    assert group.hands_off_day is None and "did not respond" in group.reason
    await runtime.async_evaluate()
    assert set(group.snapshot) == {"climate.two"} and "did not respond" not in group.reason
    # Another temperature, by hand: that is someone.
    hass.states.async_set("climate.two", "cool", {**hass.states.get("climate.two").attributes, "temperature": 20})
    await runtime.async_evaluate()
    assert not group.active and group.last_decision.reason == "hands_off"


async def test_one_thermostat_changed_leaves_the_other_raised(hass: HomeAssistant) -> None:
    House(hass)
    for name in ("one", "two"):
        hass.states.async_set(f"climate.{name}", "heat", {"temperature": 20, "current_temperature": 20, "friendly_name": name.title()})
    entry = await start(hass, [("Heat pump", {"component_type": "heatpump_load", "target_entities": ["climate.one", "climate.two"]})])
    runtime, pump = entry.runtime_data, part(entry, "Heat pump")
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    later(pump)
    hass.states.async_set("climate.one", "heat", {"temperature": 18, "current_temperature": 20, "friendly_name": "One"})
    await runtime.async_evaluate()
    assert list(pump.snapshot) == ["climate.two"] and pump.history[0]["reason"].startswith("One was changed")
    # Kept over a restart, for today.
    assert runtime._running_state()[pump.subentry_id]["units_left"] == ["climate.one"]
    hass.states.async_set("sensor.solar", "0", W)
    pump.memory.below_since = dt_util.now() - timedelta(hours=1)
    later(pump)
    await runtime.async_evaluate()
    assert hass.states.get("climate.two").attributes["temperature"] == 20
    assert hass.states.get("climate.one").attributes["temperature"] == 18
    # A tap on Automatic takes both back in hand.
    await runtime.async_set_mode(pump, "auto")
    assert pump.units == ["climate.one", "climate.two"]


# ---------- the charger, settings that change ----------


CAR = ("Car", {"component_type": "ev_load", "level_sensor": "sensor.level", "mode_select": "select.mode",
               "solar_option": "solar", "full_option": "fast", "charge_switch": "switch.charge",
               "plug_sensor": "binary_sensor.plug", "window_start": "00:00:00", "window_end": "00:00:01"})


async def with_charger(hass: HomeAssistant, level: str = "50") -> tuple[Any, Any, list[str], list[str]]:
    """A car at a charger that really changes its mode, and may be told to charge or not."""
    chosen: list[str] = []
    allowed: list[str] = []
    hass.states.async_set("sensor.level", level, {"unit_of_measurement": "%"})
    hass.states.async_set("select.mode", "eco")
    hass.states.async_set("switch.charge", "on")
    hass.states.async_set("binary_sensor.plug", "on")
    entry = await start(hass, [CAR])

    async def choose(call: Any) -> None:
        chosen.append(call.data["option"])
        hass.states.async_set("select.mode", call.data["option"])

    async def switch(call: Any) -> None:
        allowed.append(call.service)
        hass.states.async_set("switch.charge", "on" if call.service == "turn_on" else "off")

    hass.services.async_register("select", "select_option", choose)
    for service in ("turn_on", "turn_off"):
        hass.services.async_register("switch", service, switch)
    await entry.runtime_data.async_evaluate()
    return entry.runtime_data, part(entry, "Car"), chosen, allowed


async def test_a_new_session_checks_the_charger_again(hass: HomeAssistant) -> None:
    runtime, auto, chosen, _allowed = await with_charger(hass)
    assert chosen == ["solar"]
    lines = len(auto.history)
    hass.states.async_set("binary_sensor.plug", "off")
    await runtime.async_evaluate()
    hass.states.async_set("binary_sensor.plug", "on")
    hass.states.async_set("select.mode", "eco")  # the charger starts each session its own way
    await runtime.async_evaluate()
    assert chosen == ["solar", "solar"] and len(auto.history) == lines
    # You choose another mode on the charger during the session: that stays.
    hass.states.async_set("select.mode", "eco")
    await runtime.async_evaluate()
    assert chosen == ["solar", "solar"]


async def test_left_alone_the_charger_may_charge_again(hass: HomeAssistant) -> None:
    runtime, auto, chosen, allowed = await with_charger(hass, level="99")
    assert allowed == ["turn_off"] and auto.ev_applied == "stop"
    await runtime.async_set_mode(auto, "leave")
    assert allowed == ["turn_off", "turn_on"] and chosen == ["solar"]
    # And HomeSaldo off does the same, once.
    auto.ev_applied_at = None
    await runtime.async_set_mode(auto, "auto")
    assert allowed[-1] == "turn_off"
    runtime.active = False
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert allowed == ["turn_off", "turn_on", "turn_off", "turn_on"]


async def test_a_charger_that_fails_is_tried_again(hass: HomeAssistant) -> None:
    from homeassistant.exceptions import HomeAssistantError

    runtime, auto, _chosen, _allowed = await with_charger(hass, level="99")
    with patch.object(runtime, "_async_ev_set", side_effect=HomeAssistantError("charger offline")):
        auto.ev_sync = True
        await runtime.async_evaluate()
        assert auto.failing and auto.ev_sync
        await runtime.async_set_mode(auto, "leave")
        assert auto.failing and auto.ev_applied == "stop"
    await runtime.async_evaluate()
    assert not auto.failing and auto.ev_applied is None


async def test_another_entity_id_is_the_same_device(hass: HomeAssistant) -> None:
    """The user renames the switch while it runs: it stays HomeSaldo's, and nothing is switched."""
    from homeassistant.helpers import entity_registry as er

    house = House(hass)
    registry = er.async_get(hass)
    registry.async_get_or_create("input_boolean", "test", "boiler", suggested_object_id="boiler")
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    await entry.runtime_data.async_evaluate()
    house.calls.clear()
    registry.async_update_entity("input_boolean.boiler", new_entity_id="input_boolean.warm")
    hass.states.async_set("input_boolean.warm", "on")
    await hass.async_block_till_done()
    boiler = part(entry, "Boiler")
    assert boiler.target_entity == "input_boolean.warm" and boiler.switched_on
    assert house.calls == []


async def test_one_air_conditioner_less_puts_only_that_one_back(hass: HomeAssistant) -> None:
    House(hass)
    aircos(hass)
    entry = await start(hass, [AIRCOS])
    await entry.runtime_data.async_evaluate()
    subentry = next(iter(entry.subentries.values()))
    hass.config_entries.async_update_subentry(entry, subentry, data={**subentry.data, "target_entities": ["climate.two"]})
    await hass.async_block_till_done()
    assert hass.states.get("climate.one").state == "off" and hass.states.get("climate.two").state == "cool"
    assert list(part(entry, "Aircos").snapshot) == ["climate.two"]


def test_what_a_unit_did() -> None:
    from custom_components.homesaldo.engine import unit_answer

    minute = timedelta(minutes=1)

    def look(since: Any, seen: bool, mode: str, temperature: float | None, before: str = "off", step: float = 0) -> str:
        return unit_answer(since, seen, mode, temperature, "cool", 23, before, [25], step)

    assert look(minute, False, "cool", 23) == "done"
    assert look(minute, False, "cool", 23.5, step=1) == "done"  # rounds to its own step
    assert look(minute, False, "heat", 19) == "waiting"  # on its way
    assert look(5 * minute, False, "off", 25) == "waiting"  # some only ask their cloud every few minutes
    assert look(11 * minute, False, "off", 25) == "lost"
    assert look(11 * minute, False, "cool", 25) == "kept"
    assert look(11 * minute, False, "cool", 25, before="cool") == "lost"  # it already ran like this
    assert look(3 * minute, False, "heat", 19) == "changed"
    assert look(3 * minute, True, "off", 25) == "changed"
    assert look(None, True, "off", 25) == "changed"


async def test_both_air_conditioners_changed_one_after_the_other(hass: HomeAssistant) -> None:
    """First one, later the other: then all of it is left alone today."""
    House(hass)
    aircos(hass)
    entry = await start(hass, [AIRCOS])
    runtime, group = entry.runtime_data, part(entry, "Aircos")
    await runtime.async_evaluate()
    for name in ("one", "two"):
        await runtime.async_evaluate()
        later(group)
        hass.states.async_set(f"climate.{name}", "off", hass.states.get(f"climate.{name}").attributes)
        await runtime.async_evaluate()
    later(group)
    await runtime.async_evaluate()
    assert not group.active and group.last_decision.reason == "hands_off"
    assert hass.states.get("climate.one").state == hass.states.get("climate.two").state == "off"


async def test_a_lost_command_is_one_line_in_the_logbook(hass: HomeAssistant) -> None:
    house = House(hass)
    house.deaf = {"input_boolean.boiler"}
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    boiler.asked_at -= timedelta(minutes=3)
    await runtime.async_evaluate()
    assert boiler.reason.startswith("Enough sun, but") and boiler.reason.endswith("did not respond to the last command.")
    for _ in range(3):
        later(boiler)
        await runtime.async_evaluate()
    assert len(house.calls) == 4 and len(boiler.history) == 1
    house.deaf = set()
    later(boiler)
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert boiler.seen_on and "respond" not in boiler.reason


async def test_a_boiler_that_just_went_on_counts_until_its_meter_shows_it(hass: HomeAssistant) -> None:
    """Two boilers, sun for one: the second waits, also in the rounds in which the first one's meter still says 0."""
    House(hass)
    for name in ("boiler", "heater"):
        hass.states.async_set(f"input_boolean.{name}", "off")
        hass.states.async_set(f"sensor.{name}", "0", W)
    entry = await start(hass, [
        ("Boiler", {"target_entity": "input_boolean.boiler", "nominal_power_kw": 1.5, "power_sensors": ["sensor.boiler"]}),
        ("Heater", {"target_entity": "input_boolean.heater", "nominal_power_kw": 1.5, "power_sensors": ["sensor.heater"]}),
    ], solar="2000")
    runtime = entry.runtime_data
    for _ in range(3):
        await runtime.async_evaluate()
    assert hass.states.get("input_boolean.boiler").state == "on" and hass.states.get("input_boolean.heater").state == "off"


async def test_start_now_works_twice_on_a_day(hass: HomeAssistant) -> None:
    """No ready sensor and no busy sensor: by itself once a day, but Start now always presses."""
    hass.states.async_set("input_boolean.washer", "off")
    presses: list[Any] = []
    hass.services.async_register("script", "turn_on", lambda call: presses.append(call))
    entry = await start(hass, [("Washer", {"component_type": "notify_load", "start_entity": "script.washer"})])
    runtime, machine = entry.runtime_data, part(entry, "Washer")
    machine.rules["steady_minutes"] = 0
    await runtime.async_evaluate()
    machine.notify_memory.pressed_at -= timedelta(minutes=11)
    if machine.notify_memory.pressed_at.date() == dt_util.now().date():
        await runtime.async_evaluate()
        assert len(presses) == 1 and machine.last_decision.reason == "rs_pressed_today"
    await runtime.async_set_mode(machine, "on")
    assert len(presses) == 2


async def test_a_dutch_forecast_and_a_boiler_upstairs(hass: HomeAssistant) -> None:
    """Dutch entity ids: the forecast is found by what it is, and "boven" (upstairs) is not an oven."""
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er

    from custom_components.homesaldo import discover
    from custom_components.homesaldo.engine import PowerProfile
    from custom_components.homesaldo.forecast import day_forecast_sensors

    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER])
    registry = er.async_get(hass)
    registry.async_get_or_create("sensor", "forecast_solar", "x", suggested_object_id="geschatte_productie_vandaag",
                                 translation_key="energy_production_today")
    hass.states.async_set("sensor.geschatte_productie_vandaag", "12", {"unit_of_measurement": "kWh"})
    assert day_forecast_sensors(hass) == ["sensor.geschatte_productie_vandaag"]
    assert entry.runtime_data._forecast_total() == 12
    device = dr.async_get(hass).async_get_or_create(config_entry_id=entry.entry_id, identifiers={("test", "b")}, name="Boiler boven")
    for domain, name in (("switch", "boiler_boven"), ("sensor", "boiler_boven_power")):
        registry.async_get_or_create(domain, "test", name, suggested_object_id=name, device_id=device.id)
    hass.states.async_set("switch.boiler_boven", "off", {"friendly_name": "Boiler boven"})
    hass.states.async_set("sensor.boiler_boven_power", "0", W)
    fields = {name: 0.3 for name in PowerProfile.__dataclass_fields__}
    with patch.object(entry.runtime_data, "_async_history", return_value={"sensor.boiler_boven_power": [(0.0, 1.0)]}), \
            patch.object(discover, "learn_profile", return_value=PowerProfile(**fields)):
        found = await discover.async_discover(hass, entry.runtime_data)
    assert [c["type"] for c in found["candidates"]] == ["switch_load"]


async def test_a_sensor_you_took_out_stays_out(hass: HomeAssistant) -> None:
    """The battery from the first setup is sold: saved without it, it does not come back."""
    from custom_components.homesaldo.const import entry_sources

    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER], battery_soc_sensor="sensor.soc")
    assert entry.runtime_data.as_dict()["has_battery"]
    saved = {key: value for key, value in entry_sources(entry).items() if key != "battery_soc_sensor"}
    hass.config_entries.async_update_entry(entry, options=saved)
    await hass.async_block_till_done()
    assert not entry.runtime_data.as_dict()["has_battery"]


async def test_a_meter_that_is_away_is_an_attention_point(hass: HomeAssistant, freezer: Any) -> None:
    from custom_components.homesaldo.tips import collect_tips

    hass.states.async_set("sun.sun", "above_horizon", {"elevation": 40})
    hass.states.async_set("input_boolean.boiler", "off")
    entry = await start(hass, [BOILER], grid="unavailable")
    runtime = entry.runtime_data
    await runtime.async_evaluate()
    assert runtime.as_dict()["measured"] is False
    assert not [t for t in collect_tips(hass, runtime, set()) if t["id"].startswith("away:")]
    hass.states.async_set("sensor.solar", "unavailable")
    freezer.tick(timedelta(minutes=16))
    assert {t["id"] for t in collect_tips(hass, runtime, set()) if t["id"].startswith("away:")} == {"away:sensor.grid", "away:sensor.solar"}
    hass.states.async_set("sun.sun", "below_horizon", {"elevation": -4})  # an inverter that sleeps at night is fine
    assert [t["id"] for t in collect_tips(hass, runtime, set()) if t["id"].startswith("away:")] == ["away:sensor.grid"]


async def test_the_reason_says_how_much_is_left_and_who_has_the_rest(hass: HomeAssistant) -> None:
    House(hass)
    for name in ("boiler", "heater"):
        hass.states.async_set(f"input_boolean.{name}", "off")
    entry = await start(hass, [("A boiler", BOILER[1]), ("Heater", {"target_entity": "input_boolean.heater", "nominal_power_kw": 1.5})], solar="2500")
    runtime = entry.runtime_data
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    heater = part(entry, "Heater")
    assert heater.reason == "Off: 1.0 kW of sun left, switches on from 1.5 kW. (A boiler first: 1.5 kW)"
    assert heater.note and heater.reason.endswith(heater.note)  # the panel shows it apart, where there is room
    assert not part(entry, "A boiler").note
    assert part(entry, "A boiler").reason == "On: sun at 2.5 kW, stays on above 0.8 kW."


def test_used_yourself_is_what_the_dashboard_shows() -> None:
    """A battery that delivers to the grid does not make less sun 'used yourself'."""
    from custom_components.homesaldo.engine import DayLedger, split_flows

    day = DayLedger("2027-06-01")
    day.add(1.0, split_flows(3.0, 0.0, 2.0), [], [])  # 1 kWh to the house, 2 into the battery
    day.add(1.0, split_flows(0.0, -1.5, -2.0), [], [])  # at night the battery gives 0.5 to the house, 1.5 to the grid
    summary = day.summary()
    assert summary["used"] == summary["sun_house"] + summary["sun_battery"] == 3.0
    assert summary["self_consumption"] == 100


@pytest.mark.parametrize("seed", range(3))
async def test_three_days_of_everything_going_wrong(hass: HomeAssistant, freezer: Any, seed: int) -> None:
    """Clouds, a plug that is slow, deaf or away, a meter that drops out, and people who press the switch.

    Whatever happens: what a person switched on is never switched off by HomeSaldo, what a person switched
    off stays off that day, and without sun nothing stays on because of HomeSaldo.
    """
    import random

    dice = random.Random(seed)
    boiler_id = "input_boolean.boiler"
    hass.states.async_set(boiler_id, "off")
    late: list[tuple[int, str]] = []
    plug = {"deaf": 0, "slow": 0, "away": 0}
    commands: list[tuple[int, str]] = []
    minute = 0
    on_by: str | None = None
    off_day: Any = None

    entry = await start(hass, [BOILER])

    def show(state: str) -> None:
        nonlocal on_by
        hass.states.async_set(boiler_id, state)
        on_by = ("homesaldo" if state == "on" else None)

    async def command(call: Any) -> None:
        wanted = "on" if call.service == "turn_on" else "off"
        commands.append((minute, wanted))
        if plug["away"] or plug["deaf"]:
            return
        if plug["slow"]:
            late.append((minute + 1, wanted))
        else:
            show(wanted)

    for service in ("turn_on", "turn_off"):
        hass.services.async_register("input_boolean", service, command)
    runtime, boiler = entry.runtime_data, part(entry, "Boiler")
    dark = 0
    for minute in range(3 * 1440):
        freezer.tick(60)
        now = dt_util.now()
        # The house.
        light = 7 <= now.hour < 19 and dice.random() > 0.15
        sun = dice.choice([200, 1800, 3000, 4500]) if light else 0
        meter_away = dice.random() < 0.05
        hass.states.async_set("sensor.solar", "unavailable" if meter_away else str(sun), W)
        dark = dark + 1 if sun < 800 else 0
        for trouble, chance, length in (("deaf", 0.004, 20), ("slow", 0.02, 60), ("away", 0.004, 15)):
            before = plug[trouble]
            plug[trouble] = max(0, plug[trouble] - 1) or (dice.randint(1, length) if dice.random() < chance else 0)
            if trouble == "away" and plug["away"] and not before:
                hass.states.async_set(boiler_id, "unavailable")
                late.clear()
            if trouble == "away" and before and not plug["away"]:
                show("off")  # back after a power cut: off
        for due, wanted in [x for x in late if x[0] <= minute]:
            late.remove((due, wanted))
            if not plug["away"]:
                show(wanted)
        state = hass.states.get(boiler_id).state
        settled = not late and not plug["deaf"] and not plug["slow"] and not plug["away"]
        if settled and boiler.waiting_for_switch(now) is None and dice.random() < 0.004:
            if state == "off" and not boiler.switched_on:
                hass.states.async_set(boiler_id, "on")
                on_by = "person"
            elif state == "on":
                if boiler.switched_on and boiler.seen_on:
                    off_day = now.date()
                hass.states.async_set(boiler_id, "off")
                on_by = None
        # HomeSaldo.
        await asyncio.sleep(0)  # Home Assistant hands out state changes a moment later
        sent = len(commands)
        owner = on_by
        await runtime.async_evaluate()
        for _at, wanted in commands[sent:]:
            assert not (wanted == "off" and owner == "person"), f"minute {minute}: switched off what a person had on"
            assert not (wanted == "on" and off_day == now.date()), f"minute {minute}: on again after a person switched it off"
        if dark > 60 and settled and hass.states.get(boiler_id).state == "on":
            quiet = all(at < minute - 30 for at, _ in commands[-1:]) or on_by == "person"
            assert not quiet or on_by == "person", f"minute {minute}: still on without sun"
    assert len(commands) < 3 * 24 * 12


@pytest.mark.parametrize("seed", range(3))
async def test_three_days_of_slow_air_conditioners(hass: HomeAssistant, freezer: Any, seed: int) -> None:
    """Two units that show a command only after a few minutes, that drop out, and people with a remote control.

    A unit someone changed gets no command from HomeSaldo that day, and without sun no unit runs because of it.
    """
    import random

    dice = random.Random(seed)
    units = ["climate.one", "climate.two"]
    aircos(hass)
    entry = await start(hass, [AIRCOS])
    runtime, group = entry.runtime_data, part(entry, "Aircos")
    minute = 0
    late: list[tuple[int, str, dict[str, Any]]] = []
    real = {unit: {"mode": "off", "temperature": 25.0} for unit in units}
    away = dict.fromkeys(units, 0)
    person: dict[str, Any] = {}
    commands: list[tuple[int, str, Any]] = []

    def show(unit: str) -> None:
        if not away[unit]:
            hass.states.async_set(unit, real[unit]["mode"], {"temperature": real[unit]["temperature"], "current_temperature": 28,
                                                              "min_temp": 18, "max_temp": 30, "target_temp_step": 1})

    async def command(call: Any) -> None:
        unit = call.data["entity_id"]
        commands.append((minute, unit, call.data.get("hvac_mode") or call.data.get("temperature")))
        if away[unit]:
            return
        if "hvac_mode" in call.data:
            real[unit]["mode"] = call.data["hvac_mode"]
        if "temperature" in call.data:
            real[unit]["temperature"] = call.data["temperature"]
        late.append((minute + dice.randint(0, 5), unit, {}))

    for service in ("set_temperature", "set_hvac_mode"):
        hass.services.async_register("climate", service, command)
    dark = 0
    for minute in range(3 * 1440):
        freezer.tick(60)
        now = dt_util.now()
        sun = dice.choice([200, 4000, 4500]) if 9 <= now.hour < 18 else 0
        hass.states.async_set("sensor.solar", str(sun), W)
        dark = dark + 1 if not sun else 0
        for unit in units:
            was = away[unit]
            away[unit] = max(0, away[unit] - 1) or (dice.randint(1, 20) if dice.random() < 0.003 else 0)
            if away[unit] and not was:
                hass.states.async_set(unit, "unavailable")
            elif was and not away[unit]:
                show(unit)
        for item in [x for x in late if x[0] <= minute]:
            late.remove(item)
            show(item[1])
        # Someone with the remote control, once the unit has shown what HomeSaldo asked.
        for unit in units:
            seen = unit in group.units_seen and (group.asked_ago(now) or timedelta(hours=1)) > timedelta(minutes=8)
            if seen and not away[unit] and not late and dice.random() < 0.004:
                real[unit] = dice.choice([{"mode": "off", "temperature": 23.0}, {"mode": "cool", "temperature": 20.0}, {"mode": "dry", "temperature": 23.0}])
                person[unit] = now.date()
                show(unit)
        await asyncio.sleep(0)
        sent = len(commands)
        await runtime.async_evaluate()
        for _at, unit, what in commands[sent:]:
            assert person.get(unit) != now.date(), f"minute {minute}: {unit} got {what} after a person changed it"
        if dark > 90 and not late and not any(away.values()) and not any(at > minute - 30 for at, _u, _w in commands[-6:]):
            for unit in units:
                assert real[unit]["mode"] == "off" or unit in person, f"minute {minute}: {unit} still runs without sun"
    assert commands and len(commands) < 3 * 24 * 20
