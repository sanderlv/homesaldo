"""The smaller parts: entities, the panel registration, renames, the forecast reader and texts."""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry, mock_restore_cache

from custom_components.homesaldo import _async_register_panel
from custom_components.homesaldo import entity as entity_module
from custom_components.homesaldo.const import DOMAIN
from custom_components.homesaldo.forecast import async_hourly_forecast, sine_hours, whole_hours
from custom_components.homesaldo.sensor import StatusSensor
from custom_components.homesaldo.texts import reason_text

from .test_init import _setup


def _ours(hass: HomeAssistant, domain: str) -> list[str]:
    registry = er.async_get(hass)
    return sorted(e.entity_id for e in registry.entities.values() if e.platform == DOMAIN and e.domain == domain)


async def test_the_switches_and_numbers_do_what_they_say(hass: HomeAssistant) -> None:
    """Simulation, HomeSaldo on/off, holiday and a rule number, all through their Home Assistant entities."""
    entry = await _setup(hass)
    runtime = entry.runtime_data
    component = next(iter(runtime.components.values()))
    switches = _ours(hass, "switch")
    sim = next(e for e in switches if "simulation" in e)
    await hass.services.async_call("switch", "turn_off", {"entity_id": sim}, blocking=True)
    assert component.simulation is False
    await hass.services.async_call("switch", "turn_on", {"entity_id": sim}, blocking=True)
    assert component.simulation is True
    active = next(e for e in switches if e.endswith("_active") or "homesaldo_homesaldo" in e or e == "switch.homesaldo")
    await hass.services.async_call("switch", "turn_off", {"entity_id": active}, blocking=True)
    assert runtime.active is False
    await hass.services.async_call("switch", "turn_on", {"entity_id": active}, blocking=True)
    assert runtime.active is True
    holiday = next(e for e in switches if "holiday" in e)
    await hass.services.async_call("switch", "turn_on", {"entity_id": holiday}, blocking=True)
    assert runtime.holiday_on is True
    await hass.services.async_call("switch", "turn_off", {"entity_id": holiday}, blocking=True)
    assert runtime.holiday_on is False
    number = next(e for e in _ours(hass, "number") if e.endswith("on_above") or "switch_on" in e or "above" in e)
    await hass.services.async_call("number", "set_value", {"entity_id": number, "value": 1.7}, blocking=True)
    assert 1.7 in component.rules.values()


