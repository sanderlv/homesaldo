"""Prices: an indication of what the own sun saved, and cheap power that counts as sun."""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import MagicMock

from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from custom_components.homesaldo.engine import EV_FULL, EV_SOLAR, DayLedger, EvDecision, price_per_kwh
from custom_components.homesaldo.texts import Money, reason_text

from .test_init import _entry


async def _setup(hass: HomeAssistant, options: dict, solar_w: str = "300"):
    hass.states.async_set("sensor.solar", solar_w, {"unit_of_measurement": "W"})
    hass.states.async_set("sensor.grid", "0", {"unit_of_measurement": "W"})
    hass.states.async_set("input_boolean.boiler", "off")
    entry = _entry()
    entry.add_to_hass(hass)
    hass.config_entries.async_update_entry(entry, options=options)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    runtime = entry.runtime_data
    runtime.started = dt_util.utcnow() - timedelta(minutes=10)
    boiler = next(iter(runtime.components.values()))
    boiler.simulation = False
    return entry, runtime, boiler


def test_prices_in_any_unit_become_per_kwh() -> None:
    assert price_per_kwh(25.0, "ct/kWh") == 0.25
    assert price_per_kwh(250.0, "EUR/MWh") == 0.25
    assert price_per_kwh(0.25, "€/kWh") == 0.25
    assert price_per_kwh(None, "€/kWh") is None


def test_money_reads_in_both_languages() -> None:
    args = {"price": Money(-0.023, "EUR"), "below": Money(0.0, "EUR")}
    assert reason_text("nl", "cheap_on", args) == "Stroom kost nu € -0,02 per kWh, onder € 0,00: dat telt als zon, dus aan."
    assert str(reason_text("en", "cheap_keep_on", args)).startswith("Power costs € -0.02 per kWh")
    assert Money(1.5, "SEK").written("en") == "kr 1.50" and Money(1.5, "JPY").written("en") == "JPY 1.50"


def test_the_day_counts_money_per_appliance() -> None:
    day = DayLedger("2027-06-01")
    flows = {"solar": 3.0, "house": 2.0, "sun_house": 2.0, "battery_house": 0.0, "exported": 1.0,
             "imported": 0.0, "sun_battery": 0.0, "grid_house": 0.0, "battery_in": 0.0, "battery_out": 0.0}
    day.add(1.0, flows, [("boiler", 0.4)], [("car", 1.5)], spread=0.25)
    assert round(day.appliances["boiler"]["money"], 3) == 0.1
    # The car in simulation would only have had the 1 kW that went to the grid.
    assert round(day.simulated["car"]["money"], 3) == 0.25
    day.add(1.0, flows, [("boiler", 0.4)], [], spread=None)
    assert round(day.appliances["boiler"]["money"], 3) == 0.1


async def test_cheap_power_counts_as_sun(hass: HomeAssistant) -> None:
    """Little sun, but power below the limit: the boiler goes on, even with the battery first, and says why."""
    calls: list = []
    hass.services.async_register("input_boolean", "turn_on", lambda call: calls.append(call))
    hass.states.async_set("sensor.price", "-2.3", {"unit_of_measurement": "ct/kWh"})
    hass.states.async_set("sensor.soc", "30", {"unit_of_measurement": "%"})
    _entry_, runtime, boiler = await _setup(hass, {
        "price_sensor": "sensor.price", "cheap_below": 0.0, "battery_soc_sensor": "sensor.soc", "battery_first_soc": 80,
    })
    await runtime.async_evaluate()
    await hass.async_block_till_done()
    assert runtime.cheap and runtime.price_buy == -0.023
    assert boiler.last_decision.reason == "cheap_on" and len(calls) == 1
    assert runtime.as_dict()["price"]["cheap"] is True

    # It runs; the price is still low and the sun still too little: it stays on.
    hass.states.async_set("input_boolean.boiler", "on")
    await runtime.async_evaluate()
    assert boiler.last_decision.reason == "cheap_keep_on"

    # Normal price again: the sun rules decide.
    hass.states.async_set("sensor.price", "25", {"unit_of_measurement": "ct/kWh"})
    await runtime.async_evaluate()
    assert not runtime.cheap and boiler.last_decision.reason != "cheap_keep_on"


