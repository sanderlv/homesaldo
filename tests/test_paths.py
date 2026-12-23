"""Live paths: what HomeSaldo really does with a washer, air conditioners, a heat pump and phones."""

from __future__ import annotations

from datetime import timedelta
from types import MappingProxyType
from typing import Any
from unittest.mock import patch

from homeassistant.config_entries import ConfigSubentry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util

from custom_components.homesaldo.const import SUBENTRY_COMPONENT
from custom_components.homesaldo.runtime import ComponentRuntime, HomeSaldoRuntime

from .test_init import _setup


async def _add(hass: HomeAssistant, entry: Any, title: str, data: dict[str, Any]) -> tuple[HomeSaldoRuntime, ComponentRuntime]:
    """Add an appliance and return the runtime after the reload, past its warm-up."""
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(
            data=MappingProxyType({"window_start": "00:00:00", "window_end": "00:00:00", **data}),
            subentry_type=SUBENTRY_COMPONENT, title=title, unique_id=None,
        ),
    )
    await hass.async_block_till_done()
    runtime: HomeSaldoRuntime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    component = next(c for c in runtime.components.values() if c.name == title)
    return runtime, component


def _record(hass: HomeAssistant, domain: str, service: str, calls: list[tuple[str, dict[str, Any]]], fail: bool = False) -> None:
    def handle(call: ServiceCall) -> None:
        calls.append((f"{domain}.{service}", dict(call.data)))
        if fail:
            raise HomeAssistantError("device offline")

    hass.services.async_register(domain, service, handle)


async def test_remote_start_presses_on_the_sun_and_tells_the_phones(hass: HomeAssistant) -> None:
    """Made ready, enough sun: live, HomeSaldo presses start and the phones hear it; afterwards it waits."""
    calls: list[tuple[str, dict[str, Any]]] = []
    hass.states.async_set("button.washer_start", "unknown")
    hass.states.async_set("binary_sensor.washer_ready", "on")
    hass.states.async_set("sensor.washer_state", "Ready")
    entry = await _setup(hass, solar_w="3500")
    runtime, washer = await _add(hass, entry, "Washer", {
        "component_type": "notify_load", "start_entity": "button.washer_start", "ready_sensor": "binary_sensor.washer_ready",
        "busy_sensor": "sensor.washer_state", "notify_services": ["notify.mobile_app_phone"], "nominal_power_kw": 2.0,
    })
    _record(hass, "button", "press", calls)
    _record(hass, "notify", "mobile_app_phone", calls)
    washer.simulation = False
    washer.rules["steady_minutes"] = 0
    washer.rules["on_above"] = 2.0
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert ("button.press", {"entity_id": "button.washer_start"}) in calls
    assert any(name == "notify.mobile_app_phone" for name, _ in calls)
    assert washer.notify_memory.pressed_at is not None
    # Pressed once: the next rounds do not press again.
    presses = sum(1 for name, _ in calls if name == "button.press")
    await runtime.async_evaluate()
    assert sum(1 for name, _ in calls if name == "button.press") == presses


async def test_remote_start_that_fails_says_so(hass: HomeAssistant) -> None:
    """The machine refuses the start (door opened, say): the card says so, nothing is sent."""
    calls: list[tuple[str, dict[str, Any]]] = []
    hass.states.async_set("binary_sensor.washer_ready", "on")
    hass.states.async_set("sensor.washer_state", "Ready")
    entry = await _setup(hass, solar_w="3500")
    runtime, washer = await _add(hass, entry, "Washer", {
        "component_type": "notify_load", "start_entity": "button.washer_start", "ready_sensor": "binary_sensor.washer_ready",
        "busy_sensor": "sensor.washer_state",
    })
    _record(hass, "button", "press", calls, fail=True)
    washer.simulation = False
    washer.rules["steady_minutes"] = 0
    washer.rules["on_above"] = 2.0
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert washer.reason.startswith("Could not press start: device offline")
    # Not pressed after all: the next round tries again instead of waiting for a program that never started.
    assert len(calls) >= 2 and washer.notify_memory.pressed_at is None


