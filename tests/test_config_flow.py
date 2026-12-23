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
        result["flow_id"], {"name": "Keukenboiler", "component_type": "switch_load"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "details"
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {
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


async def test_climate_component(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.solar", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("climate.office", "off", {"temperature": 19})
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], SOURCES)
    entry = result["result"]
    await hass.async_block_till_done()
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, SUBENTRY_COMPONENT), context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"name": "Airco's", "component_type": "climate_load"}
    )
    empty = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"target_entities": [], "hvac_mode": "cool"}
    )
    assert empty["errors"] == {"target_entities": "no_target"}
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {
            "target_entities": ["climate.office"],
            "hvac_mode": "cool",
            "window_start": "08:00:00",
            "window_end": "20:00:00",
            "min_on_minutes": 15,
            "min_off_minutes": 15,
            "nominal_power_kw": 1.0,
            "revert": "midnight",
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    component = next(iter(entry.runtime_data.components.values()))
    assert component.ctype == "climate_load"
    assert component.modes == ["auto", "leave"]
    assert component.rules["setpoint"] == 23.0


async def test_options_reconfigure_and_every_appliance_form(hass: HomeAssistant) -> None:
    """Sources can be changed twice over (options and reconfigure); each appliance type has its form; an appliance can be changed."""
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    hass.states.async_set("sensor.solar", "0", {"unit_of_measurement": "W", "device_class": "power"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W", "device_class": "power"})
    entry = MockConfigEntry(domain=DOMAIN, unique_id=DOMAIN, data=SOURCES)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(result["flow_id"], {**SOURCES, CONF_GRID_SENSOR: "sensor.grid"})
    assert result["type"] is FlowResultType.CREATE_ENTRY

    result = await entry.start_reconfigure_flow(hass)
    assert result["type"] is FlowResultType.FORM and result["step_id"] == "reconfigure"
    hass.states.async_set("sensor.p1", "0", {"unit_of_measurement": "W", "device_class": "power"})
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {**SOURCES, CONF_GRID_SENSOR: "sensor.p1"})
    assert result["type"] is FlowResultType.ABORT and result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert entry.options[CONF_GRID_SENSOR] == "sensor.p1"

    for ctype in ("heatpump_load", "notify_load", "climate_load", "ev_load"):
        result = await hass.config_entries.subentries.async_init(
            (entry.entry_id, SUBENTRY_COMPONENT), context={"source": config_entries.SOURCE_USER}
        )
        result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"name": ctype, "component_type": ctype})
        assert result["type"] is FlowResultType.FORM and result["step_id"] == "details"

    hass.states.async_set("input_boolean.boiler", "off")
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, SUBENTRY_COMPONENT), context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {"name": "Boiler", "component_type": "switch_load"})
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {
        "target_entity": "input_boolean.boiler", "window_start": "08:00:00", "window_end": "20:00:00",
        "min_on_minutes": 5, "min_off_minutes": 5, "nominal_power_kw": 0.4, "revert": "midnight",
    })
    await hass.async_block_till_done()
    subentry = next(iter(entry.subentries.values()))
    result = await entry.start_subentry_reconfigure_flow(hass, subentry.subentry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {
        "target_entity": "input_boolean.boiler", "window_start": "09:00:00", "window_end": "20:00:00",
        "min_on_minutes": 5, "min_off_minutes": 5, "nominal_power_kw": 0.5, "revert": "midnight",
    })
    assert result["type"] is FlowResultType.ABORT and result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert entry.subentries[subentry.subentry_id].data["nominal_power_kw"] == 0.5
