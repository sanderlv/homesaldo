"""Sensors for HomeSaldo: what it measures, and what it decided and why."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import HomeSaldoConfigEntry
from .entity import HomeSaldoComponentEntity, HomeSaldoHubEntity
from .runtime import HomeSaldoRuntime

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

    def __init__(self, runtime: HomeSaldoRuntime, key: str, value) -> None:
        super().__init__(runtime, key)
        self._value = value

    @property
    def native_value(self) -> float | None:
        return self._value(self.runtime)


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
            "history": list(self.component.history),
        }
