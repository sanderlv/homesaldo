"""Discover: what HomeSaldo recognises in a house, and what it leaves alone."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.homesaldo.discover import async_discover

from .test_init import _setup


def _device(hass: HomeAssistant, name: str, entities: list[tuple[str, str, str]]) -> None:
    """A device with entities (domain, object id, state); attributes come separately."""
    config_entry = MockConfigEntry(domain="test")
    config_entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(config_entry_id=config_entry.entry_id, identifiers={("test", name)}, name=name)
    registry = er.async_get(hass)
    for domain, object_id, _state in entities:
        registry.async_get_or_create(domain, "test", f"{name}_{object_id}", suggested_object_id=object_id, device_id=device.id)


async def test_discover_finds_a_charger_and_a_washer_with_remote_start(hass: HomeAssistant) -> None:
    """A charger with a solar mode, a charge switch and a plug state; a washer with remote start, start button and status."""
    _device(hass, "peblar", [("select", "peblar_smart_charging", ""), ("switch", "peblar_charge", ""), ("sensor", "peblar_state", ""),
                             ("sensor", "peblar_power", "")])
    _device(hass, "washer", [("binary_sensor", "washer_remote_start_allowed", ""), ("button", "washer_start", ""),
                             ("sensor", "washer_operation_state", ""), ("sensor", "washer_power", "")])
    _device(hass, "kettle", [("switch", "kettle_a", ""), ("switch", "kettle_b", ""), ("sensor", "kettle_power", "")])
    _device(hass, "lonely", [("binary_sensor", "lonely_remote_start", "")])
    hass.states.async_set("select.peblar_smart_charging", "default", {"options": ["default", "custom_solar", "scheduled"]})
    hass.states.async_set("switch.peblar_charge", "on")
    hass.states.async_set("sensor.peblar_state", "suspended", {"options": ["no_ev_connected", "suspended", "charging"]})
    hass.states.async_set("sensor.peblar_power", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.model_y_battery_range", "300", {"unit_of_measurement": "km"})
    hass.states.async_set("sensor.energy_production_today", "10", {"unit_of_measurement": "kWh"})
    hass.states.async_set("sensor.energy_production_tomorrow", "12", {"unit_of_measurement": "kWh"})
    hass.states.async_set("binary_sensor.washer_remote_start_allowed", "off")
    hass.states.async_set("button.washer_start", "unknown")
    hass.states.async_set("sensor.washer_operation_state", "Ready")
    hass.states.async_set("sensor.washer_power", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("switch.kettle_a", "off")
    hass.states.async_set("switch.kettle_b", "off")
    hass.states.async_set("sensor.kettle_power", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("binary_sensor.lonely_remote_start", "off")
    hass.states.async_set("binary_sensor.no_device_remote_start", "off")
    entry = await _setup(hass)
    found = await async_discover(hass, entry.runtime_data)
    candidates = found["candidates"] if isinstance(found, dict) else found
    by_type = {c["type"]: c for c in candidates}
    car = by_type["ev_load"]["data"]
    assert car["mode_select"] == "select.peblar_smart_charging" and car["solar_option"] == "custom_solar"
    assert car["charge_switch"] == "switch.peblar_charge" and car["plug_sensor"] == "sensor.peblar_state"
    assert car["level_sensor"] == "sensor.model_y_battery_range" and car["forecast_tomorrow"] == "sensor.energy_production_tomorrow"
    washer = by_type["notify_load"]["data"]
    assert washer["start_entity"] == "button.washer_start" and washer["busy_sensor"] == "sensor.washer_operation_state"
    assert washer["power_sensors"] == ["sensor.washer_power"]
    # Two switches with one meter: not clear which one it measures, so no suggestion.
    assert not any("kettle" in str(c["data"]) for c in candidates)