async def test_without_a_limit_cheap_power_changes_nothing(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.price", "-0.05", {"unit_of_measurement": "EUR/kWh"})
    _entry_, runtime, boiler = await _setup(hass, {"price_sensor": "sensor.price"})
    await runtime.async_evaluate()
    assert not runtime.cheap and boiler.last_decision.reason == "off_too_little_sun"


async def test_what_the_sun_saved_today(hass: HomeAssistant) -> None:
    """A fixed price: the boiler on the sun for ten minutes is worth 0.4 kW x 1/6 h x (0.30 - 0.05)."""
    entry, runtime, boiler = await _setup(hass, {"price_buy": 0.30, "price_sell": 0.05}, solar_w="2500")
    hass.states.async_set("input_boolean.boiler", "on")
    await runtime.async_evaluate()
    assert runtime.saved_today() == 0.0
    start = dt_util.utcnow()
    # Each round counts at most five minutes.
    for minutes in (0, 5, 10):
        runtime._account(start + timedelta(minutes=minutes))
    assert runtime.saved_today() == round(0.4 / 6 * 0.25, 2)
    assert runtime.as_dict()["price"] == {"buy": 0.3, "sell": 0.05, "cheap": False, "below": None, "currency": "EUR"}
    # In simulation it counts apart, as what it would have saved.
    boiler.simulation = True
    assert runtime.saved_today() == 0.0


async def test_no_price_no_money(hass: HomeAssistant) -> None:
    _entry_, runtime, _boiler = await _setup(hass, {})
    await runtime.async_evaluate()
    assert runtime.saved_today() is None and runtime.as_dict()["price"] is None
    state = next(s for s in hass.states.async_all("sensor") if s.entity_id.endswith("saved_today"))
    assert state.state == "unknown"


async def test_cheap_power_charges_the_car_up_to_its_solar_limit(hass: HomeAssistant) -> None:
    hass.states.async_set("sensor.price", "0.01", {"unit_of_measurement": "EUR/kWh"})
    _entry_, runtime, _boiler = await _setup(hass, {"price_sensor": "sensor.price", "cheap_below": 0.05})
    await runtime.async_evaluate()
    car = MagicMock()
    car.ev_rules.return_value = MagicMock(solar_max=80.0, until_full=False)
    car.ev_level = 60.0
    solar = EvDecision(EV_SOLAR, "ev_solar", {"level": 60, "limit": 80})
    full = runtime._cheap_ev(car, solar)
    assert full.action == EV_FULL and full.reason == "ev_cheap" and full.args["limit"] == 80
    car.ev_level = 85.0
    assert runtime._cheap_ev(car, solar) is solar
    assert runtime._cheap_ev(car, EvDecision(EV_SOLAR, "ev_manual_solar", manual=True)).reason == "ev_manual_solar"


async def test_settings_take_the_prices(hass: HomeAssistant, hass_ws_client) -> None:
    entry, _runtime, _boiler = await _setup(hass, {})
    client = await hass_ws_client(hass)
    data = {"solar_sensors": ["sensor.solar"], "grid_sensor": "sensor.grid", "grid_import_positive": True,
            "control_signal": "solar_power", "language": "auto", "price_buy": 0.28, "price_sell": -0.01, "cheap_below": 0.0}
    await client.send_json({"id": 1, "type": "homesaldo/sources/save", "data": data})
    assert (await client.receive_json())["success"]
    await hass.async_block_till_done()
    assert entry.options["price_buy"] == 0.28 and entry.options["cheap_below"] == 0.0
    await client.send_json({"id": 2, "type": "homesaldo/state"})
    sources = (await client.receive_json())["result"]["sources"]
    assert sources["price_sell"] == -0.01 and sources["currency"] == "EUR"
