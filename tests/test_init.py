"""Tests for setup, sub-entries and the simulation safety net."""

from __future__ import annotations

from datetime import timedelta
from types import MappingProxyType

from homeassistant.config_entries import ConfigSubentry, ConfigSubentryData
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.homesaldo.const import (
    CONF_CONTROL_SIGNAL,
    CONF_GRID_IMPORT_POSITIVE,
    CONF_GRID_SENSOR,
    CONF_SOLAR_SENSORS,
    CONF_TARGET_ENTITY,
    DOMAIN,
    SUBENTRY_COMPONENT,
)


def _entry() -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="HomeSaldo",
        unique_id=DOMAIN,
        data={
            CONF_SOLAR_SENSORS: ["sensor.solar"],
            CONF_GRID_SENSOR: "sensor.grid",
            CONF_GRID_IMPORT_POSITIVE: True,
            CONF_CONTROL_SIGNAL: "solar_power",
        },
        subentries_data=[
            ConfigSubentryData(
                data={CONF_TARGET_ENTITY: "input_boolean.boiler", "window_start": "00:00:00", "window_end": "00:00:00"},
                subentry_type=SUBENTRY_COMPONENT,
                title="Boiler",
                unique_id=None,
            )
        ],
    )


async def _setup(hass: HomeAssistant, solar_w: str = "2500") -> MockConfigEntry:
    hass.states.async_set("sensor.solar", solar_w, {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("input_boolean.boiler", "off")
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_setup_creates_entities(hass: HomeAssistant) -> None:
    entry = await _setup(hass)
    runtime = entry.runtime_data
    assert runtime.solar_kw == 2.5
    assert len(runtime.components) == 1
    states = [s.entity_id for s in hass.states.async_all() if s.entity_id.split(".", 1)[1].startswith("homesaldo")]
    assert any(e.startswith("select.") for e in states)
    assert any(e.startswith("switch.") for e in states)
    assert any(e.startswith("number.") for e in states)


async def test_manual_mode_for_a_while(hass: HomeAssistant, hass_ws_client) -> None:
    """On for an hour: the select shows the end time, and after it the mode goes back to automatic."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    entry = await _setup(hass)
    runtime = entry.runtime_data
    component = next(iter(runtime.components.values()))
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "homesaldo/appliance/mode", "subentry_id": component.subentry_id, "mode": "on", "minutes": 60})
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    assert component.mode == "on" and component.mode_until is not None
    select = next(s for s in hass.states.async_all("select") if s.entity_id.startswith("select.homesaldo"))
    assert select.state == "on" and select.attributes["until"]
    # The hour is over.
    component.mode_until = dt_util.now() - timedelta(minutes=1)
    await runtime.async_evaluate()
    assert component.mode == "auto" and component.mode_until is None
    assert component.history[0]["reason"].startswith("The manual time is over")
    # Picking a mode in Home Assistant itself has no end time of its own.
    await hass.services.async_call("select", "select_option", {"entity_id": select.entity_id, "option": "off"}, blocking=True)
    assert component.mode == "off" and component.mode_until is None


async def test_hide_an_appliance_from_the_dashboard(hass: HomeAssistant, hass_ws_client) -> None:
    """The eye in the order list: hidden on the dashboard, still working, and remembered."""
    entry = await _setup(hass)
    runtime = entry.runtime_data
    sid = next(iter(runtime.components))
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "homesaldo/appliance/visible", "subentry_id": sid, "visible": False})
    assert (await client.receive_json())["success"]
    await client.send_json({"id": 2, "type": "homesaldo/state"})
    state = (await client.receive_json())["result"]
    assert state["components"][0]["hidden"] is True
    stored = await runtime._order_store.async_load()
    assert stored["hidden"] == [sid]
    await client.send_json({"id": 3, "type": "homesaldo/appliance/visible", "subentry_id": sid, "visible": True})
    assert (await client.receive_json())["success"]
    assert sid not in runtime.hidden


async def test_simulation_does_not_switch(hass: HomeAssistant) -> None:
    calls: list = []
    hass.services.async_register("input_boolean", "turn_on", lambda call: calls.append(call))
    entry = await _setup(hass)
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    await runtime.async_evaluate()
    component = next(iter(runtime.components.values()))
    assert component.simulation is True
    assert component.simulated_on is True
    assert calls == []
    assert component.reason.startswith("Simulation, would turn on.")


async def test_live_switches(hass: HomeAssistant) -> None:
    calls: list = []
    hass.services.async_register("input_boolean", "turn_on", lambda call: calls.append(call))
    entry = await _setup(hass)
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    component = next(iter(runtime.components.values()))
    component.simulation = False
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert len(calls) == 1


async def test_leaves_alone_what_someone_else_switched_on(hass: HomeAssistant) -> None:
    """A switch you (or a schedule) turned on stays on; HomeSaldo only switches off what it switched on itself."""
    calls: list = []
    hass.services.async_register("input_boolean", "turn_on", lambda call: calls.append("on"))
    hass.services.async_register("input_boolean", "turn_off", lambda call: calls.append("off"))
    entry = await _setup(hass, solar_w="0")
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    component = next(iter(runtime.components.values()))
    component.simulation = False
    hass.states.async_set("input_boolean.boiler", "on")
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert calls == [] and component.last_decision.reason == "someone_else_on"
    assert component.reason.startswith("Not switched on by HomeSaldo")

    # Off again: from then on HomeSaldo decides again, and switches off what it turned on itself.
    hass.states.async_set("input_boolean.boiler", "off")
    hass.states.async_set("sensor.solar", "2500", {"unit_of_measurement": "W"})
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert calls == ["on"] and component.switched_on is True
    hass.states.async_set("input_boolean.boiler", "on")
    hass.states.async_set("sensor.solar", "0", {"unit_of_measurement": "W"})
    component.memory.below_since = dt_util.now() - timedelta(hours=1)
    component.memory.last_change = dt_util.now() - timedelta(hours=1)
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert calls == ["on", "off"]


async def test_warmup_only_watches(hass: HomeAssistant) -> None:
    entry = await _setup(hass)
    component = next(iter(entry.runtime_data.components.values()))
    assert component.last_decision is not None
    assert component.last_decision.reason == "warmup"
    assert component.simulated_on is None


async def test_climate_cools_and_restores(hass: HomeAssistant) -> None:
    calls: list = []
    hass.services.async_register("climate", "set_temperature", lambda call: calls.append(("set_temperature", dict(call.data))))
    hass.services.async_register("climate", "set_hvac_mode", lambda call: calls.append(("set_hvac_mode", dict(call.data))))
    hass.states.async_set("sensor.solar", "4000", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.outside", "26")
    hass.states.async_set("climate.office", "off", {"temperature": 19})
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="HomeSaldo",
        unique_id=DOMAIN,
        data={CONF_SOLAR_SENSORS: ["sensor.solar"], CONF_GRID_SENSOR: "sensor.grid", CONF_GRID_IMPORT_POSITIVE: True, CONF_CONTROL_SIGNAL: "solar_power"},
        subentries_data=[
            ConfigSubentryData(
                data={
                    "component_type": "climate_load",
                    "target_entities": ["climate.office"],
                    "hvac_mode": "cool",
                    "outside_sensor": "sensor.outside",
                    "window_start": "00:00:00",
                    "window_end": "00:00:00",
                    "min_on_minutes": 0,
                    "min_off_minutes": 0,
                },
                subentry_type=SUBENTRY_COMPONENT,
                title="Aircos",
                unique_id=None,
            )
        ],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    component = next(iter(runtime.components.values()))
    component.simulation = False

    # The room is cool enough, as the unit measures it: no need to cool, however sunny.
    hass.states.async_set("climate.office", "off", {"temperature": 19, "current_temperature": 22.5})
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert component.active is False and calls == []
    assert component.reason == "Inside 22.5 °C; cooling only above 24.0 °C."
    hass.states.async_set("climate.office", "off", {"temperature": 19, "current_temperature": 25.5})

    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert component.active is True
    # The mode first, on its own, then the setpoint (with the mode, for integrations that take it there).
    assert calls[0] == ("set_hvac_mode", {"entity_id": "climate.office", "hvac_mode": "cool"})
    assert calls[1] == ("set_temperature", {"entity_id": "climate.office", "temperature": 23.0, "hvac_mode": "cool"})

    # Ticked for the holiday: it keeps going, but only to 27 °C; afterwards back to 23 °C.
    component.config["holiday_keep"] = True
    runtime.holiday_on = True
    await runtime.async_evaluate()
    assert component.active is True
    assert calls[-1] == ("set_temperature", {"entity_id": "climate.office", "temperature": 27.0})
    assert "On holiday: cooling to 27.0 °C" in component.reason
    runtime.holiday_on = False
    await runtime.async_evaluate()
    assert calls[-1] == ("set_temperature", {"entity_id": "climate.office", "temperature": 23.0})

    # A reload (or restart) while it cools: HomeSaldo still knows it started the unit and how it was before.
    hass.states.async_set("climate.office", "cool", {"temperature": 23, "current_temperature": 25.5})
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    component = next(iter(runtime.components.values()))
    component.simulation = False
    assert component.active is True
    assert component.snapshot == {"climate.office": {"hvac_mode": "off", "temperature": 19}}

    component.mode = "leave"
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert component.active is False
    assert calls[-1] == ("set_hvac_mode", {"entity_id": "climate.office", "hvac_mode": "off"})


async def test_climate_that_ignores_hvac_mode_in_set_temperature(hass: HomeAssistant) -> None:
    """Like generic_thermostat: set_temperature only changes the setpoint, never the mode."""

    def set_hvac_mode(call: ServiceCall) -> None:
        old = hass.states.get("climate.office")
        hass.states.async_set("climate.office", call.data["hvac_mode"], dict(old.attributes))

    def set_temperature(call: ServiceCall) -> None:
        old = hass.states.get("climate.office")
        hass.states.async_set("climate.office", old.state, {**old.attributes, "temperature": call.data["temperature"]})

    hass.services.async_register("climate", "set_hvac_mode", set_hvac_mode)
    hass.services.async_register("climate", "set_temperature", set_temperature)
    hass.states.async_set("sensor.solar", "4000", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("climate.office", "heat", {"temperature": 21, "current_temperature": 26})
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="HomeSaldo",
        unique_id=DOMAIN,
        data={CONF_SOLAR_SENSORS: ["sensor.solar"], CONF_GRID_SENSOR: "sensor.grid", CONF_GRID_IMPORT_POSITIVE: True, CONF_CONTROL_SIGNAL: "solar_power"},
        subentries_data=[
            ConfigSubentryData(
                data={
                    "component_type": "climate_load",
                    "target_entities": ["climate.office"],
                    "hvac_mode": "cool",
                    "window_start": "00:00:00",
                    "window_end": "00:00:00",
                    "min_on_minutes": 0,
                    "min_off_minutes": 0,
                },
                subentry_type=SUBENTRY_COMPONENT,
                title="Aircos",
                unique_id=None,
            )
        ],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    component = next(iter(runtime.components.values()))
    component.simulation = False

    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert component.active is True
    unit = hass.states.get("climate.office")
    assert unit.state == "cool" and unit.attributes["temperature"] == 23.0

    # Back the way it was: heating at 21 °C again.
    component.mode = "leave"
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert component.active is False
    unit = hass.states.get("climate.office")
    assert unit.state == "heat" and unit.attributes["temperature"] == 21


def _heatpump_entry(power: bool = True) -> MockConfigEntry:
    data = {
        "component_type": "heatpump_load",
        "target_entities": ["climate.living"],
        "window_start": "00:00:00",
        "window_end": "00:00:00",
        "min_on_minutes": 0,
        "min_off_minutes": 0,
    }
    if power:
        data["power_sensors"] = ["sensor.hp_power"]
    return MockConfigEntry(
        domain=DOMAIN,
        title="HomeSaldo",
        unique_id=DOMAIN,
        data={CONF_SOLAR_SENSORS: ["sensor.solar"], CONF_GRID_SENSOR: "sensor.grid", CONF_GRID_IMPORT_POSITIVE: True, CONF_CONTROL_SIGNAL: "solar_power"},
        subentries_data=[ConfigSubentryData(data=data, subentry_type=SUBENTRY_COMPONENT, title="Heat pump", unique_id=None)],
    )


async def _heatpump_setup(hass: HomeAssistant, calls: list, hp_w: str = "800") -> tuple:
    hass.services.async_register("climate", "set_temperature", lambda call: (
        calls.append(dict(call.data)),
        hass.states.async_set(call.data["entity_id"], "heat", {"temperature": call.data["temperature"]}),
    ))
    hass.states.async_set("sensor.solar", "4000", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.hp_power", hp_w, {"unit_of_measurement": "W"})
    hass.states.async_set("climate.living", "heat", {"temperature": 20.5})
    entry = _heatpump_entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    component = next(iter(runtime.components.values()))
    component.simulation = False
    return entry, runtime, component


async def test_heatpump_goes_a_little_warmer_and_back(hass: HomeAssistant) -> None:
    """On the sun the thermostat goes one degree up from where it was; the mode never changes."""
    calls: list = []
    _entry, runtime, component = await _heatpump_setup(hass, calls)
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert component.active is True
    assert calls == [{"entity_id": "climate.living", "temperature": 21.5}]
    stored = await runtime._boost_store.async_load()
    assert stored["boosts"]["climate.living"] == {"before": 20.5, "set": 21.5}

    hass.states.async_set("sensor.solar", "200", {"unit_of_measurement": "W"})
    component.rules["off_delay"] = 0
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert component.active is False
    assert calls[-1] == {"entity_id": "climate.living", "temperature": 20.5}


async def test_heatpump_waits_while_it_does_not_run_itself(hass: HomeAssistant) -> None:
    """A hybrid: without the heat pump running, raising could start the boiler."""
    calls: list = []
    _entry, runtime, component = await _heatpump_setup(hass, calls, hp_w="0")
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert calls == []
    assert component.last_decision.reason == "hp_idle"


async def test_heatpump_steps_back_when_someone_changes_it(hass: HomeAssistant) -> None:
    calls: list = []
    _entry, runtime, component = await _heatpump_setup(hass, calls)
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert component.active is True
    await runtime.async_evaluate()  # it shows the raised setpoint
    component.asked_at -= timedelta(minutes=3)
    # The thermostat's own schedule sets 19 °C: that wins, and HomeSaldo does not put back 20.5.
    hass.states.async_set("climate.living", "heat", {"temperature": 19})
    hass.states.async_set("sensor.solar", "200", {"unit_of_measurement": "W"})
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert component.active is False
    assert calls == [{"entity_id": "climate.living", "temperature": 21.5}]


async def test_heatpump_is_put_back_after_a_restart(hass: HomeAssistant) -> None:
    """If HomeSaldo stops while the thermostat is raised, it is put back at the next start."""
    calls: list = []
    entry, runtime, component = await _heatpump_setup(hass, calls)
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert hass.states.get("climate.living").attributes["temperature"] == 21.5
    hass.states.async_set("sensor.solar", "0", {"unit_of_measurement": "W"})
    # A reload stands in for a restart: the new runtime finds the raised thermostat on disk.
    component.active = False
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    await entry.runtime_data.async_evaluate()
    await hass.async_block_till_done()
    assert hass.states.get("climate.living").attributes["temperature"] == 20.5


async def test_climate_waits_for_warm_weather(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.solar", "4000", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.outside", "12")
    hass.states.async_set("climate.office", "off", {"temperature": 19})
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="HomeSaldo",
        unique_id=DOMAIN,
        data={CONF_SOLAR_SENSORS: ["sensor.solar"], CONF_GRID_SENSOR: "sensor.grid", CONF_GRID_IMPORT_POSITIVE: True, CONF_CONTROL_SIGNAL: "solar_power"},
        subentries_data=[
            ConfigSubentryData(
                data={"component_type": "climate_load", "target_entities": ["climate.office"], "hvac_mode": "cool",
                      "outside_sensor": "sensor.outside", "window_start": "00:00:00", "window_end": "00:00:00"},
                subentry_type=SUBENTRY_COMPONENT,
                title="Aircos",
                unique_id=None,
            )
        ],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    await runtime.async_evaluate()
    component = next(iter(runtime.components.values()))
    assert component.last_decision.reason == "outside_too_cold"
    assert component.rules["outside_limit"] == 23.0 and component.rules["setpoint"] == 23.0
    assert component.simulated_on is None


def test_heating_starts_from_other_numbers() -> None:
    """Cooling starts above 23 °C outside, to 23 °C; heating below 15 °C, to 20 °C."""
    from custom_components.homesaldo.runtime import ComponentRuntime

    cool = ComponentRuntime(subentry_id="a", name="A", config={"component_type": "climate_load", "hvac_mode": "cool"})
    heat = ComponentRuntime(subentry_id="b", name="B", config={"component_type": "climate_load", "hvac_mode": "heat"})
    assert (cool.rules["outside_limit"], cool.rules["setpoint"]) == (23.0, 23.0)
    assert (heat.rules["outside_limit"], heat.rules["setpoint"]) == (15.0, 20.0)


async def test_websocket_state(hass: HomeAssistant, hass_ws_client) -> None:
    await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "homesaldo/state"})
    msg = await client.receive_json()
    assert msg["success"]
    result = msg["result"]
    assert result["configured"] is True
    assert result["hub"]["solar_kw"] == 2.5
    component = result["components"][0]
    assert component["name"] == "Boiler"
    assert component["entities"]["mode"].startswith("select.")
    assert set(component["entities"]["rules"]) == {"on_above", "off_below", "off_delay"}


async def test_websocket_manage_appliances(hass: HomeAssistant, hass_ws_client) -> None:
    entry = await _setup(hass)
    hass.states.async_set("switch.dryer", "off")
    client = await hass_ws_client(hass)
    await client.send_json(
        {
            "id": 1,
            "type": "homesaldo/appliance/save",
            "title": "Droger",
            "data": {"component_type": "switch_load", "target_entity": "switch.dryer", "window_start": "10:00:00", "window_end": "16:00:00"},
        }
    )
    msg = await client.receive_json()
    assert msg["success"], msg
    await hass.async_block_till_done()
    assert len(entry.subentries) == 2
    new_id = next(sid for sid, sub in entry.subentries.items() if sub.title == "Droger")

    await client.send_json({"id": 2, "type": "homesaldo/appliance/remove", "subentry_id": new_id})
    msg = await client.receive_json()
    assert msg["success"]
    await hass.async_block_till_done()
    assert len(entry.subentries) == 1

    await client.send_json(
        {
            "id": 3,
            "type": "homesaldo/sources/save",
            "data": {"solar_sensors": ["sensor.solar"], "grid_sensor": "sensor.grid", "grid_import_positive": True,
                     "control_signal": "solar_power", "battery_charge_positive": True},
        }
    )
    msg = await client.receive_json()
    assert msg["success"], msg
    await hass.async_block_till_done()
    assert entry.options["control_signal"] == "solar_power"


async def test_language_setting(hass: HomeAssistant) -> None:
    hass.config.language = "en"
    hass.states.async_set("sensor.solar", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="HomeSaldo",
        unique_id=DOMAIN,
        data={CONF_SOLAR_SENSORS: ["sensor.solar"], CONF_GRID_SENSOR: "sensor.grid", CONF_GRID_IMPORT_POSITIVE: True, CONF_CONTROL_SIGNAL: "solar_power"},
        options={CONF_SOLAR_SENSORS: ["sensor.solar"], CONF_GRID_SENSOR: "sensor.grid", CONF_GRID_IMPORT_POSITIVE: True,
                 CONF_CONTROL_SIGNAL: "solar_power", "language": "nl"},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.runtime_data.lang == "nl"


async def test_power_is_measured_and_learned(hass: HomeAssistant) -> None:
    """A power sensor gives the live power; the history gives a profile and a suggestion."""
    entry = await _setup(hass)
    runtime = entry.runtime_data
    component = next(iter(runtime.components.values()))
    hass.config_entries.async_update_subentry(
        entry, next(iter(entry.subentries.values())),
        data={**component.config, "power_sensors": ["sensor.boiler_power"]},
    )
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    component = next(iter(runtime.components.values()))
    hass.states.async_set("sensor.boiler_power", "380", {"unit_of_measurement": "W"})
    await runtime.async_evaluate()
    assert component.power_kw == 0.38
    assert component.power_measured is True

    end = dt_util.utcnow().timestamp()

    async def fake_history(entity_ids, start, stop):
        house = runtime._house_entity_id()
        return {
            "sensor.boiler_power": [(end - 7200, 0.4), (end - 3600, 0.0)],
            house: [(end - 86400, 0.35)],
        }

    runtime._async_history = fake_history
    await runtime.async_learn()
    assert component.profile is not None
    assert component.profile.typical_kw == 0.4
    assert runtime.base_kw == 0.35
    assert runtime.suggestion(component) == {"on_above": 0.8, "off_below": 0.6}


async def test_ev_charger(hass: HomeAssistant) -> None:
    """In simulation nothing is set; live, the charger goes to full at night below the minimum."""
    calls: list = []
    hass.states.async_set("sensor.car_range", "180", {"unit_of_measurement": "km"})
    hass.states.async_set("select.charger_mode", "default", {"options": ["default", "custom_solar"]})
    hass.states.async_set("switch.charger_charge", "off")
    hass.states.async_set("sensor.charger_state", "suspended")
    entry = await _setup(hass)
    hass.data.pop("homesaldo_started", None)  # the reload below counts as a fresh start: nothing decided yet
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType({
                "component_type": "ev_load", "level_sensor": "sensor.car_range", "level_unit": "km", "level_max": 450,
                "mode_select": "select.charger_mode", "solar_option": "custom_solar", "full_option": "default",
                "charge_switch": "switch.charger_charge", "plug_sensor": "sensor.charger_state",
                "window_start": "00:00:00", "window_end": "00:00:00",
            }),
            subentry_type=SUBENTRY_COMPONENT, title="Electric car", unique_id=None,
        ),
    )
    await hass.async_block_till_done()
    # Registered after setup, because setting up the platforms registers the real services.
    hass.services.async_register("select", "select_option", lambda call: calls.append(("select", call.data["option"])))
    hass.services.async_register("switch", "turn_on", lambda call: calls.append(("switch", "on")))
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    car = next(c for c in runtime.components.values() if c.name == "Electric car")
    assert car.rules["min_level"] == 225  # half of a full car
    await runtime.async_evaluate()
    assert car.ev_action == "full"
    assert calls == []
    assert car.reason.startswith("Simulation, would choose full power.")

    # In simulation a manual mode switches nothing either: it only shows what it would do.
    await runtime.async_set_mode(car, "solar")
    await hass.async_block_till_done()
    assert calls == [] and car.ev_action == "solar" and car.reason.startswith("Simulation")
    await runtime.async_set_mode(car, "auto")
    await hass.async_block_till_done()
    assert calls == []

    car.simulation = False
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert ("switch", "on") in calls
    assert car.ev_applied == "full"

    # A grey coming day: no hour where the sun gets above the house plus the smallest charge.
    car.rules["grey_night_level"] = 340
    morning = dt_util.now().replace(hour=9, minute=0, second=0, microsecond=0)
    runtime.forecast_hours = [(morning + timedelta(hours=h), 0.8) for h in range(6)]
    runtime.forecast_tomorrow = list(runtime.forecast_hours)
    runtime._read_ev(car, dt_util.now())
    assert car.ev_car_sun is False and car.ev_rules().grey_night_level == 340
    runtime.forecast_hours = runtime.forecast_tomorrow = [(morning + timedelta(hours=h), 4.0) for h in range(6)]
    runtime._read_ev(car, dt_util.now())
    assert car.ev_car_sun is True
    assert car.ev_sun_day["green"] == 6 and car.ev_sun_day["battery"] is None

    # The home battery charges first up to 80%: what it takes is not there for the car.
    runtime.base_kw = 0.4
    runtime.battery_soc = 30.0
    hass.config_entries.async_update_entry(entry, options={**entry.options, "battery_first_soc": 80, "battery_capacity_kwh": 10})
    now = dt_util.now()
    # The coming day: today before noon, tomorrow from noon on; its hours are all still to come.
    coming = (now + timedelta(days=1 if now.hour >= 12 else 0)).replace(hour=9, minute=0, second=0, microsecond=0)
    if coming <= now:
        coming = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    runtime.forecast_hours = runtime.forecast_tomorrow = [(coming + timedelta(hours=h), 2.4) for h in range(4)]
    runtime._read_ev(car, now)
    day = car.ev_sun_day
    assert day["battery"]["need_kwh"] > 4.9  # at least 50% of 10 kWh, more after the night
    # Each hour 2.0 kW above the house; the battery takes it all for the first hours.
    assert [round(h[2], 1) for h in day["hours"]][:2] == [2.0, 2.0]
    assert car.ev_car_sun is (day["green"] > 0)
    # It cannot charge faster than its most: with 1.5 kW, 0.5 kW of each hour is left for the car.
    hass.config_entries.async_update_entry(entry, options={**entry.options, "battery_max_kw": 1.5})
    runtime._read_ev(car, now)
    assert [round(h[2], 1) for h in car.ev_sun_day["hours"]][:2] == [1.5, 1.5]
    assert car.ev_sun_day["battery"]["max_kw"] == 1.5
    hass.config_entries.async_update_entry(entry, options={k: v for k, v in entry.options.items() if k != "battery_max_kw"})
    # Nothing left for the car while the battery fills: the plan shows no window before that either.
    plan = runtime.plan_today(now, tomorrow=now.hour >= 12)
    windows = plan["appliances"][car.subentry_id]["expected"]
    assert all(w[0] >= day["hours"][2][0] for w in windows)
    await hass.async_block_till_done()  # let the reloads of the two setting changes above finish


async def test_discover_suggests_and_merges_shared_units(hass: HomeAssistant, hass_ws_client) -> None:
    """Two air conditioners on one outdoor unit become one suggestion; ignored ones stay away."""
    from homeassistant.helpers import device_registry as dr, entity_registry as er

    entry = await _setup(hass)
    other = MockConfigEntry(domain="test")
    other.add_to_hass(hass)
    devices, entities = dr.async_get(hass), er.async_get(hass)
    for name in ("office", "attic", "kettle", "dryer", "sewage_pump"):
        device = devices.async_get_or_create(config_entry_id=other.entry_id, identifiers={("test", name)})
        domain = "switch" if name in ("kettle", "dryer", "sewage_pump") else "climate"
        entities.async_get_or_create(domain, "test", name, device_id=device.id, suggested_object_id=name)
        entities.async_get_or_create("sensor", "test", f"{name}_power", device_id=device.id, suggested_object_id=f"{name}_power")
        hass.states.async_set(f"sensor.{name}_power", "0", {"unit_of_measurement": "W"})
    for name in ("office", "attic"):
        hass.states.async_set(f"climate.{name}", "off", {"hvac_modes": ["off", "cool", "heat", "dry"], "friendly_name": name.title()})
    hass.states.async_set("switch.kettle", "off", {"friendly_name": "Kettle"})
    hass.states.async_set("switch.dryer", "on", {"friendly_name": "Dryer"})
    hass.states.async_set("switch.sewage_pump", "off", {"friendly_name": "Sewage pump"})
    # A boiler thermostat cannot dry or ventilate, and a select with a solar option is no charger on its own.
    hass.states.async_set("climate.boiler_thermostat", "heat", {"hvac_modes": ["off", "heat", "cool"]})
    hass.states.async_set("select.battery_priority", "automatic", {"options": ["automatic", "SolarFlow 1"]})

    runtime = entry.runtime_data
    end = dt_util.utcnow().timestamp()
    run = [(end - 86400, 0.0), (end - 7200, 0.32), (end - 3600, 0.0)]

    async def fake_history(entity_ids, start, stop):
        return {
            "sensor.office_power": run,
            "sensor.attic_power": run,
            "sensor.kettle_power": [(end - 7200, 2.0), (end - 3600, 0.0)],
            "sensor.dryer_power": [(end - 9000, 2.2), (end - 3600, 0.0)],
            "sensor.sewage_pump_power": [(end - 9000, 0.8), (end - 3600, 0.0)],
        }

    runtime._async_history = fake_history
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "homesaldo/discover"})
    result = (await client.receive_json())["result"]
    names = [c["name"] for c in result["candidates"]]
    assert "Kettle" in names
    assert "Sewage pump" not in names
    assert all(c["type"] != "ev_load" for c in result["candidates"])
    dryer = next(c for c in result["candidates"] if c["name"] == "Dryer")
    assert dryer["type"] == "notify_load"  # never cut the power of a programme halfway
    assert "notify_services" not in dryer["data"]  # the phones come from Settings, not every phone in the house
    aircos = next(c for c in result["candidates"] if c["type"] == "climate_load")
    assert aircos["shared_unit"] is True
    assert sorted(aircos["data"]["target_entities"]) == ["climate.attic", "climate.office"]
    assert len(aircos["data"]["power_sensors"]) == 1

    await client.send_json({"id": 2, "type": "homesaldo/discover/ignore", "keys": ["switch.kettle"]})
    assert (await client.receive_json())["result"]["ignored"] == 1
    await client.send_json({"id": 3, "type": "homesaldo/discover"})
    result = (await client.receive_json())["result"]
    assert "Kettle" not in [c["name"] for c in result["candidates"]]
    assert result["ignored"] == 1


async def test_priority_and_battery_first(hass: HomeAssistant) -> None:
    """The first appliance takes its share of the sun; the battery can go before all of them."""
    hass.states.async_set("input_boolean.heater", "off")
    entry = await _setup(hass, solar_w="2000")
    hass.data.pop("homesaldo_started", None)  # the reload below counts as a fresh start: nothing decided yet
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType({
                CONF_TARGET_ENTITY: "input_boolean.heater", "window_start": "00:00:00", "window_end": "00:00:00",
                "nominal_power_kw": 1.0,
            }),
            subentry_type=SUBENTRY_COMPONENT, title="Heater", unique_id=None,
        ),
    )
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    boiler = next(c for c in runtime.components.values() if c.name == "Boiler")
    heater = next(c for c in runtime.components.values() if c.name == "Heater")
    boiler.config["nominal_power_kw"] = 1.0
    await runtime.async_set_order([boiler.subentry_id, heater.subentry_id])
    # Boiler (simulated on) takes 1.0 of the 2.0 kW; the heater sees 1.0 kW, below its 1.5 kW.
    assert boiler.simulated_on is True
    assert heater.claimed_before_kw == 1.0
    assert heater.simulated_on is None
    assert "(Boiler first: 1.0 kW)" in heater.reason

    # When the boiler takes more than the sun, the heater sees 0 kW, never less than nothing.
    boiler.config["nominal_power_kw"] = 3.0
    await runtime.async_evaluate()
    assert heater.claimed_before_kw == 3.0
    assert heater.last_decision.args["signal"] == 0.0

    await runtime.async_set_order([heater.subentry_id, boiler.subentry_id])
    assert [c.name for c in runtime.ordered()] == ["Heater", "Boiler"]

    hass.states.async_set("sensor.soc", "55", {"unit_of_measurement": "%"})  # the battery is there before the setting
    hass.config_entries.async_update_entry(entry, options={**entry.data, "battery_first_soc": 80, "battery_soc_sensor": "sensor.soc"})
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    await runtime.async_evaluate()
    heater = next(c for c in runtime.components.values() if c.name == "Heater")
    assert heater.last_decision.reason == "battery_first"
    assert [c.name for c in runtime.ordered()] == ["Heater", "Boiler"]  # the order survives a reload

    # The battery charges as fast as it can and 1.2 kW goes to the grid: the heater (1.0 kW) may use that.
    hass.states.async_set("sensor.grid", "-1200", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.solar", "4000", {"unit_of_measurement": "W"})
    await runtime.async_evaluate()
    assert heater.last_decision.reason != "battery_first"
    assert "cannot take more sun (1.2 kW goes to the grid)" in heater.reason


async def test_battery_full_today(hass: HomeAssistant) -> None:
    """Battery first steps aside when today's sun (at a margin) still fills the battery as well."""
    entry = await _setup(hass, solar_w="2000")
    hass.config_entries.async_update_entry(entry, options={
        **entry.data, "battery_first_soc": 80, "battery_soc_sensor": "sensor.soc",
        "battery_capacity_kwh": 5.0, "battery_full_margin": 70,
    })  # Battery full today is on by default: it decides by itself from the forecast.
    await hass.async_block_till_done()
    hass.states.async_set("sensor.soc", "60", {"unit_of_measurement": "%"})
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    boiler = next(iter(runtime.components.values()))
    boiler.config["nominal_power_kw"] = 0.4
    now = dt_util.now().replace(hour=10, minute=0, second=0, microsecond=0)
    runtime.base_kw = 0.3
    # A sunny day: 6 hours of 3.3 kW left, 3 kW above the house = 18 kWh, at 70% = 12.6 kWh.
    runtime.forecast_hours = [(now + timedelta(hours=h), 3.3) for h in range(6)]
    runtime._read_sources()
    ok, args = runtime.battery_today(now, 0.4)
    assert ok is True
    assert args == {"left": 12.6, "need": 2.0, "extra": 0.4, "margin": 70}
    assert runtime._battery_first_block(boiler, now) is None
    assert "may go first" in boiler.extra_reason

    # A grey day: 1 kWh above the house, at 70% = 0.7 kWh: the battery goes first.
    runtime.forecast_hours = [(now + timedelta(hours=h), 0.8) for h in range(2)]
    block = runtime._battery_first_block(boiler, now)
    assert block.reason == "battery_first_today"
    assert block.args["need"] == 2.0

    # Without a capacity it cannot work it out: plain Battery first.
    hass.config_entries.async_update_entry(entry, options={**entry.options, "battery_capacity_kwh": 0})
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime._read_sources()
    assert runtime._battery_first_block(next(iter(runtime.components.values())), now).reason == "battery_first"
    # ... and Attention asks for it.
    from custom_components.homesaldo.tips import collect_tips

    assert any(tip["id"] == "battcap" for tip in collect_tips(hass, runtime, set()))
    # Switched off on purpose: no question.
    hass.config_entries.async_update_entry(entry, options={**entry.options, "battery_full_today": False})
    await hass.async_block_till_done()
    assert not any(tip["id"] == "battcap" for tip in collect_tips(hass, entry.runtime_data, set()))


async def test_plan_for_tomorrow(hass: HomeAssistant) -> None:
    """Tomorrow: from tomorrow's forecast, when the boiler will probably run; no measurements yet."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    entry = await _setup(hass)
    runtime = entry.runtime_data
    now = dt_util.now().replace(hour=20, minute=0, second=0, microsecond=0)
    morning = (now + timedelta(days=1)).replace(hour=10)
    runtime.forecast_tomorrow = [(morning + timedelta(hours=h), 3.0) for h in range(4)]
    runtime.forecast_tomorrow_source = "energy"
    plan = runtime.plan_today(now, tomorrow=True)
    boiler = next(iter(runtime.components.values()))
    assert plan["day"] == "tomorrow" and plan["now"] is None and plan["samples"] == []
    assert plan["forecast_source"] == "energy" and len(plan["forecast"]) == 4
    assert plan["appliances"][boiler.subentry_id]["expected"] == [["10:00", "14:00"]]
    assert runtime.plan_today(now)["day"] == "today"

    # With battery first (up to 80%; 75% now, about 39% after the night, so about 4 kWh to go at most 2 kW an hour)
    # the boiler waits for the battery's first two hours.
    hass.config_entries.async_update_entry(
        entry, options={**entry.options, "battery_first_soc": 80, "battery_capacity_kwh": 10, "battery_max_kw": 2.0,
                        "battery_soc_sensor": "sensor.soc"},
    )
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    hass.states.async_set("sensor.soc", "75", {"unit_of_measurement": "%"})
    runtime._read_sources()
    runtime.base_kw = 0.3
    runtime.forecast_tomorrow = [(morning + timedelta(hours=h), 3.0) for h in range(4)]
    boiler = next(iter(runtime.components.values()))
    windows = runtime.plan_today(now, tomorrow=True)["appliances"][boiler.subentry_id]["expected"]
    assert windows == [["12:00", "14:00"]], windows


async def test_energy_today(hass: HomeAssistant) -> None:
    """Every round adds kWh to today; the sensors and the panel state show them."""
    entry = await _setup(hass, solar_w="3000")
    hass.states.async_set("sensor.grid", "-1000", {"unit_of_measurement": "W"})
    runtime = entry.runtime_data
    runtime._last_account = dt_util.now() - timedelta(minutes=5)
    await runtime.async_evaluate()
    today = runtime.today.summary()
    assert today["solar"] == 0.25  # 3 kW for 5 minutes
    assert today["exported"] == round(1.0 / 12, 2)
    assert today["self_consumption"] == 67
    await hass.async_block_till_done()
    state = hass.states.get("sensor.homesaldo_self_consumption_today")
    assert state is not None and state.state == "67"
    assert runtime.energy_dict()["today"]["used"] == round(2.0 / 12, 2)


async def test_night_remainder_runs_the_boiler(hass: HomeAssistant) -> None:
    """Before sunrise, a boiler that may use the remainder goes on; after sunrise it goes back."""
    entry = await _setup(hass, solar_w="0")
    sub = next(iter(entry.subentries.values()))
    hass.config_entries.async_update_subentry(entry, sub, data={**sub.data, "use_night_remainder": True})
    hass.config_entries.async_update_entry(
        entry, options={**entry.data, "night_remainder": True, "night_keep_soc": 30, "battery_soc_sensor": "sensor.soc"}
    )
    await hass.async_block_till_done()
    hass.states.async_set("sensor.soc", "60", {"unit_of_measurement": "%"})
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    runtime._next_sunrise = lambda now: now + timedelta(minutes=30)
    await runtime.async_evaluate()
    boiler = next(iter(runtime.components.values()))
    assert boiler.simulated_on is True
    assert boiler.last_decision.reason == "night_on"
    assert runtime.as_dict()["night"]["active"] is True

    runtime._next_sunrise = lambda now: now + timedelta(hours=23)
    await runtime.async_evaluate()
    assert boiler.last_decision.reason == "night_done"
    assert boiler.simulated_on is False


async def test_notification_for_the_dryer(hass: HomeAssistant) -> None:
    """Live it sends once when the sun is there; in simulation it only writes it down."""
    sent: list = []
    hass.services.async_register("notify", "phone", lambda call: sent.append(call.data["message"]))
    hass.states.async_set("binary_sensor.dryer", "off")
    entry = await _setup(hass, solar_w="3000")
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType({
                "component_type": "notify_load", "notify_services": ["notify.phone"], "busy_sensor": "binary_sensor.dryer",
                "window_start": "00:00:00", "window_end": "00:00:00", "morning": False, "run_hours": 2,
            }),
            subentry_type=SUBENTRY_COMPONENT, title="Dryer", unique_id=None,
        ),
    )
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    dryer = next(c for c in runtime.components.values() if c.name == "Dryer")
    dryer.rules["steady_minutes"] = 0
    await runtime.async_evaluate()
    assert sent == []
    assert dryer.history[0]["reason"].startswith("Simulation, would send: Dryer: now is a good moment")

    dryer.simulation = False
    dryer.notify_memory.sent_live = False
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert len(sent) == 1 and sent[0].startswith("Dryer: now is a good moment")
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert len(sent) == 1  # once a day

    hass.states.async_set("binary_sensor.dryer", "on")
    await runtime.async_evaluate()
    assert dryer.last_decision.reason == "notify_busy"
    assert runtime.effective_on(dryer) is True


async def test_test_notification(hass: HomeAssistant, hass_ws_client) -> None:
    """A test goes to the phones that exist; an unknown one is reported back."""
    sent: list = []
    hass.services.async_register("notify", "phone", lambda call: sent.append(call.data["message"]))
    await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "homesaldo/notify/test", "services": ["notify.phone", "notify.gone", "light.x"]})
    result = (await client.receive_json())["result"]
    assert result == {"sent": ["notify.phone"], "failed": ["notify.gone", "light.x"]}
    assert len(sent) == 1 and sent[0].startswith("Test:")


async def test_notification_waits_for_battery_first(hass: HomeAssistant) -> None:
    """Battery first also holds back the "now is a good moment" message."""
    sent: list = []
    hass.services.async_register("notify", "phone", lambda call: sent.append(call.data["message"]))
    hass.states.async_set("binary_sensor.dryer", "off")
    hass.states.async_set("sensor.soc", "50", {"unit_of_measurement": "%"})
    entry = await _setup(hass, solar_w="3000")
    hass.config_entries.async_update_entry(entry, options={**entry.data, "battery_first_soc": 80, "battery_soc_sensor": "sensor.soc"})
    await hass.async_block_till_done()
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType({
                "component_type": "notify_load", "notify_services": ["notify.phone"], "busy_sensor": "binary_sensor.dryer",
                "window_start": "00:00:00", "window_end": "00:00:00", "morning": False, "run_hours": 2,
            }),
            subentry_type=SUBENTRY_COMPONENT, title="Dryer", unique_id=None,
        ),
    )
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    dryer = next(c for c in runtime.components.values() if c.name == "Dryer")
    dryer.rules["steady_minutes"] = 0
    dryer.simulation = False
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert sent == []
    assert dryer.last_decision.reason == "battery_first"
    hass.states.async_set("sensor.soc", "85", {"unit_of_measurement": "%"})
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert len(sent) == 1


async def test_pause_by_holiday_mode_and_diagnostics(hass: HomeAssistant) -> None:
    """A holiday helper: appliances are left alone; diagnostics describe the setup."""
    from custom_components.homesaldo.diagnostics import async_get_config_entry_diagnostics

    hass.states.async_set("input_boolean.holiday", "on", {"friendly_name": "Holiday"})
    entry = await _setup(hass)
    hass.config_entries.async_update_entry(entry, options={**entry.data, "pause_entity": "input_boolean.holiday"})
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    await runtime.async_evaluate()
    boiler = next(iter(runtime.components.values()))
    assert boiler.reason == "On holiday: HomeSaldo leaves it alone."
    assert boiler.simulated_on is None

    hass.states.async_set("input_boolean.holiday", "off")
    await runtime.async_evaluate()
    assert boiler.simulated_on is True

    await hass.services.async_call("switch", "turn_off", {"entity_id": "switch.homesaldo_active"}, blocking=True)
    assert runtime.paused_by == "switch"
    diagnostics = await async_get_config_entry_diagnostics(hass, entry)
    assert diagnostics["appliances"][0]["type"] == "switch_load"
    assert diagnostics["sources"].get("notify_default", "**REDACTED**") == "**REDACTED**"


async def test_holiday_puts_back_and_keeps_going(hass: HomeAssistant) -> None:
    """On holiday: what HomeSaldo switched on goes off once; a ticked appliance keeps going."""
    calls: list = []
    hass.services.async_register("input_boolean", "turn_on", lambda call: calls.append(("on", call.data)))
    hass.services.async_register("input_boolean", "turn_off", lambda call: calls.append(("off", call.data)))
    entry = await _setup(hass, solar_w="3000")
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    boiler = next(iter(runtime.components.values()))
    boiler.simulation = False
    await runtime.async_evaluate()
    assert calls[-1][0] == "on" and boiler.switched_on
    hass.states.async_set("input_boolean.boiler", "on")

    await hass.services.async_call("switch", "turn_on", {"entity_id": "switch.homesaldo_holiday"}, blocking=True)
    assert runtime.holiday_by == "switch"
    assert calls[-1][0] == "off" and not boiler.switched_on
    assert boiler.reason == "On holiday: HomeSaldo leaves it alone."
    assert boiler.history[0]["reason"].startswith("Holiday: HomeSaldo put back")
    count = len(calls)
    hass.states.async_set("input_boolean.boiler", "off")
    await runtime.async_evaluate()
    assert len(calls) == count  # hands off after that

    # Ticked: it keeps going on holiday (after its minimum off time).
    boiler.config["holiday_keep"] = True
    boiler.memory.last_change = dt_util.now() - timedelta(minutes=30)
    await runtime.async_evaluate()
    assert calls[-1][0] == "on"
    assert boiler.reason.endswith("On holiday: keeps going.")


async def test_holiday_tick_is_saved(hass: HomeAssistant, hass_ws_client) -> None:
    """The Holiday card saves its tick and temperature through the normal appliance check."""
    entry = await _setup(hass)
    subentry_id = next(iter(entry.subentries))
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "homesaldo/appliance/patch", "subentry_id": subentry_id,
                            "data": {"holiday_keep": True, "holiday_temp": 26}})
    response = await client.receive_json()
    assert response["success"], response
    await hass.async_block_till_done()
    data = hass.config_entries.async_get_entry(entry.entry_id).subentries[subentry_id].data
    assert data["holiday_keep"] is True and data["holiday_temp"] == 26.0
    await client.send_json({"id": 2, "type": "homesaldo/appliance/patch", "subentry_id": subentry_id, "data": {"holiday_temp": 99}})
    assert not (await client.receive_json())["success"]


def test_holiday_temperature() -> None:
    """Cooling on holiday: 27 °C unless set; heating: its own temperature."""
    from custom_components.homesaldo.runtime import ComponentRuntime, HomeSaldoRuntime

    cool = ComponentRuntime(subentry_id="a", name="A", config={"component_type": "climate_load", "hvac_mode": "cool"})
    heat = ComponentRuntime(subentry_id="b", name="B", config={"component_type": "climate_load", "hvac_mode": "heat"})
    own = ComponentRuntime(subentry_id="c", name="C", config={"component_type": "climate_load", "hvac_mode": "cool", "holiday_temp": 26})
    temp = HomeSaldoRuntime.holiday_temp
    assert temp(None, cool) == 27.0 and temp(None, heat) == 20.0 and temp(None, own) == 26.0


async def test_an_air_conditioner_on_without_homesaldo_is_really_on(hass: HomeAssistant) -> None:
    """The panel shows what it really does, also when someone else has it running."""
    from custom_components.homesaldo.runtime import ComponentRuntime

    entry = await _setup(hass)
    runtime = entry.runtime_data
    airco = ComponentRuntime(subentry_id="a", name="A", config={
        "component_type": "climate_load", "hvac_mode": "cool", "target_entities": ["climate.one", "climate.two"]})
    assert runtime.real_on(airco) is None  # not known yet
    hass.states.async_set("climate.one", "off")
    hass.states.async_set("climate.two", "unavailable")
    assert runtime.real_on(airco) is False
    hass.states.async_set("climate.two", "heat")
    assert runtime.real_on(airco) is True and runtime.effective_on(airco) is False


async def test_ev_uses_last_known_level_when_the_car_sleeps(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.car_range", "180", {"unit_of_measurement": "km"})
    hass.states.async_set("select.charger_mode", "default", {"options": ["default", "custom_solar"]})
    entry = await _setup(hass)
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType({
                "component_type": "ev_load", "level_sensor": "sensor.car_range", "level_unit": "km", "level_max": 450,
                "mode_select": "select.charger_mode", "solar_option": "custom_solar", "full_option": "default",
                "window_start": "00:00:00", "window_end": "00:00:00",
            }),
            subentry_type=SUBENTRY_COMPONENT, title="Electric car", unique_id=None,
        ),
    )
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    await runtime.async_evaluate()
    car = next(c for c in runtime.components.values() if c.name == "Electric car")
    assert car.ev_level == 180
    hass.states.async_set("sensor.car_range", "unknown", {"unit_of_measurement": "km"})
    await runtime.async_evaluate()
    assert car.ev_level == 180
    assert "the car is asleep; last known" in car.reason


async def test_attention_points(hass: HomeAssistant, hass_ws_client) -> None:
    """A power meter on the boiler's own device is pointed out, and one click uses it."""
    from homeassistant.helpers import device_registry as dr, entity_registry as er

    other = MockConfigEntry(domain="test")
    other.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(config_entry_id=other.entry_id, identifiers={("test", "plug")})
    entities = er.async_get(hass)
    entities.async_get_or_create("input_boolean", "test", "boiler", device_id=device.id, suggested_object_id="boiler")
    entities.async_get_or_create("sensor", "test", "plug_watt", device_id=device.id, suggested_object_id="plug_watt")
    hass.states.async_set("sensor.plug_watt", "0", {"unit_of_measurement": "W", "friendly_name": "Plug power"})
    entry = await _setup(hass)
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "homesaldo/state"})
    tips = (await client.receive_json())["result"]["tips"]
    tip = next(t for t in tips if t["id"].startswith("power:"))
    # Named as people know it, not by its entity id.
    assert "Plug power" in tip["text"] and "sensor.plug_watt" not in tip["text"]
    assert tip["action"]["type"] == "patch_appliance"

    await client.send_json({"id": 2, "type": "homesaldo/appliance/patch", "subentry_id": tip["action"]["id"], "data": tip["action"]["data"]})
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    assert next(iter(entry.subentries.values())).data["power_sensors"] == ["sensor.plug_watt"]

    await client.send_json({"id": 3, "type": "homesaldo/tips/hide", "tip": "battery"})
    assert (await client.receive_json())["success"]
    await client.send_json({"id": 4, "type": "homesaldo/state"})
    tips = (await client.receive_json())["result"]["tips"]
    assert not any(t["id"] in ("battery",) or t["id"].startswith("power:") for t in tips)


