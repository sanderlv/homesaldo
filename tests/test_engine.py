"""Tests for the decision rules, without Home Assistant."""

from __future__ import annotations

from datetime import datetime, time, timedelta
import importlib.util
from pathlib import Path
import sys
import types

# Load const.py and engine.py on their own, so these tests do not need Home Assistant.
_BASE = Path(__file__).parent.parent / "custom_components" / "homesaldo"
_PKG = "homesaldo_engine_only"
sys.modules[_PKG] = types.ModuleType(_PKG)
sys.modules[_PKG].__path__ = [str(_BASE)]
for _name in ("const", "engine", "texts"):
    _spec = importlib.util.spec_from_file_location(f"{_PKG}.{_name}", _BASE / f"{_name}.py")
    _module = importlib.util.module_from_spec(_spec)
    sys.modules[f"{_PKG}.{_name}"] = _module
    _spec.loader.exec_module(_module)

engine = sys.modules[f"{_PKG}.engine"]
texts = sys.modules[f"{_PKG}.texts"]

RULES = engine.SwitchLoadRules(
    on_above_kw=1.5,
    off_below_kw=0.8,
    off_delay=timedelta(minutes=15),
    window_start=time(8, 0),
    window_end=time(20, 0),
    min_on=timedelta(minutes=5),
    min_off=timedelta(minutes=5),
)
NOON = datetime(2027, 6, 1, 12, 0)


def decide(now, mode, is_on, signal, memory=None):
    return engine.decide_switch_load(now, mode, is_on, signal, RULES, memory or engine.SwitchLoadMemory())


def test_turns_on_above_limit() -> None:
    decision = decide(NOON, "auto", False, 2.0)
    assert decision.target_on is True
    assert decision.reason == "above_on"


def test_stays_off_below_limit() -> None:
    decision = decide(NOON, "auto", False, 1.2)
    assert decision.target_on is None
    assert decision.reason == "off_too_little_sun"


def test_waits_before_switching_off() -> None:
    memory = engine.SwitchLoadMemory()
    first = decide(NOON, "auto", True, 0.5, memory)
    assert first.target_on is None
    assert first.reason == "below_waiting"
    later = decide(NOON + timedelta(minutes=15), "auto", True, 0.5, memory)
    assert later.target_on is False
    assert later.reason == "below_off"


def test_short_dip_resets_the_wait() -> None:
    memory = engine.SwitchLoadMemory()
    decide(NOON, "auto", True, 0.5, memory)
    decide(NOON + timedelta(minutes=10), "auto", True, 1.0, memory)
    again = decide(NOON + timedelta(minutes=20), "auto", True, 0.5, memory)
    assert again.target_on is None


def test_minimum_off_time() -> None:
    memory = engine.SwitchLoadMemory(last_change=NOON - timedelta(minutes=2))
    decision = decide(NOON, "auto", False, 3.0, memory)
    assert decision.target_on is None
    assert decision.reason == "min_off_wait"


def test_outside_window_switches_off() -> None:
    decision = decide(datetime(2027, 6, 1, 21, 0), "auto", True, 3.0)
    assert decision.target_on is False
    assert decision.reason == "outside_window_off"


def test_manual_modes_win() -> None:
    assert decide(NOON, "on", False, 0.0).target_on is True
    assert decide(NOON, "off", True, 9.0).target_on is False
    assert decide(NOON, "on", False, 0.0).manual is True


def test_window_across_midnight() -> None:
    assert engine.in_window(time(23, 0), time(22, 0), time(6, 0))
    assert engine.in_window(time(5, 0), time(22, 0), time(6, 0))
    assert not engine.in_window(time(12, 0), time(22, 0), time(6, 0))


def test_control_signal() -> None:
    assert engine.control_signal_kw("solar_power", 4.2, 0.0) == 4.2
    assert engine.control_signal_kw("grid_export", 4.2, -1.5, 0.4) == 1.9
    assert engine.control_signal_kw("grid_export", 4.2, 0.8) == 0.0


def test_dutch_reason_uses_comma() -> None:
    text = texts.reason_text("nl", "above_on", {"signal": 2.0, "limit": 1.5})
    assert text == "Zon 2,0 kW, boven 1,5 kW: aan."


# ---------- power profiles ----------


