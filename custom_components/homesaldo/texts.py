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
        "battery_first": "Enough sun, but the battery goes first: {soc}%, appliances from {limit}%.",
        "paused": "HomeSaldo is paused: it touches nothing.",
        "paused_by": "Paused while {name} is on: HomeSaldo touches nothing.",
        "notify_off": "Notifications off.",
        "notify_busy": "Running now.",
        "notify_done_today": "Already ran today.",
        "notify_sent": "Today's notification has been sent.",
        "notify_outside": "Notifications between {start} and {end}.",
        "notify_not_yet": "Sun at {signal} kW; a notification from {limit} kW.",
        "notify_waiting": "Sun at {signal} kW; a notification in {minutes} min if it stays like this.",
        "notify_good_moment": "Good moment: sun at {signal} kW.",
        "night_on": "Night remainder: the battery is at {soc}% (keeps {keep}%) and the sun fills it again today: on.",
        "night_running": "Running on the night remainder: battery {soc}%, keeps {keep}%.",
        "night_done": "Night remainder used: back to the normal rules.",
        "night_active": "Night remainder active until sunrise ({sunrise}): battery {soc}%, keeps {keep}%.",
        "night_outside": "Night remainder from {start} until sunrise ({sunrise}).",
        "night_no_soc": "Night remainder: no battery charge known.",
        "night_no_sun": "Night remainder: no sunrise known (check the location in Home Assistant).",
        "night_battery_low": "Night remainder: battery at {soc}%, not above the {keep}% to keep.",
        "night_cloudy": "Night remainder: the forecast is {forecast} kWh, below {refill} kWh, so the battery keeps its charge.",
        "after_higher": " ({names} first: {used} kW)",
        "ev_leave": "Left alone: HomeSaldo does not touch the charger.",
        "ev_manual_off": "Manually set to Don't charge.",
        "ev_manual_full": "Manually set to Full: charging at full power, whatever it costs.",
        "ev_manual_solar": "Manually set to Sun only.",
        "ev_unplugged": "No car connected.",
        "ev_level_unavailable": "The charge level of the car is not known.",
        "ev_night_min": "At {level} {unit}, below {target} {unit}: charging tonight from the grid or the battery.",
        "ev_night_sunny": "At {level} {unit}. The day ahead looks sunny ({forecast} kWh), so tonight only up to {target} {unit}.",
        "ev_solar_max": "At {level} {unit}: the solar limit of {limit} {unit} is reached, so it stops.",
        "ev_night_enough": "At {level} {unit}: enough for tonight (at least {target} {unit}); the sun adds the rest.",
        "ev_below_min_day": "At {level} {unit}, below {min} {unit}: on sun now, and from {start} from the grid or battery if needed.",
        "ev_solar": "At {level} {unit}: the charger follows the sun, up to {limit} {unit}.",
        "ev_wait": "Waiting {minutes} more min before changing the charger again.",
        "ev_last_known": " (the car is asleep; last known {age} ago)",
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
        "battery_first": "Genoeg zon, maar de batterij gaat voor: {soc}%, verbruikers vanaf {limit}%.",
        "paused": "HomeSaldo staat op pauze: hij raakt niets aan.",
        "paused_by": "Pauze zolang {name} aan staat: HomeSaldo raakt niets aan.",
        "notify_off": "Meldingen uit.",
        "notify_busy": "Draait nu.",
        "notify_done_today": "Heeft vandaag al gedraaid.",
        "notify_sent": "De melding van vandaag is verstuurd.",
        "notify_outside": "Meldingen tussen {start} en {end}.",
        "notify_not_yet": "Zon {signal} kW; een melding vanaf {limit} kW.",
        "notify_waiting": "Zon {signal} kW; een melding over {minutes} min als dat zo blijft.",
        "notify_good_moment": "Goed moment: zon {signal} kW.",
        "night_on": "Nachtrest: de batterij staat op {soc}% (houdt {keep}% over) en de zon vult hem vandaag weer: aan.",
        "night_running": "Draait op de nachtrest: batterij {soc}%, houdt {keep}% over.",
        "night_done": "Nachtrest op: terug naar de gewone spelregels.",
        "night_active": "Nachtrest actief tot zonsopkomst ({sunrise}): batterij {soc}%, houdt {keep}% over.",
        "night_outside": "Nachtrest vanaf {start} tot zonsopkomst ({sunrise}).",
        "night_no_soc": "Nachtrest: lading van de batterij onbekend.",
        "night_no_sun": "Nachtrest: zonsopkomst onbekend (kijk naar de locatie in Home Assistant).",
        "night_battery_low": "Nachtrest: batterij op {soc}%, niet boven de {keep}% die blijft.",
        "night_cloudy": "Nachtrest: verwachting {forecast} kWh, onder {refill} kWh, dus de batterij houdt zijn lading.",
        "after_higher": " ({names} gaan voor: {used} kW)",
        "ev_leave": "Met rust laten: HomeSaldo raakt de laadpaal niet aan.",
        "ev_manual_off": "Handmatig op Niet laden.",
        "ev_manual_full": "Handmatig op Vol: laden op vol vermogen, koste wat kost.",
        "ev_manual_solar": "Handmatig op Alleen zon.",
        "ev_unplugged": "Geen auto aangesloten.",
        "ev_level_unavailable": "De lading van de auto is niet bekend.",
        "ev_night_min": "Op {level} {unit}, onder {target} {unit}: vannacht laden uit net of batterij.",
        "ev_night_sunny": "Op {level} {unit}. De komende dag wordt zonnig ({forecast} kWh), dus vannacht maar tot {target} {unit}.",
        "ev_solar_max": "Op {level} {unit}: de zongrens van {limit} {unit} is bereikt, dus hij stopt.",
        "ev_night_enough": "Op {level} {unit}: genoeg voor vannacht (minimaal {target} {unit}); de zon doet de rest.",
        "ev_below_min_day": "Op {level} {unit}, onder {min} {unit}: nu op zon, en vanaf {start} uit net of batterij als het nodig is.",
        "ev_solar": "Op {level} {unit}: de laadpaal volgt de zon, tot {limit} {unit}.",
        "ev_wait": "Nog {minutes} min wachten voor de laadpaal weer verandert.",
        "ev_last_known": " (de auto slaapt; laatst bekend {age} geleden)",
    },
}

