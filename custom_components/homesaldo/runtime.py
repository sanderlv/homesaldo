"""The HomeSaldo loop: read sources, decide per component, act or simulate."""

from __future__ import annotations

import asyncio
from collections import deque
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, time, timedelta
from functools import partial
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.exceptions import HomeAssistantError
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_call_later,
    async_track_state_change_event,
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.helpers.storage import Store
from homeassistant.helpers.sun import get_astral_event_date, is_up
from homeassistant.util import dt as dt_util

from .const import (
    CONF_BATTERY_CHARGE_POSITIVE,
    CONF_BUSY_SENSOR,
    CONF_MORNING,
    CONF_MORNING_TIME,
    CONF_NOTIFY_SERVICES,
    CONF_RUN_HOURS,
    DEFAULT_MORNING_TIME,
    RULE_STEADY,
    TYPE_NOTIFY_LOAD,
    CONF_BATTERY_FIRST_SOC,
    CONF_BATTERY_CAPACITY,
    CONF_BATTERY_MAX_KW,
    CONF_BATTERY_FULL_MARGIN,
    CONF_BATTERY_FULL_TODAY,
    CONF_PAUSE_ENTITY,
    CONF_PRICE_BUY,
    CONF_PRICE_SELL,
    CONF_PRICE_SELL_SENSOR,
    CONF_PRICE_SENSOR,
    CONF_CHEAP_BELOW,
    CONF_HOLIDAY_KEEP,
    CONF_HOLIDAY_TEMP,
    CLIMATE_AUTO_RULES,
    CLIMATE_FIXED_RULES,
    CONF_HOLIDAY_HEAT_TEMP,
    DEFAULT_HOLIDAY_COOL,
    DEFAULT_HOLIDAY_HEAT,
    CONF_NOTIFY_DEFAULT,
    CONF_CONTROL_SIGNAL,
    CONF_NIGHT_ENABLED,
    CONF_NIGHT_FORECAST,
    CONF_NIGHT_KEEP_SOC,
    CONF_NIGHT_MINUTES,
    CONF_NIGHT_REFILL_KWH,
    CONF_USE_NIGHT,
    CONF_BUFFER_DEGREES,
    RULE_BUFFER_ABOVE,
    TYPE_RANK,
    CONF_CHARGE_SWITCH,
    CONF_FORECAST_TODAY,
    CONF_FORECAST_TOMORROW,
    CONF_FULL_OPTION,
    CONF_LEVEL_MAX,
    CONF_SOLAR_MIN_KW,
    CONF_LEVEL_SENSOR,
    CONF_LEVEL_UNIT,
    CONF_MODE_SELECT,
    CONF_PLUG_SENSOR,
    CONF_SOLAR_OPTION,
    DEFAULT_FULL_OPTION,
    DEFAULT_NIGHT_END,
    DEFAULT_NIGHT_START,
    DEFAULT_SOLAR_OPTION,
    EV_FULL,
    EV_SOLAR,
    EV_STOP,
    LEVEL_RULES,
    REVERT_UNPLUG,
    RULE_MIN_LEVEL,
    RULE_SOLAR_MAX,
    RULE_SUNNY_KWH,
    RULE_SUNNY_LEVEL,
    RULE_GREY_LEVEL,
    TYPE_EV_LOAD,
    CONF_BATTERY_POWER,
    CONF_BATTERY_SOC,
    CONF_COMPONENT_TYPE,
    CONF_GRID_IMPORT_POSITIVE,
    CONF_GRID_SENSOR,
    CONF_HVAC_MODE,
    CONF_INITIAL_RULES,
    CONF_LANGUAGE,
    CONF_MIN_OFF_MINUTES,
    CONF_MIN_ON_MINUTES,
    CONF_NOMINAL_POWER_KW,
    CONF_OUTSIDE_SENSOR,
    CONF_POWER_SENSORS,
    CONF_REVERT,
    CONF_SOLAR_SENSORS,
    CONF_TARGET_ENTITIES,
    CONF_TARGET_ENTITY,
    CONF_WINDOW_END,
    CONF_WINDOW_START,
    DEFAULT_MIN_OFF_MINUTES,
    DEFAULT_MIN_ON_MINUTES,
    DEFAULT_NOMINAL_POWER_KW,
    CLIMATE_HEAT_RULES,
    DEFAULT_RULES,
    DEFAULT_WINDOW_END,
    DEFAULT_WINDOW_START,
    DOMAIN,
    EVALUATE_INTERVAL,
    HISTORY_LENGTH,
    HVAC_AUTO,
    HVAC_COOL,
    HVAC_HEAT,
    LANGUAGE_AUTO,
    MODE_AUTO,
    MODE_LEAVE,
    MODE_ON,
    MODE_OFF,
    CONF_START_ENTITY,
    CONF_READY_SENSOR,
    CONF_LATEST_START,
    MODES_BY_TYPE,
    NAME,
    PROFILE_DAYS,
    PROFILE_FIRST_RUN,
    REVERT_MIDNIGHT,
    RULE_OFF_BELOW,
    RULE_OFF_DELAY,
    RULE_ON_ABOVE,
    RULE_INSIDE_LIMIT,
    RULE_OUTSIDE_LIMIT,
    RULE_SETPOINT,
    RULE_COOL_LIMIT,
    RULE_COOL_SETPOINT,
    RULE_HEAT_LIMIT,
    RULE_HEAT_SETPOINT,
    RUNNING_KW,
    SIGNAL_SOLAR_POWER,
    SUBENTRY_COMPONENT,
    TYPE_CLIMATE_LOAD,
    TYPE_HEATPUMP_LOAD,
    RULE_BOOST,
    RULE_HP_MIN,
    TYPE_SWITCH_LOAD,
    DEVICE_TIMEOUT,
    ENERGY_SAVE_EVERY,
    MISSING_CHECK_AFTER,
    MISSING_CHECK_EVERY,
    SOLAR_GAP_HOLD,
    WAITING_FOR_SUN,
    WARMUP,
    entry_sources,
)
from .engine import (
    ANSWER_SOON,
    NotifyMemory,
    busy_from,
    climate_auto_not_needed,
    climate_not_needed,
    kw_factor,
    price_per_kwh,
    reading,
    decide_notify,
    decide_remote_start,
    rest_of_house,
    weighted_quantile,
    DayLedger,
    night_remainder,
    Decision,
    split_flows,
    EvDecision,
    EvRules,
    decide_ev,
    plugged_in,
    PowerProfile,
    Series,
    SwitchLoadMemory,
    SwitchLoadRules,
    base_load_kw,
    combine_series,
    control_signal_kw,
    decide_climate_load,
    decide_switch_load,
    heatpump_boost,
    in_window,
    learn_profile,
    suggest_thresholds,
    unit_answer,
)
from .forecast import Hours, async_hourly_forecast, day_forecast_sensors, longest, sine_hours, windows_above
from .texts import (
    Money,
    ev_simulation_prefix,
    explain_text,
    join_text,
    language,
    notify_text,
    reason_text,
    simulation_prefix,
    text_for,
    tip_text,
)

_LOGGER = logging.getLogger(__name__)


def update_signal(entry_id: str) -> str:
    """Dispatcher signal that tells entities to refresh."""
    return f"{DOMAIN}_{entry_id}_update"


class NoAnswer(HomeAssistantError):
    """The device did not answer in time; it may still do what it was asked."""


def shared_store(hass: HomeAssistant, key: str) -> Store[dict[str, Any]]:
    """One Store per file for the whole run of Home Assistant, also across reloads,
    so a delayed save from before a reload can never overwrite newer data."""
    stores: dict[str, Store[dict[str, Any]]] = hass.data.setdefault(f"{DOMAIN}_stores", {})
    if key not in stores:
        stores[key] = Store(hass, 1, f"{DOMAIN}.{key}")
    return stores[key]