async def test_remote_start_in_simulation_and_while_warming_up(hass: HomeAssistant) -> None:
    """In simulation it only writes down that it would start; just after a start it waits for the warm-up."""
    hass.states.async_set("binary_sensor.washer_ready", "on")
    hass.states.async_set("sensor.washer_state", "Ready")
    entry = await _setup(hass, solar_w="3500")
    runtime, washer = await _add(hass, entry, "Washer", {
        "component_type": "notify_load", "start_entity": "button.washer_start", "ready_sensor": "binary_sensor.washer_ready",
        "busy_sensor": "sensor.washer_state",
    })
    washer.rules["steady_minutes"] = 0
    washer.rules["on_above"] = 2.0
    runtime.started = dt_util.utcnow()  # warming up
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert washer.reason.startswith("Just started")
    assert washer.notify_memory.pressed_at is None
    runtime.started = dt_util.utcnow() - timedelta(minutes=5)
    await runtime.async_evaluate()
    assert washer.history and washer.history[0]["simulated"] is True


async def test_remote_start_waits_for_the_battery(hass: HomeAssistant) -> None:
    """Battery first holds back a start on the sun."""
    hass.states.async_set("binary_sensor.washer_ready", "on")
    hass.states.async_set("sensor.washer_state", "Ready")
    hass.states.async_set("sensor.soc", "40", {"unit_of_measurement": "%"})
    entry = await _setup(hass, solar_w="3500")
    hass.config_entries.async_update_entry(entry, options={**entry.data, "battery_first_soc": 80, "battery_soc_sensor": "sensor.soc",
                                                           "battery_full_today": False})
    await hass.async_block_till_done()
    runtime, washer = await _add(hass, entry, "Washer", {
        "component_type": "notify_load", "start_entity": "button.washer_start", "ready_sensor": "binary_sensor.washer_ready",
        "busy_sensor": "sensor.washer_state",
    })
    washer.rules["steady_minutes"] = 0
    washer.rules["on_above"] = 2.0
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert washer.last_decision is not None and washer.last_decision.reason == "battery_first"
    assert washer.notify_memory.pressed_at is None


async def test_air_conditioners_start_and_go_back_unit_by_unit(hass: HomeAssistant) -> None:
    """Live: both units cool on the sun; when the sun goes, each goes back the way it was, also after a failure."""
    calls: list[tuple[str, dict[str, Any]]] = []
    for unit in ("climate.office", "climate.attic"):
        hass.states.async_set(unit, "off", {"temperature": 21, "current_temperature": 27, "hvac_modes": ["off", "cool", "heat"]})
    hass.states.async_set("sensor.outside", "28", {"unit_of_measurement": "°C"})
    entry = await _setup(hass, solar_w="4000")
    runtime, aircos = await _add(hass, entry, "Aircos", {
        "component_type": "climate_load", "target_entities": ["climate.office", "climate.attic"], "hvac_mode": "cool",
        "outside_sensor": "sensor.outside", "nominal_power_kw": 1.0, "min_on_minutes": 0, "min_off_minutes": 0,
    })
    _record(hass, "climate", "set_temperature", calls)
    _record(hass, "climate", "set_hvac_mode", calls)
    aircos.simulation = False
    await runtime.async_evaluate()
    assert {c[1]["entity_id"] for c in calls if c[0] == "climate.set_temperature"} == {"climate.office", "climate.attic"}
    assert aircos.active is True
    for unit in ("climate.office", "climate.attic"):
        hass.states.async_set(unit, "cool", {"temperature": 23, "current_temperature": 26, "hvac_modes": ["off", "cool", "heat"]})
    # The sun goes: back to off, unit by unit.
    calls.clear()
    hass.states.async_set("sensor.solar", "0", {"unit_of_measurement": "W"})
    aircos.rules["off_delay"] = 0
    aircos.memory.last_change = dt_util.now() - timedelta(hours=1)
    aircos.asked_at = dt_util.now() - timedelta(hours=1)
    await runtime._async_climate_restore(aircos)
    assert sorted(c[1]["entity_id"] for c in calls if c[0] == "climate.set_hvac_mode") == ["climate.attic", "climate.office"]
    assert aircos.snapshot == {}