def _airco_day(start: float = 0.0) -> list[tuple[float, float]]:
    """One heating day: a cold start, a long steady run, then off."""
    rows = [(start, 0.0)]
    rows.append((start + 3600, 1.4))  # cold start
    rows.append((start + 3600 + 300, 0.32))  # steady
    rows.append((start + 3600 + 4 * 3600, 0.63))  # a busier hour
    rows.append((start + 3600 + 5 * 3600, 0.0))
    return rows


def test_profile_learns_typical_range_and_start() -> None:
    rows = _airco_day()
    profile = engine.learn_profile(rows, end_ts=86400)
    assert profile is not None
    assert profile.typical_kw == 0.32
    assert profile.high_kw == 0.63
    assert profile.peak_kw == 1.4
    assert profile.start_kw == 1.4
    assert profile.runs == 1
    assert 0.2 < profile.on_share < 0.3
    assert profile.days == 1.0


def test_profile_needs_half_an_hour_of_running() -> None:
    assert engine.learn_profile([(0, 0.0), (100, 0.5), (400, 0.0)], end_ts=86400) is None


def test_combine_series_counts_each_unit_once() -> None:
    first = [(0, 0.3), (100, 0.0)]
    second = [(50, 0.5), (150, 0.0)]
    assert engine.combine_series([first, second]) == [(0, 0.3), (50, 0.8), (100, 0.5), (150, 0.0)]


def test_base_load_at_night() -> None:
    rows = [(0, 0.4), (3600, 2.0), (7200, 0.4)]
    assert engine.base_load_kw(rows, 10800, keep=lambda ts: ts < 3600 or ts >= 7200) == 0.4


def test_suggested_thresholds() -> None:
    assert engine.suggest_thresholds("solar_power", 0.4, 0.32, 0.63) == (1.0, 0.6)
    assert engine.suggest_thresholds("grid_export", 0.4, 0.4, 0.4) == (0.4, 0.2)
    assert engine.suggest_thresholds("solar_power", None, 0.4, 0.4) == (0.7, 0.5)


# ---------- EV charger ----------

EV_RULES = engine.EvRules(
    min_level=250, sunny_night_level=200, solar_max=400, sunny_kwh=10,
    night_start=time(23, 0), night_end=time(7, 0),
)
NIGHT = datetime(2027, 6, 1, 2, 0)


def ev(now, level, forecast=None, mode="auto", plugged=True):
    return engine.decide_ev(now, mode, plugged, level, forecast, EV_RULES)


def test_ev_charges_to_minimum_at_night() -> None:
    decision = ev(NIGHT, 180, forecast=3)
    assert (decision.action, decision.reason) == ("full", "ev_night_min")
    assert decision.args["target"] == 250


def test_ev_sunny_day_means_less_at_night() -> None:
    assert ev(NIGHT, 220, forecast=25).action == "solar"
    decision = ev(NIGHT, 180, forecast=25)
    assert (decision.action, decision.reason, decision.args["target"]) == ("full", "ev_night_sunny", 200)


def test_ev_grey_day_means_more_at_night() -> None:
    """No sun for the car on the coming day: up to the grey-day level at night."""
    from dataclasses import replace

    grey = replace(EV_RULES, grey_night_level=340)
    decision = engine.decide_ev(NIGHT, "auto", True, 280, 3, grey, car_sun=False)
    assert (decision.action, decision.reason, decision.args["target"]) == ("full", "ev_night_grey", 340)
    # With sun for the car, or without a forecast, the normal minimum.
    assert engine.decide_ev(NIGHT, "auto", True, 280, 3, grey, car_sun=True).reason == "ev_night_enough"
    assert engine.decide_ev(NIGHT, "auto", True, 280, 3, grey, car_sun=None).reason == "ev_night_enough"
    # A sunny day wins, but only with sun the car can charge on; a grey level at or below the minimum
    # does nothing; never above the sun limit.
    assert engine.decide_ev(NIGHT, "auto", True, 180, 25, grey, car_sun=True).reason == "ev_night_sunny"
    assert engine.decide_ev(NIGHT, "auto", True, 180, 25, grey, car_sun=None).reason == "ev_night_sunny"
    many_weak = engine.decide_ev(NIGHT, "auto", True, 280, 25, grey, car_sun=False)
    assert (many_weak.reason, many_weak.args["target"]) == ("ev_night_grey", 340)
    assert engine.decide_ev(NIGHT, "auto", True, 220, 25, EV_RULES, car_sun=False).reason == "ev_night_min"
    assert engine.decide_ev(NIGHT, "auto", True, 280, 3, replace(EV_RULES, grey_night_level=250), car_sun=False).reason == "ev_night_enough"
    high = engine.decide_ev(NIGHT, "auto", True, 300, 3, replace(EV_RULES, grey_night_level=450), car_sun=False)
    assert high.args["target"] == 400
    # By day nothing changes.
    assert engine.decide_ev(NOON, "auto", True, 280, 3, grey, car_sun=False).reason == "ev_solar"