async def test_a_manual_mode_with_an_end_time_survives_a_restart(hass: HomeAssistant) -> None:
    """On for an hour, then a restart: the mode and its end come back."""
    from .test_init import _entry

    until = dt_util.utcnow() + timedelta(minutes=40)
    entry = _entry()
    entry.add_to_hass(hass)
    subentry_id = next(iter(entry.subentries))
    # As after a real restart: the mode entity is already registered (newer HA keys stored states by it).
    registered = er.async_get(hass).async_get_or_create(
        "select", DOMAIN, f"{subentry_id}_mode", suggested_object_id="homesaldo_boiler_mode", config_entry=entry
    )
    mock_restore_cache(hass, [State("select.homesaldo_boiler_mode", "on", {"until": until.isoformat()})])
    # Home Assistant 2026.10+ looks stored states up by registry id; the test helper may still fill them by entity id.
    from homeassistant.helpers import restore_state as rs

    data = hass.data[rs.DATA_RESTORE_STATE]
    by_registry_id = getattr(data, "last_states_by_entity_registry_id", None)
    if isinstance(by_registry_id, dict):
        by_registry_id[registered.id] = data.last_states["select.homesaldo_boiler_mode"]
    hass.states.async_set("sensor.solar", "2500", {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("input_boolean.boiler", "off")
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    component = next(iter(entry.runtime_data.components.values()))
    assert component.mode == "on"
    assert component.mode_until is not None and abs((component.mode_until - until).total_seconds()) < 1


async def test_renames_in_lists_and_in_options_are_followed(hass: HomeAssistant) -> None:
    """A renamed solar sensor (in a list, in the setup data) and a renamed grid meter (in the options)."""
    registry = er.async_get(hass)
    registry.async_get_or_create("sensor", "test", "solar", suggested_object_id="solar")
    registry.async_get_or_create("sensor", "test", "grid", suggested_object_id="grid")
    entry = await _setup(hass)
    hass.config_entries.async_update_entry(entry, options={"grid_sensor": "sensor.grid"})
    await hass.async_block_till_done()
    registry.async_update_entity("sensor.solar", new_entity_id="sensor.roof")
    await hass.async_block_till_done()
    registry.async_update_entity("sensor.grid", new_entity_id="sensor.p1")
    await hass.async_block_till_done()
    assert entry.data["solar_sensors"] == ["sensor.roof"]
    assert entry.options["grid_sensor"] == "sensor.p1"


async def test_the_panel_is_registered_once(hass: HomeAssistant) -> None:
    """The panel's files are served once; the panel itself is (re)registered on every setup."""
    hass.config.components.add("frontend")
    hass.http = MagicMock(async_register_static_paths=AsyncMock())
    with patch("homeassistant.components.panel_custom.async_register_panel", AsyncMock()) as register, patch(
        "homeassistant.components.frontend.async_remove_panel"
    ) as remove:
        await _async_register_panel(hass)
        await _async_register_panel(hass)
    assert hass.http.async_register_static_paths.await_count == 1
    assert register.await_count == 2 and remove.call_count == 2


async def test_device_info_links_to_the_hub_in_every_version(hass: HomeAssistant) -> None:
    """Newer Home Assistant links by the hub's device id, older by its identifiers."""
    entry = await _setup(hass)
    runtime = entry.runtime_data
    component = next(iter(runtime.components.values()))
    with patch.object(entity_module, "_VIA_DEVICE_ID", True):
        linked = StatusSensor(runtime, component, "status")
        runtime_hub = runtime.hub_device_id
        runtime.hub_device_id = None
        unlinked = StatusSensor(runtime, component, "status")
        runtime.hub_device_id = runtime_hub
    with patch.object(entity_module, "_VIA_DEVICE_ID", False):
        legacy = StatusSensor(runtime, component, "status")
    assert linked.device_info is not None and unlinked.device_info is not None and legacy.device_info is not None
    # Renaming in place needs no work of its own.
    linked.async_entity_id_changed("sensor.old")


async def test_hourly_forecast_from_the_energy_dashboard(hass: HomeAssistant) -> None:
    """The forecast that the energy dashboard has, added up per hour over all solar forecasts."""
    forecast_entry = MockConfigEntry(domain="forecast_solar", entry_id="fs1")
    forecast_entry.add_to_hass(hass)
    manager = MagicMock(data={"energy_sources": [{"type": "solar", "config_entry_solar_forecast": ["fs1", "gone"]}]})

    async def platform(_hass: HomeAssistant, _entry_id: str) -> dict:
        return {"wh_hours": {"2026-06-01T10:00:00+00:00": 1500, "2026-06-01T10:30:00+00:00": 500}}

    with patch("homeassistant.components.energy.data.async_get_manager", AsyncMock(return_value=manager)), patch(
        "homeassistant.components.energy.websocket_api.async_get_energy_platforms", AsyncMock(return_value={"forecast_solar": platform})
    ):
        hours = await async_hourly_forecast(hass)
    assert hours is not None and [round(kw, 1) for _m, kw in hours] == [2.0]

    with patch("homeassistant.components.energy.data.async_get_manager", AsyncMock(side_effect=RuntimeError)):
        assert await async_hourly_forecast(hass) is None
    with patch("homeassistant.components.energy.data.async_get_manager", AsyncMock(return_value=MagicMock(data=None))):
        assert await async_hourly_forecast(hass) is None


def test_forecast_helpers_skip_what_does_not_fit() -> None:
    assert whole_hours({"not a time": 100.0}) is None
    now = dt_util.now()
    assert sine_hours(now, now, 10.0) == []
    assert sine_hours(now, now + timedelta(hours=8), 0.0) == []


def test_a_reason_with_a_missing_value_still_reads() -> None:
    """A text whose value is missing shows the text itself instead of failing."""
    assert reason_text("en", "above_on", {}) == "{Sun}, above {limit} kW: on."


@pytest.mark.parametrize(("signal", "left", "en", "nl"), [
    (2.4, False, "Sun at 2.4 kW", "Zon 2,4 kW"),
    (2.4, True, "2.4 kW of sun left", "Nog 2,4 kW zon over"),
    (0.0, False, "No sun", "Geen zon"),
    (0.0, True, "No sun left", "Geen zon over"),
    (-0.6, False, "No sun left", "Geen zon over"),  # looking at the grid: the house takes power
])
def test_the_sun_reads_as_a_plain_phrase(signal: float, left: bool, en: str, nl: str) -> None:
    args = {"signal": signal, "limit": 1.5, **({"left": True} if left else {})}
    assert reason_text("en", "notify_not_yet", args).startswith(f"{en}; ")
    assert reason_text("nl", "notify_not_yet", args).startswith(f"{nl}; ")


async def test_every_attention_point(hass: HomeAssistant) -> None:
    """Each attention point appears when its situation is there, with its own fix."""
    from types import MappingProxyType

    from homeassistant.config_entries import ConfigSubentry
    from homeassistant.helpers import device_registry as dr

    from custom_components.homesaldo.const import SUBENTRY_COMPONENT
    from custom_components.homesaldo.tips import collect_tips

    hass.states.async_set("sensor.energy_production_today", "20", {"unit_of_measurement": "kWh"})
    hass.states.async_set("sensor.energy_production_tomorrow", "15", {"unit_of_measurement": "kWh"})
    hass.states.async_set("binary_sensor.dryer", "off")
    hass.states.async_set("sensor.car_range", "unknown")
    # The air conditioner and its outdoor temperature on one device.
    config_entry = MockConfigEntry(domain="test")
    config_entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(config_entry_id=config_entry.entry_id, identifiers={("test", "ac")})
    registry = er.async_get(hass)
    registry.async_get_or_create("climate", "test", "office", suggested_object_id="office", device_id=device.id)
    registry.async_get_or_create("sensor", "test", "office_out", suggested_object_id="office_outdoor_temperature", device_id=device.id)
    hass.states.async_set("climate.office", "off", {})
    hass.states.async_set("sensor.office_outdoor_temperature", "12", {"unit_of_measurement": "°C"})

    entry = await _setup(hass)
    hass.config_entries.async_update_entry(entry, options={**entry.data, "night_remainder": True, "battery_soc_sensor": "sensor.gone_soc"})
    await hass.async_block_till_done()
    for title, data in (
        ("Heat pump", {"component_type": "heatpump_load", "target_entities": ["climate.office"]}),
        ("Aircos", {"component_type": "climate_load", "target_entities": ["climate.office"]}),
        ("Electric car", {"component_type": "ev_load", "level_sensor": "sensor.car_range", "mode_select": "select.x"}),
        ("Dryer", {"component_type": "notify_load", "busy_sensor": "binary_sensor.dryer"}),
    ):
        hass.config_entries.async_add_subentry(entry, ConfigSubentry(
            data=MappingProxyType({"window_start": "00:00:00", "window_end": "00:00:00", **data}),
            subentry_type=SUBENTRY_COMPONENT, title=title, unique_id=None,
        ))
        await hass.async_block_till_done()
    runtime = entry.runtime_data
    boiler = next(c for c in runtime.components.values() if c.name == "Boiler")
    runtime.today.simulated[boiler.subentry_id] = {"sun": 2.5}
    levels = {tip["id"].split(":")[0]: tip["level"] for tip in collect_tips(hass, runtime, set())}
    assert {"hppower", "outside", "level", "evforecast", "phones", "nforecast", "nightforecast", "nightnone", "missing"} <= levels.keys()
    # What does not work is a point of attention; what could be better is only a tip. Doing well in simulation is neither.
    assert {kind for kind, level in levels.items() if level == "warn"} == {"hppower", "level", "phones", "nightforecast", "missing"}
    assert "live" not in levels

    # Without a forecast sensor, room for the sun asks for one in the settings.
    hass.states.async_remove("sensor.energy_production_today")
    ids = {tip["id"] for tip in collect_tips(hass, runtime, set())}
    assert "nightforecast" in ids and any(i.startswith("missing:sources:") for i in ids)


async def test_no_appliances_yet_suggests_discover(hass: HomeAssistant) -> None:
    from custom_components.homesaldo.tips import collect_tips

    entry = await _setup(hass)
    runtime = entry.runtime_data
    saved = dict(runtime.components)
    runtime.components.clear()
    try:
        assert collect_tips(hass, runtime, set())[0]["id"] == "discover"
    finally:
        runtime.components.update(saved)


async def test_a_removed_entity_shows_up_under_repairs_and_goes_away_again(hass: HomeAssistant, freezer) -> None:
    """Also without the panel open: Repairs names the appliance and the entity; once it is back, the issue is gone."""
    from homeassistant.helpers import issue_registry as ir

    entry = await _setup(hass)
    runtime = entry.runtime_data
    boiler = next(iter(runtime.components.values()))
    hass.states.async_remove("input_boolean.boiler")
    runtime.started = dt_util.utcnow() - timedelta(minutes=6)
    await runtime._async_tick(dt_util.now())
    issue = ir.async_get(hass).async_get_issue(DOMAIN, f"missing_{boiler.subentry_id}")
    assert issue is not None and issue.translation_placeholders == {"name": "Boiler", "entity": "input_boolean.boiler"}
    hass.states.async_set("input_boolean.boiler", "off")
    freezer.tick(timedelta(minutes=11))
    await runtime._async_tick(dt_util.now())
    assert ir.async_get(hass).async_get_issue(DOMAIN, f"missing_{boiler.subentry_id}") is None


async def test_a_removed_appliance_takes_its_device_along(hass: HomeAssistant, hass_ws_client) -> None:
    """Remove an appliance in the panel: its device and entities are gone too, nothing stale stays behind."""
    from homeassistant.helpers import device_registry as dr

    entry = await _setup(hass)
    boiler = next(iter(entry.runtime_data.components.values()))
    devices = dr.async_get(hass)
    assert [d for d in dr.async_entries_for_config_entry(devices, entry.entry_id) if (DOMAIN, boiler.subentry_id) in d.identifiers]
    client = await hass_ws_client(hass)
    await client.send_json({"id": 1, "type": "homesaldo/appliance/remove", "subentry_id": boiler.subentry_id})
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    left = [d for d in dr.async_entries_for_config_entry(devices, entry.entry_id) if (DOMAIN, boiler.subentry_id) in d.identifiers]
    assert left == []
    assert not [e for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id) if e.unique_id.startswith(boiler.subentry_id)]


async def test_lost_sensors_are_logged_once_and_their_return_too(hass: HomeAssistant, caplog) -> None:
    """Not at every tick: one line when the solar sensor goes away, one when it is back."""
    entry = await _setup(hass)
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=10)
    solar = runtime.sources["solar_sensors"][0]
    hass.states.async_set(solar, "unavailable")
    await runtime.async_evaluate()
    await runtime.async_evaluate()
    assert caplog.text.count("No value from the solar or grid sensor") == 1
    hass.states.async_set(solar, "2500", {"unit_of_measurement": "W"})
    await runtime.async_evaluate()
    assert caplog.text.count("give values again") == 1