async def test_solar_buffer_cools_one_degree_extra(hass: HomeAssistant) -> None:
    calls: list = []
    hass.services.async_register("climate", "set_temperature", lambda call: calls.append(dict(call.data)))
    hass.services.async_register("climate", "set_hvac_mode", lambda call: None)
    hass.states.async_set("sensor.solar", "6000", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("climate.office", "off", {"temperature": 19})
    entry = MockConfigEntry(
        domain=DOMAIN, title="HomeSaldo", unique_id=DOMAIN,
        data={CONF_SOLAR_SENSORS: ["sensor.solar"], CONF_GRID_SENSOR: "sensor.grid", CONF_GRID_IMPORT_POSITIVE: True, CONF_CONTROL_SIGNAL: "solar_power"},
        subentries_data=[ConfigSubentryData(
            data={"component_type": "climate_load", "target_entities": ["climate.office"], "hvac_mode": "cool",
                  "window_start": "00:00:00", "window_end": "00:00:00", "min_on_minutes": 0, "min_off_minutes": 0, "buffer_degrees": 1},
            subentry_type=SUBENTRY_COMPONENT, title="Aircos", unique_id=None)],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    aircos = next(iter(runtime.components.values()))
    aircos.simulation = False
    await runtime.async_evaluate()
    assert aircos.active and not aircos.buffer_on
    aircos.buffer_since = dt_util.now() - timedelta(minutes=11)
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert aircos.buffer_on
    assert calls[-1] == {"entity_id": "climate.office", "temperature": 22.0}
    assert "Solar buffer: −1.0 °C, to 22.0 °C." in aircos.reason

    hass.states.async_set("sensor.solar", "3500", {"unit_of_measurement": "W"})
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert not aircos.buffer_on
    assert calls[-1] == {"entity_id": "climate.office", "temperature": 23.0}


async def test_export_and_import(hass: HomeAssistant, hass_ws_client) -> None:
    """The exported file brings the same appliances back, in simulation, with their numbers."""
    entry = await _setup(hass)
    runtime = entry.runtime_data
    boiler = next(iter(runtime.components.values()))
    boiler.rules["on_above"] = 2.2
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "homesaldo/config/export"})
    exported = (await client.receive_json())["result"]
    assert exported["format"] == "homesaldo-config"
    assert exported["appliances"][0]["title"] == "Boiler"
    assert exported["appliances"][0]["rules"]["on_above"] == 2.2

    await client.send_json({"id": 2, "type": "homesaldo/config/import", "config": exported, "replace": True})
    result = (await client.receive_json())["result"]
    assert result == {"ok": True, "added": 1, "removed": 1, "sources": True}
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    imported = next(iter(runtime.components.values()))
    assert imported.name == "Boiler"
    assert imported.subentry_id != boiler.subentry_id
    assert imported.rules["on_above"] == 2.2
    assert imported.simulation is True

    await client.send_json({"id": 3, "type": "homesaldo/config/import", "config": {"format": "something else"}})
    assert (await client.receive_json())["success"] is False


