"""Rule numbers per component: the values you can tune in the rules."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.number import NumberEntityDescription, NumberMode, RestoreNumber
from homeassistant.const import EntityCategory, UnitOfEnergy, UnitOfPower, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import HomeSaldoConfigEntry
from .const import (
    DOMAIN,
    TYPE_CLIMATE_LOAD,
    LEVEL_RULES,
    RULE_MIN_LEVEL,
    RULE_OFF_BELOW,
    RULE_OFF_DELAY,
    RULE_ON_ABOVE,
    RULE_INSIDE_LIMIT,
    RULE_OUTSIDE_LIMIT,
    RULE_SETPOINT,
    RULE_COOL_LIMIT,
    RULE_COOL_SETPOINT,
    RULE_HEAT_LIMIT,
    RULE_HEAT_SETPOINT,
    RULE_SOLAR_MAX,
    RULE_STEADY,
    RULE_BUFFER_ABOVE,
    RULE_BOOST,
    RULE_HP_MIN,
    RULE_SUNNY_KWH,
    RULE_SUNNY_LEVEL,
    RULE_GREY_LEVEL,
)
from .entity import HomeSaldoComponentEntity
from .runtime import ComponentRuntime, HomeSaldoRuntime

# Nothing polls: HomeSaldo pushes its own state, so no limit on parallel updates.
PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class RuleDescription(NumberEntityDescription):
    """A tunable value in a rule."""


RULES: tuple[RuleDescription, ...] = (
    RuleDescription(
        key=RULE_ON_ABOVE,
        native_min_value=0.1,
        native_max_value=10.0,
        native_step=0.1,
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_OFF_BELOW,
        native_min_value=0.0,
        native_max_value=10.0,
        native_step=0.1,
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_OFF_DELAY,
        native_min_value=0,
        native_max_value=60,
        native_step=1,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_INSIDE_LIMIT,
        native_min_value=10,
        native_max_value=35,
        native_step=0.5,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_OUTSIDE_LIMIT,
        native_min_value=-10,
        native_max_value=35,
        native_step=0.5,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_SETPOINT,
        native_min_value=16,
        native_max_value=30,
        native_step=0.5,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_COOL_LIMIT,
        native_min_value=10,
        native_max_value=35,
        native_step=0.5,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_COOL_SETPOINT,
        native_min_value=16,
        native_max_value=30,
        native_step=0.5,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_HEAT_LIMIT,
        native_min_value=10,
        native_max_value=35,
        native_step=0.5,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_HEAT_SETPOINT,
        native_min_value=16,
        native_max_value=30,
        native_step=0.5,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_BUFFER_ABOVE,
        native_min_value=0,
        native_max_value=50,
        native_step=0.1,
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        mode=NumberMode.BOX,
    ),
    # Heat pump: how far the thermostat goes on the sun (0.5 to 5 °C), and the power that
    # shows the heat pump itself is running (so a hybrid does not start its boiler).
    RuleDescription(
        key=RULE_BOOST,
        native_min_value=0.5,
        native_max_value=5.0,
        native_step=0.5,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_HP_MIN,
        native_min_value=0.0,
        native_max_value=10.0,
        native_step=0.1,
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        mode=NumberMode.BOX,
    ),
    RuleDescription(
        key=RULE_STEADY,
        native_min_value=0,
        native_max_value=60,
        native_step=1,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        mode=NumberMode.BOX,
    ),
    # EV charger levels: unit (% or km) and maximum come from the appliance.
    RuleDescription(key=RULE_MIN_LEVEL, native_min_value=0, native_max_value=100, native_step=1, mode=NumberMode.SLIDER),
    RuleDescription(key=RULE_SUNNY_LEVEL, native_min_value=0, native_max_value=100, native_step=1, mode=NumberMode.SLIDER),
    RuleDescription(key=RULE_GREY_LEVEL, native_min_value=0, native_max_value=100, native_step=1, mode=NumberMode.SLIDER),
    RuleDescription(key=RULE_SOLAR_MAX, native_min_value=0, native_max_value=100, native_step=1, mode=NumberMode.SLIDER),
    RuleDescription(
        key=RULE_SUNNY_KWH,
        native_min_value=0,
        native_max_value=100,
        native_step=0.5,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        mode=NumberMode.BOX,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomeSaldoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    runtime = entry.runtime_data
    registry = er.async_get(hass)
    for component in runtime.components.values():
        # Changed between a fixed direction and Automatic: the other one's numbers go away.
        if component.ctype == TYPE_CLIMATE_LOAD:
            for description in RULES:
                if description.key not in component.rules and (
                    entity_id := registry.async_get_entity_id("number", DOMAIN, f"{component.subentry_id}_{description.key}")
                ):
                    registry.async_remove(entity_id)
        async_add_entities(
            [RuleNumber(runtime, component, description) for description in RULES if description.key in component.rules],
            config_subentry_id=component.subentry_id,
        )


class RuleNumber(HomeSaldoComponentEntity, RestoreNumber):
    _attr_entity_category = EntityCategory.CONFIG
    """A number used by the rules of one component."""

    def __init__(
        self, runtime: HomeSaldoRuntime, component: ComponentRuntime, description: RuleDescription
    ) -> None:
        super().__init__(runtime, component, description.key)
        self.entity_description = description
        if description.key in LEVEL_RULES:
            self._attr_native_max_value = component.level_max
            self._attr_native_unit_of_measurement = component.level_unit

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_number_data()
        if last is not None and last.native_value is not None:
            self.component.rules[self.entity_description.key] = float(last.native_value)

    @property
    def native_value(self) -> float:
        return float(self.component.rules[self.entity_description.key])

    async def async_set_native_value(self, value: float) -> None:
        self.component.rules[self.entity_description.key] = float(value)
        await self.runtime.async_evaluate()