async def test_removing_homesaldo_clears_its_repairs(hass: HomeAssistant) -> None:
    from homeassistant.helpers import issue_registry as ir

    entry = await _setup(hass)
    ir.async_create_issue(hass, DOMAIN, "missing_x", is_fixable=False, severity=ir.IssueSeverity.WARNING,
                          translation_key="entity_missing", translation_placeholders={"name": "X", "entity": "switch.x"})
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, "missing_x") is None


async def test_removing_homesaldo_puts_back_what_it_switched(hass: HomeAssistant) -> None:
    """Remove HomeSaldo while it has the boiler on: the boiler goes off, nothing stays on because of HomeSaldo."""
    from pytest_homeassistant_custom_component.common import async_mock_service

    off = async_mock_service(hass, "input_boolean", "turn_off")
    entry = await _setup(hass)
    boiler = next(iter(entry.runtime_data.components.values()))
    boiler.simulation = False
    boiler.switched_on = True
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert [c.data["entity_id"] for c in off] == ["input_boolean.boiler"]


async def test_removing_homesaldo_in_simulation_switches_nothing(hass: HomeAssistant) -> None:
    from pytest_homeassistant_custom_component.common import async_mock_service

    off = async_mock_service(hass, "input_boolean", "turn_off")
    entry = await _setup(hass)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert off == []