async def test_one_air_conditioner_that_fails_stays_remembered(hass: HomeAssistant) -> None:
    """One unit refuses: the other is set; putting back keeps the failed one for the next round."""
    hass.states.async_set("climate.office", "off", {"temperature": 21, "current_temperature": 27})
    hass.states.async_set("climate.attic", "off", {"temperature": 21, "current_temperature": 27})
    entry = await _setup(hass, solar_w="4000")
    runtime, aircos = await _add(hass, entry, "Aircos", {
        "component_type": "climate_load", "target_entities": ["climate.office", "climate.attic"], "hvac_mode": "cool",
    })

    async def set_temperature(call: ServiceCall) -> None:
        if call.data["entity_id"] == "climate.attic":
            raise HomeAssistantError("offline")

    hass.services.async_register("climate", "set_temperature", set_temperature)
    hass.services.async_register("climate", "set_hvac_mode", set_temperature)
    await runtime._async_climate_start(aircos)
    assert list(aircos.snapshot) == ["climate.office"] and aircos.active
    aircos.snapshot["climate.attic"] = {"hvac_mode": "off", "temperature": 21}
    try:
        await runtime._async_climate_restore(aircos)
    except HomeAssistantError:
        pass
    assert list(aircos.snapshot) == ["climate.attic"]
    # All units refuse: the start itself fails, so the round can say so.
    aircos.snapshot = {}
    aircos.config["target_entities"] = ["climate.attic"]
    try:
        await runtime._async_climate_start(aircos)
        raised = False
    except HomeAssistantError:
        raised = True
    assert raised


async def test_heat_pump_boost_and_back(hass: HomeAssistant) -> None:
    """Live: the thermostat goes a degree up on the sun and back afterwards; a failure is kept to retry."""
    calls: list[tuple[str, dict[str, Any]]] = []
    hass.states.async_set("climate.living", "heat", {"temperature": 20.0, "current_temperature": 20.0})
    entry = await _setup(hass, solar_w="4000")
    runtime, pump = await _add(hass, entry, "Heat pump", {
        "component_type": "heatpump_load", "target_entities": ["climate.living"],
    })
    _record(hass, "climate", "set_temperature", calls)
    await runtime._async_heatpump_start(pump)
    assert calls[-1][1] == {"entity_id": "climate.living", "temperature": 21.0}
    hass.states.async_set("climate.living", "heat", {"temperature": 21.0, "current_temperature": 20.5})
    await runtime._async_heatpump_restore(pump)
    assert calls[-1][1] == {"entity_id": "climate.living", "temperature": 20.0}
    assert pump.active is False

    hass.services.async_remove("climate", "set_temperature")
    _record(hass, "climate", "set_temperature", calls, fail=True)
    hass.states.async_set("climate.living", "heat", {"temperature": 20.0, "current_temperature": 20.0})
    try:
        await runtime._async_heatpump_start(pump)
    except HomeAssistantError:
        pass
    assert pump.active is False and pump.snapshot == {}
    pump.snapshot = {"climate.living": {"before": 20.0, "set": 21.0}}
    pump.active = True
    hass.states.async_set("climate.living", "heat", {"temperature": 21.0})
    try:
        await runtime._async_heatpump_restore(pump)
    except HomeAssistantError:
        pass
    assert pump.active is True and "climate.living" in pump.snapshot


