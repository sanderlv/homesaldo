"""Reason sentences in Dutch and English.

Home Assistant translations cover entity names and states, but not free
sentences with numbers in them, so those live here.

Every sentence is made in all languages at once (a Text). As a plain string it
reads in HomeSaldo's own language, which the logbook and the phone messages
use. The panel asks for its viewer's language, and gets every Text in that one.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import time
from typing import Any

# How a currency is written in a sentence; others by their code.
CURRENCY_SIGNS = {"EUR": "€", "USD": "$", "GBP": "£", "CHF": "CHF", "SEK": "kr", "NOK": "kr", "DKK": "kr"}


@dataclass(frozen=True)
class Money:
    """An amount of money: its sign and two decimals, with a decimal comma in Dutch."""

    value: float
    currency: str = "EUR"

    def written(self, lang: str) -> str:
        number = f"{self.value:.2f}"
        return f"{CURRENCY_SIGNS.get(self.currency, self.currency)} {number.replace('.', ',') if lang == 'nl' else number}"

LANGS: tuple[str, ...] = ("en", "nl")


class Text(str):
    """A sentence in HomeSaldo's own language that also carries its translations."""

    by_lang: dict[str, str]
    lang: str

    def __new__(cls, by_lang: dict[str, str], lang: str) -> Text:
        own = lang if lang in by_lang else "en"
        text = super().__new__(cls, by_lang[own])
        text.by_lang = by_lang
        text.lang = own
        return text

    def in_lang(self, lang: str) -> str:
        """The sentence in this language, or in HomeSaldo's own if it has no translation."""
        return self.by_lang.get(lang, str.__str__(self))

    def __add__(self, other: str) -> Text:
        return Text({lang: value + _in(other, lang) for lang, value in self.by_lang.items()}, self.lang)

    def __radd__(self, other: str) -> Text:
        return Text({lang: _in(other, lang) + value for lang, value in self.by_lang.items()}, self.lang)

    def __reduce__(self) -> tuple[Any, ...]:
        return (Text, (dict(self.by_lang), self.lang))


def _in(value: Any, lang: str) -> str:
    return value.in_lang(lang) if isinstance(value, Text) else str(value)


def text_for(lang: str, render: Callable[[str], str]) -> Text:
    """Make a sentence in every language; as a string it reads in `lang`."""
    return Text({each: render(each) for each in LANGS}, lang)


def join_text(separator: str, parts: Iterable[str], lang: str) -> str:
    """Join sentences like str.join, keeping their translations."""
    items = list(parts)
    if not any(isinstance(item, Text) for item in items):
        return separator.join(items)
    return text_for(lang, lambda each: separator.join(_in(item, each) for item in items))