def test_ev_follows_the_sun_by_day_and_stops_at_the_limit() -> None:
    assert ev(NOON, 300).reason == "ev_solar"
    assert ev(NOON, 200).reason == "ev_below_min_day"
    assert ev(NOON, 405).action == "stop"


def test_ev_until_full_never_stops_by_itself() -> None:
    """The solar slider at the end means "until full": the car stops at its own limit."""
    from dataclasses import replace

    full = replace(EV_RULES, solar_max=450, level_max=450)
    decision = engine.decide_ev(NOON, "auto", True, 452, None, full)
    assert (decision.action, decision.reason) == ("solar", "ev_solar_full")
    # Below the end it still stops at the limit.
    limit = replace(EV_RULES, solar_max=420, level_max=450)
    assert engine.decide_ev(NOON, "auto", True, 425, None, limit).action == "stop"


def test_ev_manual_modes_and_unplugged() -> None:
    assert ev(NOON, 100, mode="full").action == "full"
    assert ev(NOON, 100, mode="off").action == "stop"
    assert ev(NOON, 100, mode="leave").action is None
    assert ev(NOON, 100, plugged=False).reason == "ev_unplugged"


def test_plugged_in_from_states() -> None:
    assert engine.plugged_in("on") is True
    assert engine.plugged_in("charging") is True
    assert engine.plugged_in("no_ev_connected") is False
    assert engine.plugged_in("unavailable") is None


# ---------- energy per day ----------


def test_split_flows_feeds_house_then_battery_then_grid() -> None:
    flows = engine.split_flows(solar_kw=4.0, grid_kw=-0.5, battery_kw=1.5)
    assert flows["house"] == 2.0
    assert flows["sun_house"] == 2.0
    assert flows["sun_battery"] == 1.5
    assert flows["exported"] == 0.5


def test_day_ledger_counts_sun_and_what_simulation_would_add() -> None:
    day = engine.DayLedger("2027-06-01")
    flows = engine.split_flows(solar_kw=4.0, grid_kw=-1.0, battery_kw=0.0)  # house 3.0, export 1.0
    day.add(2.0, flows, appliances=[("boiler", 0.4)], simulated=[("heater", 1.5)])
    summary = day.summary()
    assert summary["solar"] == 8.0
    assert summary["used"] == 6.0
    assert summary["self_consumption"] == 75
    assert summary["appliances"]["boiler"] == {"kwh": 0.8, "sun": 0.8, "battery": 0.0}
    # The heater would have taken the 1.0 kW export and 0.5 kW from elsewhere, for 2 hours.
    assert summary["simulated"]["heater"] == {"sun": 2.0, "other": 1.0}
    assert engine.DayLedger.from_store(day.to_store()).summary() == summary


def test_night_remainder() -> None:
    sunrise = datetime(2027, 6, 1, 5, 30)
    early = datetime(2027, 6, 1, 4, 0)
    assert engine.night_remainder(early, sunrise, 120, 60, 30, 18, 10)[0] is True
    assert engine.night_remainder(early, sunrise, 60, 60, 30, 18, 10)[1] == "night_outside"
    assert engine.night_remainder(early, sunrise, 120, 25, 30, 18, 10)[1] == "night_battery_low"
    assert engine.night_remainder(early, sunrise, 120, 60, 30, 4, 10)[1] == "night_cloudy"
    assert engine.night_remainder(early, sunrise, 120, 60, 30, None, 10)[0] is True


# ---------- notifications ----------


