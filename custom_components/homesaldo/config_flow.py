"""Config flow for HomeSaldo: sources first, then components as sub-entries."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TimeSelector,
)

from .const import (
    COMPONENT_TYPES,
    CONF_COMPONENT_TYPE,
    CONF_CONTROL_SIGNAL,
    CONF_GRID_IMPORT_POSITIVE,
    CONF_GRID_SENSOR,
    CONF_MIN_OFF_MINUTES,
    CONF_MIN_ON_MINUTES,
    CONF_NOMINAL_POWER_KW,
    CONF_REVERT,
    CONF_SOLAR_SENSORS,
    CONF_TARGET_ENTITY,
    CONF_WINDOW_END,
    CONF_WINDOW_START,
    CONTROL_SIGNALS,
    DEFAULT_MIN_OFF_MINUTES,
    DEFAULT_MIN_ON_MINUTES,
    DEFAULT_NOMINAL_POWER_KW,
    DEFAULT_WINDOW_END,
    DEFAULT_WINDOW_START,
    DOMAIN,
    NAME,
    REVERT_MIDNIGHT,
    REVERT_OPTIONS,
    SIGNAL_SOLAR_POWER,
    SUBENTRY_COMPONENT,
    TYPE_SWITCH_LOAD,
)

CONF_NAME = "name"


def _sources_schema(defaults: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_SOLAR_SENSORS, default=defaults.get(CONF_SOLAR_SENSORS, [])): EntitySelector(
                EntitySelectorConfig(domain="sensor", device_class="power", multiple=True)
            ),
            vol.Required(CONF_GRID_SENSOR, default=defaults.get(CONF_GRID_SENSOR, vol.UNDEFINED)): EntitySelector(
                EntitySelectorConfig(domain="sensor", device_class="power")
            ),
            vol.Required(
                CONF_GRID_IMPORT_POSITIVE, default=defaults.get(CONF_GRID_IMPORT_POSITIVE, True)
            ): BooleanSelector(),
            vol.Required(
                CONF_CONTROL_SIGNAL, default=defaults.get(CONF_CONTROL_SIGNAL, SIGNAL_SOLAR_POWER)
            ): SelectSelector(
                SelectSelectorConfig(
                    options=CONTROL_SIGNALS,
                    translation_key=CONF_CONTROL_SIGNAL,
                    mode=SelectSelectorMode.LIST,
                )
            ),
        }
    )


class HomeSaldoConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up HomeSaldo: one instance per house."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title=NAME, data=user_input)
        return self.async_show_form(step_id="user", data_schema=_sources_schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return HomeSaldoOptionsFlow()

    @classmethod
    @callback
    def async_get_supported_subentry_types(cls, config_entry: ConfigEntry) -> dict[str, type[ConfigSubentryFlow]]:
        return {SUBENTRY_COMPONENT: ComponentSubentryFlow}


class HomeSaldoOptionsFlow(OptionsFlow):
    """Change the sources later."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(step_id="init", data_schema=_sources_schema(current))


def _component_schema(defaults: dict[str, Any], with_name: bool) -> vol.Schema:
    fields: dict[Any, Any] = {}
    if with_name:
        fields[vol.Required(CONF_NAME, default=defaults.get(CONF_NAME, vol.UNDEFINED))] = TextSelector()
        fields[vol.Required(CONF_COMPONENT_TYPE, default=TYPE_SWITCH_LOAD)] = SelectSelector(
            SelectSelectorConfig(options=COMPONENT_TYPES, translation_key=CONF_COMPONENT_TYPE)
        )
    fields.update(
        {
            vol.Required(CONF_TARGET_ENTITY, default=defaults.get(CONF_TARGET_ENTITY, vol.UNDEFINED)): EntitySelector(
                EntitySelectorConfig(domain=["switch", "input_boolean", "light"])
            ),
            vol.Required(
                CONF_WINDOW_START, default=defaults.get(CONF_WINDOW_START, DEFAULT_WINDOW_START)
            ): TimeSelector(),
            vol.Required(CONF_WINDOW_END, default=defaults.get(CONF_WINDOW_END, DEFAULT_WINDOW_END)): TimeSelector(),
            vol.Required(
                CONF_MIN_ON_MINUTES, default=defaults.get(CONF_MIN_ON_MINUTES, DEFAULT_MIN_ON_MINUTES)
            ): NumberSelector(
                NumberSelectorConfig(min=0, max=120, step=1, unit_of_measurement="min", mode=NumberSelectorMode.BOX)
            ),
            vol.Required(
                CONF_MIN_OFF_MINUTES, default=defaults.get(CONF_MIN_OFF_MINUTES, DEFAULT_MIN_OFF_MINUTES)
            ): NumberSelector(
                NumberSelectorConfig(min=0, max=120, step=1, unit_of_measurement="min", mode=NumberSelectorMode.BOX)
            ),
            vol.Required(
                CONF_NOMINAL_POWER_KW, default=defaults.get(CONF_NOMINAL_POWER_KW, DEFAULT_NOMINAL_POWER_KW)
            ): NumberSelector(
                NumberSelectorConfig(min=0, max=25, step=0.1, unit_of_measurement="kW", mode=NumberSelectorMode.BOX)
            ),
            vol.Required(CONF_REVERT, default=defaults.get(CONF_REVERT, REVERT_MIDNIGHT)): SelectSelector(
                SelectSelectorConfig(options=REVERT_OPTIONS, translation_key=CONF_REVERT)
            ),
        }
    )
    return vol.Schema(fields)


class ComponentSubentryFlow(ConfigSubentryFlow):
    """Add or change a component, such as a boiler on a smart plug."""

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        if user_input is not None:
            name = user_input.pop(CONF_NAME)
            return self.async_create_entry(title=name, data=user_input)
        return self.async_show_form(step_id="user", data_schema=_component_schema({}, with_name=True))

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        subentry = self._get_reconfigure_subentry()
        if user_input is not None:
            return self.async_update_and_abort(
                self._get_entry(), subentry, data={**subentry.data, **user_input}
            )
        return self.async_show_form(
            step_id="reconfigure", data_schema=_component_schema(dict(subentry.data), with_name=False)
        )