def localize(value: Any, lang: str) -> Any:
    """Everything the panel gets, with each sentence in the viewer's language."""
    if isinstance(value, Text):
        return value.in_lang(lang)
    if isinstance(value, dict):
        return {key: localize(item, lang) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [localize(item, lang) for item in value]
    return value

REASONS: dict[str, dict[str, str]] = {
    "en": {
        "warmup": "Just started: watching for two minutes before deciding.",
        "manual_on": "Manually set to On.",
        "mode_back": "The manual time is over: back to Automatic.",
        "someone_else_on": "Not switched on by HomeSaldo, so it stays on until you (or your schedule) switch it off.",
        "manual_off": "Manually set to Off.",
        "target_unavailable": "The device cannot be reached.",
        "signal_unavailable": "No solar measurement available, so HomeSaldo waits.",
        "signal_lost": "On, but no solar measurement available. Off in {minutes} min if it stays away.",
        "signal_lost_off": "No solar measurement for {minutes} min: off, so it does not run on the grid unseen.",
        "no_answer": " The device did not respond to the last command.",
        "outside_window_off": "Outside the time window {start}–{end}: off.",
        "outside_window": "Outside the time window {start}–{end}.",
        "min_on_wait": "Too little sun, but it has only been on for {minutes} min (minimum {min} min).",
        "below_off": "{Sun}, below {limit} kW for {minutes} min: off.",
        "below_waiting": "{Sun}, below {limit} kW. Off in {minutes} min if it stays like this.",
        "on_enough_sun": "On: {sun}, stays on above {limit} kW.",
        "min_off_wait": "Enough sun, but it has only been off for {minutes} min (minimum {min} min).",
        "above_on": "{Sun}, above {limit} kW: on.",
        "cheap_on": "Power costs {price} per kWh now, below {below}: that counts as sun, so on.",
        "chk_window": "Between {start} and {end} (now {now})",
        "chk_sun_on": "More than {limit} kW of sun (now {signal} kW)",
        "chk_sun_keep": "Sun stays above {limit} kW (now {signal} kW)",
        "chk_sun_on_after": "More than {limit} kW of sun left for it (now {signal} kW; {names} first: {used} kW)",
        "chk_sun_keep_after": "Sun left for it stays above {limit} kW (now {signal} kW; {names} first: {used} kW)",
        "chk_cheap": "Power costs {price} per kWh, below {below}: counts as sun",
        "chk_battery": "Battery first: at least {limit}% (now {soc}%)",
        "chk_battery_today": "Battery first: {soc}% of {limit}%, but today's sun still fills it",
        "chk_hp_running": "The heat pump runs by itself (now {kw} kW, at least {min} kW)",
        "chk_inside_warm": "Inside warmer than {limit} °C (now {temp} °C)",
        "chk_inside_cold": "Inside colder than {limit} °C (now {temp} °C)",
        "chk_outside_warm": "Outside warmer than {limit} °C (now {temp} °C)",
        "chk_outside_cold": "Outside colder than {limit} °C (now {temp} °C)",
        "chk_ev_plugged": "The car is plugged in",
        "chk_ev_unplugged": "The car is not plugged in",
        "chk_ev_room": "Not full yet: {level} {unit}, charges on sun up to {limit} {unit}",
        "chk_ready": "Ready to start",
        "chk_not_ready": "Not ready to start yet",
        "chk_done_today": "Already done today",
        "cheap_keep_on": "Power costs {price} per kWh, below {below}: it stays on.",
        "off_too_little_sun": "Off: {sun}, switches on from {limit} kW.",
        "leave_alone": "Left alone: HomeSaldo does not touch them.",
        "leave_restore": "Left alone: back to how they were.",
        "outside_unavailable": "No outside temperature available.",
        "outside_too_cold": "Outside {outside} °C; cooling only above {limit} °C.",
        "outside_too_warm": "Outside {outside} °C; heating only below {limit} °C.",
        "inside_cool_enough": "Inside {inside} °C; cooling only above {limit} °C.",
        "rs_running": "Running. HomeSaldo never stops a program.",
        "rs_off": "Off: HomeSaldo does not start it and sends no messages.",
        "rs_pressed": "Start pressed; waiting until it runs.",
        "rs_ran_today": "Ran today. Another load: tap Start now.",
        "rs_pressed_today": "Start was pressed today. Another load: tap Start now.",
        "rs_not_ready": "Waiting until you make it ready: load it and press Remote Start on the machine.",
        "rs_not_ready_sent": "Not made ready; a message went out that now is a good moment.",
        "rs_done_today": "Ran today. Make it ready again (Remote Start) for another load.",
        "rs_wait_window": "Starts on the sun from {start}.",
        "rs_wait_window_latest": "Starts on the sun from {start}, at the latest at {latest}.",
        "rs_wait_sun": "Starts once the sun has {limit} kW to spare (now {signal} kW).",
        "rs_wait_sun_latest": "Starts once the sun has {limit} kW to spare (now {signal} kW), at the latest at {latest}.",
        "rs_waiting": "Enough sun ({signal} kW): starts in {minutes} min if it stays.",
        "rs_start_sun": "Started on the sun ({signal} kW to spare).",
        "rs_start_latest": "Started at {time}: the latest start time.",
        "rs_start_now": "Started: Start now.",
        "rs_failed": "Could not press start: {error}",
        "action_failed": "That did not work: {error}. HomeSaldo tries again in a moment.",
        "room_unknown": "No room temperature from the units, so there is nothing to choose by.",
        "inside_between": "Inside {inside} °C; heats below {heat} °C, cools above {cool} °C.",
        "chk_inside_auto": "Inside colder than {heat} or warmer than {cool} °C (now {temp} °C)",
        "auto_heat": " Heating to {temp} °C.",
        "auto_cool": " Cooling to {temp} °C.",
        "holiday_auto": " On holiday: heats below {heat} °C, cools above {cool} °C.",
        "holiday_auto_buffer": " On holiday: heats below {heat} °C, cools above {cool} °C, without solar buffer.",
        "inside_warm_enough": "Inside {inside} °C; heating only below {limit} °C.",
        "battery_first": "Enough sun, but the battery first: it is at {soc}% and has to reach {limit}%.",
        "battery_first_today": "Enough sun, but the battery first: it is at {soc}% and has to reach {limit}%. The rest of today's sun, about {left} kWh, is not enough for both (battery {need} kWh, this one {extra} kWh).",
        "battery_today_ok": "The battery still gets full today, so this one may go first.",
        "paused": "HomeSaldo is off: it touches nothing.",
        "holiday_left": "On holiday: HomeSaldo leaves it alone.",
        "holiday_put_back": "Holiday: HomeSaldo put back what it had switched on itself.",
        "off_put_back": "HomeSaldo off: it put back what it had switched on itself.",
        "sim_put_back": "To simulation: HomeSaldo put back what it had switched on itself.",
        "holiday_keep": " On holiday: keeps going.",
        "holiday_cool": " On holiday: cooling to {temp} °C.",
        "holiday_cool_buffer": " On holiday: cooling to {temp} °C, without solar buffer.",
        "holiday_heat": " On holiday: heating to {temp} °C.",
        "holiday_heat_buffer": " On holiday: heating to {temp} °C, without solar buffer.",
        "buffer_on": " Solar buffer: {sign}{degrees} °C, to {temp} °C.",
        "sim_note": "Simulation: ",
        "buffer_start": "Solar buffer: lots of sun ({signal} kW), so {temp} °C for now.",
        "buffer_stop": "Solar buffer over: the sun dropped to {signal} kW, back to {temp} °C.",
        "notify_off": "Notifications off.",
        "notify_busy": "Running now.",
        "notify_done_today": "Already ran today.",
        "notify_sent": "Today's notification has been sent.",
        "notify_outside": "Notifications between {start} and {end}.",
        "notify_not_yet": "{Sun}; a notification from {limit} kW.",
        "notify_waiting": "{Sun}; a notification in {minutes} min if it stays like this.",
        "notify_good_moment": "Good moment: {sun}.",
        "night_on": "Room for the sun: the battery is at {soc}% (keeps {keep}%) and the sun fills it again today: on.",
        "night_running": "Making room for the sun: running on the battery at {soc}%, keeps {keep}%.",
        "night_done": "Room made for the sun: back to the normal rules.",
        "night_active": "Making room for the sun until sunrise ({sunrise}): battery {soc}%, keeps {keep}%.",
        "night_outside": "Room for the sun: from {start} until sunrise ({sunrise}).",
        "night_no_soc": "Room for the sun: no battery charge known.",
        "night_no_sun": "Room for the sun: no sunrise known (check the location in Home Assistant).",
        "night_battery_low": "Room for the sun: battery at {soc}%, not above the {keep}% to keep.",
        "night_cloudy": "Room for the sun: the forecast is {forecast} kWh, below {refill} kWh, so the battery keeps its charge.",
        "sun_now": "sun at {signal} kW",
        "sun_left": "{signal} kW of sun left",
        "sun_none": "no sun",
        "sun_none_left": "no sun left",
        "after_higher": " ({names} first: {used} kW)",
        "after_higher_one": " ({names} first: {used} kW)",
        "ev_leave": "Left alone: HomeSaldo does not touch the charger.",
        "ev_manual_off": "Manually set to Don't charge.",
        "ev_manual_full": "Manually set to Full: charging at full power, whatever it costs.",
        "ev_manual_solar": "Manually set to Sun only.",
        "ev_unplugged": "No car connected.",
        "ev_level_unavailable": "The charge level of the car is not known.",
        "ev_night_min": "At {level} {unit}, below {target} {unit}: charging tonight from the grid or the battery.",
        "ev_night_grey": "At {level} {unit}. The coming day probably has no sun for the car, so tonight up to {target} {unit}.",
        "ev_night_sunny": "At {level} {unit}. The day ahead looks sunny ({forecast} kWh), so tonight only up to {target} {unit}.",
        "ev_solar_max": "At {level} {unit}: the solar limit of {limit} {unit} is reached, so it stops.",
        "ev_night_enough": "At {level} {unit}: enough for tonight (at least {target} {unit}); the sun adds the rest.",
        "ev_any_min": "At {level} {unit}, below {target} {unit}: charging now from the grid or the battery.",
        "ev_any_grey": "At {level} {unit}. The coming day probably has no sun for the car, so charging now up to {target} {unit}.",
        "ev_any_sunny": "At {level} {unit}. The day ahead looks sunny ({forecast} kWh), so charging now only up to {target} {unit}.",
        "ev_any_enough": "At {level} {unit}: enough (at least {target} {unit}); the sun adds the rest.",
        "ev_below_min_day": "At {level} {unit}, below {min} {unit}: during the day on sun only, from {start} from the grid or battery if needed.",
        "ev_solar": "At {level} {unit}: the charger follows the sun, up to {limit} {unit}.",
        "ev_cheap": "Power costs {price} per kWh, below {below}: charging at full power, up to {limit} {unit}.",
        "ev_solar_full": "At {level} {unit}: the charger follows the sun until the car is full.",
        "hp_mode": "The thermostat is on {mode}, not on heating or cooling, so there is nothing to raise.",
        "hp_idle": "The heat pump itself is not running ({kw} kW, from {min} kW), so raising could start the boiler: waiting.",
        "hp_changed": "The thermostat was changed outside HomeSaldo: that wins. HomeSaldo leaves it alone today.",
        "climate_changed": "Changed outside HomeSaldo: that wins. It stays as it is, and HomeSaldo leaves it alone today.",
        "unit_changed": "{name} was changed outside HomeSaldo: HomeSaldo leaves that one alone today.",
        "you_off": "Switched off outside HomeSaldo: it does not go on by itself again today.",
        "hands_off": "Changed outside HomeSaldo today, so it is left alone until midnight. Sooner? Tap Automatic.",
        "battery_overflow": "The home battery cannot take more sun ({export} kW goes to the grid), so this may go first.",
        "hp_boosted": " Thermostat {sign}{boost} °C on the sun.",
        "ev_wait": "Waiting {minutes} more min before changing the charger again.",
        "ev_last_known": " (the car is asleep; last known {age} ago)",
    },
    "nl": {
        "warmup": "Net opgestart: eerst twee minuten alleen kijken.",
        "manual_on": "Handmatig op Aan.",
        "mode_back": "De handmatige tijd is voorbij: weer op Automatisch.",
        "someone_else_on": "Niet door HomeSaldo aangezet, dus hij blijft aan tot jij (of je schema) hem uitzet.",
        "manual_off": "Handmatig op Uit.",
        "target_unavailable": "Het apparaat is niet bereikbaar.",
        "signal_unavailable": "Geen zonmeting beschikbaar, dus HomeSaldo wacht.",
        "signal_lost": "Aan, maar geen zonmeting beschikbaar. Uit over {minutes} min als die wegblijft.",
        "signal_lost_off": "Al {minutes} min geen zonmeting: uit, zodat hij niet ongemerkt op het net draait.",
        "no_answer": " Het apparaat reageerde niet op de laatste opdracht.",
        "outside_window_off": "Buiten het tijdvenster {start}–{end}: uit.",
        "outside_window": "Buiten het tijdvenster {start}–{end}.",
        "min_on_wait": "Te weinig zon, maar staat pas {minutes} min aan (minimaal {min} min).",
        "below_off": "{Sun}, al {minutes} min onder {limit} kW: uit.",
        "below_waiting": "{Sun}, onder {limit} kW. Uit over {minutes} min als dat zo blijft.",
        "on_enough_sun": "Aan: {sun}, blijft aan boven {limit} kW.",
        "min_off_wait": "Genoeg zon, maar staat pas {minutes} min uit (minimaal {min} min).",
        "above_on": "{Sun}, boven {limit} kW: aan.",
        "cheap_on": "Stroom kost nu {price} per kWh, onder {below}: dat telt als zon, dus aan.",
        "chk_window": "Tussen {start} en {end} (nu {now})",
        "chk_sun_on": "Meer dan {limit} kW zon (nu {signal} kW)",
        "chk_sun_keep": "Zon blijft boven {limit} kW (nu {signal} kW)",
        "chk_sun_on_after": "Meer dan {limit} kW zon over voor hem (nu {signal} kW; eerst {names}: {used} kW)",
        "chk_sun_keep_after": "Zon over voor hem blijft boven {limit} kW (nu {signal} kW; eerst {names}: {used} kW)",
        "chk_cheap": "Stroom kost {price} per kWh, onder {below}: telt als zon",
        "chk_battery": "Batterij eerst: minstens {limit}% (nu {soc}%)",
        "chk_battery_today": "Batterij eerst: {soc}% van {limit}%, maar de zon van vandaag maakt hem toch vol",
        "chk_hp_running": "De warmtepomp draait zelf (nu {kw} kW, minstens {min} kW)",
        "chk_inside_warm": "Binnen warmer dan {limit} °C (nu {temp} °C)",
        "chk_inside_cold": "Binnen kouder dan {limit} °C (nu {temp} °C)",
        "chk_outside_warm": "Buiten warmer dan {limit} °C (nu {temp} °C)",
        "chk_outside_cold": "Buiten kouder dan {limit} °C (nu {temp} °C)",
        "chk_ev_plugged": "De auto is aangesloten",
        "chk_ev_unplugged": "De auto is niet aangesloten",
        "chk_ev_room": "Nog niet vol: {level} {unit}, laadt op zon tot {limit} {unit}",
        "chk_ready": "Klaar om te starten",
        "chk_not_ready": "Nog niet klaar om te starten",
        "chk_done_today": "Vandaag al gedaan",
        "cheap_keep_on": "Stroom kost {price} per kWh, onder {below}: hij blijft aan.",
        "off_too_little_sun": "Uit: {sun}, gaat aan vanaf {limit} kW.",
        "leave_alone": "Met rust laten: HomeSaldo raakt ze niet aan.",
        "leave_restore": "Met rust laten: terug naar hoe ze stonden.",
        "outside_unavailable": "Geen buitentemperatuur beschikbaar.",
        "outside_too_cold": "Buiten {outside} °C; koelen pas boven {limit} °C.",
        "outside_too_warm": "Buiten {outside} °C; verwarmen pas onder {limit} °C.",
        "inside_cool_enough": "Binnen {inside} °C; koelen pas boven {limit} °C.",
        "rs_running": "Draait. HomeSaldo stopt nooit een programma.",
        "rs_off": "Uit: HomeSaldo start hem niet en stuurt geen meldingen.",
        "rs_pressed": "Op start gedrukt; wacht tot hij draait.",
        "rs_ran_today": "Heeft vandaag gedraaid. Nog een lading: tik op Nu starten.",
        "rs_pressed_today": "Vandaag is al op start gedrukt. Nog een lading: tik op Nu starten.",
        "rs_not_ready": "Wacht tot je hem klaarzet: vullen en Remote Start indrukken op de machine.",
        "rs_not_ready_sent": "Niet klaargezet; er ging een melding dat het nu een goed moment is.",
        "rs_done_today": "Heeft vandaag gedraaid. Zet hem opnieuw klaar (Remote Start) voor nog een lading.",
        "rs_wait_window": "Start op zon vanaf {start}.",
        "rs_wait_window_latest": "Start op zon vanaf {start}, uiterlijk om {latest}.",
        "rs_wait_sun": "Start zodra de zon {limit} kW over heeft (nu {signal} kW).",
        "rs_wait_sun_latest": "Start zodra de zon {limit} kW over heeft (nu {signal} kW), uiterlijk om {latest}.",
        "rs_waiting": "Genoeg zon ({signal} kW): start over {minutes} min als het zo blijft.",
        "rs_start_sun": "Gestart op de zon ({signal} kW over).",
        "rs_start_latest": "Gestart om {time}: de uiterlijke starttijd.",
        "rs_start_now": "Gestart: Nu starten.",
        "rs_failed": "Kon niet op start drukken: {error}",
        "action_failed": "Dat lukte niet: {error}. HomeSaldo probeert het zo opnieuw.",
        "room_unknown": "De units geven geen kamertemperatuur, dus er valt niet te kiezen.",
        "inside_between": "Binnen {inside} °C; verwarmt onder {heat} °C, koelt boven {cool} °C.",
        "chk_inside_auto": "Binnen kouder dan {heat} of warmer dan {cool} °C (nu {temp} °C)",
        "auto_heat": " Verwarmen op {temp} °C.",
        "auto_cool": " Koelen op {temp} °C.",
        "holiday_auto": " Vakantie: verwarmt onder {heat} °C, koelt boven {cool} °C.",
        "holiday_auto_buffer": " Vakantie: verwarmt onder {heat} °C, koelt boven {cool} °C, zonder zonnebuffer.",
        "inside_warm_enough": "Binnen {inside} °C; verwarmen pas onder {limit} °C.",
        "battery_first": "Genoeg zon, maar eerst de batterij: die staat op {soc}% en moet naar {limit}%.",
        "battery_first_today": "Genoeg zon, maar eerst de batterij: die staat op {soc}% en moet naar {limit}%. De rest van de zon van vandaag, ongeveer {left} kWh, is niet genoeg voor allebei (batterij {need} kWh, deze {extra} kWh).",
        "battery_today_ok": "De batterij wordt vandaag toch wel vol, dus deze mag eerst.",
        "paused": "HomeSaldo staat uit: hij raakt niets aan.",
        "holiday_left": "Vakantie: HomeSaldo laat hem met rust.",
        "holiday_put_back": "Vakantie: HomeSaldo zette terug wat hij zelf had aangezet.",
        "off_put_back": "HomeSaldo uit: hij zette terug wat hij zelf had aangezet.",
        "sim_put_back": "Naar simulatie: HomeSaldo zette terug wat hij zelf had aangezet.",
        "holiday_keep": " Vakantie: gaat door.",
        "holiday_cool": " Vakantie: koelen tot {temp} °C.",
        "holiday_cool_buffer": " Vakantie: koelen tot {temp} °C, zonder zonnebuffer.",
        "holiday_heat": " Vakantie: verwarmen tot {temp} °C.",
        "holiday_heat_buffer": " Vakantie: verwarmen tot {temp} °C, zonder zonnebuffer.",
        "buffer_on": " Zonnebuffer: {sign}{degrees} °C, naar {temp} °C.",
        "sim_note": "Simulatie: ",
        "buffer_start": "Zonnebuffer: veel zon ({signal} kW), dus even {temp} °C.",
        "buffer_stop": "Zonnebuffer voorbij: de zon zakte naar {signal} kW, terug naar {temp} °C.",
        "notify_off": "Meldingen uit.",
        "notify_busy": "Draait nu.",
        "notify_done_today": "Heeft vandaag al gedraaid.",
        "notify_sent": "De melding van vandaag is verstuurd.",
        "notify_outside": "Meldingen tussen {start} en {end}.",
        "notify_not_yet": "{Sun}; een melding vanaf {limit} kW.",
        "notify_waiting": "{Sun}; een melding over {minutes} min als dat zo blijft.",
        "notify_good_moment": "Goed moment: {sun}.",
        "night_on": "Ruimte voor de zon: de batterij staat op {soc}% (houdt {keep}% over) en de zon vult hem vandaag weer: aan.",
        "night_running": "Ruimte maken voor de zon: draait op de batterij, {soc}%, houdt {keep}% over.",
        "night_done": "Ruimte gemaakt voor de zon: terug naar de gewone regels.",
        "night_active": "Ruimte maken voor de zon tot zonsopkomst ({sunrise}): batterij {soc}%, houdt {keep}% over.",
        "night_outside": "Ruimte voor de zon: vanaf {start} tot zonsopkomst ({sunrise}).",
        "night_no_soc": "Ruimte voor de zon: lading van de batterij onbekend.",
        "night_no_sun": "Ruimte voor de zon: zonsopkomst onbekend (kijk naar de locatie in Home Assistant).",
        "night_battery_low": "Ruimte voor de zon: batterij op {soc}%, niet boven de {keep}% die blijft.",
        "night_cloudy": "Ruimte voor de zon: verwachting {forecast} kWh, onder {refill} kWh, dus de batterij houdt zijn lading.",
        "sun_now": "zon {signal} kW",
        "sun_left": "nog {signal} kW zon over",
        "sun_none": "geen zon",
        "sun_none_left": "geen zon over",
        "after_higher": " ({names} gaan voor: {used} kW)",
        "after_higher_one": " ({names} gaat voor: {used} kW)",
        "ev_leave": "Met rust laten: HomeSaldo raakt de laadpaal niet aan.",
        "ev_manual_off": "Handmatig op Niet laden.",
        "ev_manual_full": "Handmatig op Vol: laden op vol vermogen, koste wat kost.",
        "ev_manual_solar": "Handmatig op Alleen zon.",
        "ev_unplugged": "Geen auto aangesloten.",
        "ev_level_unavailable": "De lading van de auto is niet bekend.",
        "ev_night_min": "Op {level} {unit}, onder {target} {unit}: vannacht laden uit net of batterij.",
        "ev_night_grey": "Op {level} {unit}. De komende dag komt er waarschijnlijk geen zon voor de auto, dus vannacht tot {target} {unit}.",
        "ev_night_sunny": "Op {level} {unit}. De komende dag wordt zonnig ({forecast} kWh), dus vannacht maar tot {target} {unit}.",
        "ev_solar_max": "Op {level} {unit}: de zongrens van {limit} {unit} is bereikt, dus hij stopt.",
        "ev_night_enough": "Op {level} {unit}: genoeg voor vannacht (minimaal {target} {unit}); de zon doet de rest.",
        "ev_any_min": "Op {level} {unit}, onder {target} {unit}: nu laden uit net of batterij.",
        "ev_any_grey": "Op {level} {unit}. De komende dag komt er waarschijnlijk geen zon voor de auto, dus nu laden tot {target} {unit}.",
        "ev_any_sunny": "Op {level} {unit}. De komende dag wordt zonnig ({forecast} kWh), dus nu laden tot maar {target} {unit}.",
        "ev_any_enough": "Op {level} {unit}: genoeg (minimaal {target} {unit}); de zon doet de rest.",
        "ev_below_min_day": "Op {level} {unit}, onder {min} {unit}: overdag alleen op zon, vanaf {start} uit net of batterij als het nodig is.",
        "ev_solar": "Op {level} {unit}: de laadpaal volgt de zon, tot {limit} {unit}.",
        "ev_cheap": "Stroom kost {price} per kWh, onder {below}: laden op vol vermogen, tot {limit} {unit}.",
        "ev_solar_full": "Op {level} {unit}: de laadpaal volgt de zon tot de auto vol is.",
        "hp_mode": "De thermostaat staat op {mode}, niet op verwarmen of koelen, dus er valt niets op te hogen.",
        "hp_idle": "De warmtepomp draait zelf niet ({kw} kW, vanaf {min} kW), dus ophogen kan de ketel laten aanslaan: even wachten.",
        "hp_changed": "De thermostaat is buiten HomeSaldo om veranderd: dat gaat voor. HomeSaldo laat hem vandaag met rust.",
        "climate_changed": "Buiten HomeSaldo om veranderd: dat gaat voor. Hij blijft zo staan en HomeSaldo laat hem vandaag met rust.",
        "unit_changed": "{name} is buiten HomeSaldo om veranderd: die laat HomeSaldo vandaag met rust.",
        "you_off": "Buiten HomeSaldo om uitgezet: hij gaat vandaag niet meer vanzelf aan.",
        "hands_off": "Vandaag buiten HomeSaldo om veranderd, dus tot middernacht met rust gelaten. Eerder? Tik op Automatisch.",
        "battery_overflow": "De thuisbatterij kan niet meer zon aan ({export} kW gaat naar het net), dus dit mag al.",
        "hp_boosted": " Thermostaat {sign}{boost} °C op de zon.",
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
        "rs_started_sun": "{name} started on the sun ({signal} kW to spare).",
        "rs_started_latest": "{name} started at {time}: the latest start time.",
        "rs_started_now": "{name} started.",
        "live_ready": "{name}: now is a good moment, the sun delivers {signal} kW. Start it yourself, or make it ready with Remote Start and HomeSaldo starts it.",
        "morning": "{name}: today there is probably enough sun between {start} and {end} (forecast {forecast} kWh).",
        "morning_part": "{name} {start}–{end}",
        "morning_many": "Good moments today, on the sun: {parts} (forecast {forecast} kWh).",
        "no_window": "{name}: probably too little sun today (forecast {forecast} kWh), so no advice.",
        "simulated": "Simulation, would send: ",
        "simulated_start": "Simulation, would start: ",
        "sent": "Sent: ",
        "test": "Test: HomeSaldo notifications arrive on this phone.",
    },
    "nl": {
        "live": "{name}: nu is een goed moment, de zon levert {signal} kW.",
        "rs_started_sun": "{name} gestart op de zon ({signal} kW over).",
        "rs_started_latest": "{name} gestart om {time}: de uiterlijke starttijd.",
        "rs_started_now": "{name} gestart.",
        "live_ready": "{name}: nu is een goed moment, de zon levert {signal} kW. Start hem zelf, of zet hem klaar met Remote Start, dan start HomeSaldo hem.",
        "morning": "{name}: vandaag waarschijnlijk genoeg zon tussen {start} en {end} (verwachting {forecast} kWh).",
        "morning_part": "{name} {start}–{end}",
        "morning_many": "Goede momenten vandaag, op de zon: {parts} (verwachting {forecast} kWh).",
        "no_window": "{name}: vandaag waarschijnlijk te weinig zon (verwachting {forecast} kWh), dus geen advies.",
        "simulated": "Simulatie, zou sturen: ",
        "simulated_start": "Simulatie, zou starten: ",
        "sent": "Verstuurd: ",
        "test": "Test: meldingen van HomeSaldo komen aan op deze telefoon.",
    },
}


TIPS: dict[str, dict[str, str]] = {
    "en": {
        "discover_first": "No appliances yet. Press Discover: HomeSaldo looks for what could run on the sun.",
        "power_available": "{name} is not measured, but {sensor} is on the same device. Use it, then HomeSaldo works with the real power and can suggest the numbers.",
        "entity_missing": "{name} uses {entity}, but Home Assistant does not know it (any more). Renamed or removed? Pick it again, until then HomeSaldo cannot read or switch it.",
        "sensor_away": "{sensor} has given no value since {since}. Is the device or its connection still working? Until it is back, HomeSaldo has to do without it.",
        "sensor_stuck": "{sensor} has not changed since {since}. Is the meter or its connection still working? Until it does, HomeSaldo decides on an old number.",
        "settings_name": "Settings",
        "outside_available": "{name} could use the outside temperature of the unit itself ({sensor}), so it only cools when it is warm outside.",
        "ev_level_unknown": "The charge of {name} is unknown: {sensor} says '{state}'. A sleeping car often does this; once it reports a value, HomeSaldo remembers it.",
        "ev_forecast_available": "{name} has no solar forecast yet. With it, the car takes less from the grid before a sunny day.",
        "notify_no_phones": "{name} has no phones to send to. Choose them under Settings > Notifications.",
        "notify_forecast_available": "{name} has no solar forecast yet; the morning advice needs it.",
        "heatpump_no_power": "{name} has no power measurement. With it, HomeSaldo only raises the thermostat while the heat pump itself runs, so a hybrid does not start its boiler.",
        "battery_capacity": "Fill in the capacity of your home battery (Settings > Home battery). Then appliances may go earlier on days the sun fills the battery anyway; on grey days the battery still goes first.",
        "no_battery": "No home battery set up. If you have one, choose its charge and power: then Battery first and Room for the sun work too.",
        "night_forecast_available": "Room for the sun has no solar forecast. Use {sensor}, so the battery is only emptied when the sun fills it again.",
        "night_no_forecast": "Room for the sun has no solar forecast, so it also runs before a grey day.",
        "night_no_appliance": "Room for the sun is on, but no appliance takes part yet. Tick 'Room for the sun' at Change of an appliance, for example the boiler.",
        "action_discover": "Discover",
        "action_patch_appliance": "Use it",
        "action_patch_sources": "Use it",
        "action_edit": "Change",
        "action_settings": "Settings",
    },
    "nl": {
        "discover_first": "Nog geen verbruikers. Druk op Ontdekken: HomeSaldo zoekt wat op de zon kan draaien.",
        "power_available": "{name} wordt niet gemeten, maar {sensor} zit op hetzelfde apparaat. Gebruik die, dan rekent HomeSaldo met het echte vermogen en kan hij de getallen voorstellen.",
        "entity_missing": "{name} gebruikt {entity}, maar Home Assistant kent die niet (meer). Hernoemd of verwijderd? Kies hem opnieuw, tot dan kan HomeSaldo hem niet lezen of schakelen.",
        "sensor_away": "{sensor} geeft sinds {since} geen waarde. Werkt het apparaat of de verbinding nog? Tot dan moet HomeSaldo het zonder doen.",
        "sensor_stuck": "{sensor} is sinds {since} niet veranderd. Werkt de meter of de verbinding nog? Tot dan beslist HomeSaldo op een oud getal.",
        "settings_name": "Instellingen",
        "outside_available": "{name} kan de buitentemperatuur van de unit zelf gebruiken ({sensor}), zodat hij alleen koelt als het buiten warm is.",
        "ev_level_unknown": "De lading van {name} is onbekend: {sensor} zegt '{state}'. Een slapende auto doet dat vaak; zodra er een waarde is, onthoudt HomeSaldo die.",
        "ev_forecast_available": "{name} heeft nog geen zonverwachting. Daarmee haalt de auto voor een zonnige dag minder van het net.",
        "notify_no_phones": "{name} heeft geen telefoons om naar te sturen. Kies ze bij Instellingen > Meldingen.",
        "notify_forecast_available": "{name} heeft nog geen zonverwachting; het ochtendadvies heeft die nodig.",
        "heatpump_no_power": "{name} heeft geen vermogensmeting. Met een meting hoogt HomeSaldo de thermostaat alleen op als de warmtepomp zelf draait, zodat bij een hybride de ketel niet aanslaat.",
        "battery_capacity": "Vul de capaciteit van je thuisbatterij in (Instellingen > Thuisbatterij). Dan mogen verbruikers eerder op dagen dat de zon de batterij toch vol krijgt; op grijze dagen gaat de batterij nog steeds voor.",
        "no_battery": "Geen thuisbatterij ingesteld. Heb je er een, kies dan de lading en het vermogen: dan werken Batterij eerst en Ruimte voor de zon ook.",
        "night_forecast_available": "Ruimte voor de zon heeft geen zonverwachting. Gebruik {sensor}, dan wordt de batterij alleen leeggemaakt als de zon hem weer vult.",
        "night_no_forecast": "Ruimte voor de zon heeft geen zonverwachting, dus het draait ook voor een grijze dag.",
        "night_no_appliance": "Ruimte voor de zon staat aan, maar nog geen verbruiker doet mee. Vink 'Ruimte voor de zon' aan bij Wijzigen van een verbruiker, bijvoorbeeld de boiler.",
        "action_discover": "Ontdekken",
        "action_patch_appliance": "Gebruiken",
        "action_patch_sources": "Gebruiken",
        "action_edit": "Wijzigen",
        "action_settings": "Instellingen",
    },
}


EXPLAIN: dict[str, dict[str, str]] = {
    "en": {
        "morning_window": "Forecast today {forecast} kWh. {name} needs about {need} kW, the rest of your house {base} kW: the sun probably covers that between {start} and {end}.",
        "morning_none": "Forecast today {forecast} kWh. {name} needs about {need} kW, the rest of your house {base} kW: the sun probably does not cover that for long enough today, so no advice.",
        "morning_no_forecast": "No solar forecast found, so no morning advice. Add a forecast sensor at this appliance.",
        "morning_source_energy": "(Hourly forecast of your energy dashboard.)",
        "morning_source_estimate": "(Estimate: the day total spread over the day like the sun goes.)",
        "night_window": "{when}: sunrise {sunrise}, so room is made for the sun from {start} to {sunrise}.",
        "night_battery": "Battery now {soc}%; at {keep}% HomeSaldo stops switching on, the rest is for the house until the sun takes over.",
        "night_forecast_ok": "Forecast {day} {forecast} kWh, at least {refill} kWh: the sun fills the battery again.",
        "night_forecast_low": "Forecast {day} {forecast} kWh, less than {refill} kWh: the battery keeps its charge, so nothing switches on early.",
        "night_forecast_none": "No solar forecast: room is also made before a grey day.",
        "night_how": "How: HomeSaldo only switches on {names}. Your home battery (zero export) then delivers that power by itself; HomeSaldo never drives the battery.",
        "night_nobody": "No appliance takes part yet: tick Room for the sun at Change of, for example, the boiler.",
        "today": "This morning",
        "tomorrow": "Tomorrow morning",
        "day_today": "today",
        "day_tomorrow": "tomorrow",
    },
    "nl": {
        "morning_window": "Verwachting vandaag {forecast} kWh. {name} heeft ongeveer {need} kW nodig, de rest van je huis {base} kW: de zon dekt dat waarschijnlijk tussen {start} en {end}.",
        "morning_none": "Verwachting vandaag {forecast} kWh. {name} heeft ongeveer {need} kW nodig, de rest van je huis {base} kW: de zon dekt dat vandaag waarschijnlijk niet lang genoeg, dus geen advies.",
        "morning_no_forecast": "Geen zonverwachting gevonden, dus geen ochtendadvies. Voeg bij deze verbruiker een verwachting toe.",
        "morning_source_energy": "(Verwachting per uur van je energiedashboard.)",
        "morning_source_estimate": "(Schatting: het dagtotaal verdeeld over de dag, zoals de zon loopt.)",
        "night_window": "{when}: zonsopkomst {sunrise}, dus van {start} tot {sunrise} wordt er ruimte gemaakt voor de zon.",
        "night_battery": "Batterij nu {soc}%; bij {keep}% stopt HomeSaldo met aanzetten, de rest is voor het huis tot de zon het overneemt.",
        "night_forecast_ok": "Verwachting {day} {forecast} kWh, minstens {refill} kWh: de zon vult de batterij weer.",
        "night_forecast_low": "Verwachting {day} {forecast} kWh, minder dan {refill} kWh: de batterij houdt zijn lading, dus er gaat niets alvast aan.",
        "night_forecast_none": "Geen zonverwachting: er wordt ook ruimte gemaakt voor een grijze dag.",
        "night_how": "Zo werkt het: HomeSaldo zet alleen {names} aan. Je thuisbatterij (nul op de meter) levert die stroom dan vanzelf; HomeSaldo stuurt de batterij nooit aan.",
        "night_nobody": "Nog geen verbruiker doet mee: vink Ruimte voor de zon aan bij Wijzigen van bijvoorbeeld de boiler.",
        "today": "Vanochtend",
        "tomorrow": "Morgenochtend",
        "day_today": "vandaag",
        "day_tomorrow": "morgen",
    },
}


def _fill(table: dict[str, dict[str, str]], key: str, lang: str, values: dict[str, Any]) -> Text:
    def render(each: str) -> str:
        template = table.get(each, table["en"]).get(key, key)
        return template.format(**{name: _format_value(value, each) for name, value in values.items()})

    return text_for(lang, render)


def explain_text(lang: str, key: str, **values: Any) -> str:
    return _fill(EXPLAIN, key, lang, values)


def tip_text(lang: str, key: str, **values: Any) -> str:
    return _fill(TIPS, key, lang, values)


def notify_text(lang: str, key: str, **values: Any) -> str:
    """A notification for the phone, in the user's language."""
    if key not in NOTIFY["en"]:
        raise KeyError(key)
    return _fill(NOTIFY, key, lang, values)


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

    def render(each: str) -> str:
        names = EV_ACTIONS.get(each, EV_ACTIONS["en"])
        return EV_SIMULATION.get(each, EV_SIMULATION["en"]).format(action=names.get(action, action))

    return text_for(lang, render)


def language(hass_language: str | None) -> str:
    """Return 'nl' for Dutch, otherwise 'en'."""
    return "nl" if (hass_language or "").lower().startswith("nl") else "en"


def _format_value(value: Any, lang: str) -> str:
    if isinstance(value, Text):
        return value.in_lang(lang)
    if isinstance(value, Money):
        return value.written(lang)
    if isinstance(value, float):
        text = f"{value:.1f}"
        return text.replace(".", ",") if lang == "nl" else text
    if isinstance(value, time):
        return value.strftime("%H:%M")
    return str(value)


def reason_text(lang: str, key: str, args: dict[str, Any] | None = None) -> str:
    """Build the reason sentence for a decision."""

    def render(each: str) -> str:
        template = REASONS.get(each, REASONS["en"]).get(key, key)
        values = {name: _format_value(value, each) for name, value in (args or {}).items()}
        if "signal" in values:
            # The sun as a phrase: "sun at 3.3 kW", or what the ones that go first leave: "3.3 kW of sun left".
            words = REASONS.get(each, REASONS["en"])
            # Looking at the grid, below zero means the house takes power: no sun left either.
            left = values.get("left") == "True" or values["signal"].startswith("-")
            dark = values["signal"].startswith("-") or not values["signal"].strip("0.,")
            sun = words["sun_none_left" if left else "sun_none"] if dark else words["sun_left" if left else "sun_now"]
            values["sun"] = sun.format(signal=values["signal"])
            values["Sun"] = values["sun"][0].upper() + values["sun"][1:]
        try:
            return template.format(**values)
        except (KeyError, IndexError):
            return template

    return text_for(lang, render)


def simulation_prefix(lang: str, target_on: bool) -> str:
    """Prefix for a decision that was only simulated."""
    return text_for(lang, lambda each: SIMULATION_PREFIX.get(each, SIMULATION_PREFIX["en"])[target_on])
