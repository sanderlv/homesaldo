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