def test_ev_least_charge_power() -> None:
    """The least the car charges with: learned, between one phase (1.4 kW) and three phases (4.2 kW)."""
    from types import SimpleNamespace

    from custom_components.homesaldo.runtime import HomeSaldoRuntime

    least = HomeSaldoRuntime.ev_min_kw
    assert least(None, SimpleNamespace(config={}, profile=None)) == 1.4
    assert least(None, SimpleNamespace(config={}, profile=SimpleNamespace(low_kw=0.9))) == 1.4
    assert least(None, SimpleNamespace(config={}, profile=SimpleNamespace(low_kw=3.1))) == 3.1
    # Mostly charged at full power at night: still only the three-phase minimum.
    assert least(None, SimpleNamespace(config={}, profile=SimpleNamespace(low_kw=11.0))) == 4.2
    # Set by the user, for a charger that switches to one phase on sun.
    assert least(None, SimpleNamespace(config={"solar_min_kw": 1.4}, profile=SimpleNamespace(low_kw=4.8))) == 1.4

    from custom_components.homesaldo.config_flow import validate_appliance

    settings = {"level_sensor": "sensor.car", "level_unit": "km", "level_max": 450, "mode_select": "select.charger",
                "solar_option": "custom_solar", "full_option": "default", "solar_min_kw": 1.4}
    assert validate_appliance("ev_load", settings)["solar_min_kw"] == 1.4


