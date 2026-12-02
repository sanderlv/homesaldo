"""The HomeSaldo loop: read sources, decide per component, act or simulate."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry, ConfigSubentry
from homeassistant.const import STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN, UnitOfPower
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_track_time_change, async_track_time_interval
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CONTROL_SIGNAL,
    CONF_GRID_IMPORT_POSITIVE,
    CONF_GRID_SENSOR,
    CONF_MIN_OFF_MINUTES,
    CONF_MIN_ON_MINUTES,
    CONF_NOMINAL_POWER_KW,
    CONF_REVERT,
    CONF_SOLAR_SENSORS,
    CONF_TARGET_ENTITY,
    CONF_WINDOW_END,
    CONF_WINDOW_START,
    DEFAULT_MIN_OFF_MINUTES,
    DEFAULT_MIN_ON_MINUTES,
    DEFAULT_NOMINAL_POWER_KW,
    DEFAULT_RULES,
    DEFAULT_WINDOW_END,
    DEFAULT_WINDOW_START,
    DOMAIN,
    EVALUATE_INTERVAL,
    HISTORY_LENGTH,
    MODE_AUTO,
    NAME,
    REVERT_MIDNIGHT,
    RULE_OFF_BELOW,
    RULE_OFF_DELAY,
    RULE_ON_ABOVE,
    SIGNAL_SOLAR_POWER,
    SUBENTRY_COMPONENT,
    WARMUP,
)
from .engine import (
    Decision,
    SwitchLoadMemory,
    SwitchLoadRules,
    control_signal_kw,
    decide_switch_load,
)
from .texts import language, reason_text, simulation_prefix

_LOGGER = logging.getLogger(__name__)


def update_signal(entry_id: str) -> str:
    """Dispatcher signal that tells entities to refresh."""
    return f"{DOMAIN}_{entry_id}_update"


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
    simulation: bool = True
    rules: dict[str, float] = field(default_factory=lambda: dict(DEFAULT_RULES))
    memory: SwitchLoadMemory = field(default_factory=SwitchLoadMemory)
    reason: str = ""
    last_decision: Decision | None = None
    simulated_on: bool | None = None
    history: deque[dict[str, Any]] = field(default_factory=lambda: deque(maxlen=HISTORY_LENGTH))

    @property
    def target_entity(self) -> str:
        return self.config[CONF_TARGET_ENTITY]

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
        self.lang = language(hass.config.language)
        self.started = dt_util.utcnow()
        self.solar_kw: float | None = None
        self.grid_kw: float | None = None
        self.signal_kw: float | None = None
        self.components: dict[str, ComponentRuntime] = {}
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
        return {**self.entry.data, **self.entry.options}

    async def async_start(self) -> None:
        """Start the evaluation loop and the midnight reset."""
        self.entry.async_on_unload(
            async_track_time_interval(self.hass, self._async_tick, EVALUATE_INTERVAL)
        )
        self.entry.async_on_unload(
            async_track_time_change(self.hass, self._async_midnight, hour=0, minute=0, second=0)
        )
        await self.async_evaluate()

    async def _async_tick(self, _now: datetime) -> None:
        await self.async_evaluate()

    @callback
    def _async_midnight(self, _now: datetime) -> None:
        """Manual modes that revert at midnight go back to automatic."""
        changed = False
        for component in self.components.values():
            if component.mode != MODE_AUTO and component.config.get(CONF_REVERT, REVERT_MIDNIGHT) == REVERT_MIDNIGHT:
                component.mode = MODE_AUTO
                changed = True
        if changed:
            self.notify()

    @callback
    def notify(self) -> None:
        """Tell the entities to refresh their state."""
        async_dispatcher_send(self.hass, update_signal(self.entry.entry_id))

    def _read_kw(self, entity_id: str) -> float | None:
        state = self.hass.states.get(entity_id)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        try:
            value = float(state.state)
        except ValueError:
            return None
        unit = state.attributes.get("unit_of_measurement")
        if unit == UnitOfPower.WATT:
            return value / 1000
        if unit == UnitOfPower.MEGA_WATT:
            return value * 1000
        return value

    def _read_sources(self) -> None:
        sources = self.sources
        solar_values = [self._read_kw(entity_id) for entity_id in sources.get(CONF_SOLAR_SENSORS, [])]
        known = [value for value in solar_values if value is not None]
        self.solar_kw = round(sum(known), 3) if known else None

        grid = self._read_kw(sources[CONF_GRID_SENSOR]) if sources.get(CONF_GRID_SENSOR) else None
        if grid is not None and not sources.get(CONF_GRID_IMPORT_POSITIVE, True):
            grid = -grid
        self.grid_kw = grid

        # Loads HomeSaldo switched on itself count as surplus, otherwise a load
        # would see its own consumption and switch itself off again.
        own_load_kw = 0.0
        for component in self.components.values():
            if self._effective_on(component) and component.memory.last_change is not None:
                own_load_kw += float(component.config.get(CONF_NOMINAL_POWER_KW, DEFAULT_NOMINAL_POWER_KW))
        self.signal_kw = control_signal_kw(
            sources.get(CONF_CONTROL_SIGNAL, SIGNAL_SOLAR_POWER), self.solar_kw, self.grid_kw, own_load_kw
        )

    def _target_is_on(self, component: ComponentRuntime) -> bool | None:
        state = self.hass.states.get(component.target_entity)
        if state is None or state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return None
        return state.state == STATE_ON

    def _effective_on(self, component: ComponentRuntime) -> bool | None:
        """The real state, or in simulation the state HomeSaldo pretends."""
        if component.simulation and component.mode == MODE_AUTO and component.simulated_on is not None:
            return component.simulated_on
        return self._target_is_on(component)

    def effective_on(self, component: ComponentRuntime) -> bool | None:
        """Public access for the status sensor."""
        return self._effective_on(component)

    async def async_evaluate(self) -> None:
        """One round: read the sources and decide for every component."""
        self._read_sources()
        now = dt_util.now()
        warming_up = dt_util.utcnow() - self.started < WARMUP

        for component in self.components.values():
            # In simulation the load does not really switch, so HomeSaldo
            # remembers what it would be and decides from there.
            is_on = self._effective_on(component)
            decision = decide_switch_load(
                now, component.mode, is_on, self.signal_kw, component.switch_rules(), component.memory
            )
            if warming_up and not decision.manual:
                component.reason = reason_text(self.lang, "warmup")
                component.last_decision = Decision(None, "warmup")
                continue
            await self._async_apply(component, decision, is_on, now)

        self.notify()

    async def _async_apply(
        self, component: ComponentRuntime, decision: Decision, is_on: bool | None, now: datetime
    ) -> None:
        text = reason_text(self.lang, decision.reason, decision.args)
        component.last_decision = decision

        if decision.target_on is None or decision.target_on == is_on:
            component.reason = text
            if not (component.simulation and component.mode == MODE_AUTO):
                component.simulated_on = None
            return

        simulated = component.simulation and not decision.manual
        if simulated:
            component.simulated_on = decision.target_on
            text = simulation_prefix(self.lang, decision.target_on) + text
        else:
            component.simulated_on = None
            domain = component.target_entity.split(".", 1)[0]
            service = "turn_on" if decision.target_on else "turn_off"
            try:
                await self.hass.services.async_call(
                    domain, service, {"entity_id": component.target_entity}, blocking=True
                )
            except Exception:  # noqa: BLE001 - one failing device must not stop the loop
                _LOGGER.exception("Could not %s %s", service, component.target_entity)
                return

        component.memory.last_change = now
        component.memory.below_since = None
        component.reason = text
        component.history.appendleft(
            {"time": now.isoformat(timespec="seconds"), "on": decision.target_on, "simulated": simulated, "reason": text}
        )
        await self._async_logbook(component, text)

    async def _async_logbook(self, component: ComponentRuntime, text: str) -> None:
        if not self.hass.services.has_service("logbook", "log"):
            return
        await self.hass.services.async_call(
            "logbook",
            "log",
            {"name": f"{NAME} {component.name}", "message": text, "domain": DOMAIN},
            blocking=False,
        )
