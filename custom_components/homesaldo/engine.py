"""Decision logic for HomeSaldo.

This module has no Home Assistant imports, so the rules can be tested and
read on their own. Every decision comes with a reason key; texts.py turns
that key into a sentence in the user's language.
"""

from __future__ import annotations

from collections.abc import Callable
import math
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta
from statistics import median
from typing import Any

from .const import (
    EV_FULL,
    EV_SOLAR,
    EV_STOP,
    HVAC_COOL,
    MODE_AUTO,
    MODE_FULL,
    MODE_LEAVE,
    MODE_OFF,
    MODE_ON,
    MODE_SOLAR,
)


@dataclass
class SwitchLoadRules:
    """Rules for a load that is switched on and off on solar power."""

    on_above_kw: float
    off_below_kw: float
    off_delay: timedelta
    window_start: time
    window_end: time
    min_on: timedelta
    min_off: timedelta


@dataclass
class SwitchLoadMemory:
    """What a switch load needs to remember between evaluations."""

    below_since: datetime | None = None
    last_change: datetime | None = None


@dataclass
class Decision:
    """Outcome of one evaluation.

    target_on is True or False when the load should change, None to leave it.
    """

    target_on: bool | None
    reason: str
    args: dict[str, Any] = field(default_factory=dict)
    manual: bool = False


def in_window(now: time, start: time, end: time) -> bool:
    """Return True when now lies in [start, end), also across midnight."""
    if start == end:
        return True
    if start < end:
        return start <= now < end
    return now >= start or now < end