async def test_messages_sent_today_survive_a_reload(hass: HomeAssistant) -> None:
    """The morning advice and "now is a good moment" go out once a day, also after a reload."""
    entry = await _setup(hass)
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType({"component_type": "notify_load", "window_start": "00:00:00", "window_end": "00:00:00"}),
            subentry_type=SUBENTRY_COMPONENT, title="Dryer", unique_id=None,
        ),
    )
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    dryer = next(c for c in runtime.components.values() if c.name == "Dryer")
    dryer.notify_memory.new_day(dt_util.now().date().isoformat())
    dryer.notify_memory.sent_morning = True
    dryer.notify_memory.sent_live = True
    await runtime.async_evaluate()
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    dryer = next(c for c in entry.runtime_data.components.values() if c.name == "Dryer")
    assert dryer.notify_memory.sent_morning is True and dryer.notify_memory.sent_live is True


async def test_one_morning_message_for_several_appliances(hass: HomeAssistant) -> None:
    """Morning advice for the washer and the dryer goes out as one message per phone."""
    from custom_components.homesaldo.runtime import ComponentRuntime

    sent: list = []
    hass.services.async_register("notify", "phone", lambda call: sent.append(call.data["message"]))
    entry = await _setup(hass)
    runtime = entry.runtime_data
    now = dt_util.now()
    for name, part in (("Washer", "Washer 11:15–15:45"), ("Dryer", "Dryer 12:00–15:00")):
        appliance = ComponentRuntime(
            subentry_id=name, name=name, config={"component_type": "notify_load", "notify_services": ["notify.phone"]}
        )
        appliance.simulation = False
        await runtime._async_send(appliance, f"{name}: advice", now, morning=(part, 21.4))
        assert appliance.history[0]["reason"] == f"Sent: {name}: advice"
    assert sent == []
    await runtime._async_flush_morning()
    await hass.async_block_till_done()
    assert sent == ["Good moments today, on the sun: Washer 11:15–15:45 · Dryer 12:00–15:00 (forecast 21.4 kWh)."]

    # Only one appliance with advice: its own message, as before.
    appliance.history.clear()
    await runtime._async_send(appliance, "Dryer: advice", now, morning=("Dryer 12:00–15:00", 21.4))
    await runtime._async_flush_morning()
    await hass.async_block_till_done()
    assert sent[-1] == "Dryer: advice"


