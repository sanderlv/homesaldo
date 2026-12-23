"""The solar forecast per hour, and what it means for today.

HomeSaldo reads the hourly forecast that the Home Assistant energy dashboard
uses (for example Forecast.Solar). Without it, it draws the day as half a sine
from sunrise to sunset, scaled to the forecast total of the day.
"""

from __future__ import annotations

from typing import Any

from datetime import datetime, timedelta
import logging
import math

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

_LOGGER = logging.getLogger(__name__)

Hours = list[tuple[datetime, float]]


def day_forecast_sensors(hass: HomeAssistant, tomorrow: bool = False) -> list[str]:
    """The forecast sensors for the total of today or tomorrow.

    By their entity id, or by what the forecast itself calls them: on a Dutch or German
    Home Assistant the entity id is Dutch or German too.
    """
    key = "energy_production_tomorrow" if tomorrow else "energy_production_today"
    registry = er.async_get(hass)
    found = []
    for state in hass.states.async_all("sensor"):
        if state.attributes.get("unit_of_measurement") != "kWh":
            continue
        entry = registry.async_get(state.entity_id)
        if state.entity_id.endswith(key) or (entry is not None and entry.translation_key == key):
            found.append(state.entity_id)
    return found


async def async_hourly_forecast(hass: HomeAssistant) -> Hours | None:
    """kW per hour (the average of that hour) from the energy dashboard, or None."""
    try:
        from homeassistant.components.energy.data import async_get_manager
        from homeassistant.components.energy.websocket_api import async_get_energy_platforms
    except ImportError:
        return None
    try:
        manager = await async_get_manager(hass)
        prefs: dict[str, Any] = dict(manager.data or {})
        entry_ids = {
            entry_id
            for source in prefs.get("energy_sources", [])
            if source.get("type") == "solar"
            for entry_id in source.get("config_entry_solar_forecast") or []
        }
        if not entry_ids:
            return None
        platforms = await async_get_energy_platforms(hass)
        totals: dict[str, float] = {}
        for entry_id in entry_ids:
            entry = hass.config_entries.async_get_entry(entry_id)
            if entry is None or entry.domain not in platforms:
                continue
            forecast: dict[str, Any] = dict(await platforms[entry.domain](hass, entry_id) or {})
            for timestamp, wh in (forecast.get("wh_hours") or {}).items():
                totals[timestamp] = totals.get(timestamp, 0.0) + float(wh)
    except Exception:  # noqa: BLE001 - the forecast is a nice-to-have
        _LOGGER.debug("No hourly solar forecast", exc_info=True)
        return None
    return whole_hours(totals)


def whole_hours(wh_by_start: dict[str, float]) -> Hours | None:
    """Wh per period into kW per clock hour.

    Some forecasts come in quarters or half hours (a paid Forecast.Solar account, Solcast);
    the Wh of all periods that start in the same hour add up to that hour's average kW.
    """
    buckets: dict[datetime, float] = {}
    for timestamp, wh in wh_by_start.items():
        moment = dt_util.parse_datetime(timestamp)
        if moment is None:
            continue
        hour = dt_util.as_utc(moment).replace(minute=0, second=0, microsecond=0)
        buckets[hour] = buckets.get(hour, 0.0) + wh
    return sorted((dt_util.as_local(hour), wh / 1000) for hour, wh in buckets.items()) or None


def sine_hours(sunrise: datetime, sunset: datetime, forecast_kwh: float) -> Hours:
    """The day as half a sine, per hour, when there is no hourly forecast."""
    length = (sunset - sunrise).total_seconds() / 3600
    if length <= 0 or forecast_kwh <= 0:
        return []
    peak = forecast_kwh * math.pi / (2 * length)
    start = sunrise.replace(minute=0, second=0, microsecond=0)
    hours: Hours = []
    moment = start
    while moment < sunset:
        middle = moment + timedelta(minutes=30)
        x = (middle - sunrise).total_seconds() / 3600 / length
        hours.append((moment, round(max(0.0, peak * math.sin(math.pi * x)) if 0 <= x <= 1 else 0.0, 3)))
        moment += timedelta(hours=1)
    return hours


def windows_above(hours: Hours, need_kw: float, min_hours: float = 0.5) -> list[tuple[datetime, datetime]]:
    """Stretches where the forecast covers at least need_kw."""
    windows: list[tuple[datetime, datetime]] = []
    start: datetime | None = None
    end: datetime | None = None
    for moment, kw in hours:
        if kw >= need_kw:
            if start is None:
                start = moment
            end = moment + timedelta(hours=1)
        elif start is not None and end is not None:
            windows.append((start, end))
            start = end = None
    if start is not None and end is not None:
        windows.append((start, end))
    return [w for w in windows if (w[1] - w[0]).total_seconds() / 3600 >= min_hours]


def longest(windows: list[tuple[datetime, datetime]]) -> tuple[datetime, datetime] | None:
    return max(windows, key=lambda w: w[1] - w[0]) if windows else None
