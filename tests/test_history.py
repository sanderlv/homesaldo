"""Reading power history from the recorder, in its compact form."""

from datetime import timedelta

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.components.recorder.common import async_wait_recording_done

from .test_init import _setup


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(recorder_mock, enable_custom_integrations):
    """The recorder has to start before Home Assistant itself in these tests."""
    yield


async def test_history_reads_power_in_kw(hass: HomeAssistant, freezer) -> None:
    """Values come back in kW with their time, without building a State object per row."""
    start = dt_util.utcnow()
    hass.states.async_set("sensor.p1", "500", {"unit_of_measurement": "W"})
    await async_wait_recording_done(hass)
    freezer.tick(timedelta(minutes=5))
    hass.states.async_set("sensor.p1", "1500", {"unit_of_measurement": "W"})
    await async_wait_recording_done(hass)
    freezer.tick(timedelta(minutes=5))
    hass.states.async_set("sensor.p1", "unavailable", {"unit_of_measurement": "W"})
    await async_wait_recording_done(hass)
    freezer.tick(timedelta(minutes=5))
    hass.states.async_set("sensor.p1", "250", {"unit_of_measurement": "W"})
    await async_wait_recording_done(hass)

    freezer.tick(timedelta(seconds=1))
    entry = await _setup(hass)
    series = await entry.runtime_data._async_history(["sensor.p1"], start - timedelta(minutes=1), dt_util.utcnow())
    rows = series["sensor.p1"]
    assert [round(kw, 3) for _ts, kw in rows] == [0.5, 1.5, 0.0, 0.25]
    assert rows[1][0] - rows[0][0] == 300


async def test_a_sleeping_car_starts_from_its_last_known_level(hass: HomeAssistant, freezer) -> None:
    """The car's range is unavailable after a restart (car asleep): HomeSaldo starts from the last value it recorded."""
    from types import MappingProxyType

    from homeassistant.config_entries import ConfigSubentry

    from custom_components.homesaldo.const import SUBENTRY_COMPONENT

    hass.states.async_set("sensor.car_range", "310", {"unit_of_measurement": "km"})
    await async_wait_recording_done(hass)
    freezer.tick(timedelta(minutes=10))
    hass.states.async_set("sensor.car_range", "unavailable", {"unit_of_measurement": "km"})
    await async_wait_recording_done(hass)
    freezer.tick(timedelta(seconds=1))
    entry = await _setup(hass)
    hass.config_entries.async_add_subentry(entry, ConfigSubentry(
        data=MappingProxyType({"component_type": "ev_load", "level_sensor": "sensor.car_range", "level_unit": "km",
                               "window_start": "00:00:00", "window_end": "00:00:00"}),
        subentry_type=SUBENTRY_COMPONENT, title="Car", unique_id=None,
    ))
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    car = next(c for c in runtime.components.values() if c.name == "Car")
    await runtime._async_restore_levels()
    assert car.ev_known_level == 310.0 and car.ev_known_at is not None


async def test_learning_from_two_weeks_of_history(hass: HomeAssistant, freezer) -> None:
    """At night the house uses 0.3 kW besides the boiler; the boiler runs at 2 kW for an hour; the battery charges at most 2.4 kW."""
    from homeassistant.helpers import entity_registry as er

    entry = await _setup(hass)
    runtime = entry.runtime_data
    house = runtime._house_entity_id()
    assert house is not None
    boiler = next(iter(runtime.components.values()))
    boiler.config["power_sensors"] = ["sensor.boiler_power"]
    hass.config_entries.async_update_entry(entry, options={**entry.data, "battery_power_sensor": "sensor.battery"})
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    boiler = next(iter(runtime.components.values()))
    boiler.config["power_sensors"] = ["sensor.boiler_power"]
    start = dt_util.now().replace(hour=1, minute=0, second=0, microsecond=0) - timedelta(days=1)
    freezer.move_to(start)
    for step in range(0, 24 * 6):
        moment = start + timedelta(minutes=10 * step)
        freezer.move_to(moment)
        running = moment.hour == 13
        hass.states.async_set("sensor.boiler_power", "2000" if running else "0", {"unit_of_measurement": "W"})
        hass.states.async_set(house, "2.3" if running else "0.3", {"unit_of_measurement": "kW"})
        hass.states.async_set("sensor.battery", "2400" if moment.hour == 11 else "500", {"unit_of_measurement": "W"})
    await async_wait_recording_done(hass)
    freezer.move_to(start + timedelta(days=1))
    await runtime.async_learn()
    assert runtime.base_kw is not None and abs(runtime.base_kw - 0.3) < 0.05
    assert boiler.profile is not None and abs(boiler.profile.typical_kw - 2.0) < 0.1
    assert runtime.battery_max_learned == 2.4
    assert er.async_get(hass).async_get(house) is not None