async def test_forecast_from_the_energy_dashboard_and_estimated(hass: HomeAssistant) -> None:
    """With an hourly forecast HomeSaldo uses it for today and tomorrow; without, it estimates from a day total."""
    entry = await _setup(hass)
    runtime: HomeSaldoRuntime = entry.runtime_data
    now = dt_util.now().replace(hour=10, minute=0, second=0, microsecond=0)
    today = [(now.replace(hour=h), 1.0) for h in range(9, 16)]
    tomorrow = [(m + timedelta(days=1), kw) for m, kw in today]
    with patch("custom_components.homesaldo.runtime.async_hourly_forecast", return_value=today + tomorrow):
        runtime._forecast_at = None
        await runtime._async_refresh_forecast(now)
    assert runtime.forecast_source == "energy" and len(runtime.forecast_hours) == 7
    assert runtime.forecast_tomorrow_source == "energy"

    hass.states.async_set("sensor.energy_production_today", "12", {"unit_of_measurement": "kWh"})
    hass.states.async_set("sensor.energy_production_tomorrow", "8", {"unit_of_measurement": "kWh"})
    with patch("custom_components.homesaldo.runtime.async_hourly_forecast", return_value=None):
        runtime._forecast_at = None
        await runtime._async_refresh_forecast(now)
    assert runtime.forecast_source == "estimate"
    assert round(sum(kw for _m, kw in runtime.forecast_hours), 1) == 12.0
    assert runtime.forecast_tomorrow_source == "estimate"


async def test_morning_message_with_and_without_a_good_window(hass: HomeAssistant, freezer) -> None:
    """In the morning the phones hear when today is a good moment; on a grey day the logbook says why not."""
    calls: list[tuple[str, dict[str, Any]]] = []
    freezer.move_to(dt_util.now().replace(hour=8, minute=30, second=0, microsecond=0))
    hass.states.async_set("sensor.energy_production_today", "25", {"unit_of_measurement": "kWh"})
    hass.states.async_set("binary_sensor.dryer", "off")
    entry = await _setup(hass, solar_w="0")
    runtime, dryer = await _add(hass, entry, "Dryer", {
        "component_type": "notify_load", "busy_sensor": "binary_sensor.dryer", "forecast_today": "sensor.energy_production_today",
        "notify_services": ["notify.mobile_app_phone"], "nominal_power_kw": 1.0, "morning": True, "morning_time": "08:00:00",
        "window_start": "09:00:00", "window_end": "18:00:00",
    })
    _record(hass, "notify", "mobile_app_phone", calls)
    dryer.simulation = False
    dryer.notify_memory.sent_morning = False  # the start-up round already wrote its simulated advice
    with patch.object(HomeSaldoRuntime, "notify_explain", return_value={
        "forecast": 25.0, "window": (dt_util.now().replace(hour=11, minute=0), dt_util.now().replace(hour=14, minute=0)),
    }):
        await runtime._async_notify_morning(dryer, dt_util.now(), dt_util.parse_time("18:00:00"))
        await runtime._async_flush_morning()
    await hass.async_block_till_done()
    assert any(name == "notify.mobile_app_phone" for name, _ in calls)
    assert dryer.notify_window == "11:00–14:00"

    dryer.notify_memory.sent_morning = False
    with patch.object(HomeSaldoRuntime, "notify_explain", return_value={"forecast": 3.0, "window": None}):
        await runtime._async_notify_morning(dryer, dt_util.now(), dt_util.parse_time("18:00:00"))
    assert dryer.notify_window is None
    assert "3" in dryer.history[0]["reason"]


