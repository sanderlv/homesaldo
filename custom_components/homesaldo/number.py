"""Rule numbers per component: the values you can tune in the rules."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.number import NumberEntityDescription, NumberMode, RestoreNumber
from homeassistant.const import UnitOfPower, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import HomeSaldoConfigEntry
from .const import DEFAULT_RULES, RULE_OFF_BELOW, RULE_OFF_DELAY, RULE_ON_ABOVE
from .entity import HomeSaldoComponentEntity
from .runtime import ComponentRuntime, HomeSaldoRuntime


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
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HomeSaldoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    runtime = entry.runtime_data
    for component in runtime.components.values():
        async_add_entities(
            [RuleNumber(runtime, component, description) for description in RULES],
            config_subentry_id=component.subentry_id,
        )


class RuleNumber(HomeSaldoComponentEntity, RestoreNumber):
    """A number used by the rules of one component."""

    def __init__(
        self, runtime: HomeSaldoRuntime, component: ComponentRuntime, description: RuleDescription
    ) -> None:
        super().__init__(runtime, component, description.key)
        self.entity_description = description

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_number_data()
        if last is not None and last.native_value is not None:
            self.component.rules[self.entity_description.key] = float(last.native_value)

    @property
    def native_value(self) -> float:
        return float(
            self.component.rules.get(self.entity_description.key, DEFAULT_RULES[self.entity_description.key])
        )

    async def async_set_native_value(self, value: float) -> None:
        self.component.rules[self.entity_description.key] = float(value)
        await self.runtime.async_evaluate()
