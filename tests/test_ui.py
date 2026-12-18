"""What the panel shows: rules as a checklist, a live preview of other numbers, and simulation as a trial."""

from __future__ import annotations

from datetime import timedelta
from types import MappingProxyType
from typing import Any

from homeassistant.config_entries import ConfigSubentry
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from custom_components.homesaldo.const import SUBENTRY_COMPONENT
from custom_components.homesaldo.tips import collect_tips

from .test_init import _heatpump_setup, _setup
from .test_websocket import _send


def _texts(component: Any) -> list[tuple[bool, str]]:
    return [(c["ok"], str(c["text"])) for c in component.checks]


async def _add(hass: HomeAssistant, entry: Any, title: str, data: dict[str, Any]) -> Any:
    hass.config_entries.async_add_subentry(
        entry, ConfigSubentry(data=MappingProxyType(data), subentry_type=SUBENTRY_COMPONENT, title=title, unique_id=None)
    )
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=10)
    return runtime, next(c for c in runtime.components.values() if c.name == title)


async def test_a_switch_lists_what_is_met_and_what_it_waits_for(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.soc", "40", {"unit_of_measurement": "%"})
    entry = await _setup(hass, solar_w="800")
    hass.config_entries.async_update_entry(entry, options={"battery_soc_sensor": "sensor.soc", "battery_first_soc": 80})
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=10)
    boiler = next(iter(runtime.components.values()))
    await runtime.async_evaluate()
    checks = _texts(boiler)
    assert (False, "More than 1.5 kW of sun (now 0.8 kW)") in checks
    assert (False, "Battery first: at least 80% (now 40%)") in checks
    assert not any("Between" in text for _ok, text in checks)  # no time window of its own

    # In simulation the switch is 'on' as HomeSaldo sees it: the check becomes whether the sun stays.
    hass.states.async_set("sensor.solar", "2500", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.soc", "90", {"unit_of_measurement": "%"})
    await runtime.async_evaluate()
    assert (True, "More than 1.5 kW of sun (now 2.5 kW)") in _texts(boiler)  # why it went on
    await runtime.async_evaluate()
    assert (True, "Sun stays above 0.8 kW (now 2.5 kW)") in _texts(boiler)  # what keeps it on

    # In a manual mode the rules do not apply, so there is no list.
    await runtime.async_set_mode(boiler, "on")
    assert boiler.checks == []


async def test_a_heat_pump_and_air_conditioners_show_their_own_conditions(hass: HomeAssistant) -> None:
    calls: list = []
    _entry, runtime, heatpump = await _heatpump_setup(hass, calls, hp_w="900")
    await runtime.async_evaluate()
    assert (True, "The heat pump runs by itself (now 0.9 kW, at least 0.3 kW)") in _texts(heatpump)

    hass.states.async_set("sensor.outside", "12")
    hass.states.async_set("climate.office", "off", {"temperature": 19, "current_temperature": 17.5})
    runtime, aircos = await _add(hass, _entry, "Aircos", {
        "component_type": "climate_load", "target_entities": ["climate.office"], "hvac_mode": "heat",
        "outside_sensor": "sensor.outside", "window_start": "08:00:00", "window_end": "20:00:00",
    })
    await runtime.async_evaluate()
    texts = [text for _ok, text in _texts(aircos)]
    assert any(text.startswith("Between 08:00 and 20:00") for text in texts)
    assert any(text.startswith("Inside colder than") and "(now 17.5 °C)" in text for text in texts)
    assert any(text.startswith("Outside colder than") and "(now 12.0 °C)" in text for text in texts)

    # Cooling asks the other way round.
    aircos.config = {**aircos.config, "hvac_mode": "cool"}
    runtime._set_checks(aircos, dt_util.now(), False, 4.0)
    texts = [text for _ok, text in _texts(aircos)]
    assert any(text.startswith("Inside warmer than") for text in texts)
    assert any(text.startswith("Outside warmer than") for text in texts)


async def test_the_car_and_a_message_have_checks_too(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.car_range", "236", {"unit_of_measurement": "km"})
    hass.states.async_set("select.charger_mode", "default", {"options": ["default", "custom_solar"]})
    hass.states.async_set("switch.charger_charge", "off")
    hass.states.async_set("sensor.charger_state", "suspended")
    entry = await _setup(hass)
    runtime, car = await _add(hass, entry, "Electric car", {
        "component_type": "ev_load", "level_sensor": "sensor.car_range", "level_unit": "km", "level_max": 450,
        "mode_select": "select.charger_mode", "solar_option": "custom_solar", "full_option": "default",
        "charge_switch": "switch.charger_charge", "plug_sensor": "sensor.charger_state",
        "window_start": "00:00:00", "window_end": "00:00:00",
    })
    await runtime.async_evaluate()
    texts = [text for _ok, text in _texts(car)]
    assert "The car is plugged in" in texts
    assert any(text.startswith("Room for the sun: 236 km") for text in texts)
    assert any(text.startswith("More than") for text in texts)

    hass.states.async_set("sensor.charger_state", "disconnected")
    await runtime.async_evaluate()
    assert (False, "The car is not plugged in") in _texts(car)
    runtime.cheap = True
    runtime._set_ev_checks(car, 0.2)
    assert any(ok and text.startswith("Power costs") for ok, text in _texts(car))
    runtime.cheap = False
    assert runtime.preview(car, {}, dt_util.now()) is None  # the car has its own bar, no preview

    hass.states.async_set("sensor.washer_state", "ready")
    hass.states.async_set("binary_sensor.washer_ready", "off")
    hass.states.async_set("button.washer_start", "unknown")
    runtime, washer = await _add(hass, entry, "Washer", {
        "component_type": "notify_load", "busy_sensor": "sensor.washer_state", "start_entity": "button.washer_start",
        "ready_sensor": "binary_sensor.washer_ready", "window_start": "00:00:00", "window_end": "00:00:00",
    })
    await runtime.async_evaluate()
    assert (False, "Not ready to start yet") in _texts(washer)
    washer.notify_memory.ran_today = True
    runtime._set_notify_checks(washer, dt_util.now())
    assert (False, "Already done today") in _texts(washer)
    hass.states.async_set("binary_sensor.washer_ready", "on")
    washer.remote_ready = True
    runtime._set_notify_checks(washer, dt_util.now())
    assert (True, "Ready to start") in _texts(washer)
    await runtime.async_set_mode(washer, "off")
    assert washer.checks == []
    await runtime.async_set_mode(car, "off")
    assert car.checks == []


async def test_cheap_power_shows_as_a_met_condition(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.price", "-2", {"unit_of_measurement": "ct/kWh"})
    entry = await _setup(hass, solar_w="300")
    hass.config_entries.async_update_entry(entry, options={"price_sensor": "sensor.price", "cheap_below": 0.0})
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=10)
    boiler = next(iter(runtime.components.values()))
    await runtime.async_evaluate()
    assert any(ok and text.startswith("Power costs") for ok, text in _texts(boiler))


async def test_the_preview_shows_what_other_numbers_would_do(hass: HomeAssistant, hass_ws_client) -> None:
    entry = await _setup(hass, solar_w="800")
    runtime = entry.runtime_data
    boiler = next(iter(runtime.components.values()))
    start = dt_util.start_of_local_day() + timedelta(hours=8)
    curve = [0.5, 1.0, 2.0, 3.0, 3.5, 3.5, 3.0, 2.0, 1.0, 0.5]
    runtime.forecast_hours = [(start + timedelta(hours=i), kw) for i, kw in enumerate(curve)]
    runtime.forecast_tomorrow = list(runtime.forecast_hours)
    client = await hass_ws_client(hass)
    counter = [0]

    reply = await _send(client, {"type": "homesaldo/preview", "subentry_id": boiler.subentry_id, "changes": {"on_above": 1.0}}, counter)
    assert reply["success"], reply
    result = reply["result"]
    assert result["hours"] > result["hours_now"] and result["windows"]
    assert result["day"] in ("today", "tomorrow")

    # The same numbers as now: the same hours.
    now = runtime.preview(boiler, {}, dt_util.now())
    assert now is not None and now["hours"] == now["hours_now"]
    # A time window of its own narrows it.
    narrow = runtime.preview(boiler, {"window_start": "11:00", "window_end": "13:00"}, dt_util.now())
    assert narrow is not None and narrow["hours"] <= 2.0
    # After the last sun of today it looks at tomorrow.
    late = runtime.preview(boiler, {}, start + timedelta(hours=12))
    assert late is not None and late["day"] == "tomorrow"
    runtime.forecast_tomorrow = []
    assert runtime.preview(boiler, {}, start + timedelta(hours=12)) is None

    reply = await _send(client, {"type": "homesaldo/preview", "subentry_id": "nope", "changes": {}}, counter)
    assert not reply["success"] and reply["error"]["code"] == "not_found"
    reply = await _send(client, {"type": "homesaldo/preview", "subentry_id": boiler.subentry_id, "changes": {"on_above": "lots"}}, counter)
    assert not reply["success"] and reply["error"]["code"] == "invalid"


async def test_simulation_runs_as_a_trial_with_your_thumbs(hass: HomeAssistant, hass_ws_client) -> None:
    entry = await _setup(hass, solar_w="2500")
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=10)
    boiler = next(iter(runtime.components.values()))
    assert boiler.simulation
    sim_switch = next(e for e in hass.states.async_entity_ids("switch") if "simulation" in e)

    # Going live and back starts a fresh trial.
    await hass.services.async_call("switch", "turn_off", {"entity_id": sim_switch}, blocking=True)
    assert boiler.sim_since is None
    await hass.services.async_call("switch", "turn_on", {"entity_id": sim_switch}, blocking=True)
    # Switching it on lets HomeSaldo decide straight away: that is the trial's first decision.
    assert boiler.sim_since == dt_util.now().date().isoformat() and boiler.sim_decisions <= 1
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert boiler.sim_decisions >= 1 and boiler.history[0]["simulated"]

    client = await hass_ws_client(hass)
    counter = [0]
    reply = await _send(client, {"type": "homesaldo/state"}, counter)
    state = next(c for c in reply["result"]["components"] if c["id"] == boiler.subentry_id)
    assert state["trial"]["days"] == 1 and state["trial"]["decisions"] == boiler.sim_decisions
    assert state["checks"] and all("text" in c for c in state["checks"])

    time = boiler.history[0]["time"]
    reply = await _send(client, {"type": "homesaldo/feedback", "subentry_id": boiler.subentry_id, "time": time, "value": "down"}, counter)
    assert reply["success"] and boiler.history[0]["feedback"] == "down"
    reply = await _send(client, {"type": "homesaldo/state"}, counter)
    state = next(c for c in reply["result"]["components"] if c["id"] == boiler.subentry_id)
    assert state["trial"]["down"] == 1

    # A thumbs down: no advice to go live, however much sun it would have used.
    runtime.today.simulated[boiler.subentry_id] = {"sun": 9.0, "other": 0.0}
    assert not any(t["id"].startswith("live:") for t in collect_tips(hass, runtime, set()))
    reply = await _send(client, {"type": "homesaldo/feedback", "subentry_id": boiler.subentry_id, "time": time, "value": None}, counter)
    assert reply["success"] and "feedback" not in boiler.history[0]
    assert any(t["id"].startswith("live:") for t in collect_tips(hass, runtime, set()))

    reply = await _send(client, {"type": "homesaldo/feedback", "subentry_id": boiler.subentry_id, "time": "never", "value": "up"}, counter)
    assert not reply["success"] and reply["error"]["code"] == "not_found"

    # Live: no trial to show.
    boiler.simulation = False
    from custom_components.homesaldo.websocket import _trial

    assert _trial(boiler) is None


async def test_the_trial_survives_a_restart(hass: HomeAssistant) -> None:
    entry = await _setup(hass, solar_w="2500")
    runtime = entry.runtime_data
    boiler = next(iter(runtime.components.values()))
    boiler.sim_since = (dt_util.now().date() - timedelta(days=2)).isoformat()
    boiler.sim_decisions = 7
    saved: dict[str, Any] = runtime._running_state()
    item = saved[boiler.subentry_id]
    assert item["trial"] == {"since": boiler.sim_since, "decisions": 7, "v": 2}

    boiler.sim_since = None
    boiler.sim_decisions = 0
    runtime._restore_running(saved)
    assert boiler.sim_decisions == 7 and boiler.sim_since is not None

    # A trial that started before HomeSaldo kept count starts counting today.
    boiler.history.clear()
    boiler.sim_since = None
    await runtime.async_evaluate()
    assert boiler.sim_since == dt_util.now().date().isoformat()


async def test_a_trial_from_before_the_count_starts_at_its_first_simulated_decision(hass: HomeAssistant) -> None:
    """The logbook knows when simulation began: the trial starts there, not on the day of the update."""
    entry = await _setup(hass, solar_w="300")
    runtime = entry.runtime_data
    boiler = next(iter(runtime.components.values()))
    today = dt_util.now().date()
    four_days_ago = (dt_util.now() - timedelta(days=4)).isoformat(timespec="seconds")
    rows = [
        {"time": dt_util.now().isoformat(timespec="seconds"), "on": True, "simulated": True, "reason": "x"},
        {"time": four_days_ago, "on": False, "simulated": True, "reason": "x"},
        {"time": "2020-01-01T10:00:00+01:00", "on": True, "simulated": False, "reason": "live before"},
    ]
    # Stored by 0.32.0: the trial began on the day of the update, with no decisions counted yet.
    stored = {boiler.subentry_id: {"history": rows, "trial": {"since": today.isoformat(), "decisions": 0}}}
    boiler.history.clear()
    runtime._restore_running(stored)
    assert boiler.sim_since == four_days_ago[:10] and boiler.sim_decisions == 2

    # A trial stored by this version stays as it is.
    stored[boiler.subentry_id]["trial"] = {"since": today.isoformat(), "decisions": 0, "v": 2}
    boiler.history.clear()
    runtime._restore_running(stored)
    assert boiler.sim_since == today.isoformat() and boiler.sim_decisions == 0

    # Nothing stored yet: the first round takes it from the logbook.
    boiler.sim_since = None
    await runtime.async_evaluate()
    assert boiler.sim_since == four_days_ago[:10]


def test_the_day_keeps_where_the_sun_went_for_the_home_balance() -> None:
    from custom_components.homesaldo.engine import DayLedger, split_flows

    day = DayLedger("2027-06-01")
    day.add(1.0, split_flows(3.0, -1.0, 0.5), [], [])
    summary = day.summary()
    assert summary["sun_house"] == 1.5 and summary["sun_battery"] == 0.5 and summary["exported"] == 1.0
    assert summary["grid_house"] == 0.0 and summary["battery_house"] == 0.0


def test_every_split_of_the_day_adds_up() -> None:
    """Whatever the meters say, the parts of the sun, the use and the grid always add up to their totals."""
    from itertools import product

    from custom_components.homesaldo.engine import DayLedger, split_flows

    for solar, grid, battery in product((0.0, 0.1, 3.0), (-2.0, 0.0, 0.58, 2.0), (-1.5, 0.0, 1.5)):
        if solar + grid - battery < 0:
            continue  # not a house that can exist
        day = DayLedger("2027-06-01")
        day.add(1.0, split_flows(solar, grid, battery), [], [])
        s = day.summary()
        where = (solar, grid, battery)
        assert abs(s["sun_house"] + s["sun_battery"] + s["sun_grid"] - s["solar"]) < 0.02, where
        assert abs(s["sun_house"] + s["battery_house"] + s["grid_house"] - s["house"]) < 0.02, where
        assert abs(s["sun_grid"] + s["battery_grid"] - s["exported"]) < 0.02, where
        assert abs(s["grid_house"] + s["grid_battery"] - s["imported"]) < 0.02, where


async def test_next_on_and_its_check_show_the_same_sun(hass: HomeAssistant) -> None:
    """The dashboard's "Next on" and the window's checklist use the same number for what is left for it."""
    entry = await _setup(hass, solar_w="800")
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=10)
    boiler = next(iter(runtime.components.values()))
    await runtime.async_evaluate()
    nxt = runtime.next_up()
    assert nxt is not None and nxt["id"] == boiler.subentry_id
    sun = next(text for _ok, text in _texts(boiler) if "of sun" in text)
    assert f"(now {nxt['signal']} kW" in sun and f"More than {nxt['limit']} kW" in sun

    # With another appliance first, the check says what is left and who goes first, like the reason does.
    boiler.claimed_before_kw, boiler.claimed_by = 0.5, ["Electric car"]
    runtime._sun_check(boiler, 0.3, 1.5, "chk_sun_on")
    assert str(boiler.checks[-1]["text"]) == "More than 1.5 kW of sun left for it (now 0.3 kW; Electric car first: 0.5 kW)"


