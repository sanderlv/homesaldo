"""Reason sentences in Dutch and English.

Home Assistant translations cover entity names and states, but not free
sentences with numbers in them, so those live here.
"""

from __future__ import annotations

from datetime import time
from typing import Any

REASONS: dict[str, dict[str, str]] = {
    "en": {
        "warmup": "Just started: watching for two minutes before deciding.",
        "manual_on": "Manually set to On.",
        "manual_off": "Manually set to Off.",
        "target_unavailable": "The device cannot be reached.",
        "signal_unavailable": "No solar measurement available, so nothing changes.",
        "outside_window_off": "Outside the time window {start}–{end}: off.",
        "outside_window": "Outside the time window {start}–{end}.",
        "min_on_wait": "Too little sun, but it has only been on for {minutes} min (minimum {min} min).",
        "below_off": "Sun at {signal} kW, below {limit} kW for {minutes} min: off.",
        "below_waiting": "Sun at {signal} kW, below {limit} kW. Off in {minutes} min if it stays like this.",
        "on_enough_sun": "On: sun at {signal} kW, stays on above {limit} kW.",
        "min_off_wait": "Enough sun, but it has only been off for {minutes} min (minimum {min} min).",
        "above_on": "Sun at {signal} kW, above {limit} kW: on.",
        "off_too_little_sun": "Off: sun at {signal} kW, switches on from {limit} kW.",
        "leave_alone": "Left alone: HomeSaldo does not touch them.",
        "leave_restore": "Left alone: back to how they were.",
        "outside_unavailable": "No outside temperature available.",
        "outside_too_cold": "Outside {outside} °C; cooling only above {limit} °C.",
        "outside_too_warm": "Outside {outside} °C; heating only below {limit} °C.",
    },
    "nl": {
        "warmup": "Net opgestart: eerst twee minuten alleen kijken.",
        "manual_on": "Handmatig op Aan.",
        "manual_off": "Handmatig op Uit.",
        "target_unavailable": "Het apparaat is niet bereikbaar.",
        "signal_unavailable": "Geen zonmeting beschikbaar, dus er verandert niets.",
        "outside_window_off": "Buiten het tijdvenster {start}–{end}: uit.",
        "outside_window": "Buiten het tijdvenster {start}–{end}.",
        "min_on_wait": "Te weinig zon, maar staat pas {minutes} min aan (minimaal {min} min).",
        "below_off": "Zon {signal} kW, al {minutes} min onder {limit} kW: uit.",
        "below_waiting": "Zon {signal} kW, onder {limit} kW. Uit over {minutes} min als dat zo blijft.",
        "on_enough_sun": "Aan: zon {signal} kW, blijft aan boven {limit} kW.",
        "min_off_wait": "Genoeg zon, maar staat pas {minutes} min uit (minimaal {min} min).",
        "above_on": "Zon {signal} kW, boven {limit} kW: aan.",
        "off_too_little_sun": "Uit: zon {signal} kW, gaat aan vanaf {limit} kW.",
        "leave_alone": "Met rust laten: HomeSaldo raakt ze niet aan.",
        "leave_restore": "Met rust laten: terug naar hoe ze stonden.",
        "outside_unavailable": "Geen buitentemperatuur beschikbaar.",
        "outside_too_cold": "Buiten {outside} °C; koelen pas boven {limit} °C.",
        "outside_too_warm": "Buiten {outside} °C; verwarmen pas onder {limit} °C.",
    },
}

SIMULATION_PREFIX: dict[str, dict[bool, str]] = {
    "en": {True: "Simulation, would turn on. ", False: "Simulation, would turn off. "},
    "nl": {True: "Simulatie, zou aanzetten. ", False: "Simulatie, zou uitzetten. "},
}


def language(hass_language: str | None) -> str:
    """Return 'nl' for Dutch, otherwise 'en'."""
    return "nl" if (hass_language or "").lower().startswith("nl") else "en"


def _format_value(value: Any, lang: str) -> str:
    if isinstance(value, float):
        text = f"{value:.1f}"
        return text.replace(".", ",") if lang == "nl" else text
    if isinstance(value, time):
        return value.strftime("%H:%M")
    return str(value)


def reason_text(lang: str, key: str, args: dict[str, Any] | None = None) -> str:
    """Build the reason sentence for a decision."""
    template = REASONS.get(lang, REASONS["en"]).get(key, key)
    values = {name: _format_value(value, lang) for name, value in (args or {}).items()}
    try:
        return template.format(**values)
    except (KeyError, IndexError):
        return template


def simulation_prefix(lang: str, target_on: bool) -> str:
    """Prefix for a decision that was only simulated."""
    return SIMULATION_PREFIX.get(lang, SIMULATION_PREFIX["en"])[target_on]