async def test_plan_with_room_for_the_sun_windows_and_messages(hass: HomeAssistant) -> None:
    """Now & next: the night window, a daytime window, one across midnight, and a message window for today and tomorrow."""
    hass.states.async_set("sensor.soc", "60", {"unit_of_measurement": "%"})
    hass.states.async_set("sensor.energy_production_today", "20", {"unit_of_measurement": "kWh"})
    hass.states.async_set("binary_sensor.dryer", "off")
    entry = await _setup(hass)
    hass.config_entries.async_update_entry(entry, options={
        **entry.data, "night_remainder": True, "night_minutes": 90, "battery_soc_sensor": "sensor.soc",
        "night_forecast_sensor": "sensor.energy_production_today", "control_signal": "grid_export",
    })
    await hass.async_block_till_done()
    runtime, dryer = await _add(hass, entry, "Dryer", {
        "component_type": "notify_load", "busy_sensor": "binary_sensor.dryer", "nominal_power_kw": 0.5,
        "window_start": "09:00:00", "window_end": "17:00:00",
    })
    _runtime, late = await _add(hass, entry, "Late", {
        "target_entity": "input_boolean.late", "window_start": "22:00:00", "window_end": "06:00:00",
    })
    runtime = entry.runtime_data
    now = dt_util.now().replace(hour=4, minute=0)
    hours = [(now.replace(hour=h, minute=0), 2.5) for h in range(9, 17)]
    runtime.forecast_hours = hours
    runtime.forecast_tomorrow = [(m + timedelta(days=1), kw) for m, kw in hours]
    plan = runtime.plan_today(now)
    late_id = next(c.subentry_id for c in runtime.components.values() if c.name == "Late")
    dryer_id = next(c.subentry_id for c in runtime.components.values() if c.name == "Dryer")
    assert plan["appliances"][late_id]["allowed"] == [["00:00", "06:00"], ["22:00", "24:00"]]
    assert plan["appliances"][dryer_id]["allowed"] == [["09:00", "17:00"]]
    assert plan["night"] is not None
    tomorrow = runtime.plan_today(now, tomorrow=True)
    assert tomorrow["appliances"][dryer_id]["expected"]
    lines = runtime.night_explain(now)
    assert any("60" in line for line in lines) and any("20" in line for line in lines)


async def test_a_new_day_starts_a_new_ledger(hass: HomeAssistant) -> None:
    entry = await _setup(hass)
    runtime = entry.runtime_data
    today = runtime.today
    runtime._account(dt_util.now() + timedelta(days=1, minutes=1))
    assert runtime.today is not today and runtime.days[0] is today


async def test_restart_brings_back_switched_on_hands_off_and_profiles(hass: HomeAssistant) -> None:
    """What HomeSaldo switched on, a hands-off day and what was learned come back; an old profile shape is skipped."""
    entry = await _setup(hass)
    runtime = entry.runtime_data
    boiler = next(iter(runtime.components.values()))
    today = dt_util.now().date().isoformat()
    profile = {"typical_kw": 0.4, "low_kw": 0.35, "high_kw": 0.45, "peak_kw": 0.5, "runs_per_day": 2.0, "run_minutes": 60.0}
    boiler.profile = None
    from custom_components.homesaldo.engine import PowerProfile
    import dataclasses
    fields = {f.name for f in dataclasses.fields(PowerProfile)}
    good = {k: v for k, v in profile.items() if k in fields}
    for name in fields - set(good):
        good[name] = 1.0
    runtime._restore_running({boiler.subentry_id: {"switched_on": True, "hands_off_day": today, "profile": good}})
    assert boiler.switched_on is True and boiler.hands_off_day == today and boiler.profile is not None
    boiler.profile = None
    runtime._restore_running({boiler.subentry_id: {"profile": {"no_such_field": 1}}})
    assert boiler.profile is None


async def test_charger_stops_with_or_without_a_charge_switch(hass: HomeAssistant) -> None:
    """Stop: with a charge switch it is switched off; without one, the charger goes to its solar mode."""
    calls: list[tuple[str, dict[str, Any]]] = []
    hass.states.async_set("select.mode", "default", {"options": ["default", "custom_solar"]})
    hass.states.async_set("switch.charge", "on")
    entry = await _setup(hass)
    runtime, car = await _add(hass, entry, "Car", {
        "component_type": "ev_load", "mode_select": "select.mode", "solar_option": "custom_solar", "full_option": "default",
        "charge_switch": "switch.charge",
    })
    _record(hass, "switch", "turn_off", calls)
    _record(hass, "select", "select_option", calls)
    await runtime._async_ev_set(car, "stop")
    assert ("switch.turn_off", {"entity_id": "switch.charge"}) in calls
    calls.clear()
    car.config.pop("charge_switch")
    await runtime._async_ev_set(car, "stop")
    assert ("select.select_option", {"entity_id": "select.mode", "option": "custom_solar"}) in calls