async def test_appliance_devices_hang_under_the_homesaldo_device(hass: HomeAssistant) -> None:
    """Each appliance's device links to the HomeSaldo device (by device id on newer Home Assistant)."""
    from homeassistant.helpers import device_registry as dr

    entry = await _setup(hass)
    runtime = entry.runtime_data
    registry = dr.async_get(hass)
    hub = registry.async_get(runtime.hub_device_id)
    assert hub is not None and hub.name == "HomeSaldo"
    sid = next(iter(runtime.components))
    if hasattr(registry, "async_get_device_by_identifier"):
        device = registry.async_get_device_by_identifier((DOMAIN, sid), entry.entry_id)
    else:
        device = registry.async_get_device(identifiers={(DOMAIN, sid)})
    assert device is not None and device.via_device_id == hub.id


async def test_remote_start_washer(hass: HomeAssistant) -> None:
    """A washer you made ready starts on the sun; running it is left alone, and Start now works at once."""
    pressed: list = []
    sent: list = []
    hass.services.async_register("button", "press", lambda call: pressed.append(call.data["entity_id"]))
    hass.services.async_register("notify", "phone", lambda call: sent.append(call.data["message"]))
    hass.states.async_set("binary_sensor.washer_remote_start_allowed", "off")
    hass.states.async_set("sensor.washer_operation_state", "ready")
    hass.states.async_set("button.washer_start", "unknown")
    entry = await _setup(hass, solar_w="3000")
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType({
                "component_type": "notify_load", "notify_services": ["notify.phone"],
                "busy_sensor": "sensor.washer_operation_state", "start_entity": "button.washer_start",
                "ready_sensor": "binary_sensor.washer_remote_start_allowed",
                "window_start": "00:00:00", "window_end": "00:00:00", "morning": False, "run_hours": 2,
            }),
            subentry_type=SUBENTRY_COMPONENT, title="Washer", unique_id=None,
        ),
    )
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    washer = next(c for c in runtime.components.values() if c.name == "Washer")
    assert washer.remote and washer.modes == ["auto", "on", "off"]
    washer.rules["steady_minutes"] = 0
    washer.simulation = False

    # Not made ready: it does not start, but once a day the usual message says now is a good moment.
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert pressed == [] and washer.last_decision.reason == "rs_not_ready"
    assert len(sent) == 1 and "Start it yourself, or make it ready with Remote Start" in sent[0]
    assert washer.reason == "Not made ready; a message went out that now is a good moment."
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert len(sent) == 1  # once a day

    # Ready (Remote Start pressed on the machine) and enough sun: one press, and a message.
    hass.states.async_set("binary_sensor.washer_remote_start_allowed", "on")
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert pressed == ["button.washer_start"]
    assert sent and sent[-1].startswith("Washer started on the sun")
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert pressed == ["button.washer_start"]  # never twice

    # It runs: HomeSaldo leaves it alone, also when the sun goes.
    hass.states.async_set("sensor.washer_operation_state", "BSH.Common.EnumType.OperationState.Run")
    hass.states.async_set("binary_sensor.washer_remote_start_allowed", "off")
    await runtime.async_evaluate()
    assert washer.last_decision.reason == "rs_running" and runtime.effective_on(washer) is True

    # Next load, made ready again, no sun: Start now starts it at once, then it is automatic again.
    hass.states.async_set("sensor.washer_operation_state", "finished")
    hass.states.async_set("binary_sensor.washer_remote_start_allowed", "on")
    hass.states.async_set("sensor.solar", "0", {"unit_of_measurement": "W"})
    washer.notify_memory.pressed_at = None
    await runtime.async_evaluate()
    assert len(pressed) == 1
    await runtime.async_set_mode(washer, "on")
    await hass.async_block_till_done()
    assert len(pressed) == 2 and washer.mode == "auto"