async def test_putting_back_covers_every_kind_and_survives_a_failure(hass: HomeAssistant) -> None:
    """The car back to its solar mode with charging allowed, units back to how they were; one failure stops nothing."""
    entry = await _setup(hass)
    runtime = entry.runtime_data

    def part(ctype: str, **values) -> MagicMock:
        component = MagicMock(ctype=ctype, simulation=False, mode="auto")
        component.name = ctype
        for key, value in values.items():
            setattr(component, key, value)
        return component

    car = part("ev_load", ev_applied="stop")
    solar_car = part("ev_load", ev_applied="solar")
    airco = part("climate_load", active=True)
    broken = part("heatpump_load", active=True)
    left = part("switch_load", switched_on=True, mode="leave")
    runtime.components = {str(i): c for i, c in enumerate((car, solar_car, broken, airco, left))}
    switched: list[object] = []

    async def switch(component, turn_on):
        if component is broken:
            raise RuntimeError("unit offline")
        switched.append((component, turn_on))

    with patch.object(runtime, "_async_ev_set", AsyncMock()) as ev_set, patch.object(runtime, "_async_switch", switch):
        await runtime.async_put_back_all()
    ev_set.assert_awaited_once_with(car, "solar")
    assert switched == [(airco, False)]
    runtime.components = {}  # the stand-ins cannot be saved when HomeSaldo stops


