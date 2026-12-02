"""Decision logic for HomeSaldo.

This module has no Home Assistant imports, so the rules can be tested and
read on their own. Every decision comes with a reason key; texts.py turns
that key into a sentence in the user's language.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, time, timedelta
from typing import Any

from .const import HVAC_COOL, MODE_AUTO, MODE_LEAVE, MODE_OFF, MODE_ON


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
    if signal_kw is None:
        return Decision(None, "signal_unavailable")

    window = {"start": rules.window_start, "end": rules.window_end}
    if not in_window(now.time(), rules.window_start, rules.window_end):
        memory.below_since = None
        if is_on:
            return Decision(False, "outside_window_off", window)
        return Decision(None, "outside_window", window)

    since_change = now - memory.last_change if memory.last_change else None

    if is_on:
        if signal_kw < rules.off_below_kw:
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
                    {"signal": signal_kw, "limit": rules.off_below_kw, "minutes": _minutes(below_for)},
                )
            return Decision(
                None,
                "below_waiting",
                {
                    "signal": signal_kw,
                    "limit": rules.off_below_kw,
                    "minutes": max(1, _minutes(rules.off_delay - below_for)),
                },
            )
        memory.below_since = None
        return Decision(None, "on_enough_sun", {"signal": signal_kw, "limit": rules.off_below_kw})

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
) -> Decision:
    """Decide whether air conditioners should run on solar power.

    'active' means HomeSaldo itself has them cooling or heating. Turning off
    means: back to how they were before HomeSaldo started.
    """
    if mode == MODE_LEAVE:
        if active:
            return Decision(False, "leave_restore", manual=True)
        return Decision(None, "leave_alone", manual=True)

    if not active and has_outside_sensor:
        if outside_c is None:
            return Decision(None, "outside_unavailable")
        cooling = hvac_mode == HVAC_COOL
        warm_enough = outside_c > outside_limit_c if cooling else outside_c < outside_limit_c
        if not warm_enough:
            return Decision(
                None,
                "outside_too_cold" if cooling else "outside_too_warm",
                {"outside": outside_c, "limit": outside_limit_c},
            )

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