def _age_text(lang: str, age: timedelta) -> str:
    minutes = int(age.total_seconds() // 60)
    if minutes < 90:
        return f"{minutes} min"
    hours = round(minutes / 60)
    return text_for(lang, lambda each: f"{hours} {'uur' if each == 'nl' else 'hours'}")


def _trial_from_history(component: ComponentRuntime) -> tuple[str | None, int]:
    """The start of the current run of simulated decisions in the logbook, and how many there are."""
    rows = []
    for row in component.history:  # newest first
        if not row.get("simulated"):
            break
        rows.append(row)
    if not rows or not isinstance(rows[-1].get("time"), str):
        return None, 0
    return str(rows[-1]["time"])[:10], len(rows)


def _clip_windows(windows: list[tuple[datetime, datetime]], start: time, end: time) -> list[tuple[datetime, datetime]]:
    """Keep only the parts of sunny windows that fall inside an appliance's own time window."""
    spans: list[tuple[time, time | None]] = [(start, end)] if start < end else [(time(0), end), (start, None)]
    if start == end:
        spans = [(time(0), None)]
    clipped: list[tuple[datetime, datetime]] = []
    for a, b in windows:
        midnight = datetime.combine(a.date(), time(0), a.tzinfo)
        for s, e in spans:
            lo = max(a, datetime.combine(a.date(), s, a.tzinfo))
            hi = min(b, datetime.combine(a.date(), e, a.tzinfo) if e else midnight + timedelta(days=1))
            if hi > lo:
                clipped.append((lo, hi))
    return clipped


def _parse_time(value: str | None, default: str) -> time:
    parsed = dt_util.parse_time(value or default)
    return parsed or dt_util.parse_time(default)  # type: ignore[return-value]


@dataclass
class ComponentRuntime:
    """Runtime state of one component (one sub-entry)."""

    subentry_id: str
    name: str
    config: dict[str, Any]
    mode: str = MODE_AUTO
    # A manual mode with an end time goes back to automatic by itself at that time.
    mode_until: datetime | None = None
    simulation: bool = True
    rules: dict[str, float] = field(default_factory=dict)
    memory: SwitchLoadMemory = field(default_factory=SwitchLoadMemory)
    reason: str = ""
    # The part of the reason that says who goes first. The panel leaves it out where its checklist says it already.
    note: str = ""
    last_decision: Decision | None = None
    simulated_on: bool | None = None
    # Climate only: HomeSaldo has the units running, and how they were before.
    active: bool = False
    snapshot: dict[str, dict[str, Any]] = field(default_factory=dict)
    # The temperature HomeSaldo set the units to (normal or holiday).
    setpoint_now: float | None = None
    # The one before, for units that take a while to follow.
    setpoint_before: float | None = None
    # Units seen as HomeSaldo asked: from then on, a difference is someone else's doing.
    units_seen: set[str] = field(default_factory=set)
    # Units (one of several) someone else changed today: HomeSaldo leaves those alone for the rest of the day.
    units_left: set[str] = field(default_factory=set)
    # Switch only: HomeSaldo itself switched it on (so on holiday it can switch it off again) ...
    switched_on: bool = False
    # ... and it was seen on since, so an "off" after that is someone else's doing.
    seen_on: bool = False
    # HomeSaldo asked it to go off, but its state still says on.
    off_pending: bool = False
    # It came back from "unavailable" as off: the power was cut or it restarted, nobody touched it.
    came_back_off: bool = False
    # It did not do what was asked last time; HomeSaldo tries again.
    no_answer: bool = False
    # Someone else switched it off or changed it while HomeSaldo had it on: hands off for the rest of that day.
    hands_off_day: str | None = None
    # When HomeSaldo last asked the device for something: devices take a moment to show it.
    asked_at: datetime | None = None
    # A device that keeps failing is logged once, not every round.
    failing: bool = False
    # On holiday and keeping going: the name of what started the holiday.
    holiday: str | None = None
    history: deque[dict[str, Any]] = field(default_factory=lambda: deque(maxlen=HISTORY_LENGTH))
    # The rules as a checklist with the values of now, for the panel: what is met and what is missing.
    checks: list[dict[str, Any]] = field(default_factory=list)
    # Simulation as a trial: since when, and how many decisions it made in it.
    sim_since: str | None = None
    sim_decisions: int = 0
    # What it uses now (measured, or the fixed power when it really runs) and
    # what it usually uses, learned from the recorder history.
    power_kw: float | None = None
    power_measured: bool = False
    profile: PowerProfile | None = None
    # EV charger only.
    ev_level: float | None = None
    ev_plugged: bool | None = None
    # The last time the plug sensor said anything: a gap in between does not hide that the car left.
    ev_plugged_known: bool | None = None
    # A new car session: check once that the charger still stands as HomeSaldo set it.
    ev_sync: bool = False
    ev_forecast: float | None = None
    # The coming day probably has (True) or has no (False) sun for the car; None without a forecast.
    ev_car_sun: bool | None = None
    # The coming day hour by hour, for the panel: sun, what the home battery takes first, and the verdict.
    ev_sun_day: dict[str, Any] | None = None
    ev_action: str | None = None
    ev_applied: str | None = None
    ev_applied_at: datetime | None = None
    # A sleeping car reports 'unknown'; then HomeSaldo uses the last level it knew.
    ev_known_level: float | None = None
    ev_known_at: datetime | None = None
    ev_level_age: timedelta | None = None
    # Priority: what appliances higher in the order already use this round.
    priority: int = 0
    night_on: bool = False
    # Solar buffer (climate): a degree further while there is a lot of sun.
    buffer_on: bool = False
    # A note to add to the reason, for example why Battery first stepped aside.
    extra_reason: str = ""
    buffer_since: datetime | None = None
    # Notification only.
    notify_memory: NotifyMemory = field(default_factory=NotifyMemory)
    notify_busy: bool | None = None
    notify_window: str | None = None
    # Remote start: whether the appliance may be started now (Remote Start on), when it says.
    remote_ready: bool | None = None
    claimed_before_kw: float = 0.0
    claimed_by: list[str] = field(default_factory=list)
    # What it takes from the sun itself, for the ones after it (the panel draws it).
    claim_kw: float = 0.0
    # Air conditioners: heating or cooling now. Fixed by the setting, or with Automatic by the room.
    auto_direction: str = HVAC_COOL

    @property
    def direction(self) -> str:
        if self.auto:
            return self.auto_direction
        return HVAC_HEAT if self.config.get(CONF_HVAC_MODE) == HVAC_HEAT else HVAC_COOL

    @property
    def auto(self) -> bool:
        return self.ctype == TYPE_CLIMATE_LOAD and self.config.get(CONF_HVAC_MODE) == HVAC_AUTO

    def __post_init__(self) -> None:
        defaults = dict(DEFAULT_RULES.get(self.ctype, DEFAULT_RULES[TYPE_SWITCH_LOAD]))
        if self.ctype == TYPE_CLIMATE_LOAD and self.config.get(CONF_HVAC_MODE) == HVAC_HEAT:
            defaults.update(CLIMATE_HEAT_RULES)
        if self.auto:
            defaults = {key: value for key, value in defaults.items() if key not in CLIMATE_FIXED_RULES}
            defaults.update(CLIMATE_AUTO_RULES)
        if self.ctype == TYPE_EV_LOAD:
            for key in LEVEL_RULES:
                defaults[key] = round(defaults[key] * self.level_max)
        # Thresholds suggested when the appliance was added, for example by Discover.
        initial = {
            key: float(value)
            for key, value in (self.config.get(CONF_INITIAL_RULES) or {}).items()
            if key in defaults and isinstance(value, (int, float))
        }
        self.rules = {**defaults, **initial, **self.rules}

    @property
    def level_max(self) -> float:
        return float(self.config.get(CONF_LEVEL_MAX) or 100)

    @property
    def level_unit(self) -> str:
        return self.config.get(CONF_LEVEL_UNIT) or "%"

    def ev_rules(self) -> EvRules:
        return EvRules(
            min_level=float(self.rules[RULE_MIN_LEVEL]),
            sunny_night_level=float(self.rules[RULE_SUNNY_LEVEL]),
            solar_max=float(self.rules[RULE_SOLAR_MAX]),
            sunny_kwh=float(self.rules[RULE_SUNNY_KWH]),
            grey_night_level=float(self.rules[RULE_GREY_LEVEL]) if RULE_GREY_LEVEL in self.rules else None,
            night_start=_parse_time(self.config.get(CONF_WINDOW_START), DEFAULT_NIGHT_START),
            night_end=_parse_time(self.config.get(CONF_WINDOW_END), DEFAULT_NIGHT_END),
            level_max=self.level_max,
        )

    @property
    def ctype(self) -> str:
        return str(self.config.get(CONF_COMPONENT_TYPE, TYPE_SWITCH_LOAD))

    @property
    def modes(self) -> list[str]:
        if self.remote:
            # Automatic on the sun, Start now, or Off (no start, no messages).
            return [MODE_AUTO, MODE_ON, MODE_OFF]
        return MODES_BY_TYPE.get(self.ctype, MODES_BY_TYPE[TYPE_SWITCH_LOAD])

    @property
    def remote(self) -> bool:
        """A notification appliance with a start button: HomeSaldo starts it itself."""
        return self.ctype == TYPE_NOTIFY_LOAD and bool(self.config.get(CONF_START_ENTITY))

    @property
    def target_entity(self) -> str:
        return str(self.config.get(CONF_TARGET_ENTITY) or "")

    @property
    def target_entities(self) -> list[str]:
        return list(self.config.get(CONF_TARGET_ENTITIES, []))

    @property
    def units(self) -> list[str]:
        """The thermostats or air conditioners HomeSaldo may use now, without the ones someone else took over today."""
        return [entity_id for entity_id in self.target_entities if entity_id not in self.units_left]

    def asked_ago(self, now: datetime) -> timedelta | None:
        return now - self.asked_at if self.asked_at is not None else None

    def waiting_for_switch(self, now: datetime) -> bool | None:
        """What HomeSaldo just asked of a switch that has not shown it yet; None when nothing is on its way."""
        if self.asked_at is None or now - self.asked_at >= ANSWER_SOON:
            return None
        if self.off_pending:
            return False
        return True if self.switched_on and not self.seen_on else None

    @property
    def power_sensors(self) -> list[str]:
        return [entity_id for entity_id in self.config.get(CONF_POWER_SENSORS, []) or [] if entity_id]

    @property
    def nominal_kw(self) -> float:
        return float(self.config.get(CONF_NOMINAL_POWER_KW, DEFAULT_NOMINAL_POWER_KW))

    @property
    def expected_kw(self) -> float:
        """What it usually uses when it runs: learned, or the fixed power."""
        return self.profile.typical_kw if self.profile is not None else self.nominal_kw

    def switch_rules(self) -> SwitchLoadRules:
        return SwitchLoadRules(
            on_above_kw=float(self.rules[RULE_ON_ABOVE]),
            off_below_kw=float(self.rules[RULE_OFF_BELOW]),
            off_delay=timedelta(minutes=float(self.rules[RULE_OFF_DELAY])),
            window_start=_parse_time(self.config.get(CONF_WINDOW_START), DEFAULT_WINDOW_START),
            window_end=_parse_time(self.config.get(CONF_WINDOW_END), DEFAULT_WINDOW_END),
            min_on=timedelta(minutes=float(self.config.get(CONF_MIN_ON_MINUTES, DEFAULT_MIN_ON_MINUTES))),
            min_off=timedelta(minutes=float(self.config.get(CONF_MIN_OFF_MINUTES, DEFAULT_MIN_OFF_MINUTES))),
        )


class HomeSaldoRuntime:
    """Everything HomeSaldo keeps while the config entry is loaded."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        chosen = entry_sources(entry).get(CONF_LANGUAGE, LANGUAGE_AUTO)
        self.lang = language(chosen if chosen != LANGUAGE_AUTO else hass.config.language)
        # A chosen language holds for everyone; on Automatic each panel viewer gets their own.
        self.fixed_lang: str | None = None if chosen == LANGUAGE_AUTO else self.lang
        self.started = dt_util.utcnow()
        # One round at a time: the timer and a tap in the panel must not work on the same appliance together.
        self._lock = asyncio.Lock()
        self.closed = False
        self._energy_saved_at: datetime | None = None
        self.solar_kw: float | None = None
        self.grid_kw: float | None = None
        self.signal_kw: float | None = None
        self.battery_kw: float | None = None
        self.battery_soc: float | None = None
        self.house_kw: float | None = None
        # False while a solar or grid sensor is away: then the day's kWh would be counted wrong.
        self.sources_complete = True
        self.base_kw: float | None = None
        # The most the home battery was seen charging with (kW), learned with the profiles.
        self.battery_max_learned: float | None = None
        self.learned_at: datetime | None = None
        self._solar_gap_since: datetime | None = None
        self._missing_checked_at: datetime | None = None
        self._sources_lost = False
        self.price_buy: float | None = None
        self.price_sell: float | None = None
        self.cheap = False
        self.components: dict[str, ComponentRuntime] = {}
        self.order: list[str] = []
        # Appliances the user hid from the dashboard (the eye in the order list).
        self.hidden: set[str] = set()
        self._order_store: Store[dict[str, Any]] = shared_store(hass, "order")
        # kWh per day, kept for two weeks.
        self.today = DayLedger(dt_util.now().date().isoformat())
        self.days: list[DayLedger] = []
        self._energy_store: Store[dict[str, Any]] = shared_store(hass, "energy")
        # Heat pump thermostats HomeSaldo raised, kept on disk so a restart can put them back.
        self._boost_store: Store[dict[str, Any]] = shared_store(hass, "boost")
        self._undo_boosts: dict[str, dict[str, float]] = {}
        # What HomeSaldo has running: air conditioners it started (and how they were before), a switch it
        # turned on, and the messages sent today. On disk, so a restart or a reload does not forget it.
        self._running_store: Store[dict[str, Any]] = shared_store(hass, "running")
        # The HomeSaldo device in the device registry, which each appliance's device links to.
        self.hub_device_id: str | None = None
        self._running_saved: dict[str, Any] | None = None
        # Morning advice of this round, per set of phones: sent together as one message.
        self._morning_outbox: dict[tuple[str, ...], list[tuple[str, str, float]]] = {}
        self._last_account: datetime | None = None
        self.night: tuple[bool, str, dict[str, Any]] = (False, "night_off", {})
        # Days on which the night remainder really ran, for the timeline.
        self.night_days: set[Any] = set()
        # Today: the hourly solar forecast, and a sample every 5 minutes for the timeline.
        self.forecast_hours: Hours = []
        self.forecast_source: str | None = None
        # Tomorrow, for the Today/Tomorrow switch on Now & next.
        self.forecast_tomorrow: Hours = []
        self.forecast_tomorrow_source: str | None = None
        self._forecast_at: datetime | None = None
        self.samples: list[dict[str, Any]] = []
        # Off: HomeSaldo touches nothing (the On/Off switch).
        self.active = True
        # Holiday: by HomeSaldo's own switch, or by an entity such as your own holiday mode.
        self.holiday_on = False
        for subentry in entry.subentries.values():
            self._add_component(subentry)

    def _add_component(self, subentry: ConfigSubentry) -> None:
        if subentry.subentry_type != SUBENTRY_COMPONENT:
            return
        self.components[subentry.subentry_id] = ComponentRuntime(
            subentry_id=subentry.subentry_id,
            name=subentry.title,
            config=dict(subentry.data),
        )

    @property
    def sources(self) -> dict[str, Any]:
        """Source settings; options win over the original data."""
        return entry_sources(self.entry)

    def ordered(self) -> list[ComponentRuntime]:
        """Appliances in the order in which they get the sun."""
        position = {subentry_id: index for index, subentry_id in enumerate(self.order)}
        result = sorted(
            self.components.values(),
            key=lambda c: (position.get(c.subentry_id, 1000 + TYPE_RANK.get(c.ctype, 9)), c.name.lower()),
        )
        for index, component in enumerate(result):
            component.priority = index + 1
        return result

    async def async_set_order(self, ids: list[str]) -> None:
        """Save a new order and decide again with it."""
        self.order = [subentry_id for subentry_id in ids if subentry_id in self.components]
        await self._save_order()
        await self.async_evaluate()

    async def async_set_hidden(self, subentry_id: str, hidden: bool) -> None:
        """Show or hide an appliance on the dashboard. It keeps working either way."""
        if hidden:
            self.hidden.add(subentry_id)
        else:
            self.hidden.discard(subentry_id)
        await self._save_order()

    async def _save_order(self) -> None:
        await self._order_store.async_save({"order": self.order, "hidden": sorted(self.hidden)})

    async def async_start(self) -> None:
        """Start the evaluation loop and the midnight reset."""
        stored = await self._order_store.async_load() or {}
        self.order = list(stored.get("order", []))
        self.hidden = set(stored.get("hidden", []))
        boosts = await self._boost_store.async_load() or {}
        self._undo_boosts = dict(boosts.get("boosts") or {})
        running = await self._running_store.async_load() or {}
        self._restore_running(dict(running.get("appliances") or {}))
        # Home Assistant was off at midnight: do now what midnight would have done.
        saved_day = running.get("day")
        if saved_day and saved_day != dt_util.now().date().isoformat():
            self._revert_midnight_modes()
        # What was learned last night is still good: no "still learning" and no heavy history read after a restart.
        learned = running.get("learned") or {}
        learned_at = dt_util.parse_datetime(learned.get("at") or "")
        if learned_at is not None and dt_util.utcnow() - learned_at < timedelta(hours=26):
            self.learned_at = learned_at
            self.base_kw = learned.get("base_kw")
            self.battery_max_learned = learned.get("battery_max")
        # The two-minute warm-up is for sensors that are still starting. After a settings change
        # (a reload while Home Assistant keeps running) they are live, so HomeSaldo goes on at once.
        started_before = self.hass.data.setdefault(f"{DOMAIN}_started", set())
        if self.entry.entry_id in started_before:
            self.started = dt_util.utcnow() - WARMUP
        started_before.add(self.entry.entry_id)
        energy = await self._energy_store.async_load() or {}
        self.days = [DayLedger.from_store(day) for day in energy.get("days", [])][:14]
        samples = energy.get("samples") or {}
        if samples.get("day") == self.today.day:
            self.samples = list(samples.get("rows", []))
        if energy.get("today"):
            stored_today = DayLedger.from_store(energy["today"])
            if stored_today.day == self.today.day:
                self.today = stored_today
            else:
                self.days.insert(0, stored_today)
        self.entry.async_on_unload(
            async_track_time_interval(self.hass, self._async_tick, EVALUATE_INTERVAL)
        )
        self.entry.async_on_unload(
            async_track_time_change(self.hass, self._async_midnight, hour=0, minute=0, second=0)
        )
        # A sleeping car: start from the last level the recorder knows.
        self.entry.async_create_background_task(self.hass, self._async_restore_levels(), "homesaldo_levels")
        # Learn what the appliances use: shortly after starting (unless still known), then every night.
        if self.learned_at is None:
            self.entry.async_on_unload(
                async_call_later(self.hass, PROFILE_FIRST_RUN, self._async_learn_job)
            )
        self.entry.async_on_unload(
            async_track_time_change(self.hass, self._async_learn_job, hour=3, minute=17, second=0)
        )
        if switches := [c.target_entity for c in self.components.values() if c.ctype == TYPE_SWITCH_LOAD and c.target_entity]:
            self.entry.async_on_unload(async_track_state_change_event(self.hass, switches, self._switch_changed))
        await self.async_evaluate()

    @callback
    def _switch_changed(self, event: Event[EventStateChangedData]) -> None:
        """Follow the switches between the rounds: a quick off and on, or a device that restarts, is not missed."""
        old, new = event.data["old_state"], event.data["new_state"]
        if new is None or new.state not in (STATE_ON, STATE_OFF):
            return
        for component in self.components.values():
            if component.ctype != TYPE_SWITCH_LOAD or component.target_entity != event.data["entity_id"]:
                continue
            if new.state == STATE_ON:
                component.came_back_off = False
                if component.switched_on and not component.off_pending:
                    component.seen_on = True
            elif component.off_pending:
                component.switched_on = component.seen_on = component.off_pending = component.no_answer = False
            elif old is None or old.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                component.came_back_off = True

    async def _async_tick(self, _now: datetime) -> None:
        if self._lock.locked():
            return  # the round before this one still waits for a slow device
        await self.async_evaluate()
        now = dt_util.utcnow()
        # Every 10 minutes (not right after a start, while other integrations still load): entities that are gone.
        if now - self.started >= MISSING_CHECK_AFTER and (
            self._missing_checked_at is None or now - self._missing_checked_at >= MISSING_CHECK_EVERY
        ):
            self._missing_checked_at = now
            self.async_check_missing()

    @callback
    def async_check_missing(self) -> None:
        """A Repairs issue for each appliance (or the settings) that uses an entity that no longer exists."""
        from .tips import missing_entities

        owners = [(c.subentry_id, c.name, c.config) for c in self.components.values()]
        owners.append(("sources", tip_text(self.lang, "settings_name"), self.sources))
        wanted: set[str] = set()
        for owner_id, name, settings in owners:
            issue_id = f"missing_{owner_id}"
            if gone := missing_entities(self.hass, settings):
                wanted.add(issue_id)
                ir.async_create_issue(
                    self.hass, DOMAIN, issue_id, is_fixable=False, severity=ir.IssueSeverity.WARNING,
                    translation_key="entity_missing", translation_placeholders={"name": name, "entity": ", ".join(gone[:3])},
                )
        for domain, issue_id in list(ir.async_get(self.hass).issues):
            if domain == DOMAIN and issue_id.startswith("missing_") and issue_id not in wanted:
                ir.async_delete_issue(self.hass, DOMAIN, issue_id)

    async def _async_midnight(self, _now: datetime) -> None:
        """Manual modes that revert at midnight go back to automatic (unless they have their own end time)."""
        if self._revert_midnight_modes():
            await self.async_evaluate()

    def _revert_midnight_modes(self) -> bool:
        changed = False
        for component in self.components.values():
            if (
                component.mode != MODE_AUTO
                and component.mode_until is None
                and self.revert_rule(component) == REVERT_MIDNIGHT
            ):
                component.mode = MODE_AUTO
                changed = True
        return changed

    @callback
    def notify(self) -> None:
        """Tell the entities to refresh their state."""
        async_dispatcher_send(self.hass, update_signal(self.entry.entry_id))

    def _failed(self, component: ComponentRuntime, what: str, err: Exception) -> None:
        """A device did not do what was asked: say so on the card, and log it once (the next rounds try again)."""
        if component.failing:
            _LOGGER.debug("Still could not %s %s: %s", what, component.name, err)
        else:
            _LOGGER.warning("Could not %s %s: %s", what, component.name, err, exc_info=not isinstance(err, HomeAssistantError))
        component.failing = True
        component.reason = reason_text(self.lang, "action_failed", {"error": str(err) or type(err).__name__})

    def _read_float(self, entity_id: str | None) -> float | None:
        if not entity_id:
            return None
        state = self.hass.states.get(entity_id)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        return reading(state.state)

    def _read_kw(self, entity_id: str) -> float | None:
        """A power sensor in kW; None when it is not there, or is not a power (a kWh meter, say)."""
        value = self._read_float(entity_id)
        state = self.hass.states.get(entity_id)
        factor = kw_factor(state.attributes.get("unit_of_measurement")) if state is not None else None
        if value is None or factor is None:
            return None
        return value * factor

    def _read_sources(self) -> None:
        sources = self.sources
        solar_values = [self._read_kw(entity_id) for entity_id in sources.get(CONF_SOLAR_SENSORS, [])]
        known = [value for value in solar_values if value is not None]
        self.solar_kw = round(sum(known), 3) if known else None
        # Many inverters switch themselves off at night: then there is no sun, not an unknown amount of it.
        if not known and solar_values and not is_up(self.hass):
            self.solar_kw = 0.0
        # One of several inverters briefly gone (a restart, a reconnect): the sum would look like less sun.
        # Hold for a few minutes; one that stays away (switched off, removed) is left out after that.
        if known and len(known) < len(solar_values):
            now = dt_util.utcnow()
            self._solar_gap_since = self._solar_gap_since or now
            if now - self._solar_gap_since < SOLAR_GAP_HOLD:
                self.solar_kw = None
        else:
            self._solar_gap_since = None

        grid = self._read_kw(sources[CONF_GRID_SENSOR]) if sources.get(CONF_GRID_SENSOR) else None
        if grid is not None and not sources.get(CONF_GRID_IMPORT_POSITIVE, True):
            grid = -grid
        self.grid_kw = grid

        battery = self._read_kw(sources[CONF_BATTERY_POWER]) if sources.get(CONF_BATTERY_POWER) else None
        if battery is not None and not sources.get(CONF_BATTERY_CHARGE_POSITIVE, True):
            battery = -battery
        self.battery_kw = battery
        self.battery_soc = self._read_float(sources.get(CONF_BATTERY_SOC))
        # House use = what comes in (sun, grid) minus what goes into the battery. With a meter away it is not known.
        self.sources_complete = not (
            (solar_values and self.solar_kw is None) or (sources.get(CONF_GRID_SENSOR) and grid is None)
        )
        if self.sources_complete and (self.solar_kw is not None or grid is not None):
            self.house_kw = round((self.solar_kw or 0.0) + (grid or 0.0) - (battery or 0.0), 3)
        else:
            self.house_kw = None

        for component in self.components.values():
            self._read_power(component)

        # Loads HomeSaldo really switched on itself count as surplus, otherwise
        # a load would see its own consumption and switch itself off again.
        own_load_kw = sum(c.power_kw or 0.0 for c in self.components.values() if self._own_load(c))
        self.signal_kw = control_signal_kw(
            sources.get(CONF_CONTROL_SIGNAL, SIGNAL_SOLAR_POWER), self.solar_kw, self.grid_kw, own_load_kw
        )
        # Log once when the sensors the rules look at go away, and once when they are back (not while starting up).
        if self.signal_kw is None and not self._sources_lost and dt_util.utcnow() - self.started >= WARMUP:
            self._sources_lost = True
            _LOGGER.info("No value from the solar or grid sensor; HomeSaldo waits and switches nothing new")
        elif self.signal_kw is not None and self._sources_lost:
            self._sources_lost = False
            _LOGGER.info("The solar and grid sensors give values again")
        # Prices are optional: an indication of what HomeSaldo saves, and cheap power that counts as sun.
        self.price_buy = self._price(sources.get(CONF_PRICE_SENSOR), sources.get(CONF_PRICE_BUY))
        self.price_sell = self._price(sources.get(CONF_PRICE_SELL_SENSOR), sources.get(CONF_PRICE_SELL))
        below = sources.get(CONF_CHEAP_BELOW)
        self.cheap = below is not None and self.price_buy is not None and self.price_buy < float(below)

    def _own_load(self, component: ComponentRuntime) -> bool:
        """Does it run because of HomeSaldo? In simulation, or switched on by someone else, it does not."""
        if component.simulation:
            return False
        if component.ctype == TYPE_SWITCH_LOAD:
            return component.switched_on and bool(self._target_is_on(component))
        if component.ctype == TYPE_EV_LOAD:
            return component.ev_applied is not None and bool(self._target_is_on(component))
        return component.ctype in (TYPE_CLIMATE_LOAD, TYPE_HEATPUMP_LOAD) and component.active

    def _price(self, sensor: str | None, fixed: Any) -> float | None:
        """A price per kWh: from its sensor when there is one, else the fixed price, else unknown."""
        if sensor:
            state = self.hass.states.get(sensor)
            if state is None:
                return None
            return price_per_kwh(reading(state.state), state.attributes.get("unit_of_measurement"))
        return float(fixed) if fixed is not None else None

    def _money(self, value: float) -> Money:
        return Money(value, self.hass.config.currency)

    def _cheap_args(self) -> dict[str, Any]:
        return {"price": self._money(self.price_buy or 0.0), "below": self._money(float(self.sources.get(CONF_CHEAP_BELOW) or 0))}

    def _cheap_rule(self, component: ComponentRuntime, now: datetime, decision: Decision) -> Decision:
        """Cheap power counts as sun: what waits for the sun goes on, what runs on the sun stays on."""
        if not self.cheap or decision.manual:
            return decision
        if decision.reason == "off_too_little_sun":
            last = component.memory.last_change
            if last is not None and now - last < component.switch_rules().min_off:
                return decision
            return Decision(True, "cheap_on", self._cheap_args())
        if decision.reason in ("below_off", "below_waiting"):
            return Decision(None, "cheap_keep_on", self._cheap_args())
        return decision

    def _cheap_ev(self, component: ComponentRuntime, decision: EvDecision) -> EvDecision:
        """Cheap power: the car charges at full power, up to its solar limit."""
        if not self.cheap or decision.manual or decision.action != EV_SOLAR:
            return decision
        rules = component.ev_rules()
        level = component.ev_level
        if level is not None and level >= rules.solar_max and not rules.until_full:
            return decision
        return EvDecision(EV_FULL, "ev_cheap", {**self._cheap_args(), "limit": round(rules.solar_max)})

    def _read_power(self, component: ComponentRuntime) -> None:
        """What the appliance uses now: measured, or its fixed power when it runs."""
        if component.power_sensors:
            values = [self._read_kw(entity_id) for entity_id in component.power_sensors]
            known = [value for value in values if value is not None]
            component.power_kw = round(max(0.0, sum(known)), 3) if known else None
            component.power_measured = True
            return
        component.power_measured = False
        if component.ctype == TYPE_EV_LOAD:
            # A charge switch only says charging is allowed, not that the car takes power.
            component.power_kw = 0.0
            return
        component.power_kw = component.nominal_kw if self._target_is_on(component) else 0.0

    def _target_is_on(self, component: ComponentRuntime) -> bool | None:
        if component.ctype in (TYPE_CLIMATE_LOAD, TYPE_HEATPUMP_LOAD):
            return component.active
        if component.ctype == TYPE_EV_LOAD:
            return self._ev_charging(component)
        if component.ctype == TYPE_NOTIFY_LOAD:
            return self._notify_busy(component)
        state = self.hass.states.get(component.target_entity)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        return state.state == STATE_ON

    def _notify_busy(self, component: ComponentRuntime) -> bool | None:
        """Is a notification appliance (washer, dryer) running right now?"""
        sensor = component.config.get(CONF_BUSY_SENSOR)
        state = self.hass.states.get(sensor) if sensor else None
        if state is not None:
            return busy_from(state.state, state.attributes.get("unit_of_measurement"))
        if component.power_sensors:
            values = [self._read_kw(entity_id) for entity_id in component.power_sensors]
            known = [value for value in values if value is not None]
            return sum(known) > 0.05 if known else None
        return None

    def _ev_charging(self, component: ComponentRuntime) -> bool | None:
        """An EV charger is 'on' while it really charges."""
        if component.power_sensors:
            values = [self._read_kw(entity_id) for entity_id in component.power_sensors]
            known = [value for value in values if value is not None]
            return sum(known) > 0.1 if known else None
        switch = component.config.get(CONF_CHARGE_SWITCH)
        state = self.hass.states.get(switch) if switch else None
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        return state.state == STATE_ON

    def _read_ev(self, component: ComponentRuntime, now: datetime) -> None:
        """Level, plug and forecast; a manual mode reverts when the car leaves."""
        level = self._read_float(component.config.get(CONF_LEVEL_SENSOR))
        component.ev_level_age = None
        if level is not None:
            component.ev_known_level, component.ev_known_at = level, now
        elif component.ev_known_at is not None and now - component.ev_known_at < timedelta(hours=24):
            level = component.ev_known_level
            component.ev_level_age = now - component.ev_known_at
        component.ev_level = level
        plug = component.config.get(CONF_PLUG_SENSOR)
        state = self.hass.states.get(plug) if plug else None
        plugged = plugged_in(state.state) if state else None
        if (
            component.ev_plugged_known is True
            and plugged is False
            and component.mode != MODE_AUTO
            and self.revert_rule(component) == REVERT_UNPLUG
        ):
            component.mode = MODE_AUTO
            component.mode_until = None
        if plugged and component.ev_plugged_known is False:
            component.ev_sync = True  # some chargers start a new session in a mode of their own
        component.ev_plugged = plugged
        if plugged is not None:
            component.ev_plugged_known = plugged
        # Before noon "the coming day" is today; in the evening it is tomorrow.
        key = CONF_FORECAST_TODAY if now.hour < 12 else CONF_FORECAST_TOMORROW
        component.ev_forecast = self._read_float(component.config.get(key))
        # Sun for the car: at least one hour where the sun covers the house, what the home battery takes
        # first, and the least the car charges with. The timeline uses the same test.
        component.ev_sun_day = self.ev_sun_day(component, now)
        component.ev_car_sun = component.ev_sun_day["green"] > 0 if component.ev_sun_day else None

    def ev_sun_day(self, component: ComponentRuntime, now: datetime) -> dict[str, Any] | None:
        """The coming day for the car, hour by hour: the sun, what the home battery takes first, what is left.

        An hour is "green" when what is left covers the least the car charges with.
        Before noon the coming day is today, from noon on it is tomorrow.
        """
        tomorrow = now.hour >= 12
        hours = self.forecast_tomorrow if tomorrow else self.forecast_hours
        if not hours:
            return None
        base = self.base_kw or 0.3
        start = self.ev_min_kw(component)
        take, battery = self._battery_take(hours, now, tomorrow)
        green = sum(1 for (_moment, kw), t in zip(hours, take) if kw - base - t >= start)
        rules = component.ev_rules()
        forecast = component.ev_forecast
        sunny = forecast is not None and forecast >= rules.sunny_kwh and green > 0
        grey = not sunny and green == 0 and rules.grey_night_level is not None and rules.grey_night_level > rules.min_level
        return {
            "day": "tomorrow" if tomorrow else "today",
            "hours": [[f"{moment:%H:%M}", round(kw, 2), round(t, 2)] for (moment, kw), t in zip(hours, take)],
            "base": round(base, 2),
            "green": green,
            "sun_kwh": round(sum(kw for _moment, kw in hours), 1),
            "battery": battery,
            "kind": "sunny" if sunny else "grey" if grey else "normal",
        }

    @property
    def battery_max_kw(self) -> float | None:
        """The most the home battery charges with: set, or learned; None when unknown."""
        own = float(self.sources.get(CONF_BATTERY_MAX_KW) or 0)
        return own if own > 0 else self.battery_max_learned

    def sun_after_battery(self, hours: Hours, now: datetime, tomorrow: bool) -> Hours:
        """The forecast per hour without what the home battery takes first."""
        take, _battery = self._battery_take(hours, now, tomorrow)
        return [(moment, kw - part) for (moment, kw), part in zip(hours, take)]

    def _battery_take(self, hours: Hours, now: datetime, tomorrow: bool) -> tuple[list[float], dict[str, Any] | None]:
        """What the home battery takes first from the sun, hour by hour, when it charges first up to a level.

        It starts at its charge now, minus what the house uses from it until sunrise, and takes all sun
        the house does not use until it reaches that level, as a battery does that keeps the meter at zero.
        """
        zero = [0.0] * len(hours)
        first = float(self.sources.get(CONF_BATTERY_FIRST_SOC) or 0)
        capacity = float(self.sources.get(CONF_BATTERY_CAPACITY) or 0)
        if first <= 0 or capacity <= 0 or self.battery_soc is None:
            return zero, None
        base = self.base_kw or 0.3
        sunrise, _sunset = self._sun_times(now.date() + timedelta(days=1) if tomorrow else now.date())
        night_hours = max(0.0, (sunrise - now).total_seconds() / 3600) if sunrise else 0.0
        soc = max(0.0, self.battery_soc - base * night_hours / capacity * 100)
        need = max(0.0, first - soc) / 100 * capacity
        cap = self.battery_max_kw or float("inf")
        left, take = need, []
        for moment, kw in hours:
            if moment + timedelta(hours=1) <= now:
                take.append(0.0)  # already past: what it took is in the charge now
                continue
            # It cannot charge faster than its most: above that, the sun is there for the rest.
            part = min(max(0.0, kw - base), left, cap)
            left -= part
            take.append(part)
        return take, {
            "soc": round(soc), "first_soc": round(first), "need_kwh": round(need, 1),
            "max_kw": round(cap, 1) if cap != float("inf") else None,
        }

    def ev_min_kw(self, component: ComponentRuntime) -> float:
        """The least the car charges with: 1.4 kW (6 A on one phase) up to 4.2 kW (6 A on three phases).

        Learned from its measured power. Capped at 4.2 kW: a car that mostly charges at full power
        at night would otherwise look as if it needs 11 kW of sun.
        """
        own = component.config.get(CONF_SOLAR_MIN_KW)
        if own:
            return max(1.0, float(own))  # set by the user, for example 1.4 kW when the charger switches phases
        low = component.profile.low_kw if component.profile is not None else None
        return min(4.2, max(1.4, float(low))) if low else 1.4

    def _effective_on(self, component: ComponentRuntime) -> bool | None:
        """The real state, or in simulation the state HomeSaldo pretends.

        A switch that was asked a moment ago counts as what it was asked: it only has to show it yet.
        """
        if self.shows_simulated(component):
            return component.simulated_on
        real = self._target_is_on(component)
        if component.ctype == TYPE_SWITCH_LOAD and real is not None and not component.simulation:
            asked = component.waiting_for_switch(dt_util.now())
            return real if asked is None else asked
        return real

    def effective_on(self, component: ComponentRuntime) -> bool | None:
        """Public access for the status sensor and the panel."""
        return self._effective_on(component)

    def real_on(self, component: ComponentRuntime) -> bool | None:
        """The real state of the device, also in simulation, and also when HomeSaldo has nothing to do with it."""
        if component.ctype != TYPE_CLIMATE_LOAD:
            return self._target_is_on(component)
        # An air conditioner that someone else has running is on, even though HomeSaldo did not start it.
        states = [self.hass.states.get(entity_id) for entity_id in component.target_entities]
        known = [s.state for s in states if s is not None and s.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN)]
        return any(state != "off" for state in known) if known else None

    def shows_simulated(self, component: ComponentRuntime) -> bool:
        """True when effective_on is what HomeSaldo pretends, not the real state."""
        return component.simulation and component.mode != MODE_LEAVE and component.simulated_on is not None

    def _sun_times(self, day: Any) -> tuple[datetime | None, datetime | None]:
        try:
            sunrise = get_astral_event_date(self.hass, "sunrise", day)
            sunset = get_astral_event_date(self.hass, "sunset", day)
        except (ValueError, AttributeError):
            return None, None
        return (dt_util.as_local(sunrise) if sunrise else None, dt_util.as_local(sunset) if sunset else None)

    def _forecast_total(self, tomorrow: bool = False) -> float | None:
        """The day total of a forecast sensor, from the settings or found by its name."""
        configured = [self.sources.get(CONF_NIGHT_FORECAST)] if not tomorrow else []
        configured += [c.config.get(CONF_FORECAST_TOMORROW if tomorrow else CONF_FORECAST_TODAY) for c in self.components.values()]
        for entity_id in [*configured, *day_forecast_sensors(self.hass, tomorrow)]:
            value = self._read_float(entity_id) if entity_id else None
            if value is not None:
                return value
        return None

    async def _async_refresh_forecast(self, now: datetime) -> None:
        """The hourly forecast for today, every 30 minutes."""
        # Every 30 minutes, and at once on a new day (else "today" is still yesterday for a while).
        if self._forecast_at is not None and now - self._forecast_at < timedelta(minutes=30) and self._forecast_at.date() == now.date():
            return
        self._forecast_at = now
        try:
            async with asyncio.timeout(DEVICE_TIMEOUT):
                hours = await async_hourly_forecast(self.hass)
        except TimeoutError:
            hours = None
        tomorrow = now.date() + timedelta(days=1)
        self.forecast_tomorrow, self.forecast_tomorrow_source = [], None
        if hours:
            self.forecast_hours = [(moment, kw) for moment, kw in hours if moment.date() == now.date()]
            self.forecast_source = "energy"
            self.forecast_tomorrow = [(moment, kw) for moment, kw in hours if moment.date() == tomorrow]
            if self.forecast_tomorrow:
                self.forecast_tomorrow_source = "energy"
        else:
            sunrise, sunset = self._sun_times(now.date())
            total = self._forecast_total()
            if sunrise and sunset and total is not None:
                self.forecast_hours = sine_hours(sunrise, sunset, total)
                self.forecast_source = "estimate"
            else:
                self.forecast_hours, self.forecast_source = [], None
        if not self.forecast_tomorrow:
            sunrise, sunset = self._sun_times(tomorrow)
            total = self._forecast_total(tomorrow=True)
            if sunrise and sunset and total is not None:
                self.forecast_tomorrow = sine_hours(sunrise, sunset, total)
                self.forecast_tomorrow_source = "estimate"

    def night_explain(self, now: datetime) -> list[str]:
        """The night remainder in concrete numbers: when, how full, which forecast, and how it works."""
        sources = self.sources
        minutes = float(sources.get(CONF_NIGHT_MINUTES) or 120)
        sunrise = self._next_sunrise(now)
        lines: list[str] = []
        tomorrow = sunrise is not None and sunrise.date() != now.date()
        if sunrise is not None:
            lines.append(explain_text(
                self.lang, "night_window", when=explain_text(self.lang, "tomorrow" if tomorrow else "today"),
                sunrise=sunrise.time(), start=(sunrise - timedelta(minutes=minutes)).time(),
            ))
        if self.battery_soc is not None:
            lines.append(explain_text(self.lang, "night_battery", soc=round(self.battery_soc),
                                      keep=round(float(sources.get(CONF_NIGHT_KEEP_SOC) or 30))))
        # Before midnight the coming morning belongs to tomorrow's forecast.
        forecast = self._forecast_total(tomorrow=True) if tomorrow else self._read_float(sources.get(CONF_NIGHT_FORECAST))
        if forecast is None and not tomorrow:
            forecast = self._forecast_total()
        refill = float(sources.get(CONF_NIGHT_REFILL_KWH) or 10)
        day = explain_text(self.lang, "day_tomorrow" if tomorrow else "day_today")
        if forecast is None:
            lines.append(explain_text(self.lang, "night_forecast_none"))
        else:
            key = "night_forecast_ok" if forecast >= refill else "night_forecast_low"
            lines.append(explain_text(self.lang, key, day=day, forecast=forecast, refill=refill))
        names = [c.name for c in self.ordered() if c.config.get(CONF_USE_NIGHT)]
        lines.append(explain_text(self.lang, "night_how", names=", ".join(names)) if names else explain_text(self.lang, "night_nobody"))
        return lines

    def plan_today(self, now: datetime, tomorrow: bool = False) -> dict[str, Any]:
        """For the timeline: forecast, samples so far, and per appliance when it may and probably will run.

        With tomorrow: the same for tomorrow, from tomorrow's forecast (no measurements yet).
        """
        hours = self.forecast_tomorrow if tomorrow else self.forecast_hours
        sunrise, sunset = self._sun_times(now.date() + timedelta(days=1) if tomorrow else now.date())
        night_start = night_end = None
        if self.sources.get(CONF_NIGHT_ENABLED) and sunrise is not None:
            night_end = sunrise
            night_start = sunrise - timedelta(minutes=float(self.sources.get(CONF_NIGHT_MINUTES) or 120))

        def hm(moment: datetime | None) -> str | None:
            return f"{moment:%H:%M}" if moment else None

        def span(start: time, end: time) -> list[list[str]]:
            if start == end:
                return [["00:00", "24:00"]]
            if start < end:
                return [[f"{start:%H:%M}", f"{end:%H:%M}"]]
            return [["00:00", f"{end:%H:%M}"], [f"{start:%H:%M}", "24:00"]]

        base = self.base_kw or 0.3
        # What the home battery takes first is not there for the appliances (they wait for it).
        after = self.sun_after_battery(hours, now, tomorrow)
        appliances: dict[str, Any] = {}
        for c in self.ordered():
            start = _parse_time(c.config.get(CONF_WINDOW_START), DEFAULT_WINDOW_START)
            end = _parse_time(c.config.get(CONF_WINDOW_END), DEFAULT_WINDOW_END)
            expected: list[list[str | None]] = []
            if c.ctype in (TYPE_SWITCH_LOAD, TYPE_CLIMATE_LOAD, TYPE_HEATPUMP_LOAD):
                need = float(c.rules.get(RULE_ON_ABOVE, 1.5))
                if self.sources.get(CONF_CONTROL_SIGNAL) == "grid_export":
                    need += base
                windows = _clip_windows(windows_above(after, need), start, end)
                expected = [[hm(a), hm(b)] for a, b in windows]
            elif c.ctype == TYPE_EV_LOAD:
                windows = windows_above(after, self.ev_min_kw(c) + base)
                expected = [[hm(a), hm(b)] for a, b in windows]
            elif c.ctype == TYPE_NOTIFY_LOAD:
                if tomorrow:
                    need = c.profile.high_kw if c.profile is not None else c.nominal_kw
                    run = float(c.config.get(CONF_RUN_HOURS) or 2)
                    window = longest(windows_above(after, need + base, run * 0.75))
                else:
                    window = self.notify_explain(c)["window"]
                expected = [[hm(window[0]), hm(window[1])]] if window else []
            appliances[c.subentry_id] = {
                "allowed": span(start, end),
                "expected": expected,
                "night": bool(c.config.get(CONF_USE_NIGHT)),
            }
        # The home battery gets the sun first: whatever the house does not use.
        battery = None
        if self.sources.get(CONF_BATTERY_POWER) or self.sources.get(CONF_BATTERY_SOC):
            windows = windows_above(hours, base + 0.05)
            left = sum(max(0.0, kw - base) for moment, kw in hours if tomorrow or moment + timedelta(hours=1) > now)
            battery = {
                "expected": [[hm(a), hm(b)] for a, b in windows],
                "left_kwh": round(left, 1),
                "first_soc": float(self.sources.get(CONF_BATTERY_FIRST_SOC) or 0),
                "today": None if tomorrow else (lambda r: {"ok": r[0], **r[1]} if r else None)(self.battery_today(now)),
            }
        # The night remainder band: only when it ran today, or may still run (tomorrow it may).
        night = None
        if night_start and night_end and (tomorrow or now.date() in self.night_days or now < night_end):
            night = [hm(night_start), hm(night_end)]
        return {
            "day": "tomorrow" if tomorrow else "today",
            "now": None if tomorrow else hm(now),
            "sunrise": hm(sunrise),
            "sunset": hm(sunset),
            "forecast": [[hm(moment), round(kw, 2)] for moment, kw in hours],
            "forecast_source": self.forecast_tomorrow_source if tomorrow else self.forecast_source,
            "night": night,
            "samples": [] if tomorrow else self.samples,
            "appliances": appliances,
            "battery": battery,
        }

    def solar_plan(self, need_kw: float, min_hours: float = 0.5) -> tuple[datetime, datetime] | None:
        """The longest stretch today where the forecast covers need_kw plus the house, after the battery's share."""
        hours = self.sun_after_battery(self.forecast_hours, dt_util.now(), False)
        return longest(windows_above(hours, need_kw + (self.base_kw or 0.3), min_hours))

    def _next_sunrise(self, now: datetime) -> datetime | None:
        """The coming sunrise, in local time."""
        for days in (0, 1):
            day = (now + timedelta(days=days)).date()
            try:
                sunrise = get_astral_event_date(self.hass, "sunrise", day)
            except (ValueError, AttributeError):
                return None
            if sunrise is not None and dt_util.as_local(sunrise) > now:
                return dt_util.as_local(sunrise)
        return None

    def _read_night(self, now: datetime) -> None:
        sources = self.sources
        if not sources.get(CONF_NIGHT_ENABLED):
            self.night = (False, "night_off", {})
            return
        self.night = night_remainder(
            now,
            self._next_sunrise(now),
            float(sources.get(CONF_NIGHT_MINUTES) or 120),
            self.battery_soc,
            float(sources.get(CONF_NIGHT_KEEP_SOC) or 30),
            self._read_float(sources.get(CONF_NIGHT_FORECAST)),
            float(sources.get(CONF_NIGHT_REFILL_KWH) or 10),
        )
        if self.night[0]:
            self.night_days.add(now.date())

    def _decide_night(self, component: ComponentRuntime, is_on: bool | None) -> Decision | None:
        """Before sunrise, the battery remainder may run appliances that allow it."""
        if (
            component.mode != MODE_AUTO
            or not component.config.get(CONF_USE_NIGHT)
            or component.ctype not in (TYPE_SWITCH_LOAD, TYPE_CLIMATE_LOAD)
        ):
            return None
        active, _key, args = self.night
        if active and is_on is None:
            return None  # the device is away: the normal rules say so
        if active and component.ctype == TYPE_CLIMATE_LOAD and not is_on:
            # Room for the sun is no reason to cool a cool room.
            if (block := self._climate_not_needed(component)) is not None:
                return block
        if active:
            component.night_on = True
            return Decision(None if is_on else True, "night_running" if is_on else "night_on", args)
        if component.night_on:
            component.night_on = False
            if is_on:
                return Decision(False, "night_done", args)
        return None

    def _check(self, component: ComponentRuntime, ok: bool, key: str, args: dict[str, Any] | None = None) -> None:
        component.checks.append({"ok": ok, "text": reason_text(self.lang, key, args or {})})

    def _sun_check(self, component: ComponentRuntime, signal: float, limit: float, key: str) -> None:
        """The sun condition, with the same number as the reason: what is left for it after the ones that go first."""
        args: dict[str, Any] = {"signal": round(signal, 1), "limit": limit}
        if component.claimed_before_kw >= 0.05 and component.claimed_by:
            key += "_after"
            args.update(names=", ".join(component.claimed_by), used=component.claimed_before_kw)
        self._check(component, signal >= limit, key, args)

    def _check_window(self, component: ComponentRuntime, now: datetime) -> None:
        start = _parse_time(component.config.get(CONF_WINDOW_START), DEFAULT_WINDOW_START)
        end = _parse_time(component.config.get(CONF_WINDOW_END), DEFAULT_WINDOW_END)
        if start != end:
            self._check(component, in_window(now.time(), start, end), "chk_window",
                        {"start": f"{start:%H:%M}", "end": f"{end:%H:%M}", "now": f"{now:%H:%M}"})

    def _set_checks(self, component: ComponentRuntime, now: datetime, is_on: bool | None, signal: float | None) -> None:
        """The rules of a switch, air conditioner or heat pump as a checklist, with the values of now."""
        component.checks = []
        if component.mode != MODE_AUTO:
            return
        self._check_window(component, now)
        if component.ctype == TYPE_HEATPUMP_LOAD:
            minimum = float(component.rules.get(RULE_HP_MIN, 0.3))
            if component.power_sensors and minimum > 0:
                power = component.power_kw or 0.0
                self._check(component, power >= minimum, "chk_hp_running", {"kw": round(power, 2), "min": minimum})
        if component.ctype == TYPE_CLIMATE_LOAD:
            heat = component.direction == HVAC_HEAT
            room = self._room_temp(component)
            if component.auto and not is_on:
                coldest, warmest, low, high = self._auto_range(component)
                if coldest is not None and warmest is not None:
                    self._check(component, coldest < low or warmest > high, "chk_inside_auto",
                                {"temp": round(warmest if warmest > high else coldest, 1), "heat": low, "cool": high})
            elif (limit := self._inside_limit(component)) is not None and room is not None:
                self._check(component, room < limit if heat else room > limit,
                            "chk_inside_cold" if heat else "chk_inside_warm", {"temp": round(room, 1), "limit": limit})
            outside = self._read_float(component.config.get(CONF_OUTSIDE_SENSOR))
            if outside is not None and RULE_OUTSIDE_LIMIT in component.rules:
                limit = float(component.rules[RULE_OUTSIDE_LIMIT])
                self._check(component, outside < limit if heat else outside > limit,
                            "chk_outside_cold" if heat else "chk_outside_warm", {"temp": round(outside, 1), "limit": limit})
        if self.cheap:
            self._check(component, True, "chk_cheap", self._cheap_args())
        elif signal is not None:
            key, rule, default = ("chk_sun_keep", RULE_OFF_BELOW, 0.8) if is_on else ("chk_sun_on", RULE_ON_ABOVE, 1.5)
            limit = float(component.rules.get(rule, default))
            if is_on:  # never "off" above "on", as in the decision itself
                limit = min(limit, float(component.rules.get(RULE_ON_ABOVE, limit)))
            self._sun_check(component, signal, limit, key)
        first = float(self.sources.get(CONF_BATTERY_FIRST_SOC) or 0)
        if first > 0 and self.battery_soc is not None and not is_on and not self.cheap:
            args = {"soc": round(self.battery_soc), "limit": round(first)}
            if self.battery_soc >= first:
                self._check(component, True, "chk_battery", args)
            else:
                today = self.battery_today(now, self._appliance_kwh(component))
                self._check(component, bool(today and today[0]), "chk_battery_today" if today and today[0] else "chk_battery", args)

    def _set_ev_checks(self, component: ComponentRuntime, signal: float | None) -> None:
        """The car: plugged in, room left for the sun, and enough sun to charge on."""
        component.checks = []
        if component.mode != MODE_AUTO:
            return
        if component.ev_plugged is not None:
            self._check(component, bool(component.ev_plugged), "chk_ev_plugged" if component.ev_plugged else "chk_ev_unplugged")
        rules = component.ev_rules()
        if component.ev_level is not None:
            self._check(component, component.ev_level < rules.solar_max, "chk_ev_room",
                        {"level": round(component.ev_level), "limit": round(rules.solar_max), "unit": component.level_unit})
        if self.cheap:
            self._check(component, True, "chk_cheap", self._cheap_args())
        elif signal is not None:
            self._sun_check(component, signal, round(self.ev_min_kw(component), 1), "chk_sun_on")

    def _set_notify_checks(self, component: ComponentRuntime, now: datetime) -> None:
        """A message or a remote start: within its times, ready, not done today, and enough sun."""
        component.checks = []
        if component.mode != MODE_AUTO:
            return
        self._check_window(component, now)
        if component.remote:
            self._check(component, bool(component.remote_ready), "chk_ready" if component.remote_ready else "chk_not_ready")
        if component.notify_memory.ran_today:
            self._check(component, False, "chk_done_today")
        decision = component.last_decision
        if decision is not None and decision.args.get("limit") is not None and decision.args.get("signal") is not None:
            self._check(component, float(decision.args["signal"]) >= float(decision.args["limit"]), "chk_sun_on",
                        {"signal": decision.args["signal"], "limit": decision.args["limit"]})

    def preview(self, component: ComponentRuntime, changes: dict[str, Any], now: datetime) -> dict[str, Any] | None:
        """What other numbers would do: from the forecast, when it may run today (or tomorrow, after sunset)."""
        if RULE_ON_ABOVE in changes:
            float(changes[RULE_ON_ABOVE])  # a number that is not one is an error at any time of day
        if component.ctype not in (TYPE_SWITCH_LOAD, TYPE_CLIMATE_LOAD, TYPE_HEATPUMP_LOAD):
            return None
        base = self.base_kw or 0.3
        extra = base if self.sources.get(CONF_CONTROL_SIGNAL) == "grid_export" else 0.0

        def windows(hours: Hours, tomorrow: bool, values: dict[str, Any]) -> list[tuple[datetime, datetime]]:
            start = _parse_time(values.get(CONF_WINDOW_START) or component.config.get(CONF_WINDOW_START), DEFAULT_WINDOW_START)
            end = _parse_time(values.get(CONF_WINDOW_END) or component.config.get(CONF_WINDOW_END), DEFAULT_WINDOW_END)
            need = float(values.get(RULE_ON_ABOVE, component.rules.get(RULE_ON_ABOVE, 1.5))) + extra
            return _clip_windows(windows_above(self.sun_after_battery(hours, now, tomorrow), need), start, end)

        tomorrow = not any(end > now for end in (b for _a, b in windows(self.forecast_hours, False, {RULE_ON_ABOVE: 0.05})))
        hours = self.forecast_tomorrow if tomorrow else self.forecast_hours
        if not hours:
            return None
        new = windows(hours, tomorrow, changes)
        old = windows(hours, tomorrow, {})

        def total(spans: list[tuple[datetime, datetime]]) -> float:
            return round(sum((b - a).total_seconds() for a, b in spans) / 3600, 1)

        return {
            "day": "tomorrow" if tomorrow else "today",
            "windows": [[f"{a:%H:%M}", f"{b:%H:%M}"] for a, b in new],
            "hours": total(new),
            "hours_now": total(old),
        }

    def _decide(
        self, component: ComponentRuntime, now: datetime, is_on: bool | None, signal_kw: float | None
    ) -> Decision:
        if not is_on and component.ctype == TYPE_CLIMATE_LOAD and component.mode == MODE_AUTO and not self._reachable(component):
            return Decision(None, "target_unavailable")
        if component.auto and not is_on and not component.active:
            self._pick_direction(component)
        night = self._decide_night(component, is_on)
        if night is not None:
            return night
        decision = self._decide_rules(component, now, is_on, signal_kw)
        # Cheap power comes from the grid, so the home battery does not have to go first.
        if decision.target_on is True and not decision.manual and not is_on and decision.reason != "cheap_on":
            block = self._battery_first_block(component, now)
            if block is not None:
                return block
        return decision

    def _battery_first_block(self, component: ComponentRuntime, now: datetime) -> Decision | None:
        """Battery first: appliances wait until the home battery is full enough.

        With Battery full today, an appliance may go first when the sun that is
        left today (with a safety margin) still fills the battery as well.
        """
        component.extra_reason = ""
        limit = float(self.sources.get(CONF_BATTERY_FIRST_SOC) or 0)
        if limit <= 0 or self.battery_soc is None or self.battery_soc >= limit:
            return None
        args: dict[str, Any] = {"soc": round(self.battery_soc), "limit": round(limit)}
        # The battery already charges as fast as it can and sun goes to the grid: that may be used.
        export = -self.grid_kw if self.grid_kw is not None else 0.0
        if export >= component.expected_kw + 0.1:
            component.extra_reason = reason_text(self.lang, "battery_overflow", {"export": round(export, 1)})
            return None
        today = self.battery_today(now, self._appliance_kwh(component))
        if today is None:
            return Decision(None, "battery_first", args)
        ok, extra = today
        if ok:
            component.extra_reason = reason_text(self.lang, "battery_today_ok", extra)
            return None
        return Decision(None, "battery_first_today", {**args, **extra})

    def _appliance_kwh(self, component: ComponentRuntime) -> float:
        """Roughly what the appliance takes from the sun: an hour of use, or a whole programme."""
        hours = float(component.config.get(CONF_RUN_HOURS) or 2) if component.ctype == TYPE_NOTIFY_LOAD else 1.0
        return component.expected_kw * hours

    def battery_today(self, now: datetime, extra_kwh: float = 0.0) -> tuple[bool, dict[str, Any]] | None:
        """Battery full today: is there sun enough left today for the battery and this appliance?

        None when it is switched off or cannot be worked out (no capacity, charge or forecast).
        The forecast counts at a safety margin, because forecasts are often too sunny.
        """
        # On by default: it decides by itself, from the forecast, so it never needs switching per season.
        if not self.sources.get(CONF_BATTERY_FULL_TODAY, True):
            return None
        capacity = float(self.sources.get(CONF_BATTERY_CAPACITY) or 0)
        if capacity <= 0 or self.battery_soc is None or not self.forecast_hours:
            return None
        margin = float(self.sources.get(CONF_BATTERY_FULL_MARGIN) or 70) / 100
        base = self.base_kw or 0.3
        left = 0.0
        for moment, kw in self.forecast_hours:
            end = moment + timedelta(hours=1)
            if end <= now:
                continue
            share = min(1.0, (end - now).total_seconds() / 3600)
            left += max(0.0, kw - base) * share
        left *= margin
        need = max(0.0, 100.0 - self.battery_soc) / 100 * capacity
        args = {"left": round(left, 1), "need": round(need, 1), "extra": round(extra_kwh, 1), "margin": round(margin * 100)}
        return left >= need + extra_kwh, args

    def _decide_rules(
        self, component: ComponentRuntime, now: datetime, is_on: bool | None, signal_kw: float | None
    ) -> Decision:
        if component.ctype == TYPE_CLIMATE_LOAD:
            outside_sensor = None if component.auto else component.config.get(CONF_OUTSIDE_SENSOR)
            return self._cheap_rule(component, now, decide_climate_load(
                now,
                component.mode,
                bool(is_on),
                signal_kw,
                component.switch_rules(),
                component.memory,
                component.direction,
                self._read_float(outside_sensor),
                float(component.rules.get(RULE_OUTSIDE_LIMIT, 0.0)),
                bool(outside_sensor),
                self._room_temp(component),
                self._inside_limit(component),
                self._auto_range(component) if component.auto else None,
            ))
        if component.ctype == TYPE_HEATPUMP_LOAD:
            if component.mode == MODE_LEAVE:
                if is_on:
                    return Decision(False, "leave_restore", manual=True)
                return Decision(None, "leave_alone", manual=True)
            decision = self._cheap_rule(component, now, decide_switch_load(
                now, component.mode, is_on, signal_kw, component.switch_rules(), component.memory
            ))
            if decision.target_on is True and not is_on:
                return self._heatpump_block(component) or decision
            return decision
        return self._cheap_rule(component, now, decide_switch_load(
            now, component.mode, is_on, signal_kw, component.switch_rules(), component.memory
        ))

    def _reachable(self, component: ComponentRuntime) -> bool:
        """Is at least one of its units there?"""
        states = (self.hass.states.get(entity_id) for entity_id in component.units)
        return any(state is not None and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN) for state in states)

    def _climate_not_needed(self, component: ComponentRuntime) -> Decision | None:
        if component.auto:
            return climate_auto_not_needed(*self._auto_range(component))
        outside_sensor = component.config.get(CONF_OUTSIDE_SENSOR)
        return climate_not_needed(
            component.direction,
            self._read_float(outside_sensor),
            float(component.rules[RULE_OUTSIDE_LIMIT]),
            bool(outside_sensor),
            self._room_temp(component),
            self._inside_limit(component),
        )

    def _room_temps(self, component: ComponentRuntime) -> list[float]:
        """The room temperatures the air conditioners measure themselves."""
        temps = []
        for entity_id in component.units or [component.target_entity]:
            state = self.hass.states.get(entity_id) if entity_id else None
            value = state.attributes.get("current_temperature") if state is not None else None
            try:
                temps.append(float(value))  # type: ignore[arg-type]  # None or text is caught below
            except (TypeError, ValueError):
                continue
        return temps

    def _room_temp(self, component: ComponentRuntime) -> float | None:
        """With several units: the warmest room when cooling, the coldest when heating.

        None when no unit reports it; then only the other conditions count.
        """
        temps = self._room_temps(component)
        if not temps:
            return None
        return min(temps) if component.direction == HVAC_HEAT else max(temps)

    def _auto_range(self, component: ComponentRuntime) -> tuple[float | None, float | None, float, float]:
        """Automatic: coldest and warmest room, and below and above what it starts.

        On holiday the holiday temperatures are the limits. Heating always starts
        at least a degree below cooling, so the two never fight.
        """
        temps = self._room_temps(component)
        if component.holiday:
            high = self.holiday_temp(component, HVAC_COOL)
            low = self.holiday_temp(component, HVAC_HEAT)
        else:
            high = float(component.rules[RULE_COOL_LIMIT])
            low = float(component.rules[RULE_HEAT_LIMIT])
        return (min(temps) if temps else None, max(temps) if temps else None, min(low, high - 1.0), high)

    def _inside_limit(self, component: ComponentRuntime) -> float | None:
        if component.auto:
            _coldest, _warmest, low, high = self._auto_range(component)
            return low if component.direction == HVAC_HEAT else high
        value = component.rules.get(RULE_INSIDE_LIMIT)
        return float(value) if value is not None else None

    def _pick_direction(self, component: ComponentRuntime) -> None:
        """Automatic, while nothing runs: cool a warm room, heat a cold one."""
        coldest, warmest, low, high = self._auto_range(component)
        if warmest is not None and warmest > high:
            component.auto_direction = HVAC_COOL
        elif coldest is not None and coldest < low:
            component.auto_direction = HVAC_HEAT

    def _heatpump_block(self, component: ComponentRuntime) -> Decision | None:
        """Reasons not to raise the thermostat, even with enough sun."""
        state = next(
            (self.hass.states.get(e) for e in component.target_entities if self.hass.states.get(e) is not None), None
        )
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return Decision(None, "target_unavailable")
        setpoint = state.attributes.get("temperature")
        boost = float(component.rules.get(RULE_BOOST, 1.0))
        if heatpump_boost(state.state, float(setpoint) if setpoint is not None else None, boost) is None:
            return Decision(None, "hp_mode", {"mode": state.state})
        # A hybrid: only when the heat pump itself runs, otherwise the boiler could start.
        minimum = float(component.rules.get(RULE_HP_MIN, 0.3))
        if component.power_sensors and minimum > 0:
            power = component.power_kw
            if power is None or power < minimum:
                return Decision(None, "hp_idle", {"kw": round(power or 0.0, 2), "min": minimum})
        return None

    @staticmethod
    def _still_set(state: Any, item: dict[str, float]) -> bool:
        """Does the thermostat still stand where HomeSaldo put it? Thermostats may round to their own step."""
        current = state.attributes.get("temperature") if state is not None else None
        if current is None:
            return False
        step = float(state.attributes.get("target_temp_step") or 0)
        return abs(float(current) - float(item["set"])) < max(0.05, step * 0.99)

    async def _async_hands_off(self, component: ComponentRuntime, now: datetime, key: str) -> None:
        """Someone else changed what HomeSaldo had on: write it down, and leave it alone for the rest of today."""
        component.memory.last_change = now
        component.hands_off_day = now.date().isoformat()
        component.units_left = set()  # all of it, not one unit
        text = reason_text(self.lang, key)
        component.reason = text
        component.history.appendleft({"time": now.isoformat(timespec="seconds"), "on": False, "simulated": False, "reason": text})
        await self._async_logbook(component, text)

    async def _async_device(self, domain: str, service: str, data: dict[str, Any]) -> None:
        """Ask a device for something and wait for it, but not forever: one slow device must not hold up the rest.

        After the time-out the command itself goes on; HomeSaldo looks again next round.
        """
        task = self.hass.async_create_task(self.hass.services.async_call(domain, service, data, blocking=True))
        done, _waiting = await asyncio.wait({task}, timeout=DEVICE_TIMEOUT)
        if not done:
            task.add_done_callback(lambda late: late.cancelled() or late.exception())  # already told; nothing to add
            raise NoAnswer(f"{data.get('entity_id')}: no answer within {DEVICE_TIMEOUT} s")
        task.result()

    def _away(self, entity_id: str) -> bool:
        """There, but not reachable now. An entity that is gone for good is not away."""
        state = self.hass.states.get(entity_id)
        if state is None:
            return er.async_get(self.hass).async_get(entity_id) is not None
        return state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN)

    def _within_range(self, entity_id: str, temperature: float) -> float:
        """The wanted temperature, within what this unit can be set to."""
        state = self.hass.states.get(entity_id)
        low, high = (state.attributes.get("min_temp"), state.attributes.get("max_temp")) if state is not None else (None, None)
        if isinstance(low, (int, float)):
            temperature = max(temperature, float(low))
        if isinstance(high, (int, float)):
            temperature = min(temperature, float(high))
        return temperature

    def _look_at_units(self, component: ComponentRuntime, now: datetime) -> tuple[list[str], list[str]]:
        """The units HomeSaldo has in hand: which did someone else change, and which never did what was asked?"""
        changed: list[str] = []
        lost: list[str] = []
        climate = component.ctype == TYPE_CLIMATE_LOAD
        since = component.asked_ago(now)
        for entity_id, item in component.snapshot.items():
            state = self.hass.states.get(entity_id)
            if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                continue
            shows = state.attributes.get("temperature")
            if climate:
                wanted = item.get("kept", component.setpoint_now)
                modes = component.direction, str(item.get("hvac_mode"))
                before = [item.get("temperature")] + ([component.setpoint_before] if component.setpoint_before is not None else [])
                if wanted is not None and "kept" not in item:
                    wanted = self._within_range(entity_id, float(wanted))
            else:
                wanted, modes, before = item["set"], (state.state, state.state), [item["before"]]
                if shows is None:
                    continue
            answer = unit_answer(
                since, entity_id in component.units_seen, state.state, float(shows) if shows is not None else None,
                modes[0], wanted, modes[1], before, float(state.attributes.get("target_temp_step") or 0),
            )
            if answer == "done":
                component.units_seen.add(entity_id)
            elif answer == "kept":
                item["kept"] = float(shows or 0)
                component.units_seen.add(entity_id)
            elif answer == "changed":
                changed.append(entity_id)
            elif answer == "lost":
                lost.append(entity_id)
        return changed, lost

    async def _async_follow_units(self, component: ComponentRuntime, now: datetime) -> None:
        """Someone changed a thermostat or air conditioner: that wins. The others stay in HomeSaldo's hands."""
        if not component.active or not component.snapshot or component.simulation:
            return
        changed, lost = self._look_at_units(component, now)
        if not changed and not lost:
            component.no_answer = component.no_answer and not component.units_seen
            return
        for entity_id in (*changed, *lost):
            component.snapshot.pop(entity_id, None)
            component.units_seen.discard(entity_id)
        component.no_answer = bool(lost)
        component.active = bool(component.snapshot)
        if not component.active:
            component.setpoint_now = component.setpoint_before = None
            component.buffer_on, component.buffer_since = False, None
        if component.ctype == TYPE_HEATPUMP_LOAD:
            await self._async_save_boosts()
        if not changed:
            return
        if not component.active:
            await self._async_hands_off(component, now, "hp_changed" if component.ctype == TYPE_HEATPUMP_LOAD else "climate_changed")
            return
        component.units_left.update(changed)
        component.hands_off_day = now.date().isoformat()
        for entity_id in changed:
            state = self.hass.states.get(entity_id)
            name = str(state.attributes.get("friendly_name") or entity_id) if state is not None else entity_id
            text = reason_text(self.lang, "unit_changed", {"name": name})
            component.history.appendleft(
                {"time": now.isoformat(timespec="seconds"), "on": True, "simulated": False, "reason": text}
            )
            await self._async_logbook(component, text)

    async def _async_heatpump_start(self, component: ComponentRuntime) -> None:
        """Remember the setpoint, then go a little warmer (or cooler) on the sun. The mode stays."""
        boost = float(component.rules.get(RULE_BOOST, 1.0))
        component.snapshot, component.units_seen = {}, set()
        component.asked_at = dt_util.now()
        errors: list[HomeAssistantError] = []
        for entity_id in component.units:
            state = self.hass.states.get(entity_id)
            if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                continue
            before = state.attributes.get("temperature")
            target = heatpump_boost(state.state, float(before) if before is not None else None, boost)
            if target is None or before is None:
                continue
            target = self._within_range(entity_id, target)
            # Written down before asking: whatever happens in between, HomeSaldo knows what to put back.
            component.snapshot[entity_id] = {"before": float(before), "set": target}
            component.active = True
            try:
                await self._async_device("climate", "set_temperature", {"entity_id": entity_id, "temperature": target})
            except NoAnswer as err:
                _LOGGER.debug("%s: %s", component.name, err)
            except HomeAssistantError as err:
                errors.append(err)
                del component.snapshot[entity_id]
        component.active = bool(component.snapshot)
        await self._async_save_boosts()
        if errors and not component.snapshot:
            raise errors[0]

    async def _async_heatpump_restore(self, component: ComponentRuntime) -> None:
        """Back to the setpoint from before, unless someone changed it meanwhile: then that wins."""
        errors: list[HomeAssistantError] = []
        for entity_id, item in list(component.snapshot.items()):
            if self._away(entity_id):
                errors.append(NoAnswer(f"{entity_id}: unavailable"))  # still raised, so remembered
                continue
            if self._still_set(self.hass.states.get(entity_id), item) or (
                entity_id not in component.units_seen and (component.asked_ago(dt_util.now()) or ANSWER_SOON) < ANSWER_SOON
            ):
                try:
                    await self._async_device("climate", "set_temperature", {"entity_id": entity_id, "temperature": item["before"]})
                except HomeAssistantError as err:
                    errors.append(err)
                    continue
            del component.snapshot[entity_id]
            component.units_seen.discard(entity_id)
        component.active = bool(component.snapshot)
        await self._async_save_boosts()
        if errors:
            raise errors[0]

    async def _async_save_boosts(self) -> None:
        boosts = dict(self._undo_boosts)
        for c in self.components.values():
            if c.ctype == TYPE_HEATPUMP_LOAD and c.active:
                boosts.update({entity_id: dict(item) for entity_id, item in c.snapshot.items()})
        await self._boost_store.async_save({"boosts": boosts})

    async def _async_undo_boosts(self) -> None:
        """After a restart: put back thermostats that HomeSaldo had raised, once they are there again."""
        if not self._undo_boosts:
            return
        changed = False
        for entity_id, item in list(self._undo_boosts.items()):
            state = self.hass.states.get(entity_id)
            if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                continue
            if self._still_set(state, item):
                try:
                    await self._async_device("climate", "set_temperature", {"entity_id": entity_id, "temperature": item["before"]})
                except Exception as err:  # noqa: BLE001 - try again next round
                    _LOGGER.debug("Could not put %s back yet: %s", entity_id, err)
                    continue
            del self._undo_boosts[entity_id]
            changed = True
        if changed:
            await self._async_save_boosts()

    def _claim_kw(self, component: ComponentRuntime, now: datetime) -> float:
        """What this appliance takes from the sun for the ones after it."""
        power = float(component.power_kw or 0.0)
        if component.simulation and component.mode != MODE_LEAVE and component.simulated_on:
            would = component.expected_kw
        else:
            would = 0.0
        # HomeSaldo switched it on a moment ago: its meter does not show it yet. Count what it
        # usually uses, or the ones after it would think the same sun is still free and go on too.
        # (A charger is left out: in solar mode it follows the sun by itself.)
        last = component.memory.last_change
        if (
            not component.simulation
            and component.ctype in (TYPE_SWITCH_LOAD, TYPE_CLIMATE_LOAD, TYPE_HEATPUMP_LOAD)
            and (component.active or component.switched_on) and not component.off_pending
            and last is not None and now - last < ANSWER_SOON
        ):
            would = component.expected_kw
        if self.sources.get(CONF_CONTROL_SIGNAL) == "grid_export" and not self._own_load(component):
            # What goes to the grid is what is left after everything that already runs: do not subtract that again.
            return max(0.0, would - power)
        return max(power, would)

    async def async_set_mode(self, component: ComponentRuntime, mode: str, minutes: int | None = None) -> None:
        """Set a mode; with minutes it goes back to automatic by itself after that time."""
        component.mode = mode if mode in component.modes else MODE_AUTO
        component.hands_off_day = None  # a choice in the panel takes over again
        component.units_left = set()
        component.no_answer = False
        if component.mode != MODE_AUTO:
            component.checks = []  # its rules do not apply now
        component.mode_until = (
            dt_util.now() + timedelta(minutes=minutes) if minutes and component.mode != MODE_AUTO else None
        )
        await self.async_evaluate()

    def revert_rule(self, component: ComponentRuntime) -> str:
        """When a manual mode without its own end time goes back to automatic."""
        default = REVERT_UNPLUG if component.ctype == TYPE_EV_LOAD else REVERT_MIDNIGHT
        return str(component.config.get(CONF_REVERT) or default)

    async def _async_expire_modes(self, now: datetime) -> None:
        """Manual modes whose time is up go back to automatic, with a line in the logbook."""
        for component in self.components.values():
            if component.mode_until is None or now < component.mode_until:
                continue
            component.mode_until = None
            if component.mode == MODE_AUTO:
                continue
            component.mode = MODE_AUTO
            text = reason_text(self.lang, "mode_back")
            component.history.appendleft(
                {"time": now.isoformat(timespec="seconds"), "on": bool(self.effective_on(component)), "simulated": False, "reason": text}
            )
            await self._async_logbook(component, text)

    async def async_evaluate(self) -> None:
        """One round: read the sources and decide for every component."""
        async with self._lock:
            if not self.closed:
                await self._async_round()

    async def async_close(self) -> None:
        """Before a reload or removal: let the round of now finish, start no new one, and save."""
        async with self._lock:
            self.closed = True
        try:
            if any(c.ctype == TYPE_HEATPUMP_LOAD and c.active for c in self.components.values()):
                await self._async_save_boosts()
            await self._async_save_running()
            await self.async_save_energy()
        except Exception:  # noqa: BLE001 - not being able to save must not keep HomeSaldo from stopping
            _LOGGER.exception("Could not save everything before stopping")

    async def _async_round(self) -> None:
        self._read_sources()
        now = dt_util.now()
        await self._async_expire_modes(now)
        await self._async_undo_boosts()
        await self._async_refresh_forecast(now)
        self._read_night(now)
        warming_up = dt_util.utcnow() - self.started < WARMUP

        claimed = 0.0
        claimed_by: list[str] = []
        for component in self.ordered():
            component.claimed_before_kw = round(claimed, 3)
            component.claimed_by = list(claimed_by)
            try:
                await self._async_evaluate_one(component, now, warming_up)
            except Exception as err:  # noqa: BLE001 - one appliance must never stop the others
                self._failed(component, "decide for", err)
            take = self._claim_kw(component, now)
            component.claim_kw = round(take, 3)
            if take > 0.01:
                claimed += take
                claimed_by.append(component.name)

        await self._async_flush_morning()
        self._account(now)
        await self._async_save_running()
        self.notify()

    async def _async_notify_phones(self, services: tuple[str, ...] | list[str], message: str, name: str) -> None:
        for service in services:
            domain, _, service_name = str(service).partition(".")
            if domain != "notify" or not service_name or not self.hass.services.has_service("notify", service_name):
                _LOGGER.warning("Notify service %s not found for %s", service, name)
                continue
            try:
                await self.hass.services.async_call(
                    "notify", service_name, {"title": NAME, "message": str(message)}, blocking=False
                )
            except Exception:  # noqa: BLE001 - a phone that is away must not stop the loop
                _LOGGER.exception("Could not send to %s", service)

    async def _async_flush_morning(self) -> None:
        """One morning message per set of phones, also when several appliances have advice."""
        outbox, self._morning_outbox = self._morning_outbox, {}
        for services, items in outbox.items():
            if len(items) == 1:
                message = items[0][0]
            else:
                message = notify_text(
                    self.lang, "morning_many", parts=join_text(" · ", (part for _, part, _ in items), self.lang),
                    forecast=items[0][2],
                )
            await self._async_notify_phones(services, message, ", ".join(part for _, part, _ in items))

    def _running_state(self) -> dict[str, Any]:
        """What must survive a restart or reload, per appliance."""
        state: dict[str, Any] = {}
        for subentry_id, component in self.components.items():
            item: dict[str, Any] = {}
            # The panel's logbook: without this it was empty after every restart or update.
            if component.history:
                item["history"] = [dict(row) for row in component.history]
            if component.profile is not None:
                item["profile"] = asdict(component.profile)
            if component.ctype == TYPE_CLIMATE_LOAD and component.active and component.snapshot:
                item["climate"] = {
                    "snapshot": {entity_id: dict(before) for entity_id, before in component.snapshot.items()},
                    "setpoint_now": component.setpoint_now,
                    "buffer_on": component.buffer_on,
                    "hvac_mode": component.config.get(CONF_HVAC_MODE, HVAC_COOL),
                    "direction": component.direction,
                }
            if component.ctype == TYPE_CLIMATE_LOAD:
                item["hvac"] = component.config.get(CONF_HVAC_MODE, HVAC_COOL)
            if component.ctype == TYPE_SWITCH_LOAD and (component.switched_on or component.off_pending):
                item["switched_on"] = component.switched_on
                item["target"] = component.target_entity
                item["seen_on"] = component.seen_on
                item["off_pending"] = component.off_pending
            if component.ctype == TYPE_EV_LOAD and component.ev_plugged_known is not None:
                item["ev_plugged"] = component.ev_plugged_known
            if component.hands_off_day:
                item["hands_off_day"] = component.hands_off_day
            if component.units_left:
                item["units_left"] = sorted(component.units_left)
            if component.simulation and component.sim_since:
                item["trial"] = {"since": component.sim_since, "decisions": component.sim_decisions, "v": 2}
            memory = component.notify_memory
            if component.ctype == TYPE_NOTIFY_LOAD and memory.day:
                item["notify"] = {
                    "day": memory.day,
                    "ran_today": memory.ran_today,
                    "sent_live": memory.sent_live,
                    "sent_morning": memory.sent_morning,
                    "pressed_at": memory.pressed_at.isoformat() if memory.pressed_at is not None else None,
                }
            if item:
                state[subentry_id] = item
        return state

    def _restore_running(self, stored: dict[str, Any]) -> None:
        """After a restart or reload: carry on with what HomeSaldo had running, as if nothing happened."""
        today = dt_util.now().date().isoformat()
        for subentry_id, item in stored.items():
            component = self.components.get(subentry_id)
            if component is None or not isinstance(item, dict):
                continue
            climate = item.get("climate")
            mode = component.config.get(CONF_HVAC_MODE, HVAC_COOL)
            if (
                component.ctype == TYPE_CLIMATE_LOAD and isinstance(climate, dict) and isinstance(climate.get("snapshot"), dict)
                and climate.get("hvac_mode", mode) == mode
            ):
                # A unit that no longer belongs to this appliance was put back when the settings changed.
                component.snapshot = {
                    str(e): dict(before) for e, before in climate["snapshot"].items()
                    if isinstance(before, dict) and e in component.target_entities
                }
                component.units_seen = set(component.snapshot)
                component.active = bool(component.snapshot)
                if component.auto and climate.get("direction") in (HVAC_COOL, HVAC_HEAT):
                    component.auto_direction = climate["direction"]
                setpoint = climate.get("setpoint_now")
                component.setpoint_now = float(setpoint) if isinstance(setpoint, (int, float)) else None
                component.buffer_on = bool(climate.get("buffer_on")) and component.active
            if component.ctype == TYPE_CLIMATE_LOAD and item.get("hvac", mode) != mode and not component.auto:
                # Changed over between cooling and heating: a limit of 24 °C must not stay behind for heating.
                defaults = {**DEFAULT_RULES[TYPE_CLIMATE_LOAD], **(CLIMATE_HEAT_RULES if mode == HVAC_HEAT else {})}
                component.rules.update({key: defaults[key] for key in CLIMATE_FIXED_RULES})
            if component.ctype == TYPE_SWITCH_LOAD and item.get("target", component.target_entity) == component.target_entity:
                component.switched_on = bool(item.get("switched_on"))
                component.seen_on = component.switched_on and bool(item.get("seen_on", True))
                component.off_pending = bool(item.get("off_pending"))
            if isinstance(item.get("ev_plugged"), bool):
                component.ev_plugged_known = item["ev_plugged"]
            if item.get("hands_off_day") == today:
                component.hands_off_day = today
                component.units_left = {str(e) for e in item.get("units_left") or [] if e in component.target_entities}
            if isinstance(item.get("profile"), dict) and component.profile is None:
                try:
                    component.profile = PowerProfile(**item["profile"])
                except TypeError:
                    pass  # an older shape: learned again tonight
            rows = item.get("history")
            if isinstance(rows, list) and not component.history:
                component.history.extend(row for row in rows[:HISTORY_LENGTH] if isinstance(row, dict))
            trial = item.get("trial")
            if isinstance(trial, dict) and isinstance(trial.get("since"), str):
                component.sim_since = trial["since"]
                component.sim_decisions = int(trial.get("decisions") or 0)
                if not trial.get("v"):
                    # 0.32.0 started every trial on the day of the update; the logbook knows better.
                    since, decisions = _trial_from_history(component)
                    if since is not None and since < component.sim_since:
                        component.sim_since = since
                        component.sim_decisions = max(component.sim_decisions, decisions)
            notify = item.get("notify")
            if component.ctype == TYPE_NOTIFY_LOAD and isinstance(notify, dict) and notify.get("day") == today:
                memory = component.notify_memory
                memory.day = today
                memory.ran_today = bool(notify.get("ran_today"))
                memory.sent_live = bool(notify.get("sent_live"))
                memory.sent_morning = bool(notify.get("sent_morning"))
                memory.pressed_at = dt_util.parse_datetime(str(notify.get("pressed_at") or ""))
        self._running_saved = None  # the first round writes it, with today as the day

    async def _async_save_running(self) -> None:
        state: dict[str, Any] = {"appliances": self._running_state(), "day": dt_util.now().date().isoformat()}
        if self.learned_at is not None:
            state["learned"] = {"at": self.learned_at.isoformat(), "base_kw": self.base_kw, "battery_max": self.battery_max_learned}
        if state == self._running_saved:
            return
        self._running_saved = state
        await self._running_store.async_save(state)

    def _account(self, now: datetime) -> None:
        """Add the time since the last round to today's kWh."""
        last, self._last_account = self._last_account, now
        day = now.date().isoformat()
        if day != self.today.day:
            self.days = [self.today, *self.days][:14]
            self.today = DayLedger(day)
            self.samples = []
        # A meter that is away would make the sum wrong (sun without export looks like use): leave that time out.
        if last is None or not self.sources_complete or (self.solar_kw is None and self.grid_kw is None):
            return
        hours = min((now - last).total_seconds(), 300) / 3600
        if hours <= 0:
            return
        self._sample(now)
        flows = split_flows(self.solar_kw or 0.0, self.grid_kw or 0.0, self.battery_kw or 0.0)
        appliances = [(c.subentry_id, c.power_kw) for c in self.components.values() if c.power_kw is not None and c.power_kw > 0.01]
        # In simulation: what it would have taken extra, so without what it really used already.
        simulated = [
            (c.subentry_id, extra)
            for c in self.ordered()
            if c.simulation and c.mode == MODE_AUTO and c.simulated_on
            and (extra := (c.expected_kw or 0.0) - (c.power_kw or 0.0)) > 0.01
        ]
        spread = self.price_buy - (self.price_sell or 0.0) if self.price_buy is not None else None
        self.today.add(hours, flows, appliances, simulated, spread)
        if self._energy_saved_at is None or now - self._energy_saved_at >= ENERGY_SAVE_EVERY:
            # Written shortly before the next time, or when Home Assistant stops. Asking for it every round would
            # push it forward every time, and then it is never written while Home Assistant runs.
            self._energy_saved_at = now
            self._energy_store.async_delay_save(self._energy_data, ENERGY_SAVE_EVERY.total_seconds() - 60)

    def _sample(self, now: datetime) -> None:
        """Every 5 minutes: sun, house and what each appliance used (or would use)."""
        minute = now.hour * 60 + now.minute
        if self.samples and minute - self.samples[-1]["m"] < 5:
            return
        self.samples.append(
            {
                "m": minute - minute % 5,
                "s": round(self.solar_kw or 0.0, 2),
                "h": round(self.house_kw or 0.0, 2),
                "b": round(self.battery_kw or 0.0, 2),
                "a": {c.subentry_id: round(c.power_kw, 2) for c in self.components.values() if c.power_kw is not None and c.power_kw > 0.01},
                "sim": [c.subentry_id for c in self.components.values() if c.simulation and c.simulated_on],
            }
        )

    def _energy_data(self) -> dict[str, Any]:
        return {
            "today": self.today.to_store(),
            "days": [day.to_store() for day in self.days],
            "samples": {"day": self.today.day, "rows": self.samples},
        }

    async def async_save_energy(self) -> None:
        await self._energy_store.async_save(self._energy_data())

    def energy_dict(self) -> dict[str, Any]:
        """Today and the days before, for the panel."""
        return {"today": self.today.summary(), "days": [day.summary() for day in self.days[:13]]}

    def rename(self, old: str, new: str) -> None:
        """An entity got another id: what HomeSaldo has in hand goes on under the new one."""
        for component in self.components.values():
            component.config = {
                key: new if value == old else [new if item == old else item for item in value] if isinstance(value, list) else value
                for key, value in component.config.items()
            }
            component.snapshot = {new if e == old else e: item for e, item in component.snapshot.items()}
            component.units_left = {new if e == old else e for e in component.units_left}
        self._undo_boosts = {new if e == old else e: item for e, item in self._undo_boosts.items()}

    @property
    def paused_by(self) -> str | None:
        """"switch" when HomeSaldo is off (it touches nothing), else None."""
        return None if self.active else "switch"

    @property
    def holiday_by(self) -> str | None:
        """On holiday: "switch" (HomeSaldo's own), the name of the entity that says so, or None."""
        if self.holiday_on:
            return "switch"
        entity_id = self.sources.get(CONF_PAUSE_ENTITY)
        state = self.hass.states.get(entity_id) if entity_id else None
        if state is not None and state.state in (STATE_ON, "home_away", "away", "vacation"):
            return str(state.attributes.get("friendly_name") or entity_id)
        return None

    def holiday_temp(self, component: ComponentRuntime, direction: str | None = None) -> float:
        """The holiday temperature of an air conditioner, cooling or heating: set, or a safe default."""
        direction = direction or component.direction
        cool = component.config.get(CONF_HOLIDAY_TEMP)
        if direction == HVAC_COOL:
            return float(cool) if cool not in (None, "") else DEFAULT_HOLIDAY_COOL
        heat = component.config.get(CONF_HOLIDAY_HEAT_TEMP)
        if heat not in (None, ""):
            return float(heat)
        if component.auto:
            return DEFAULT_HOLIDAY_HEAT
        # Before 0.36 one field held both; a low number there was meant for heating.
        if cool not in (None, "") and float(cool) <= 23:
            return float(cool)
        return float(component.rules[RULE_SETPOINT])

    def _climate_setpoint(self, component: ComponentRuntime) -> float:
        if component.holiday:
            return self.holiday_temp(component)
        if not component.auto:
            return float(component.rules[RULE_SETPOINT])
        # Never past where the other side starts, or it would heat and cool in turns.
        if component.direction == HVAC_HEAT:
            return min(float(component.rules[RULE_HEAT_SETPOINT]), float(component.rules[RULE_COOL_LIMIT]))
        return max(float(component.rules[RULE_COOL_SETPOINT]), float(component.rules[RULE_HEAT_LIMIT]))

    def _in_hand(self, component: ComponentRuntime) -> bool:
        """Is something on, changed or stopped now because of HomeSaldo?"""
        if component.ctype in (TYPE_CLIMATE_LOAD, TYPE_HEATPUMP_LOAD):
            return component.active
        if component.ctype == TYPE_SWITCH_LOAD:
            return component.switched_on or component.off_pending
        return component.ctype == TYPE_EV_LOAD and component.ev_applied in (EV_STOP, EV_FULL)

    async def _async_put_back(self, component: ComponentRuntime) -> None:
        """One appliance back to how it was without HomeSaldo; a charger to its own solar mode, charging allowed."""
        if component.ctype == TYPE_EV_LOAD:
            await self._async_ev_set(component, EV_SOLAR)
            component.ev_applied = component.ev_action = None
        else:
            await self._async_switch(component, False)

    async def async_put_back_all(self, entry: ConfigEntry | None = None) -> None:
        """Nothing stays on because of HomeSaldo when it, or an appliance, is removed.

        With the entry as it is now: only the appliances that are gone from it, or that got another device.
        """
        now_there = {
            subentry_id: subentry.data for subentry_id, subentry in (entry.subentries.items() if entry is not None else ())
        }
        for component in self.components.values():
            new = now_there.get(component.subentry_id)
            if new is not None:
                same = all(
                    component.config.get(key) == new.get(key)
                    for key in (CONF_TARGET_ENTITY, CONF_HVAC_MODE, CONF_MODE_SELECT, CONF_CHARGE_SWITCH)
                )
                stays = set(new.get(CONF_TARGET_ENTITIES) or []) if same else set()
                if same and set(component.snapshot) <= stays:
                    continue
                if component.ctype == TYPE_CLIMATE_LOAD:
                    component.snapshot = {e: item for e, item in component.snapshot.items() if e not in stays}
            elif component.simulation or component.mode == MODE_LEAVE:
                continue  # it switched nothing here
            if not self._in_hand(component):
                continue
            try:
                await self._async_put_back(component)
            except Exception as err:  # noqa: BLE001 - one failing device must not stop the others
                _LOGGER.warning("Could not put back %s: %s", component.name, err)

    async def _async_release(self, component: ComponentRuntime, now: datetime, key: str) -> bool:
        """HomeSaldo steps back (off, on holiday, to simulation): put back what it switched on itself, once.

        A manual mode is the user's own choice, so that stays as it is (in simulation nothing stays on).
        False when a device did not cooperate.
        """
        if not self._in_hand(component) or (component.mode != MODE_AUTO and key != "sim_put_back"):
            return True
        if key == "holiday_put_back" and component.ctype == TYPE_EV_LOAD and component.ev_applied != EV_STOP:
            return True  # a car that charges for the trip goes on
        if component.ctype == TYPE_SWITCH_LOAD:
            real = self._target_is_on(component)
            if real is None and self._away(component.target_entity):
                return True  # not reachable: as soon as it is back
            if real is False and component.waiting_for_switch(now) is not True:
                component.switched_on = component.seen_on = component.off_pending = False
                return True
            if component.waiting_for_switch(now) is False:
                return True  # asked a moment ago
        again = component.off_pending
        try:
            await self._async_put_back(component)
        except Exception as err:  # noqa: BLE001 - one failing device must not stop the loop
            self._failed(component, "put back", err)
            return False
        component.failing = False
        component.memory.last_change = now
        if again:
            return True  # it did not listen the first time; that is already in the logbook
        text = reason_text(self.lang, key)
        component.history.appendleft({"time": now.isoformat(timespec="seconds"), "on": False, "simulated": False, "reason": text})
        await self._async_logbook(component, text)
        return True

    async def _async_climate_target(self, component: ComponentRuntime) -> None:
        """Running for HomeSaldo: keep the units at the temperature of now (holiday or normal)."""
        if component.ctype != TYPE_CLIMATE_LOAD or not component.active or component.buffer_on or component.simulation:
            return
        want = self._climate_setpoint(component)
        if component.setpoint_now is not None and abs(component.setpoint_now - want) < 0.05:
            return
        await self._async_all_to(component, want)

    async def _async_all_to(self, component: ComponentRuntime, temperature: float) -> None:
        """All units HomeSaldo has running to another temperature."""
        component.setpoint_before, component.setpoint_now = component.setpoint_now, temperature
        component.asked_at = dt_util.now()
        component.units_seen = set()
        for entity_id, item in component.snapshot.items():
            item.pop("kept", None)
            try:
                await self._async_device(
                    "climate", "set_temperature", {"entity_id": entity_id, "temperature": self._within_range(entity_id, temperature)}
                )
            except Exception as err:  # noqa: BLE001 - one unit failing must not stop the others
                _LOGGER.warning("Could not set %s: %s", entity_id, err)

    async def _async_evaluate_one(self, component: ComponentRuntime, now: datetime, warming_up: bool) -> None:
        """Decide for one appliance, with what the ones before it left over."""
        paused = self.paused_by
        holiday = self.holiday_by
        component.holiday = holiday if holiday is not None and component.config.get(CONF_HOLIDAY_KEEP) else None
        component.checks = []
        if component.simulation and component.sim_since is None:
            # A trial that started before HomeSaldo kept count: from the logbook, or else from today.
            since, decisions = _trial_from_history(component)
            component.sim_since = since or now.date().isoformat()
            component.sim_decisions = decisions
        if component.simulation:
            await self._async_release(component, now, "sim_put_back")
        if paused is not None or (holiday is not None and component.holiday is None):
            key = "paused" if paused is not None else "holiday_left"
            component.simulated_on = None
            if not await self._async_release(component, now, "off_put_back" if paused is not None else "holiday_put_back"):
                return  # the card says what went wrong; next round again
            component.last_decision = Decision(None, key, {"name": paused or holiday})
            component.reason = reason_text(self.lang, key, {"name": paused or holiday})
            if component.ctype == TYPE_NOTIFY_LOAD:
                component.notify_busy = self._notify_busy(component)
            return
        signal = round(self.signal_kw - component.claimed_before_kw, 3) if self.signal_kw is not None else None
        # What the appliances above take can use up the sun, but never make it less than nothing.
        if signal is not None and component.claimed_before_kw > 0:
            signal = max(signal, min(self.signal_kw or 0.0, 0.0))
        if component.ctype == TYPE_NOTIFY_LOAD:
            await self._async_notify_one(component, now, signal, warming_up)
            self._set_notify_checks(component, now)
            return
        if component.ctype == TYPE_EV_LOAD:
            self._read_ev(component, now)
            ev_decision = self._cheap_ev(component, decide_ev(
                now, component.mode, component.ev_plugged, component.ev_level,
                component.ev_forecast, component.ev_rules(), component.ev_car_sun,
            ))
            if warming_up and not ev_decision.manual:
                component.reason = reason_text(self.lang, "warmup")
                component.last_decision = Decision(None, "warmup")
                return
            await self._async_apply_ev(component, ev_decision, now)
            self._set_ev_checks(component, signal)
            return
        if component.hands_off_day is not None and component.hands_off_day != now.date().isoformat():
            component.hands_off_day, component.units_left = None, set()
        if not warming_up:
            if component.ctype in (TYPE_CLIMATE_LOAD, TYPE_HEATPUMP_LOAD):
                await self._async_follow_units(component, now)
            if component.ctype == TYPE_SWITCH_LOAD and not await self._async_follow_switch(component, now):
                return
        if (
            component.hands_off_day is not None
            and not component.units_left
            and component.mode == MODE_AUTO
            and not component.simulation
            and component.ctype in (TYPE_SWITCH_LOAD, TYPE_CLIMATE_LOAD, TYPE_HEATPUMP_LOAD)
            and not self._effective_on(component)
        ):
            component.last_decision = Decision(None, "hands_off")
            component.reason = reason_text(self.lang, "hands_off")
            return
        component.extra_reason = ""
        # In simulation the load does not really switch, so HomeSaldo
        # remembers what it would be and decides from there.
        is_on = self._effective_on(component)
        decision = self._decide(component, now, is_on, signal)
        if component.off_pending and is_on and decision.target_on is not False:
            # It never went off, and by now it may stay on: HomeSaldo has it on, as before.
            component.switched_on, component.seen_on, component.off_pending, component.no_answer = True, True, False, False
        if warming_up and not decision.manual:
            component.reason = reason_text(self.lang, "warmup")
            component.last_decision = Decision(None, "warmup")
            return
        await self._async_apply(component, decision, is_on, now)
        self._set_checks(component, now, is_on, signal)
        if component.extra_reason and decision.target_on is True:
            component.reason += " " + component.extra_reason
        if component.no_answer and not component.failing:
            component.reason += reason_text(self.lang, "no_answer")
        if component.ctype == TYPE_CLIMATE_LOAD:
            await self._async_buffer(component, signal, now)
            await self._async_climate_target(component)
        if component.auto and self._effective_on(component):
            component.reason += reason_text(
                self.lang, f"auto_{component.direction}", {"temp": self._climate_setpoint(component)}
            )
        if component.holiday:
            if component.ctype != TYPE_CLIMATE_LOAD:
                component.reason += reason_text(self.lang, "holiday_keep")
            else:
                buffer = "_buffer" if float(component.config.get(CONF_BUFFER_DEGREES) or 0) > 0 else ""
                if component.auto:
                    _coldest, _warmest, low, high = self._auto_range(component)
                    component.reason += reason_text(self.lang, "holiday_auto" + buffer, {"heat": low, "cool": high})
                else:
                    key = "holiday_heat" if component.direction == HVAC_HEAT else "holiday_cool"
                    component.reason += reason_text(self.lang, key + buffer, {"temp": self.holiday_temp(component)})
        if component.ctype == TYPE_HEATPUMP_LOAD and self._effective_on(component):
            state = next((self.hass.states.get(e) for e in component.target_entities if self.hass.states.get(e)), None)
            sign = "−" if state is not None and state.state == "cool" else "+"
            component.reason += reason_text(self.lang, "hp_boosted", {"sign": sign, "boost": float(component.rules.get(RULE_BOOST, 1.0))})

    def take_over(self, component: ComponentRuntime) -> None:
        """Going live: a switch that is on already is HomeSaldo's from here, or nobody would ever switch it off.

        Only at that moment. Switching it on yourself afterwards wins, as always.
        """
        if (
            component.ctype != TYPE_SWITCH_LOAD or component.mode != MODE_AUTO or self._target_is_on(component) is not True
            or self.paused_by is not None or self.holiday_by is not None
        ):
            return
        component.switched_on, component.seen_on, component.off_pending = True, True, False
        component.hands_off_day = None
        component.memory.last_change = component.memory.below_since = None

    async def _async_follow_switch(self, component: ComponentRuntime, now: datetime) -> bool:
        """What the switch shows against what HomeSaldo asked of it. False: someone else has it on, leave it alone."""
        real = self._target_is_on(component)
        mine = not component.simulation and component.mode == MODE_AUTO
        if real:
            if component.switched_on and not component.off_pending:
                component.seen_on, component.no_answer = True, False
            elif component.off_pending and component.waiting_for_switch(now) is None:
                # Still on after a while: when the rules still say off, they ask again now.
                component.no_answer = True
                component.memory.below_since = now - component.switch_rules().off_delay
                component.memory.last_change = None
            elif not component.switched_on and not component.off_pending and mine:
                # Someone else turned it on (you, a schedule, another automation): HomeSaldo leaves it alone
                # until it is off again. It only switches off what it switched on itself.
                component.last_decision = Decision(None, "someone_else_on")
                component.reason = reason_text(self.lang, "someone_else_on")
                return False
            return True
        if real is False and component.waiting_for_switch(now) is not True:
            touched = component.switched_on and component.seen_on and not component.off_pending and not component.came_back_off
            component.no_answer = (component.switched_on and not component.seen_on) or (component.no_answer and not component.off_pending)
            component.switched_on = component.seen_on = component.off_pending = component.came_back_off = False
            if touched and mine:
                # HomeSaldo had it on and someone switched it off: not on again today.
                await self._async_hands_off(component, now, "you_off")
        return True

    async def _async_buffer(self, component: ComponentRuntime, signal: float | None, now: datetime) -> None:
        """With a lot of sun, heat or cool a little further; back when the sun drops.

        The house stores the extra warmth or cold, like a battery. Only while
        HomeSaldo itself has the units running.
        """
        degrees = float(component.config.get(CONF_BUFFER_DEGREES) or 0)
        running = component.active or (component.simulation and bool(component.simulated_on))
        # On holiday only the holiday temperature: no extra degrees.
        if degrees <= 0 or component.mode != MODE_AUTO or not running or signal is None or component.holiday:
            component.buffer_on, component.buffer_since = False, None
            return
        above = float(component.rules.get(RULE_BUFFER_ABOVE, 5.0))
        heat = component.direction == HVAC_HEAT
        base = self._climate_setpoint(component)
        target = base + degrees if heat else base - degrees
        if signal >= above:
            component.buffer_since = component.buffer_since or now
            if not component.buffer_on and now - component.buffer_since >= timedelta(minutes=10):
                await self._async_buffer_set(component, True, target, signal, now)
        elif signal < above - 1.0:
            component.buffer_since = None
            if component.buffer_on:
                await self._async_buffer_set(component, False, base, signal, now)
        if component.buffer_on:
            component.reason += reason_text(
                self.lang, "buffer_on", {"sign": "+" if heat else "−", "degrees": degrees, "temp": target}
            )

    async def _async_buffer_set(
        self, component: ComponentRuntime, on: bool, temperature: float, signal: float, now: datetime
    ) -> None:
        component.buffer_on = on
        simulated = component.simulation
        if not simulated:
            await self._async_all_to(component, temperature)
        key = "buffer_start" if on else "buffer_stop"
        text = reason_text(self.lang, key, {"signal": signal, "temp": temperature})
        if simulated:
            text = reason_text(self.lang, "sim_note") + text
        component.history.appendleft({"time": now.isoformat(timespec="seconds"), "on": True, "simulated": simulated, "reason": text})
        await self._async_logbook(component, text)

    async def _async_notify_one(
        self, component: ComponentRuntime, now: datetime, signal: float | None, warming_up: bool
    ) -> None:
        """Washer, dryer: tell people when the sun is there; never switch anything."""
        component.notify_busy = self._notify_busy(component)
        memory = component.notify_memory
        memory.new_day(now.date().isoformat())
        window_start = _parse_time(component.config.get(CONF_WINDOW_START), DEFAULT_WINDOW_START)
        window_end = _parse_time(component.config.get(CONF_WINDOW_END), DEFAULT_WINDOW_END)
        if not warming_up:
            await self._async_notify_morning(component, now, window_end)
        if component.remote:
            await self._async_remote_start(component, now, signal, warming_up, window_start, window_end)
            return
        send, key, args = decide_notify(
            now,
            component.mode,
            component.notify_busy,
            signal,
            float(component.rules[RULE_ON_ABOVE]),
            timedelta(minutes=float(component.rules[RULE_STEADY])),
            window_start,
            window_end,
            memory,
        )
        component.last_decision = Decision(None, key, args)
        if send and warming_up:
            memory.sent_live = False
            component.reason = reason_text(self.lang, "warmup")
            return
        if send:
            # Battery first also holds back the "now is a good moment" message.
            block = self._battery_first_block(component, now)
            if block is not None:
                memory.sent_live = False
                component.last_decision = block
                component.reason = reason_text(self.lang, block.reason, block.args)
                return
        component.reason = self._sentence(component, component.last_decision)
        if send:
            await self._async_send(component, notify_text(self.lang, "live", name=component.name, signal=signal or 0.0), now)

    def _remote_ready(self, component: ComponentRuntime) -> bool | None:
        """May it be started now? From its Remote Start sensor; None when it does not say."""
        sensor = component.config.get(CONF_READY_SENSOR)
        state = self.hass.states.get(sensor) if sensor else None
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None if not sensor else False
        return state.state == STATE_ON

    async def _async_remote_start(
        self,
        component: ComponentRuntime,
        now: datetime,
        signal: float | None,
        warming_up: bool,
        window_start: time,
        window_end: time,
    ) -> None:
        """A washer you made ready: HomeSaldo presses start on the sun, at the latest at a set time.

        It never stops a program, and starting it yourself (on the machine, or with Start now) always works.
        """
        memory = component.notify_memory
        component.remote_ready = self._remote_ready(component)
        raw_latest = component.config.get(CONF_LATEST_START)
        latest = dt_util.parse_time(str(raw_latest)) if raw_latest else None
        pressed_before = memory.pressed_at
        press, key, args = decide_remote_start(
            now,
            component.mode,
            component.notify_busy,
            component.remote_ready,
            signal,
            float(component.rules[RULE_ON_ABOVE]),
            timedelta(minutes=float(component.rules[RULE_STEADY])),
            window_start,
            window_end,
            latest,
            memory,
        )
        component.last_decision = Decision(None, key, args)
        if key == "rs_not_ready" and component.mode == MODE_AUTO:
            # Not made ready: then it is a notification appliance after all, once a day "now is a good moment".
            await self._async_remote_hint(component, now, signal, warming_up, window_start, window_end)
            return
        if press and (warming_up and key != "rs_start_now"):
            memory.pressed_at = pressed_before
            component.reason = reason_text(self.lang, "warmup")
            return
        if press and key == "rs_start_sun":
            # Battery first holds back a start on the sun, not Start now or the latest start time.
            block = self._battery_first_block(component, now)
            if block is not None:
                memory.pressed_at = pressed_before
                component.last_decision = block
                component.reason = reason_text(self.lang, block.reason, block.args)
                return
        component.reason = reason_text(self.lang, key, args) if press else self._sentence(component, component.last_decision)
        if not press:
            return
        simulated = component.simulation
        if not simulated:
            entity_id = str(component.config.get(CONF_START_ENTITY))
            domain = entity_id.split(".", 1)[0]
            service = {"button": "press", "input_button": "press"}.get(domain, "turn_on")
            try:
                await self._async_device(domain, service, {"entity_id": entity_id})
            except NoAnswer as err:
                _LOGGER.debug("%s: %s", component.name, err)  # pressed; whether it runs shows by itself
            except HomeAssistantError as err:
                # Not started after all: try again next round, instead of waiting for a program that never began.
                memory.pressed_at = pressed_before
                if not component.failing:
                    _LOGGER.warning("%s: could not start %s: %s", component.name, entity_id, err)
                component.failing = True
                component.reason = reason_text(self.lang, "rs_failed", {"error": str(err)})
                return
            component.failing = False
        message_key = {"rs_start_now": "rs_started_now", "rs_start_latest": "rs_started_latest"}.get(key, "rs_started_sun")
        message = notify_text(self.lang, message_key, name=component.name, signal=signal or 0.0, time=latest or now.time())
        if simulated:
            # Nothing pressed and nothing sent: only written down what it would do.
            text = notify_text(self.lang, "simulated_start") + message
            component.reason = notify_text(self.lang, "simulated_start") + component.reason
            component.history.appendleft({"time": now.isoformat(timespec="seconds"), "on": True, "simulated": True, "reason": text})
            await self._async_logbook(component, text)
        else:
            await self._async_send(component, message, now)
        if component.mode == MODE_ON:
            # Start now is once: afterwards it is automatic again.
            component.mode = MODE_AUTO
            component.mode_until = None

    async def _async_remote_hint(
        self, component: ComponentRuntime, now: datetime, signal: float | None, warming_up: bool, window_start: time, window_end: time
    ) -> None:
        """A washer that was not made ready gets the usual message when the sun is there, with how to let HomeSaldo start it."""
        memory = component.notify_memory
        send, _key, _args = decide_notify(
            now,
            MODE_AUTO,
            component.notify_busy,
            signal,
            float(component.rules[RULE_ON_ABOVE]),
            timedelta(minutes=float(component.rules[RULE_STEADY])),
            window_start,
            window_end,
            memory,
        )
        component.reason = reason_text(self.lang, "rs_not_ready_sent" if memory.sent_live else "rs_not_ready")
        if not send:
            return
        if warming_up or self._battery_first_block(component, now) is not None:
            memory.sent_live = False
            component.reason = reason_text(self.lang, "rs_not_ready")
            return
        await self._async_send(component, notify_text(self.lang, "live_ready", name=component.name, signal=signal or 0.0), now)

    async def _async_notify_morning(self, component: ComponentRuntime, now: datetime, until: time) -> None:
        """Once a day: when the sun will probably be enough today."""
        memory = component.notify_memory
        morning = _parse_time(component.config.get(CONF_MORNING_TIME), DEFAULT_MORNING_TIME)
        if (
            memory.sent_morning
            or component.mode != MODE_AUTO
            or not component.config.get(CONF_MORNING, True)
            or not (morning <= now.time() < until or until == time(0, 0) and now.time() >= morning)
        ):
            return
        memory.sent_morning = True
        explain = self.notify_explain(component)
        forecast = explain["forecast"]
        window = explain["window"]
        if forecast is None:
            component.notify_window = None
            return
        if window is None:
            component.notify_window = None
            text = notify_text(self.lang, "no_window", name=component.name, forecast=forecast)
            component.history.appendleft(
                {"time": now.isoformat(timespec="seconds"), "on": False, "simulated": component.simulation, "reason": text}
            )
            return
        start, end = window
        component.notify_window = f"{start:%H:%M}–{end:%H:%M}"
        part = notify_text(self.lang, "morning_part", name=component.name, start=start.time(), end=end.time())
        await self._async_send(
            component,
            notify_text(self.lang, "morning", name=component.name, start=start.time(), end=end.time(), forecast=forecast),
            now,
            morning=(part, forecast),
        )

    def notify_explain(self, component: ComponentRuntime) -> dict[str, Any]:
        """How the morning advice is worked out, in numbers and in one sentence."""
        need = component.profile.high_kw if component.profile is not None else component.nominal_kw
        base = self.base_kw or 0.3
        run = float(component.config.get(CONF_RUN_HOURS) or 2)
        forecast = self._read_float(component.config.get(CONF_FORECAST_TODAY))
        if forecast is None:
            forecast = self._forecast_total()
        window = self.solar_plan(need, run * 0.75) if self.forecast_hours else None
        args = {"name": component.name, "forecast": forecast if forecast is not None else 0.0, "need": need, "base": base}
        if forecast is None and not self.forecast_hours:
            key = "morning_no_forecast"
        elif window is None:
            key = "morning_none"
        else:
            key = "morning_window"
            args.update(start=window[0].time(), end=window[1].time())
        source = "morning_source_energy" if self.forecast_source == "energy" else "morning_source_estimate"
        text = explain_text(self.lang, key, **args) + " " + explain_text(self.lang, source)
        return {"forecast": forecast, "window": window, "text": text}

    async def _async_send(
        self, component: ComponentRuntime, message: str, now: datetime, morning: tuple[str, float] | None = None
    ) -> None:
        """Send to the chosen phones; in simulation only write down what would be sent.

        Morning advice waits until the end of the round, so several appliances share one message.
        """
        simulated = component.simulation
        if simulated:
            text = notify_text(self.lang, "simulated") + message
        else:
            text = notify_text(self.lang, "sent") + message
            services = tuple(component.config.get(CONF_NOTIFY_SERVICES) or self.sources.get(CONF_NOTIFY_DEFAULT) or [])
            if morning is not None:
                self._morning_outbox.setdefault(services, []).append((message, morning[0], morning[1]))
            else:
                await self._async_notify_phones(services, message, component.name)
        component.history.appendleft(
            {"time": now.isoformat(timespec="seconds"), "on": True, "simulated": simulated, "reason": text}
        )
        await self._async_logbook(component, text)

    def _sentence(self, component: ComponentRuntime, decision: Decision) -> str:
        """The reason. When others go first: how much of the sun is left for it, and who has the rest."""
        component.note = ""
        if decision.manual or component.claimed_before_kw < 0.05 or decision.args.get("signal") is None:
            return reason_text(self.lang, decision.reason, decision.args)
        key = "after_higher" if len(component.claimed_by) > 1 else "after_higher_one"
        component.note = reason_text(self.lang, key, {"names": ", ".join(component.claimed_by), "used": component.claimed_before_kw})
        return reason_text(self.lang, decision.reason, {**decision.args, "left": True}) + component.note

    async def _async_apply(
        self, component: ComponentRuntime, decision: Decision, is_on: bool | None, now: datetime
    ) -> None:
        text = self._sentence(component, decision)
        component.last_decision = decision

        if decision.target_on is None or decision.target_on == is_on:
            component.reason = text
            if not (component.simulation and component.mode != MODE_LEAVE):
                component.simulated_on = None
            return

        # In simulation nothing is switched, also not by a manual mode.
        simulated = component.simulation
        if not simulated and component.ctype == TYPE_SWITCH_LOAD and is_on is None:
            # A command to a device that is away goes nowhere: wait until it is back.
            component.last_decision = Decision(None, "target_unavailable", manual=decision.manual)
            component.reason = reason_text(self.lang, "target_unavailable")
            return
        # The same command once more, because the device did not respond: one line in the logbook, not one per try.
        repeat = component.no_answer and bool(component.history) and component.history[0].get("on") == decision.target_on
        if simulated:
            component.simulated_on = decision.target_on
            text = simulation_prefix(self.lang, decision.target_on) + text
        else:
            component.simulated_on = None
            try:
                await self._async_switch(component, decision.target_on)
            except Exception as err:  # noqa: BLE001 - one failing device must not stop the loop
                self._failed(component, "switch", err)
                return
            component.failing = False

        component.memory.last_change = now
        component.memory.below_since = None
        component.reason = text
        if repeat:
            component.history[0]["time"] = now.isoformat(timespec="seconds")
            return
        component.history.appendleft(
            {"time": now.isoformat(timespec="seconds"), "on": decision.target_on, "simulated": simulated, "reason": text}
        )
        await self._async_logbook(component, text)

    async def _async_apply_ev(self, component: ComponentRuntime, decision: EvDecision, now: datetime) -> None:
        """Simulate or really set the charger; only when the wanted action changes."""
        text = reason_text(self.lang, decision.reason, {**decision.args, "unit": component.level_unit})
        if component.ev_level_age is not None and "level" in decision.args:
            text += reason_text(self.lang, "ev_last_known", {"age": _age_text(self.lang, component.ev_level_age)})
        component.last_decision = Decision(None, decision.reason, decision.args, decision.manual)
        action = decision.action
        simulated = component.simulation
        if decision.reason == "ev_leave" and not simulated and component.ev_applied == EV_STOP:
            # Left alone from now on, so not left behind with charging blocked by HomeSaldo.
            try:
                await self._async_put_back(component)
            except Exception as err:  # noqa: BLE001 - next round again
                self._failed(component, "put back", err)
                return
            component.failing = False
        if component.ev_sync and not simulated and action is not None and action == component.ev_applied:
            try:
                await self._async_ev_set(component, action)
            except Exception as err:  # noqa: BLE001 - next round again
                self._failed(component, "set the charger of", err)
                return
            component.failing = False
        component.ev_sync = False
        if action is None or action == (component.ev_action if simulated else component.ev_applied):
            if action is not None:
                component.ev_action = action
            component.reason = text
            return

        # Real and simulated changes each keep their own pace.
        gap = timedelta(minutes=float(component.config.get(CONF_MIN_ON_MINUTES, DEFAULT_MIN_ON_MINUTES)))
        last = component.memory.last_change if simulated else component.ev_applied_at
        since = now - last if last else None
        if not decision.manual and since is not None and since < gap:
            minutes = max(1, int((gap - since).total_seconds() // 60))
            component.reason = reason_text(self.lang, "ev_wait", {"minutes": minutes})
            return

        if simulated:
            text = ev_simulation_prefix(self.lang, action) + text
        else:
            try:
                await self._async_ev_set(component, action)
            except Exception as err:  # noqa: BLE001 - one failing device must not stop the loop
                self._failed(component, "set the charger of", err)
                return
            component.failing = False
            component.ev_applied = action
            component.ev_applied_at = now
        component.ev_action = action
        component.memory.last_change = now
        component.reason = text
        component.history.appendleft(
            {"time": now.isoformat(timespec="seconds"), "on": action != EV_STOP, "simulated": simulated, "reason": text}
        )
        await self._async_logbook(component, text)

    async def _async_ev_set(self, component: ComponentRuntime, action: str) -> None:
        """Choose the charger's mode and allow or stop charging."""
        select = component.config.get(CONF_MODE_SELECT)
        switch = component.config.get(CONF_CHARGE_SWITCH)

        async def choose(option: str) -> None:
            state = self.hass.states.get(select) if select else None
            if select and (state is None or state.state != option):
                await self._async_device("select", "select_option", {"entity_id": select, "option": option})

        async def charge(turn_on: bool) -> None:
            state = self.hass.states.get(switch) if switch else None
            if switch and (state is None or (state.state == STATE_ON) != turn_on):
                await self._async_device("switch", "turn_on" if turn_on else "turn_off", {"entity_id": switch})

        solar = component.config.get(CONF_SOLAR_OPTION) or DEFAULT_SOLAR_OPTION
        if action == EV_STOP:
            if switch:
                await charge(False)
            else:
                await choose(solar)
            return
        full = component.config.get(CONF_FULL_OPTION) or DEFAULT_FULL_OPTION
        await choose(full if action == EV_FULL else solar)
        await charge(True)

    async def _async_switch(self, component: ComponentRuntime, turn_on: bool) -> None:
        """Really switch the component."""
        if component.ctype == TYPE_HEATPUMP_LOAD:
            if turn_on:
                await self._async_heatpump_start(component)
            else:
                await self._async_heatpump_restore(component)
            return
        if component.ctype == TYPE_CLIMATE_LOAD:
            if turn_on:
                await self._async_climate_start(component)
            else:
                await self._async_climate_restore(component)
            return
        domain = component.target_entity.split(".", 1)[0]
        # Written down before asking, because the answer may come before the call is done. When the call
        # fails it stays written down: a switch that does react after all is HomeSaldo's, not someone else's.
        component.came_back_off = False
        component.asked_at = dt_util.now()
        if turn_on:
            component.switched_on, component.seen_on, component.off_pending = True, False, False
        else:
            component.off_pending = self._target_is_on(component) is not False
            component.switched_on = component.seen_on = False
        try:
            await self._async_device(domain, "turn_on" if turn_on else "turn_off", {"entity_id": component.target_entity})
        except Exception:
            component.asked_at = None  # nothing to wait for: again next round
            raise

    async def _async_climate_start(self, component: ComponentRuntime) -> None:
        """Remember how each unit was, then cool or heat at the setpoint."""
        hvac_mode = component.direction
        setpoint = self._climate_setpoint(component)
        component.setpoint_now, component.setpoint_before = setpoint, None
        component.snapshot, component.units_seen = {}, set()
        component.asked_at = dt_util.now()
        errors: list[HomeAssistantError] = []
        for entity_id in component.units:
            state = self.hass.states.get(entity_id)
            if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
                continue
            # Written down before asking: whatever happens in between, HomeSaldo knows what to put back.
            component.snapshot[entity_id] = {"hvac_mode": state.state, "temperature": state.attributes.get("temperature")}
            component.active = True
            changed = False
            try:
                if state.state != hvac_mode:
                    # Not every integration switches the mode from set_temperature (generic_thermostat
                    # ignores the hvac_mode there), so the mode goes first, on its own.
                    await self._async_device("climate", "set_hvac_mode", {"entity_id": entity_id, "hvac_mode": hvac_mode})
                    changed = True
                await self._async_device(
                    "climate",
                    "set_temperature",
                    {"entity_id": entity_id, "temperature": self._within_range(entity_id, setpoint), "hvac_mode": hvac_mode},
                )
            except HomeAssistantError as err:
                # The others go on. Only units that did or may have changed are put back later.
                errors.append(err)
                if not changed and not isinstance(err, NoAnswer):
                    del component.snapshot[entity_id]
        component.active = bool(component.snapshot)
        if errors and not component.snapshot:
            raise errors[0]

    async def _async_climate_restore(self, component: ComponentRuntime) -> None:
        """Put each unit back the way it was before HomeSaldo started."""
        errors: list[HomeAssistantError] = []
        for entity_id, before in list(component.snapshot.items()):
            if self._away(entity_id):
                errors.append(NoAnswer(f"{entity_id}: unavailable"))
                continue
            mode = before.get("hvac_mode") or "off"
            temperature = before.get("temperature")
            now_state = self.hass.states.get(entity_id)
            try:
                if mode == "off":
                    if temperature is not None:
                        # Its own temperature first, for when you switch it on yourself. Off matters most, so that always follows.
                        try:
                            await self._async_device("climate", "set_temperature", {"entity_id": entity_id, "temperature": temperature})
                        except HomeAssistantError as err:
                            _LOGGER.debug("%s kept its temperature: %s", entity_id, err)
                    await self._async_device("climate", "set_hvac_mode", {"entity_id": entity_id, "hvac_mode": "off"})
                else:
                    if temperature is None or (now_state is not None and now_state.state != mode):
                        # Same as at the start: the mode on its own first, for units that ignore it below.
                        await self._async_device("climate", "set_hvac_mode", {"entity_id": entity_id, "hvac_mode": mode})
                    if temperature is not None:
                        await self._async_device(
                            "climate", "set_temperature", {"entity_id": entity_id, "temperature": temperature, "hvac_mode": mode}
                        )
            except HomeAssistantError as err:
                errors.append(err)
                continue
            del component.snapshot[entity_id]
            component.units_seen.discard(entity_id)
        if errors:
            # The ones that failed stay remembered, so the next round puts them back too.
            raise errors[0]
        component.active = False
        component.setpoint_now = component.setpoint_before = None
        component.buffer_on, component.buffer_since = False, None

    async def _async_learn_job(self, _now: datetime | None = None) -> None:
        try:
            await self.async_learn()
        except Exception:  # noqa: BLE001 - learning is a nice-to-have, never fatal
            _LOGGER.exception("Could not learn power profiles")

    def _house_entity_id(self) -> str | None:
        return er.async_get(self.hass).async_get_entity_id(
            "sensor", DOMAIN, f"{self.entry.entry_id}_house_power"
        )

    async def async_learn(self) -> None:
        """Learn from the recorder what each appliance and the house use."""
        house = self._house_entity_id()
        battery = self.sources.get(CONF_BATTERY_POWER)
        wanted = {entity_id for c in self.components.values() for entity_id in c.power_sensors}
        if house:
            wanted.add(house)
        if battery:
            wanted.add(battery)
        if not wanted:
            return
        end = dt_util.utcnow()
        series = await self._async_history(sorted(wanted), end - timedelta(days=PROFILE_DAYS), end)
        end_ts = end.timestamp()
        for component in self.components.values():
            parts = [series.get(entity_id, []) for entity_id in component.power_sensors]
            parts = [rows for rows in parts if rows]
            component.profile = learn_profile(combine_series(parts), end_ts, RUNNING_KW) if parts else None
        if house and series.get(house):

            def at_night(ts: float) -> bool:
                return 1 <= dt_util.as_local(datetime.fromtimestamp(ts, UTC)).hour < 5

            # What the house uses at night without HomeSaldo's own appliances: a car charging
            # at night or a heat pump would otherwise count as "the house" all day.
            measured = sorted({entity_id for c in self.components.values() for entity_id in c.power_sensors})
            rest = rest_of_house(series[house], [series.get(entity_id, []) for entity_id in measured])
            self.base_kw = base_load_kw(rest, end_ts, at_night)
        if battery and series.get(battery):
            # The most it charges with: almost the highest charging power of the last days.
            sign = 1.0 if self.sources.get(CONF_BATTERY_CHARGE_POSITIVE, True) else -1.0
            rows = series[battery]
            pairs = [
                (sign * kw, (rows[i + 1][0] if i + 1 < len(rows) else end_ts) - ts)
                for i, (ts, kw) in enumerate(rows)
                if sign * kw > 0.05
            ]
            top = weighted_quantile(pairs, 0.99)
            self.battery_max_learned = round(top, 1) if top else None
        self.learned_at = end
        self.notify()

    async def _async_restore_levels(self) -> None:
        if "recorder" not in self.hass.config.components:
            return
        from homeassistant.components.recorder import get_instance, history

        end = dt_util.utcnow()
        for component in self.components.values():
            sensor = component.config.get(CONF_LEVEL_SENSOR)
            if component.ctype != TYPE_EV_LOAD or not sensor or component.ev_known_at is not None:
                continue
            try:
                states = await get_instance(self.hass).async_add_executor_job(
                    partial(
                        history.get_significant_states, self.hass, end - timedelta(days=2), end, [sensor],
                        significant_changes_only=False, no_attributes=True,
                    )
                )
            except Exception:  # noqa: BLE001 - only a better start, never required
                _LOGGER.debug("Could not read the history of %s", sensor, exc_info=True)
                continue
            for state in reversed(states.get(sensor, [])):
                value = reading(state.state)
                if value is None:
                    continue
                component.ev_known_level = value
                component.ev_known_at = dt_util.as_local(state.last_updated)
                break

    async def _async_history(self, entity_ids: list[str], start: datetime, end: datetime) -> dict[str, Series]:
        """Power history from the recorder, in kW. Empty when there is no recorder."""
        if "recorder" not in self.hass.config.components:
            return {}
        from homeassistant.components.recorder import get_instance, history

        # The compact form (plain values and timestamps, no State objects): 14 days of a P1 meter
        # that reports every few seconds are hundreds of thousands of rows, too heavy for a small box.
        states = await get_instance(self.hass).async_add_executor_job(
            partial(
                history.get_significant_states,
                self.hass,
                start,
                end,
                entity_ids,
                significant_changes_only=False,
                minimal_response=True,
                no_attributes=True,
                compressed_state_format=True,
            )
        )
        result: dict[str, Series] = {}
        for entity_id, rows in states.items():
            current = self.hass.states.get(entity_id)
            factor = kw_factor(current.attributes.get("unit_of_measurement") if current else None)
            if factor is None:
                continue
            series: Series = []
            for row in rows:
                if isinstance(row, dict):
                    ts, text = row.get("lu") or row.get("lc"), row.get("s")
                else:
                    ts, text = row.last_updated.timestamp(), row.state
                if ts is None:
                    continue
                value = reading(text)
                series.append((float(ts), value * factor if value is not None else 0.0))
            result[entity_id] = series
        return result

    def suggestion(self, component: ComponentRuntime) -> dict[str, float] | None:
        """Suggested thresholds, from the learned profile or the fixed power."""
        if component.profile is not None:
            return self.suggestion_for(component.profile.typical_kw, component.profile.high_kw)
        if not component.power_sensors:
            return self.suggestion_for(component.nominal_kw, component.nominal_kw)
        return None

    def suggestion_for(self, typical_kw: float, high_kw: float) -> dict[str, float]:
        signal = self.sources.get(CONF_CONTROL_SIGNAL, SIGNAL_SOLAR_POWER)
        on_above, off_below = suggest_thresholds(signal, self.base_kw, typical_kw, high_kw)
        return {RULE_ON_ABOVE: on_above, RULE_OFF_BELOW: off_below}

    def profile_dict(self, component: ComponentRuntime) -> dict[str, Any] | None:
        return asdict(component.profile) if component.profile else None

    async def _async_logbook(self, component: ComponentRuntime, text: str) -> None:
        if component.simulation and component.history and component.history[0].get("simulated"):
            component.sim_decisions += 1
        if not self.hass.services.has_service("logbook", "log"):
            return
        await self.hass.services.async_call(
            "logbook",
            "log",
            {"name": f"{NAME} {component.name}", "message": str(text), "domain": DOMAIN},
            blocking=False,
        )

    def saved_today(self) -> float | None:
        """An indication in money: the own sun that went into the live appliances, times what it was worth.

        Unknown without a price. Appliances in simulation count apart, as what they would have saved.
        """
        if self.price_buy is None:
            return None
        live = [c.subentry_id for c in self.components.values() if not c.simulation]
        return round(sum(self.today.appliances.get(key, {}).get("money", 0.0) for key in live), 2)

    def next_up(self) -> dict[str, Any] | None:
        """The first appliance, in priority order, that waits for more sun: who goes next, and from how much."""
        for component in self.ordered():
            decision = component.last_decision
            if (component.mode == MODE_AUTO and decision is not None and decision.reason in WAITING_FOR_SUN
                    and decision.args.get("limit") is not None):
                return {
                    "id": component.subentry_id,
                    "name": component.name,
                    "limit": decision.args["limit"],
                    "signal": decision.args.get("signal"),
                    "simulation": component.simulation,
                }
        return None

    def as_dict(self) -> dict[str, Any]:
        """Everything the panel needs, in one dictionary."""
        return {
            "lang": self.lang,
            "next": self.next_up(),
            "price": None if self.price_buy is None else {
                "buy": round(self.price_buy, 4),
                "sell": None if self.price_sell is None else round(self.price_sell, 4),
                "cheap": self.cheap,
                "below": self.sources.get(CONF_CHEAP_BELOW),
                "currency": self.hass.config.currency,
            },
            "solar_kw": self.solar_kw,
            "grid_kw": self.grid_kw,
            "signal_kw": self.signal_kw,
            "battery_kw": self.battery_kw,
            "battery_soc": self.battery_soc,
            "house_kw": self.house_kw,
            # False while a solar or grid sensor gives no value: then the panel says so, instead of drawing zeros.
            "measured": self.sources_complete,
            "base_kw": self.base_kw,
            "learned": self.learned_at.isoformat() if self.learned_at else None,
            "has_battery": bool(self.sources.get(CONF_BATTERY_POWER) or self.sources.get(CONF_BATTERY_SOC)),
            "battery_first_soc": float(self.sources.get(CONF_BATTERY_FIRST_SOC) or 0),
            "paused": self.paused_by,
            "holiday": self.holiday_by,
            "holiday_switch": self.holiday_on,
            "night": {
                "enabled": bool(self.sources.get(CONF_NIGHT_ENABLED)),
                "active": self.night[0],
                "text": reason_text(self.lang, self.night[1], self.night[2]) if self.night[1] != "night_off" else "",
            },
            "control_signal": self.sources.get(CONF_CONTROL_SIGNAL, SIGNAL_SOLAR_POWER),
            "warming_up": dt_util.utcnow() - self.started < WARMUP,
        }