async def test_the_dashboard_names_who_goes_next(hass: HomeAssistant) -> None:
    """Too little sun for the boiler: it is next, with the sun it needs and the sun there is."""
    entry = await _setup(hass, solar_w="800")
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=10)
    await runtime.async_evaluate()
    nxt = runtime.as_dict()["next"]
    assert nxt is not None and nxt["name"] == "Boiler" and nxt["limit"] > nxt["signal"] == 0.8
    # Manual: it is not waiting for the sun, so nobody is next.
    next(iter(runtime.components.values())).mode = "off"
    assert runtime.next_up() is None


async def test_a_stuck_meter_is_pointed_out(hass: HomeAssistant, freezer) -> None:
    """The grid meter stops reporting, the sun shines but solar power does not move: both show up, once."""
    from custom_components.homesaldo.tips import collect_tips

    entry = await _setup(hass, solar_w="1800")
    runtime = entry.runtime_data
    hass.states.async_set("sun.sun", "above_horizon", {"elevation": 40})
    assert not [t for t in collect_tips(hass, runtime, set()) if t["id"].startswith("stuck:")]
    freezer.tick(timedelta(minutes=61))
    hass.states.async_set("sun.sun", "above_horizon", {"elevation": 41})
    stuck = {t["id"]: t["text"] for t in collect_tips(hass, runtime, set()) if t["id"].startswith("stuck:")}
    assert set(stuck) == {"stuck:sensor.grid", "stuck:sensor.solar"}
    assert "has not changed since" in stuck["stuck:sensor.grid"]
    # Reporting again (even the same value) clears the grid meter; at night the sun is not watched.
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"}, force_update=True)
    hass.states.async_set("sun.sun", "below_horizon", {"elevation": -5})
    assert not [t for t in collect_tips(hass, runtime, set()) if t["id"].startswith("stuck:")]


async def test_diagnostics_carry_the_logbook_and_the_attention_points(hass: HomeAssistant) -> None:
    from custom_components.homesaldo.diagnostics import async_get_config_entry_diagnostics

    entry = await _setup(hass)
    data = await async_get_config_entry_diagnostics(hass, entry)
    assert isinstance(data["attention_points"], list)
    assert all(set(point) == {"id", "level"} for point in data["attention_points"])
    assert isinstance(data["appliances"][0]["history"], list)
