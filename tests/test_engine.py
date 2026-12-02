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