def test_solar_window_from_the_forecast() -> None:
    sunrise, sunset = datetime(2027, 6, 1, 5, 30), datetime(2027, 6, 1, 21, 30)
    window = engine.solar_window(sunrise, sunset, 30, need_kw=2.0, base_kw=0.4)
    assert window is not None
    start, end = window
    # 30 kWh over 16 hours peaks near 2.9 kW; 2.4 kW is covered from 10:30 to 16:30.
    assert (start.time(), end.time()) == (time(10, 30), time(16, 30))
    assert engine.solar_window(sunrise, sunset, 5, need_kw=2.0, base_kw=0.4) is None


def test_notify_once_a_day_after_steady_sun() -> None:
    memory = engine.NotifyMemory()
    args = dict(on_above_kw=2.0, steady=timedelta(minutes=10), window_start=time(9), window_end=time(17), memory=memory)
    assert engine.decide_notify(NOON, "auto", False, 2.5, **args)[1] == "notify_waiting"
    sent = engine.decide_notify(NOON + timedelta(minutes=11), "auto", False, 2.5, **args)
    assert sent[0] is True and sent[1] == "notify_good_moment"
    assert engine.decide_notify(NOON + timedelta(minutes=20), "auto", False, 2.5, **args)[1] == "notify_sent"
    assert engine.decide_notify(NOON + timedelta(minutes=30), "auto", True, 2.5, **args)[1] == "notify_busy"
    tomorrow = NOON + timedelta(days=1)
    assert engine.decide_notify(tomorrow, "auto", False, 1.0, **args)[1] == "notify_not_yet"


def test_busy_from_states() -> None:
    assert engine.busy_from("on", None) is True
    assert engine.busy_from("off", None) is False
    assert engine.busy_from("850", "W") is True
    assert engine.busy_from("3", "W") is False
    assert engine.busy_from("unavailable", "W") is None


def test_forecast_windows() -> None:
    import importlib.util, sys
    from pathlib import Path

    path = Path(__file__).parents[1] / "custom_components" / "homesaldo" / "forecast.py"
    spec = importlib.util.spec_from_file_location("hs_forecast", path)
    forecast = importlib.util.module_from_spec(spec)
    sys.modules["hs_forecast"] = forecast
    spec.loader.exec_module(forecast)
    sunrise, sunset = datetime(2027, 6, 1, 5, 30), datetime(2027, 6, 1, 21, 30)
    hours = forecast.sine_hours(sunrise, sunset, 30)
    assert round(sum(kw for _, kw in hours)) == 30
    best = forecast.longest(forecast.windows_above(hours, 2.4))
    assert best is not None and best[0].hour == 10 and best[1].hour == 17


def test_expected_windows_stay_inside_the_time_window() -> None:
    """A sunny window from 09 to 17 becomes 10 to 17 for an appliance allowed from 10:00 to 18:00."""
    from datetime import datetime, time

    from custom_components.homesaldo.runtime import _clip_windows

    day = datetime(2027, 6, 7, 9, 0)
    windows = [(day, day.replace(hour=17))]
    assert _clip_windows(windows, time(10), time(18)) == [(day.replace(hour=10), day.replace(hour=17))]
    # Across midnight (22:00 to 07:00) only the early part of a sunny morning is left.
    morning = [(day.replace(hour=6), day.replace(hour=12))]
    assert _clip_windows(morning, time(22), time(7)) == [(day.replace(hour=6), day.replace(hour=7))]
    # The same start and end means all day.
    assert _clip_windows(windows, time(0), time(0)) == windows


def test_heatpump_boost_follows_the_mode() -> None:
    assert engine.heatpump_boost("heat", 20.5, 1.0) == 21.5
    assert engine.heatpump_boost("cool", 24.0, 0.5) == 23.5
    assert engine.heatpump_boost("off", 20.0, 1.0) is None
    assert engine.heatpump_boost("heat_cool", 20.0, 1.0) is None
    assert engine.heatpump_boost("heat", None, 1.0) is None