async def test_holiday_puts_back_what_homesaldo_switched_on(hass: HomeAssistant) -> None:
    """Going on holiday: live, a switch HomeSaldo turned on goes off once; a failure is shown, a manual mode stays."""
    calls: list[tuple[str, dict[str, Any]]] = []
    entry = await _setup(hass)
    runtime = entry.runtime_data
    boiler = next(iter(runtime.components.values()))
    boiler.simulation = False
    boiler.switched_on = True
    hass.states.async_set("input_boolean.boiler", "on")
    _record(hass, "input_boolean", "turn_off", calls, fail=True)
    await runtime._async_release(boiler, dt_util.now(), "holiday_put_back")
    assert boiler.failing is True and boiler.reason.startswith("That did not work")
    boiler.mode = "on"
    calls.clear()
    await runtime._async_release(boiler, dt_util.now(), "holiday_put_back")
    assert calls == []


async def test_phones_that_are_missing_or_fail_do_not_stop_the_others(hass: HomeAssistant, caplog) -> None:
    calls: list[tuple[str, dict[str, Any]]] = []
    entry = await _setup(hass)
    runtime = entry.runtime_data
    _record(hass, "notify", "good", calls)
    _record(hass, "notify", "bad", calls, fail=True)
    await runtime._async_notify_phones(["notify.gone", "not_a_service", "notify.bad", "notify.good"], "Hello", "Washer")
    await hass.async_block_till_done()
    assert ("notify.good", {"title": "HomeSaldo", "message": "Hello"}) in calls
    assert "notify.gone not found" in caplog.text