async def test_switched_off_by_someone_else_stays_off_today(hass: HomeAssistant) -> None:
    """HomeSaldo switched it on, you switched it off: not on again today, until you tap Automatic."""
    calls: list = []
    hass.services.async_register("input_boolean", "turn_on", lambda call: calls.append("on"))
    hass.services.async_register("input_boolean", "turn_off", lambda call: calls.append("off"))
    entry = await _setup(hass)
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    boiler = next(iter(runtime.components.values()))
    boiler.simulation = False
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert calls == ["on"] and boiler.switched_on
    hass.states.async_set("input_boolean.boiler", "on")
    await runtime.async_evaluate()

    # You switch it off.
    hass.states.async_set("input_boolean.boiler", "off")
    boiler.memory.last_change = dt_util.now() - timedelta(hours=1)
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert calls == ["on"] and boiler.last_decision.reason == "hands_off"
    assert boiler.history[0]["reason"].startswith("Switched off outside HomeSaldo")
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert calls == ["on"]
    assert runtime._running_state()[boiler.subentry_id]["hands_off_day"] == dt_util.now().date().isoformat()

    # Tapping Automatic hands it back to HomeSaldo (after its usual minimum time off).
    boiler.memory.last_change = dt_util.now() - timedelta(hours=1)
    await runtime.async_set_mode(boiler, "auto")
    await hass.async_block_till_done()
    assert calls == ["on", "on"]


