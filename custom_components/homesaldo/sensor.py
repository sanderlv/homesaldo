"""Sensors for HomeSaldo: what it measures, and what it decided and why."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import EntityCategory, PERCENTAGE, UnitOfEnergy, UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from . import HomeSaldoConfigEntry
from .entity import HomeSaldoComponentEntity, HomeSaldoHubEntity
from .runtime import HomeSaldoRuntime
from .texts import localize

# Nothing polls: HomeSaldo pushes its own state, so no limit on parallel updates.
PARALLEL_UPDATES = 0

STATUS_ON = "on"
STATUS_OFF = "off"
STATUS_UNAVAILABLE = "unavailable"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomeSaldoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    runtime = entry.runtime_data
    async_add_entities(
        [
            HubPowerSensor(runtime, "solar_power", lambda r: r.solar_kw),
            HubPowerSensor(runtime, "grid_power", lambda r: r.grid_kw),
            HubPowerSensor(runtime, "control_signal", lambda r: r.signal_kw),
            HubPowerSensor(runtime, "house_power", lambda r: r.house_kw),
            HubEnergySensor(runtime, "solar_used_today", lambda d: d["used"]),
            HubEnergySensor(runtime, "exported_today", lambda d: d["exported"]),
            HubEnergySensor(
                runtime, "simulation_extra_today", lambda d: round(sum(v["sun"] for v in d["simulated"].values()), 2)
            ),
            SelfConsumptionSensor(runtime, "self_consumption_today"),
            SavedTodaySensor(runtime, "saved_today"),
        ]
    )
    for component in runtime.components.values():
        async_add_entities(
            [StatusSensor(runtime, component, "status"), ReasonSensor(runtime, component, "reason")],
            config_subentry_id=component.subentry_id,
        )


class HubPowerSensor(HomeSaldoHubEntity, SensorEntity):
    """A power value of the house, in kW."""

    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.KILO_WATT
    _attr_suggested_display_precision = 1

    def __init__(self, runtime: HomeSaldoRuntime, key: str, value: Callable[[HomeSaldoRuntime], float | None]) -> None:
        super().__init__(runtime, key)
        self._value = value
        if key == "control_signal":
            # What the rules look at: useful when something seems off, not on a dashboard (the panel has its own copy).
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
            self._attr_entity_registry_enabled_default = False

    @property
    def native_value(self) -> float | None:
        return self._value(self.runtime)


class HubEnergySensor(HomeSaldoHubEntity, SensorEntity):
    """kWh of today; starts at zero every night."""

    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 1

    def __init__(self, runtime: HomeSaldoRuntime, key: str, value: Callable[[dict[str, Any]], Any]) -> None:
        super().__init__(runtime, key)
        self._value = value

    @property
    def native_value(self) -> float:
        return float(self._value(self.runtime.today.summary()))


class SavedTodaySensor(HomeSaldoHubEntity, SensorEntity):
    """An indication: what the own sun in the appliances was worth today. Unknown without a price."""

    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_state_class = SensorStateClass.TOTAL
    _attr_suggested_display_precision = 2

    def __init__(self, runtime: HomeSaldoRuntime, key: str) -> None:
        super().__init__(runtime, key)
        self._attr_native_unit_of_measurement = runtime.hass.config.currency

    @property
    def native_value(self) -> float | None:
        return self.runtime.saved_today()

    @property
    def last_reset(self) -> datetime:
        return dt_util.start_of_local_day()


class SelfConsumptionSensor(HomeSaldoHubEntity, SensorEntity):
    """Share of today's sun that the house used itself."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = PERCENTAGE

    @property
    def native_value(self) -> int | None:
        share = self.runtime.today.summary()["self_consumption"]
        return int(share) if share is not None else None


class StatusSensor(HomeSaldoComponentEntity, SensorEntity):
    """On or off: the real state, or in simulation the pretended state."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = [STATUS_ON, STATUS_OFF, STATUS_UNAVAILABLE]

    @property
    def native_value(self) -> str:
        is_on = self.runtime.effective_on(self.component)
        if is_on is None:
            return STATUS_UNAVAILABLE
        return STATUS_ON if is_on else STATUS_OFF


class ReasonSensor(HomeSaldoComponentEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    """One sentence: what HomeSaldo does now and why."""

    @property
    def native_value(self) -> str:
        return (self.component.reason or "")[:255]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        decision = self.component.last_decision
        return {
            "simulation": self.component.simulation,
            "mode": self.component.mode,
            "reason_key": decision.reason if decision else None,
            # Plain text in HomeSaldo's own language, like the logbook.
            "history": localize(list(self.component.history), self.runtime.lang),
        }