async def test_heat_pump_left_alone_and_measured_appliances(hass: HomeAssistant) -> None:
    """Leave alone puts back what HomeSaldo raised; busy and charging follow their power meters when there is no other sign."""
    hass.states.async_set("climate.living", "heat", {"temperature": 20.0})
    hass.states.async_set("sensor.dryer_power", "800", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.car_power", "7000", {"unit_of_measurement": "W"})
    entry = await _setup(hass)
    runtime, pump = await _add(hass, entry, "Pump", {"component_type": "heatpump_load", "target_entities": ["climate.living"]})
    _r, dryer = await _add(hass, entry, "Dryer", {"component_type": "notify_load", "power_sensors": ["sensor.dryer_power"]})
    _r, car = await _add(hass, entry, "Car", {"component_type": "ev_load", "power_sensors": ["sensor.car_power"]})
    runtime = entry.runtime_data
    pump = next(c for c in runtime.components.values() if c.name == "Pump")
    dryer = next(c for c in runtime.components.values() if c.name == "Dryer")
    car = next(c for c in runtime.components.values() if c.name == "Car")
    pump.mode = "leave"
    assert runtime._decide_rules(pump, dt_util.now(), True, 2.0).reason == "leave_restore"
    assert runtime._decide_rules(pump, dt_util.now(), False, 2.0).reason == "leave_alone"
    assert runtime._notify_busy(dryer) is True
    assert runtime._ev_charging(car) is True
    hass.states.async_set("sensor.dryer_power", "unavailable")
    assert runtime._notify_busy(dryer) is None


async def test_reversed_meters_and_a_car_that_leaves(hass: HomeAssistant) -> None:
    """Meters that count the other way round are turned; unplugging ends a manual car mode."""
    hass.states.async_set("sensor.battery", "-1500", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.plug", "charging")
    entry = await _setup(hass)
    hass.config_entries.async_update_entry(entry, options={
        **entry.data, "grid_import_positive": False, "battery_power_sensor": "sensor.battery", "battery_charge_positive": False,
    })
    await hass.async_block_till_done()
    hass.states.async_set("sensor.grid", "800", {"unit_of_measurement": "W"})
    runtime, car = await _add(hass, entry, "Car", {"component_type": "ev_load", "plug_sensor": "sensor.plug"})
    runtime._read_sources()
    assert runtime.grid_kw == -0.8 and runtime.battery_kw == 1.5
    car.mode = "on"
    runtime._read_ev(car, dt_util.now())
    hass.states.async_set("sensor.plug", "no_ev_connected")
    runtime._read_ev(car, dt_util.now())
    assert car.mode == "auto"


async def test_waiting_messages_just_after_a_start(hass: HomeAssistant) -> None:
    """Just after a start, a good moment is not sent yet: first the warm-up."""
    hass.states.async_set("binary_sensor.dryer", "off")
    hass.states.async_set("binary_sensor.washer_ready", "off")
    hass.states.async_set("sensor.washer_state", "Ready")
    entry = await _setup(hass, solar_w="4000")
    runtime, dryer = await _add(hass, entry, "Dryer", {"component_type": "notify_load", "busy_sensor": "binary_sensor.dryer"})
    _r, washer = await _add(hass, entry, "Washer", {
        "component_type": "notify_load", "start_entity": "button.washer_start", "ready_sensor": "binary_sensor.washer_ready",
        "busy_sensor": "sensor.washer_state",
    })
    runtime = entry.runtime_data
    for c in runtime.components.values():
        c.rules["steady_minutes"] = 0
        c.rules["on_above"] = 1.0
    runtime.started = dt_util.utcnow()
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    dryer = next(c for c in runtime.components.values() if c.name == "Dryer")
    washer = next(c for c in runtime.components.values() if c.name == "Washer")
    assert dryer.reason.startswith("Just started") and washer.reason.startswith(("Just started", "Waiting until you make it ready"))


async def test_failures_in_learning_deciding_and_charging_are_contained(hass: HomeAssistant) -> None:
    """A bug or a failing charger in one place never stops the loop or learning for the rest."""
    hass.states.async_set("select.mode", "default", {"options": ["default", "custom_solar"]})
    hass.states.async_set("sensor.range", "100", {"unit_of_measurement": "km"})
    entry = await _setup(hass)
    runtime, car = await _add(hass, entry, "Car", {
        "component_type": "ev_load", "mode_select": "select.mode", "solar_option": "custom_solar", "full_option": "default",
        "level_sensor": "sensor.range", "level_unit": "km",
    })
    with patch.object(HomeSaldoRuntime, "async_learn", side_effect=RuntimeError("boom")):
        await runtime._async_learn_job()
    with patch.object(HomeSaldoRuntime, "_async_evaluate_one", side_effect=RuntimeError("boom")):
        await runtime.async_evaluate()
    assert car.reason.startswith("That did not work: boom")
    car.simulation = False
    car.failing = False
    with patch.object(HomeSaldoRuntime, "_async_ev_set", side_effect=HomeAssistantError("charger offline")):
        await runtime.async_evaluate()
    assert car.failing is True


async def test_midnight_and_what_is_kept_for_a_restart(hass: HomeAssistant) -> None:
    from custom_components.homesaldo.engine import PowerProfile
    import dataclasses

    entry = await _setup(hass)
    runtime = entry.runtime_data
    boiler = next(iter(runtime.components.values()))
    boiler.mode = "on"
    await runtime._async_midnight(dt_util.now())
    assert boiler.mode == "auto"
    boiler.profile = PowerProfile(**{f.name: 1.0 for f in dataclasses.fields(PowerProfile)})
    assert "profile" in runtime._running_state()[boiler.subentry_id]


def test_age_in_hours() -> None:
    from custom_components.homesaldo.runtime import _age_text

    assert _age_text("nl", timedelta(hours=3)) == "3 uur"
    assert _age_text("en", timedelta(hours=5)) == "5 hours"