def test_air_conditioner_waits_for_a_warm_room() -> None:
    """Cooling starts only when the room is above its limit, whatever it is outside; once on, it stays on."""
    memory = engine.SwitchLoadMemory()

    def climate(active, inside, outside=None, hvac="cool", limit=24.0, outside_limit=23.0):
        return engine.decide_climate_load(
            NOON, "auto", active, 4.0, RULES, memory, hvac, outside, outside_limit, outside is not None, inside, limit
        )

    cool = climate(False, 22.5)
    assert cool.target_on is None and cool.reason == "inside_cool_enough"
    assert texts.reason_text("nl", cool.reason, cool.args) == "Binnen 22,5 °C; koelen pas boven 24,0 °C."
    # A warm room on a mild day: the room counts first, the outside sensor is an extra condition.
    assert climate(False, 25.0).target_on is True
    assert climate(False, 25.0, outside=18.0).reason == "outside_too_cold"
    assert climate(False, 25.0, outside=26.0).target_on is True
    # Once HomeSaldo has it cooling, a cooler room does not switch it off: the unit's own thermostat does that.
    assert climate(True, 22.0).target_on is not False
    # Heating the other way round; without a room temperature only the other conditions count.
    assert climate(False, 20.0, hvac="heat", limit=19.0).reason == "inside_warm_enough"
    assert climate(False, 18.0, hvac="heat", limit=19.0).target_on is True
    assert climate(False, None).target_on is True


def test_remote_start_latest_time_and_once_a_day() -> None:
    """At the latest start time it starts without sun; without a ready sensor it presses once a day."""
    memory = engine.NotifyMemory()
    nine, four = time(9, 0), time(16, 0)

    def remote(at, ready=True, signal=0.2, mode="auto", latest=time(14, 0)):
        return engine.decide_remote_start(
            at, mode, False, ready, signal, 2.0, timedelta(minutes=10), nine, four, latest, memory
        )

    assert remote(datetime(2027, 6, 1, 8, 0))[1] == "rs_wait_window_latest"
    press, key, args = remote(datetime(2027, 6, 1, 11, 0))
    assert not press and key == "rs_wait_sun_latest"
    assert texts.reason_text("nl", key, args) == "Start zodra de zon 2,0 kW over heeft (nu 0,2 kW), uiterlijk om 14:00."
    press, key, _ = remote(datetime(2027, 6, 1, 14, 0))
    assert press and key == "rs_start_latest"
    # After 16:00 it waits for tomorrow's window; it never starts in the evening by itself.
    memory.pressed_at = None
    assert remote(datetime(2027, 6, 1, 17, 0))[1] == "rs_wait_window_latest"
    # Start now: at once, also in the evening.
    assert remote(datetime(2027, 6, 1, 17, 1), mode="on")[1] == "rs_start_now"

    # Without a ready sensor: once a day.
    memory2 = engine.NotifyMemory()
    first = engine.decide_remote_start(datetime(2027, 6, 2, 12, 0), "auto", False, None, 3.0, 2.0, timedelta(0), nine, four, None, memory2)
    again = engine.decide_remote_start(datetime(2027, 6, 2, 13, 0), "auto", False, None, 3.0, 2.0, timedelta(0), nine, four, None, memory2)
    assert first[0] and not again[0] and again[1] == "rs_pressed_today"
    assert engine.busy_from("BSH.Common.EnumType.OperationState.Run", None) is True
    assert engine.busy_from("ready", None) is False


def test_house_at_night_leaves_out_the_car() -> None:
    """A car charging at night is not 'what the house uses': it is taken out before learning the base."""
    start = datetime(2027, 1, 4, 0, 0).timestamp()
    hour = 3600.0
    # Night by night: the house meter shows 0.4 kW, plus 11 kW on the nights the car charges (4 of 7).
    house, car = [], []
    for night in range(7):
        t = start + night * 24 * hour
        charging = night % 2 == 0
        house += [(t, 11.4 if charging else 0.4), (t + 6 * hour, 0.4)]
        car += [(t, 11.0 if charging else 0.0), (t + 6 * hour, 0.0)]
    end = start + 7 * 24 * hour
    night = lambda ts: (ts - start) % (24 * hour) < 6 * hour  # noqa: E731
    assert engine.base_load_kw(house, end, night) == 11.4
    assert engine.base_load_kw(engine.rest_of_house(house, [car]), end, night) == 0.4
    # Never below zero when meters disagree a little.
    assert engine.rest_of_house([(start, 0.2)], [[(start, 0.5)]]) == [(start, 0.0)]


def test_power_units() -> None:
    """Only power units count; a kWh meter, NaN or text is not a reading."""
    from custom_components.homesaldo.engine import kw_factor, reading

    assert kw_factor("W") == 0.001 and kw_factor("Watt") == 0.001 and kw_factor("kW") == 1.0
    assert kw_factor(None) == 1.0 and kw_factor("MW") == 1000.0
    assert kw_factor("kWh") is None and kw_factor("%") is None
    assert reading("1.5") == 1.5 and reading("nan") is None and reading("inf") is None and reading("on") is None