SIMULATION_PREFIX: dict[str, dict[bool, str]] = {
    "en": {True: "Simulation, would turn on. ", False: "Simulation, would turn off. "},
    "nl": {True: "Simulatie, zou aanzetten. ", False: "Simulatie, zou uitzetten. "},
}


NOTIFY: dict[str, dict[str, str]] = {
    "en": {
        "live": "{name}: now is a good moment, the sun delivers {signal} kW.",
        "morning": "{name}: today there is probably enough sun between {start} and {end} (forecast {forecast} kWh).",
        "no_window": "{name}: probably too little sun today (forecast {forecast} kWh), so no advice.",
        "simulated": "Simulation, would send: ",
        "sent": "Sent: ",
    },
    "nl": {
        "live": "{name}: nu is een goed moment, de zon levert {signal} kW.",
        "morning": "{name}: vandaag waarschijnlijk genoeg zon tussen {start} en {end} (verwachting {forecast} kWh).",
        "no_window": "{name}: vandaag waarschijnlijk te weinig zon (verwachting {forecast} kWh), dus geen advies.",
        "simulated": "Simulatie, zou sturen: ",
        "sent": "Verstuurd: ",
    },
}


def notify_text(lang: str, key: str, **values: Any) -> str:
    """A notification for the phone, in the user's language."""
    template = NOTIFY.get(lang, NOTIFY["en"])[key]
    return template.format(**{name: _format_value(value, lang) for name, value in values.items()})


EV_ACTIONS: dict[str, dict[str, str]] = {
    "en": {"full": "full power", "solar": "solar charging", "stop": "stop charging"},
    "nl": {"full": "vol vermogen", "solar": "zonneladen", "stop": "stoppen met laden"},
}

EV_SIMULATION: dict[str, str] = {
    "en": "Simulation, would choose {action}. ",
    "nl": "Simulatie, zou kiezen voor {action}. ",
}


def ev_simulation_prefix(lang: str, action: str) -> str:
    """Prefix for a charger decision that was only simulated."""
    names = EV_ACTIONS.get(lang, EV_ACTIONS["en"])
    return EV_SIMULATION.get(lang, EV_SIMULATION["en"]).format(action=names.get(action, action))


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