async def test_go_live_advice_counts_the_trial_days(hass: HomeAssistant) -> None:
    from custom_components.homesaldo.engine import DayLedger

    entry = await _setup(hass, solar_w="300")
    runtime = entry.runtime_data
    boiler = next(iter(runtime.components.values()))
    today = dt_util.now().date()
    runtime.today = DayLedger(today.isoformat(), simulated={boiler.subentry_id: {"sun": 0.6, "other": 0.0}})
    runtime.days = [DayLedger((today - timedelta(days=1)).isoformat(), simulated={boiler.subentry_id: {"sun": 3.0, "other": 0.0}})]
    boiler.sim_since = today.isoformat()
    assert not any(t["id"].startswith("live:") for t in collect_tips(hass, runtime, set()))  # only today's 0.6 counts
    boiler.sim_since = (today - timedelta(days=1)).isoformat()
    tip = next(t for t in collect_tips(hass, runtime, set()) if t["id"].startswith("live:"))
    assert "last 2 days" in str(tip["text"]) and "3.6 kWh" in str(tip["text"])
    runtime.days = []
    runtime.today = DayLedger(today.isoformat(), simulated={boiler.subentry_id: {"sun": 1.5, "other": 0.0}})
    tip = next(t for t in collect_tips(hass, runtime, set()) if t["id"].startswith("live:"))
    assert str(tip["text"]).startswith("Ready to go live? Today")