async def test_air_conditioner_changed_by_someone_else(hass: HomeAssistant) -> None:
    """Turned off by hand while HomeSaldo cooled: nothing is put back, and it is left alone today."""
    calls: list = []
    hass.services.async_register("climate", "set_temperature", lambda call: calls.append(("set", dict(call.data))))
    hass.services.async_register("climate", "set_hvac_mode", lambda call: calls.append(("mode", dict(call.data))))
    hass.states.async_set("sensor.solar", "4000", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("climate.office", "heat", {"temperature": 19, "current_temperature": 26})
    entry = MockConfigEntry(
        domain=DOMAIN, title="HomeSaldo", unique_id=DOMAIN,
        data={CONF_SOLAR_SENSORS: ["sensor.solar"], CONF_GRID_SENSOR: "sensor.grid", CONF_GRID_IMPORT_POSITIVE: True, CONF_CONTROL_SIGNAL: "solar_power"},
        subentries_data=[ConfigSubentryData(
            data={"component_type": "climate_load", "target_entities": ["climate.office"], "hvac_mode": "cool",
                  "window_start": "00:00:00", "window_end": "00:00:00", "min_on_minutes": 0, "min_off_minutes": 0},
            subentry_type=SUBENTRY_COMPONENT, title="Aircos", unique_id=None,
        )],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    aircos = next(iter(runtime.components.values()))
    aircos.simulation = False
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert aircos.active and calls[0] == ("mode", {"entity_id": "climate.office", "hvac_mode": "cool"}) and calls[1][0] == "set"
    hass.states.async_set("climate.office", "cool", {"temperature": 23, "current_temperature": 26})

    # Right after the start the unit is still catching up: that is not a change by someone else.
    await runtime.async_evaluate()
    assert aircos.active

    # Someone turns it off.
    hass.states.async_set("climate.office", "off", {"temperature": 23, "current_temperature": 26})
    aircos.memory.last_change = aircos.asked_at = dt_util.now() - timedelta(minutes=10)
    calls.clear()
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert not aircos.active and aircos.snapshot == {}
    assert calls == []  # not put back to heating, not started again
    assert aircos.last_decision.reason == "hands_off"
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert calls == []


async def test_a_failing_device_is_shown_and_does_not_stop_the_loop(hass: HomeAssistant, caplog) -> None:
    """A switch whose action fails: the card says so, it is logged once, and the next round tries again."""
    from homeassistant.exceptions import HomeAssistantError

    tries: list = []

    def fail(call) -> None:
        tries.append(call)
        raise HomeAssistantError("device offline")

    hass.services.async_register("input_boolean", "turn_on", fail)
    entry = await _setup(hass)
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    component = next(iter(runtime.components.values()))
    component.simulation = False
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert len(tries) == 2 and component.failing is True
    assert component.reason.startswith("That did not work: device offline")
    assert caplog.text.count("Could not switch Boiler") == 1
    # The day's bookkeeping still ran.
    assert runtime._last_account is not None


async def test_an_energy_meter_is_not_read_as_power(hass: HomeAssistant) -> None:
    """A kWh sensor picked by mistake reads as "not there", never as thousands of kW."""
    entry = await _setup(hass)
    runtime = entry.runtime_data
    hass.states.async_set("sensor.grid", "12345", {"unit_of_measurement": "kWh"})
    hass.states.async_set("sensor.solar", "nan", {"unit_of_measurement": "W"})
    await runtime.async_evaluate()
    assert runtime.grid_kw is None and runtime.solar_kw is None


async def test_everyone_may_change_a_mode(hass: HomeAssistant, hass_ws_client, hass_admin_user) -> None:
    """A household member without admin rights can still say "on now"; changing settings stays admin-only."""
    hass_admin_user.groups = []
    entry = await _setup(hass)
    component = next(iter(entry.runtime_data.components.values()))
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "homesaldo/appliance/mode", "subentry_id": component.subentry_id, "mode": "on"})
    assert (await client.receive_json())["success"]
    assert component.mode == "on"
    await client.send_json({"id": 2, "type": "homesaldo/order", "ids": []})
    assert not (await client.receive_json())["success"]