def test_quarter_hour_forecast_adds_up_to_whole_hours() -> None:
    """Forecast.Solar (paid) and Solcast give quarters or half hours: per clock hour they add up to that hour's kW."""
    from custom_components.homesaldo.forecast import whole_hours

    hours = whole_hours({
        "2026-06-01T10:00:00+00:00": 500, "2026-06-01T10:15:00+00:00": 500,
        "2026-06-01T10:30:00+00:00": 500, "2026-06-01T10:45:00+00:00": 500,
        "2026-06-01T11:00:00+00:00": 3000,
    })
    assert [round(kw, 3) for _moment, kw in hours] == [2.0, 3.0]
    assert whole_hours({}) is None


def test_edges_of_messages_remote_start_and_room_for_the_sun() -> None:
    """Off, already sent, no signal, no sunrise or no battery level: each says so instead of acting."""
    from datetime import time, timedelta

    from custom_components.homesaldo import engine

    now = datetime(2026, 6, 1, 12, 0)
    day = (time(0, 0), time(0, 0))
    memory = engine.NotifyMemory()
    assert engine.decide_notify(now, "off", False, 3.0, 1.0, timedelta(0), *day, memory)[1] == "notify_off"
    assert engine.decide_notify(now, "auto", False, None, 1.0, timedelta(0), *day, memory)[1] == "signal_unavailable"
    memory.ran_today = True
    assert engine.decide_notify(now, "auto", False, 3.0, 1.0, timedelta(0), *day, memory)[1] == "notify_done_today"
    rs = engine.NotifyMemory()
    assert engine.decide_remote_start(now, "off", False, True, 3.0, 1.0, timedelta(0), *day, None, rs)[1] == "rs_off"
    assert engine.decide_remote_start(now, "auto", False, True, None, 1.0, timedelta(0), *day, None, rs)[1] == "signal_unavailable"
    assert engine.night_remainder(now, None, 120, 60, 30, 18, 10)[1] == "night_no_sun"
    sunrise = now + timedelta(minutes=30)
    assert engine.night_remainder(now, sunrise, 120, None, 30, 18, 10)[1] == "night_no_soc"


def test_small_helpers_at_their_edges() -> None:
    from custom_components.homesaldo import engine

    house = [(0.0, 1.0), (60.0, 2.0)]
    assert engine.rest_of_house(house, []) == house
    assert engine.weighted_quantile([], 0.5) is None
    assert engine.weighted_quantile([(1.0, 0.0), (2.0, 0.0)], 0.99) is None or engine.weighted_quantile([(1.0, 0.0), (2.0, 0.0)], 0.99) == 2.0
    assert engine.busy_from("lots", "W") is None


def test_off_above_on_does_not_flap() -> None:
    """Off set higher than on by mistake: just enough sun to go on also keeps it on."""
    rules = engine.SwitchLoadRules(
        on_above_kw=0.5,
        off_below_kw=2.0,
        off_delay=timedelta(minutes=15),
        window_start=time(8, 0),
        window_end=time(20, 0),
        min_on=timedelta(minutes=5),
        min_off=timedelta(minutes=5),
    )
    decision = engine.decide_switch_load(NOON, "auto", True, 1.0, rules, engine.SwitchLoadMemory())
    assert decision.target_on is None
    assert decision.reason == "on_enough_sun"


def test_car_may_charge_from_the_grid_all_day():
    """The same begin and end time: below the level it charges at once, and the texts do not speak of the night."""
    from dataclasses import replace

    anytime = replace(EV_RULES, night_start=time(0, 0), night_end=time(0, 0))
    noon = NIGHT.replace(hour=13)
    for level, forecast, car_sun, reason in (
        (100, 5, True, "ev_any_min"),
        (100, 25, True, "ev_any_sunny"),
        (280, 3, False, "ev_any_grey"),
        (300, 3, True, "ev_any_enough"),
    ):
        rules = replace(anytime, grey_night_level=340)
        assert engine.decide_ev(noon, "auto", True, level, forecast, rules, car_sun=car_sun).reason == reason
