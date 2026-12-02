"""Tests for the config flow and the component sub-entry flow."""

from __future__ import annotations

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.homesaldo.const import (
    CONF_CONTROL_SIGNAL,
    CONF_GRID_IMPORT_POSITIVE,
    CONF_GRID_SENSOR,
    CONF_SOLAR_SENSORS,
    DOMAIN,
    SUBENTRY_COMPONENT,
)

SOURCES = {
    CONF_SOLAR_SENSORS: ["sensor.solar"],
    CONF_GRID_SENSOR: "sensor.grid",
    CONF_GRID_IMPORT_POSITIVE: True,
    CONF_CONTROL_SIGNAL: "solar_power",
}


async def test_user_flow_and_component(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.solar", "0", {"unit_of_measurement": "W", "device_class": "power"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W", "device_class": "power"})
    hass.states.async_set("input_boolean.boiler", "off")

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(result["flow_id"], SOURCES)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    entry = result["result"]
    await hass.async_block_till_done()

    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, SUBENTRY_COMPONENT), context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {
            "name": "Keukenboiler",
            "component_type": "switch_load",
            "target_entity": "input_boolean.boiler",
            "window_start": "08:00:00",
            "window_end": "20:00:00",
            "min_on_minutes": 5,
            "min_off_minutes": 5,
            "nominal_power_kw": 0.4,
            "revert": "midnight",
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert len(entry.subentries) == 1
    assert len(entry.runtime_data.components) == 1


async def test_single_instance(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    await hass.config_entries.flow.async_configure(result["flow_id"], SOURCES)
    await hass.async_block_till_done()
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.ABORT