async def test_a_missed_midnight_is_caught_up_after_a_restart(hass: HomeAssistant, hass_storage) -> None:
    """Home Assistant was off at midnight: a manual mode from yesterday goes back to automatic at the start."""
    yesterday = (dt_util.now().date() - timedelta(days=1)).isoformat()
    hass_storage[f"{DOMAIN}.running"] = {"version": 1, "key": f"{DOMAIN}.running", "data": {"appliances": {}, "day": yesterday}}
    entry = _entry()
    entry.add_to_hass(hass)
    hass.states.async_set("sensor.solar", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("input_boolean.boiler", "off")

    from custom_components.homesaldo.runtime import HomeSaldoRuntime

    original = HomeSaldoRuntime.async_start

    async def start_with_a_manual_mode(self) -> None:
        for component in self.components.values():
            component.mode = "on"  # as the mode entity restores it
        await original(self)

    HomeSaldoRuntime.async_start = start_with_a_manual_mode
    try:
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    finally:
        HomeSaldoRuntime.async_start = original
    component = next(iter(entry.runtime_data.components.values()))
    assert component.mode == "auto"
    assert hass_storage[f"{DOMAIN}.running"]["data"]["day"] == dt_util.now().date().isoformat()


async def test_the_logbook_survives_a_restart(hass: HomeAssistant) -> None:
    """What HomeSaldo did (or would have done) is still in the panel's logbook after a restart or update."""
    entry = await _setup(hass)
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    component = next(iter(runtime.components.values()))
    assert component.history, "the simulated switch-on is in the logbook"
    before = list(component.history)

    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    component = next(iter(entry.runtime_data.components.values()))
    after = list(component.history)
    assert all(row in after for row in before)


async def test_a_renamed_switch_is_followed(hass: HomeAssistant) -> None:
    """You give the boiler's switch a new entity id: HomeSaldo keeps using it, nothing to pick again."""
    registry = er.async_get(hass)
    registry.async_get_or_create("input_boolean", "test", "boiler", suggested_object_id="boiler")
    entry = await _setup(hass)
    registry.async_update_entity("input_boolean.boiler", new_entity_id="input_boolean.kitchen_boiler")
    await hass.async_block_till_done()
    subentry = next(iter(entry.subentries.values()))
    assert subentry.data[CONF_TARGET_ENTITY] == "input_boolean.kitchen_boiler"
    component = next(iter(entry.runtime_data.components.values()))
    assert component.config[CONF_TARGET_ENTITY] == "input_boolean.kitchen_boiler"


async def test_a_removed_switch_is_pointed_out(hass: HomeAssistant) -> None:
    """A switch that no longer exists gets an attention point, with a way to pick it again."""
    from custom_components.homesaldo.tips import collect_tips

    entry = await _setup(hass)
    runtime = entry.runtime_data
    assert not [t for t in collect_tips(hass, runtime, set()) if t["id"].startswith("missing:")]
    hass.states.async_remove("input_boolean.boiler")
    tips = [t for t in collect_tips(hass, runtime, set()) if t["id"].startswith("missing:")]
    assert len(tips) == 1 and tips[0]["level"] == "warn" and "input_boolean.boiler" in tips[0]["text"]
    assert tips[0]["action"]["type"] == "edit"


async def test_a_settings_change_needs_no_warm_up_and_keeps_what_was_learned(hass: HomeAssistant) -> None:
    """After a reload (a slider, a new appliance) HomeSaldo goes on at once and still knows what it learned."""
    entry = await _setup(hass)
    runtime = entry.runtime_data
    runtime.learned_at = dt_util.utcnow()
    runtime.base_kw = 0.42
    await runtime.async_evaluate()  # saves what was learned with the running state
    await hass.async_block_till_done()
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    assert runtime.base_kw == 0.42 and runtime.learned_at is not None
    assert dt_util.utcnow() - runtime.started >= timedelta(minutes=2)  # no warm-up after a reload


async def test_one_of_two_solar_sensors_gone_holds_briefly(hass: HomeAssistant, freezer) -> None:
    """A second inverter that drops out for a moment does not look like less sun; one that stays away is left out."""
    entry = await _setup(hass)
    hass.config_entries.async_update_entry(entry, options={**entry.options, "solar_sensors": ["sensor.solar", "sensor.solar2"]})
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    hass.states.async_set("sensor.solar", "2000", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.solar2", "1000", {"unit_of_measurement": "W"})
    runtime._read_sources()
    assert runtime.solar_kw == 3.0
    hass.states.async_set("sensor.solar2", "unavailable")
    runtime._read_sources()
    assert runtime.solar_kw is None  # held, not 2.0
    freezer.tick(timedelta(minutes=11))
    runtime._read_sources()
    assert runtime.solar_kw == 2.0  # still away: the other one counts alone


async def test_switched_on_this_round_counts_for_the_ones_after_it(hass: HomeAssistant) -> None:
    """The boiler just went on and its meter does not show it yet: the heater must not count on the same sun."""
    calls: list = []
    hass.services.async_register("input_boolean", "turn_on", lambda call: calls.append(call))
    hass.states.async_set("input_boolean.heater", "off")
    entry = await _setup(hass, solar_w="2000")
    hass.data.pop("homesaldo_started", None)
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType({
                CONF_TARGET_ENTITY: "input_boolean.heater", "window_start": "00:00:00", "window_end": "00:00:00",
                "nominal_power_kw": 1.0,
            }),
            subentry_type=SUBENTRY_COMPONENT, title="Heater", unique_id=None,
        ),
    )
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    boiler = next(c for c in runtime.components.values() if c.name == "Boiler")
    heater = next(c for c in runtime.components.values() if c.name == "Heater")
    boiler.config["nominal_power_kw"] = 1.0
    heater.rules["on_above"] = 1.5
    for component in (boiler, heater):
        component.simulation = False
    await runtime.async_set_order([boiler.subentry_id, heater.subentry_id])
    await hass.async_block_till_done()
    # The boiler went on (2.0 kW of sun, from 1.5 kW); the heater sees 2.0 - 1.0 = 1.0 kW, below its 1.5 kW.
    assert boiler.last_decision.target_on is True
    assert heater.claimed_before_kw == 1.0
    assert boiler.claim_kw == 1.0 and heater.claim_kw == 0.0  # what the panel draws
    assert [call.data["entity_id"] for call in calls] == ["input_boolean.boiler"]


async def test_an_appliance_without_a_device_is_refused(hass: HomeAssistant, hass_ws_client) -> None:
    entry = await _setup(hass)
    client = await hass_ws_client(hass)
    for number, ctype in enumerate(("climate_load", "heatpump_load"), start=1):
        data = {"component_type": ctype, "target_entities": []}
        await client.send_json({"id": number, "type": "homesaldo/appliance/save", "title": "Empty", "data": data})
        msg = await client.receive_json()
        assert not msg["success"]
        assert msg["error"]["code"] == "invalid_data"
    assert len(entry.subentries) == 1