def _minutes(delta: timedelta) -> int:
    return int(delta.total_seconds() // 60)


# Without any sun or grid reading a load that runs goes off after this long (or its own off delay, if longer).
SIGNAL_LOST_OFF = timedelta(minutes=15)


def decide_switch_load(
    now: datetime,
    mode: str,
    is_on: bool | None,
    signal_kw: float | None,
    rules: SwitchLoadRules,
    memory: SwitchLoadMemory,
) -> Decision:
    """Decide what a switch load should do now."""
    if mode == MODE_ON:
        return Decision(True, "manual_on", manual=True)
    if mode == MODE_OFF:
        return Decision(False, "manual_off", manual=True)

    if is_on is None:
        return Decision(None, "target_unavailable")

    # The time window comes first: its end counts too when the sun cannot be measured.
    window = {"start": rules.window_start, "end": rules.window_end}
    if not in_window(now.time(), rules.window_start, rules.window_end):
        memory.below_since = None
        if is_on:
            return Decision(False, "outside_window_off", window)
        return Decision(None, "outside_window", window)

    since_change = now - memory.last_change if memory.last_change else None

    if signal_kw is None:
        if not is_on:
            return Decision(None, "signal_unavailable")
        # On, and no idea whether the sun still shines: wait a moment, then off. It must not run on the grid unseen.
        memory.below_since = memory.below_since or now
        gone_for, wait = now - memory.below_since, max(rules.off_delay, SIGNAL_LOST_OFF)
        if gone_for >= wait and (since_change is None or since_change >= rules.min_on):
            return Decision(False, "signal_lost_off", {"minutes": _minutes(gone_for)})
        return Decision(None, "signal_lost", {"minutes": max(1, _minutes(wait - gone_for))})

    # Never "off" above "on": with the two the wrong way round it would switch on and off over and over.
    off_below_kw = min(rules.off_below_kw, rules.on_above_kw)
    if is_on:
        if signal_kw < off_below_kw:
            if memory.below_since is None:
                memory.below_since = now
            below_for = now - memory.below_since
            if below_for >= rules.off_delay:
                if since_change is not None and since_change < rules.min_on:
                    return Decision(
                        None,
                        "min_on_wait",
                        {"minutes": _minutes(since_change), "min": _minutes(rules.min_on)},
                    )
                return Decision(
                    False,
                    "below_off",
                    {"signal": signal_kw, "limit": off_below_kw, "minutes": _minutes(below_for)},
                )
            return Decision(
                None,
                "below_waiting",
                {
                    "signal": signal_kw,
                    "limit": off_below_kw,
                    "minutes": max(1, _minutes(rules.off_delay - below_for)),
                },
            )
        memory.below_since = None
        return Decision(None, "on_enough_sun", {"signal": signal_kw, "limit": off_below_kw})

    memory.below_since = None
    if signal_kw >= rules.on_above_kw:
        if since_change is not None and since_change < rules.min_off:
            return Decision(
                None,
                "min_off_wait",
                {"minutes": _minutes(since_change), "min": _minutes(rules.min_off)},
            )
        return Decision(True, "above_on", {"signal": signal_kw, "limit": rules.on_above_kw})
    return Decision(None, "off_too_little_sun", {"signal": signal_kw, "limit": rules.on_above_kw})


def climate_not_needed(
    hvac_mode: str,
    outside_c: float | None,
    outside_limit_c: float,
    has_outside_sensor: bool,
    inside_c: float | None = None,
    inside_limit_c: float | None = None,
) -> Decision | None:
    """Why the air conditioners need not start: the room or the day is already cool (or warm) enough."""
    cooling = hvac_mode == HVAC_COOL
    if inside_c is not None and inside_limit_c is not None:
        needed = inside_c > inside_limit_c if cooling else inside_c < inside_limit_c
        if not needed:
            return Decision(
                None,
                "inside_cool_enough" if cooling else "inside_warm_enough",
                {"inside": inside_c, "limit": inside_limit_c},
            )
    if has_outside_sensor:
        if outside_c is None:
            return Decision(None, "outside_unavailable")
        warm_enough = outside_c > outside_limit_c if cooling else outside_c < outside_limit_c
        if not warm_enough:
            return Decision(
                None,
                "outside_too_cold" if cooling else "outside_too_warm",
                {"outside": outside_c, "limit": outside_limit_c},
            )
    return None


def climate_auto_not_needed(
    coldest_c: float | None, warmest_c: float | None, heat_limit_c: float, cool_limit_c: float
) -> Decision | None:
    """Automatic: why the air conditioners need not start. Without a room temperature there is nothing to choose by."""
    if coldest_c is None or warmest_c is None:
        return Decision(None, "room_unknown")
    if warmest_c > cool_limit_c or coldest_c < heat_limit_c:
        return None
    inside = warmest_c if warmest_c - heat_limit_c > cool_limit_c - coldest_c else coldest_c
    return Decision(None, "inside_between", {"inside": inside, "heat": heat_limit_c, "cool": cool_limit_c})


# Units take a moment to report what they were asked, and some only ask their cloud every few minutes.
ANSWER_SOON = timedelta(minutes=2)
ANSWER_LATEST = timedelta(minutes=10)


def unit_answer(
    since: timedelta | None,
    seen: bool,
    mode: str,
    temperature: float | None,
    asked_mode: str,
    asked: float | None,
    before_mode: str,
    before: list[float | None],
    step: float = 0.0,
) -> str:
    """What a thermostat or air conditioner did with what HomeSaldo asked.

    done: it stands as asked. waiting: it still stands as it was, give it time. lost: it never did it.
    kept: it runs, but holds on to a temperature of its own. changed: someone else changed it.
    """
    close = max(0.05, step * 0.99)

    def near(value: float | None) -> bool:
        return value is None or temperature is None or abs(temperature - value) < close

    if mode == asked_mode and near(asked):
        return "done"
    if seen:
        return "changed" if since is None or since >= ANSWER_SOON else "waiting"
    as_it_was = mode in (asked_mode, before_mode) and (near(asked) or any(near(value) for value in before))
    if since is not None and since < (ANSWER_LATEST if as_it_was else ANSWER_SOON):
        return "waiting"
    if not as_it_was:
        return "changed"
    return "kept" if mode == asked_mode and before_mode != asked_mode else "lost"


def decide_climate_load(
    now: datetime,
    mode: str,
    active: bool,
    signal_kw: float | None,
    rules: SwitchLoadRules,
    memory: SwitchLoadMemory,
    hvac_mode: str,
    outside_c: float | None,
    outside_limit_c: float,
    has_outside_sensor: bool,
    inside_c: float | None = None,
    inside_limit_c: float | None = None,
    auto: tuple[float | None, float | None, float, float] | None = None,
) -> Decision:
    """Decide whether air conditioners should run on solar power.

    'active' means HomeSaldo itself has them cooling or heating. Turning off
    means: back to how they were before HomeSaldo started.
    They only start when the room is warm (or cold) enough, as the unit itself
    measures it; with an outside sensor, also only on a warm (or cold) day.
    """
    if mode == MODE_LEAVE:
        if active:
            return Decision(False, "leave_restore", manual=True)
        return Decision(None, "leave_alone", manual=True)

    if not active:
        block = (
            climate_auto_not_needed(*auto) if auto is not None
            else climate_not_needed(hvac_mode, outside_c, outside_limit_c, has_outside_sensor, inside_c, inside_limit_c)
        )
        if block is not None:
            return block

    return decide_switch_load(now, MODE_AUTO, active, signal_kw, rules, memory)


def control_signal_kw(
    signal: str,
    solar_kw: float | None,
    grid_kw: float | None,
    own_load_kw: float = 0.0,
) -> float | None:
    """Return the power the rules compare against.

    solar_power: the solar production. Use this with a home battery that keeps
    the grid at zero, because then the grid tells nothing about the surplus.

    grid_export: what goes to the grid, plus the power of loads HomeSaldo has
    switched on itself, so a load does not switch itself off again.
    grid_kw is positive for import and negative for export.
    """
    if signal == "solar_power":
        return solar_kw
    if grid_kw is None:
        return None
    return max(0.0, -grid_kw) + own_load_kw


# ---------- notifications ----------


def kw_factor(unit: str | None) -> float | None:
    """What to multiply a power reading by to get kW; None when the unit is not a power at all.

    No unit counts as kW. An energy meter (kWh) or anything else picked by mistake gives None,
    so it reads as "not available" instead of a wild number.
    """
    text = (unit or "").strip()
    if not text:
        return 1.0
    if text in ("MW", "megawatt"):
        return 1000.0
    lower = text.lower()
    if lower in ("w", "watt", "watts"):
        return 0.001
    if lower in ("kw", "kilowatt", "kilowatts"):
        return 1.0
    return None


def price_per_kwh(value: float | None, unit: str | None) -> float | None:
    """A price per kWh, from a sensor in currency/kWh, cents/kWh or currency/MWh."""
    if value is None:
        return None
    compact = (unit or "").lower().replace(" ", "")
    if "mwh" in compact:
        return value / 1000
    if compact.startswith(("ct", "cent", "c/")):
        return value / 100
    return value


def reading(value: str | None) -> float | None:
    """A sensor state as a number; None for text, NaN or infinity."""
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def busy_from(state: str | None, unit: str | None) -> bool | None:
    """Is the appliance running? From a binary sensor, or a power sensor above 50 W."""
    if state is None or state.lower() in _UNKNOWN:
        return None
    # Program states as appliances report them, also as "BSH.Common.EnumType.OperationState.Run".
    word = state.lower().rsplit(".", 1)[-1]
    if word in ("on", "true", "running", "run", "pause", "paused", "delayedstart", "actionrequired", "aborting"):
        return True
    if word in ("off", "false", "idle", "standby", "finished", "done", "ready", "inactive", "error"):
        return False
    value, factor = reading(state), kw_factor(unit)
    return value * factor > 0.05 if value is not None and factor is not None else None


def solar_window(
    sunrise: datetime, sunset: datetime, forecast_kwh: float, need_kw: float, base_kw: float
) -> tuple[datetime, datetime] | None:
    """When the sun probably covers the house plus this appliance today.

    The day is drawn as half a sine from sunrise to sunset, scaled to the
    forecast in kWh. Good enough for advice, and it needs nothing but the
    forecast total and the sun.
    """
    hours = (sunset - sunrise).total_seconds() / 3600
    if hours <= 0 or forecast_kwh <= 0:
        return None
    peak_kw = forecast_kwh * math.pi / (2 * hours)
    share = (need_kw + base_kw) / peak_kw
    if share >= 1:
        return None
    offset = timedelta(hours=hours * math.asin(share) / math.pi)
    quarter = 15 * 60

    def up(moment: datetime) -> datetime:
        ts = moment.timestamp()
        return datetime.fromtimestamp(math.ceil(ts / quarter) * quarter, moment.tzinfo)

    def down(moment: datetime) -> datetime:
        ts = moment.timestamp()
        return datetime.fromtimestamp(math.floor(ts / quarter) * quarter, moment.tzinfo)

    start, end = up(sunrise + offset), down(sunset - offset)
    if end - start < timedelta(minutes=30):
        return None
    return start, end


@dataclass
class NotifyMemory:
    """What a notification appliance remembers during the day."""

    day: str = ""
    ran_today: bool = False
    sent_live: bool = False
    sent_morning: bool = False
    above_since: datetime | None = None
    # Remote start: when HomeSaldo last pressed start, so it never presses twice.
    pressed_at: datetime | None = None

    def new_day(self, day: str) -> None:
        if day != self.day:
            self.day, self.ran_today, self.sent_live, self.sent_morning, self.above_since = day, False, False, False, None


def decide_notify(
    now: datetime,
    mode: str,
    busy: bool | None,
    signal_kw: float | None,
    on_above_kw: float,
    steady: timedelta,
    window_start: time,
    window_end: time,
    memory: NotifyMemory,
) -> tuple[bool, str, dict[str, Any]]:
    """Send 'now is a good moment'? At most once a day, and not when it already ran."""
    memory.new_day(now.date().isoformat())
    if mode == MODE_OFF:
        return False, "notify_off", {}
    if busy:
        memory.ran_today = True
        memory.above_since = None
        return False, "notify_busy", {}
    if memory.ran_today:
        return False, "notify_done_today", {}
    if memory.sent_live:
        return False, "notify_sent", {}
    if not in_window(now.time(), window_start, window_end):
        return False, "notify_outside", {"start": window_start, "end": window_end}
    if signal_kw is None:
        return False, "signal_unavailable", {}
    if signal_kw < on_above_kw:
        memory.above_since = None
        return False, "notify_not_yet", {"signal": signal_kw, "limit": on_above_kw}
    if memory.above_since is None:
        memory.above_since = now
    lasted = now - memory.above_since
    if lasted < steady:
        return False, "notify_waiting", {"signal": signal_kw, "minutes": max(1, _minutes(steady - lasted))}
    memory.sent_live = True
    return True, "notify_good_moment", {"signal": signal_kw}


def decide_remote_start(
    now: datetime,
    mode: str,
    busy: bool | None,
    ready: bool | None,
    signal_kw: float | None,
    on_above_kw: float,
    steady: timedelta,
    window_start: time,
    window_end: time,
    latest: time | None,
    memory: NotifyMemory,
) -> tuple[bool, str, dict[str, Any]]:
    """Press start now? A washer you made ready (Remote Start) starts on the sun.

    Running, it is left alone: HomeSaldo never stops a program, and starting by hand always works.
    'ready' None means the appliance does not say; then HomeSaldo presses at most once a day
    and the appliance itself refuses when it was not made ready.
    """
    memory.new_day(now.date().isoformat())
    if busy:
        memory.ran_today = True
        memory.above_since = None
        memory.pressed_at = None
        return False, "rs_running", {}
    if mode == MODE_OFF:
        return False, "rs_off", {}
    if memory.pressed_at is not None and now - memory.pressed_at < timedelta(minutes=10):
        return False, "rs_pressed", {}
    if ready is False:
        # The sun timer keeps running: not made ready, a message may say it is a good moment.
        return False, "rs_done_today" if memory.ran_today else "rs_not_ready", {}
    if mode == MODE_ON:
        memory.pressed_at = now
        return True, "rs_start_now", {}
    if ready is None:
        # It does not say whether it is ready, so by itself HomeSaldo presses at most once a day.
        if memory.ran_today:
            return False, "rs_ran_today", {}
        if memory.pressed_at is not None and memory.pressed_at.date() == now.date():
            return False, "rs_pressed_today", {}
    if not in_window(now.time(), window_start, window_end):
        memory.above_since = None
        return False, "rs_wait_window_latest" if latest is not None else "rs_wait_window", {"start": window_start, "latest": latest}
    if latest is not None and in_window(latest, window_start, window_end) and in_window(now.time(), latest, window_end):
        memory.pressed_at = now
        return True, "rs_start_latest", {"time": latest, "signal": signal_kw or 0.0}
    if signal_kw is None:
        return False, "signal_unavailable", {}
    if signal_kw < on_above_kw:
        memory.above_since = None
        key = "rs_wait_sun_latest" if latest is not None else "rs_wait_sun"
        return False, key, {"signal": signal_kw, "limit": on_above_kw, "latest": latest}
    if memory.above_since is None:
        memory.above_since = now
    lasted = now - memory.above_since
    if lasted < steady:
        return False, "rs_waiting", {"signal": signal_kw, "minutes": max(1, _minutes(steady - lasted))}
    memory.pressed_at = now
    return True, "rs_start_sun", {"signal": signal_kw}


# ---------- night remainder ----------


def night_remainder(
    now: datetime,
    sunrise: datetime | None,
    minutes: float,
    soc: float | None,
    keep_soc: float,
    forecast_kwh: float | None,
    refill_kwh: float,
) -> tuple[bool, str, dict[str, Any]]:
    """May appliances use what is left in the battery before sunrise?

    Only in the last minutes before sunrise, only above the level to keep, and
    only when the forecast says the sun fills the battery again today.
    """
    if sunrise is None:
        return False, "night_no_sun", {}
    start = sunrise - timedelta(minutes=minutes)
    window = {"start": start.time(), "sunrise": sunrise.time()}
    if not start <= now < sunrise:
        return False, "night_outside", window
    if soc is None:
        return False, "night_no_soc", window
    args = {**window, "soc": round(soc), "keep": round(keep_soc)}
    if soc <= keep_soc:
        return False, "night_battery_low", args
    if forecast_kwh is not None and forecast_kwh < refill_kwh:
        return False, "night_cloudy", {**args, "forecast": float(forecast_kwh), "refill": float(refill_kwh)}
    return True, "night_active", args


# ---------- EV charger ----------


@dataclass
class EvRules:
    """The sliders of an EV charger, in the unit of the car's level (% or km)."""

    min_level: float
    sunny_night_level: float
    solar_max: float
    sunny_kwh: float
    night_start: time
    night_end: time
    # Higher at night when the coming day probably has no sun for the car (only above the minimum).
    grey_night_level: float | None = None
    # The level of a full car. A solar limit at (or above) it means "until full":
    # HomeSaldo then never stops the charger itself; the car stops at its own limit.
    level_max: float | None = None

    @property
    def until_full(self) -> bool:
        return self.level_max is not None and self.solar_max >= self.level_max


@dataclass
class EvDecision:
    """What the charger should do: full, solar, stop, or None to leave it."""

    action: str | None
    reason: str
    args: dict[str, Any] = field(default_factory=dict)
    manual: bool = False


_UNPLUGGED = {"off", "false", "no_ev_connected", "disconnected", "unplugged", "not_connected", "available"}
_UNKNOWN = {"", "unknown", "unavailable", "none"}


def plugged_in(state: str | None) -> bool | None:
    """Read 'is a car connected' from a binary sensor or a charger state sensor."""
    if state is None or state.lower() in _UNKNOWN:
        return None
    return state.lower() not in _UNPLUGGED


def decide_ev(
    now: datetime,
    mode: str,
    plugged: bool | None,
    level: float | None,
    forecast_kwh: float | None,
    rules: EvRules,
    car_sun: bool | None = None,
) -> EvDecision:
    """Decide what the charger should do.

    Below the minimum, the car charges at night from the grid or the battery.
    When the forecast says the coming day is sunny, a lower night level is
    enough because the sun will add the rest. When the coming day probably has
    no sun for the car at all (car_sun False), a higher night level can be set.
    Above that, the charger follows the sun on its own, up to the solar maximum.
    """
    if mode == MODE_LEAVE:
        return EvDecision(None, "ev_leave", manual=True)
    if mode == MODE_OFF:
        return EvDecision(EV_STOP, "ev_manual_off", manual=True)
    if mode == MODE_FULL:
        return EvDecision(EV_FULL, "ev_manual_full", manual=True)
    if mode == MODE_SOLAR:
        return EvDecision(EV_SOLAR, "ev_manual_solar", manual=True)

    if plugged is False:
        return EvDecision(None, "ev_unplugged")
    if level is None:
        return EvDecision(None, "ev_level_unavailable")

    night = in_window(now.time(), rules.night_start, rules.night_end)
    # Same begin and end: the car may charge from the grid at any time, so the texts do not speak of the night.
    prefix = "ev_any" if rules.night_start == rules.night_end else "ev_night"
    # A sunny day only counts when the sun is also strong enough for the car to charge on.
    sunny = forecast_kwh is not None and forecast_kwh >= rules.sunny_kwh and car_sun is not False
    grey = (
        not sunny
        and car_sun is False
        and rules.grey_night_level is not None
        and rules.grey_night_level > rules.min_level
    )
    if sunny:
        target_value = min(rules.sunny_night_level, rules.min_level)
    elif grey:
        target_value = min(float(rules.grey_night_level or 0), rules.solar_max)
    else:
        target_value = rules.min_level
    window = {"start": rules.night_start, "end": rules.night_end}
    whole = {"level": round(level), "target": round(target_value), "min": round(rules.min_level), "limit": round(rules.solar_max)}

    if night and level < target_value:
        if sunny:
            return EvDecision(EV_FULL, f"{prefix}_sunny", {**whole, "forecast": float(forecast_kwh or 0.0)})
        if grey:
            return EvDecision(EV_FULL, f"{prefix}_grey", whole)
        return EvDecision(EV_FULL, f"{prefix}_min", whole)
    if level >= rules.solar_max and not rules.until_full:
        return EvDecision(EV_STOP, "ev_solar_max", whole)
    if night:
        return EvDecision(EV_SOLAR, f"{prefix}_enough", whole)
    if level < rules.min_level:
        return EvDecision(EV_SOLAR, "ev_below_min_day", {**whole, **window})
    return EvDecision(EV_SOLAR, "ev_solar_full" if rules.until_full else "ev_solar", whole)


# ---------- power profiles ----------
#
# A power series is a list of (timestamp in seconds, kW) pairs, sorted by time.
# Each value holds until the next one: that is how Home Assistant stores states.

Series = list[tuple[float, float]]


@dataclass
class PowerProfile:
    """What an appliance uses when it runs, learned from its history."""

    typical_kw: float
    low_kw: float
    high_kw: float
    peak_kw: float
    start_kw: float | None
    on_share: float
    kwh_per_day: float
    runs: int
    days: float


def combine_series(series: list[Series]) -> Series:
    """Add several power series into one, for example one per outdoor unit."""
    events = sorted(
        ((ts, index, kw) for index, rows in enumerate(series) for ts, kw in rows),
        key=lambda event: (event[0], event[1]),
    )
    current = [0.0] * len(series)
    combined: Series = []
    for ts, index, kw in events:
        current[index] = kw
        total = round(sum(current), 4)
        if combined and combined[-1][0] == ts:
            combined[-1] = (ts, total)
        else:
            combined.append((ts, total))
    return combined


def rest_of_house(house: Series, appliances: list[Series]) -> Series:
    """The house without the appliances HomeSaldo measures itself (car, heat pump, air conditioners...).

    The house figure is everything behind the meter; what HomeSaldo plans for separately
    must not count as "what the house uses anyway".
    """
    negative = [[(ts, -kw) for ts, kw in rows] for rows in appliances if rows]
    if not negative:
        return house
    return [(ts, max(0.0, kw)) for ts, kw in combine_series([house, *negative])]


def _segments(rows: Series, end_ts: float) -> list[tuple[float, float, float]]:
    """(start, duration, kW) for every value in the series."""
    segments = []
    for index, (ts, kw) in enumerate(rows):
        until = rows[index + 1][0] if index + 1 < len(rows) else end_ts
        if until > ts:
            segments.append((ts, until - ts, kw))
    return segments


def weighted_quantile(pairs: list[tuple[float, float]], q: float) -> float | None:
    """Quantile of (value, weight) pairs, where the weight is how long the value lasted."""
    total = sum(weight for _, weight in pairs)
    if total <= 0:
        return None
    acc = 0.0
    for value, weight in sorted(pairs):
        acc += weight
        if acc >= q * total:
            return value
    return max(value for value, _ in pairs)


def learn_profile(
    rows: Series,
    end_ts: float,
    running_kw: float = 0.05,
    start_window_s: float = 600,
    min_running_s: float = 1800,
) -> PowerProfile | None:
    """Learn typical power, range, start-up peak and how often it runs.

    Returns None when the appliance ran less than half an hour in the period,
    because then there is nothing sensible to say yet.
    """
    segments = _segments(rows, end_ts)
    total_s = sum(duration for _, duration, _ in segments)
    running = [(kw, duration) for _, duration, kw in segments if kw > running_kw]
    running_s = sum(duration for _, duration in running)
    if total_s <= 0 or running_s < min_running_s:
        return None

    runs: list[list[tuple[float, float, float]]] = []
    for segment in segments:
        start, _duration, kw = segment
        if kw <= running_kw:
            continue
        last = runs[-1][-1] if runs else None
        if last is not None and start - (last[0] + last[1]) < 180:
            runs[-1].append(segment)
        else:
            runs.append([segment])

    start_peaks = []
    for run in runs:
        begin = run[0][0]
        if run[-1][0] + run[-1][1] - begin < start_window_s:
            continue
        start_peaks.append(max(kw for ts, _, kw in run if ts - begin < start_window_s))

    energy_kwh = sum(kw * duration for _, duration, kw in segments if kw > 0) / 3600
    days = total_s / 86400
    return PowerProfile(
        typical_kw=round(weighted_quantile(running, 0.5) or 0.0, 2),
        low_kw=round(weighted_quantile(running, 0.1) or 0.0, 2),
        high_kw=round(weighted_quantile(running, 0.9) or 0.0, 2),
        peak_kw=round(max(kw for kw, _ in running), 2),
        start_kw=round(median(start_peaks), 2) if start_peaks else None,
        on_share=round(running_s / total_s, 3),
        kwh_per_day=round(energy_kwh / days, 2) if days > 0 else 0.0,
        runs=len(runs),
        days=round(days, 1),
    )


def base_load_kw(rows: Series, end_ts: float, keep: Callable[[float], bool]) -> float | None:
    """Median of the moments 'keep' accepts, for example the house at night."""
    pairs = []
    for start, duration, kw in _segments(rows, end_ts):
        # Long values are cut into quarters of an hour, so 'keep' sees every moment.
        offset = 0.0
        while offset < duration:
            piece = min(900.0, duration - offset)
            if keep(start + offset):
                pairs.append((kw, piece))
            offset += piece
    value = weighted_quantile(pairs, 0.5)
    return round(value, 2) if value is not None else None


def suggest_thresholds(
    signal: str, base_kw: float | None, typical_kw: float, high_kw: float
) -> tuple[float, float]:
    """Suggest 'on above' and 'off below' from what the appliance and the house use.

    solar_power: on when the sun covers the house at night plus the appliance
    at its busiest; off when the sun covers less than half of its usual power.
    grid_export: the signal already leaves out the house, so only the appliance counts.
    """
    base = 0.0 if signal == "grid_export" else (base_kw if base_kw is not None else 0.3)
    on_above = round(base + high_kw, 1)
    off_below = round(base + typical_kw / 2, 1)
    if off_below > on_above - 0.2:
        off_below = round(max(0.0, on_above - 0.2), 1)
    return max(0.1, on_above), off_below


# ---------- energy per day ----------


def split_flows(solar_kw: float, grid_kw: float, battery_kw: float) -> dict[str, float]:
    """Who feeds whom right now, in kW.

    The sun feeds the house first, then the battery, then the grid. grid_kw is
    positive for import, battery_kw positive for charging.
    """
    solar = max(0.0, solar_kw)
    imported, exported = max(0.0, grid_kw), max(0.0, -grid_kw)
    charging, discharging = max(0.0, battery_kw), max(0.0, -battery_kw)
    house = max(0.0, solar + grid_kw - battery_kw)
    sun_house = min(solar, house)
    sun_battery = min(solar - sun_house, charging)
    battery_house = min(discharging, max(0.0, house - sun_house))
    grid_house = max(0.0, house - sun_house - battery_house)
    return {
        "solar": solar,
        "imported": imported,
        "exported": exported,
        "battery_in": charging,
        "battery_out": discharging,
        "house": house,
        "sun_house": sun_house,
        "sun_battery": sun_battery,
        "battery_house": battery_house,
        "grid_house": grid_house,
    }


@dataclass
class DayLedger:
    """kWh of one day: the house as a whole, each appliance, and what simulation would have added."""

    day: str
    totals: dict[str, float] = field(default_factory=dict)
    appliances: dict[str, dict[str, float]] = field(default_factory=dict)
    simulated: dict[str, dict[str, float]] = field(default_factory=dict)

    def add(
        self,
        hours: float,
        flows: dict[str, float],
        appliances: list[tuple[str, float]],
        simulated: list[tuple[str, float]],
        spread: float | None = None,
    ) -> None:
        """Add 'hours' of the current power to the day.

        appliances: (id, kW really used). simulated: (id, kW it would use), in
        priority order; they would first take what now goes to the grid.
        spread: what a kWh of own sun used is worth now (buying price minus what
        exporting it pays); with it the day also counts what that saved.
        """
        for key, kw in flows.items():
            self.totals[key] = self.totals.get(key, 0.0) + kw * hours
        house = flows["house"]
        sun_share = flows["sun_house"] / house if house > 0 else 0.0
        battery_share = flows["battery_house"] / house if house > 0 else 0.0
        for appliance_id, kw in appliances:
            entry = self.appliances.setdefault(appliance_id, {"kwh": 0.0, "sun": 0.0, "battery": 0.0})
            entry["kwh"] += kw * hours
            entry["sun"] += kw * sun_share * hours
            entry["battery"] += kw * battery_share * hours
            if spread is not None:
                entry["money"] = entry.get("money", 0.0) + kw * sun_share * hours * spread
        export_left = flows["exported"]
        for appliance_id, kw in simulated:
            from_export = min(kw, export_left)
            export_left -= from_export
            entry = self.simulated.setdefault(appliance_id, {"sun": 0.0, "other": 0.0})
            entry["sun"] += from_export * hours
            entry["other"] += (kw - from_export) * hours
            if spread is not None:
                entry["money"] = entry.get("money", 0.0) + from_export * hours * spread

    def summary(self) -> dict[str, Any]:
        """Rounded totals and the shares that matter."""
        t = self.totals
        solar, exported, imported, house = (t.get(k, 0.0) for k in ("solar", "exported", "imported", "house"))
        sun_house, sun_battery, battery_house, grid_house = (
            t.get(k, 0.0) for k in ("sun_house", "sun_battery", "battery_house", "grid_house")
        )
        # The rest follows from the same totals, so every bar adds up: the sun went to the house, the battery
        # or the grid; the grid's share went to the house or the battery; the battery's to the house or the grid.
        sun_grid = max(0.0, solar - sun_house - sun_battery)
        used = solar - sun_grid
        return {
            "day": self.day,
            "solar": round(solar, 2),
            "used": round(used, 2),
            "exported": round(exported, 2),
            "imported": round(imported, 2),
            "house": round(house, 2),
            "battery_in": round(t.get("battery_in", 0.0), 2),
            "battery_out": round(t.get("battery_out", 0.0), 2),
            # Where the sun went and where the use came from: the home balance of the day.
            "sun_house": round(sun_house, 2),
            "sun_battery": round(sun_battery, 2),
            "sun_grid": round(sun_grid, 2),
            "battery_house": round(battery_house, 2),
            "battery_grid": round(max(0.0, exported - sun_grid), 2),
            "grid_house": round(grid_house, 2),
            "grid_battery": round(max(0.0, imported - grid_house), 2),
            "self_consumption": round(100 * used / solar) if solar > 0.05 else None,
            "appliances": {
                key: {name: round(value, 2) for name, value in entry.items()} for key, entry in self.appliances.items()
            },
            "simulated": {
                key: {name: round(value, 2) for name, value in entry.items()} for key, entry in self.simulated.items()
            },
        }

    def to_store(self) -> dict[str, Any]:
        return {"day": self.day, "totals": self.totals, "appliances": self.appliances, "simulated": self.simulated}

    @classmethod
    def from_store(cls, data: dict[str, Any]) -> DayLedger:
        return cls(
            day=str(data.get("day", "")),
            totals=dict(data.get("totals", {})),
            appliances={k: dict(v) for k, v in data.get("appliances", {}).items()},
            simulated={k: dict(v) for k, v in data.get("simulated", {}).items()},
        )


# ---------- heat pump ----------


def heatpump_boost(hvac_mode: str | None, setpoint: float | None, boost: float) -> float | None:
    """The setpoint on the sun: a little warmer when it heats, a little cooler when it cools.

    None when there is nothing to raise: the thermostat is off, on auto, or has no setpoint.
    HomeSaldo never changes the mode of a heat pump, only the temperature.
    """
    if setpoint is None or boost <= 0:
        return None
    if hvac_mode == "heat":
        return round(setpoint + boost, 1)
    if hvac_mode == "cool":
        return round(setpoint - boost, 1)
    return None
