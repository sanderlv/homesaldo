"""Config flow for HomeSaldo: sources first, then components as sub-entries."""

from __future__ import annotations

from typing import Any

try:
    import probatio as vol  # Home Assistant 2026.10 and newer validate with probatio
except ImportError:  # older Home Assistant
    import voluptuous as vol  # type: ignore[no-redef]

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
    TextSelectorConfig,
    TimeSelector,
)

from .const import (
    entry_sources,
    CONF_HOLIDAY_KEEP,
    CONF_HOLIDAY_HEAT_TEMP,
    CONF_HOLIDAY_TEMP,
    COMPONENT_TYPES,
    CONF_BATTERY_FIRST_SOC,
    CONF_BATTERY_CAPACITY,
    CONF_BATTERY_MAX_KW,
    CONF_BATTERY_FULL_MARGIN,
    CONF_BATTERY_FULL_TODAY,
    CONF_PAUSE_ENTITY,
    CONF_NOTIFY_DEFAULT,
    CONF_BUSY_SENSOR,
    CONF_START_ENTITY,
    CONF_READY_SENSOR,
    CONF_LATEST_START,
    START_DOMAINS,
    CONF_MORNING,
    CONF_MORNING_TIME,
    CONF_NOTIFY_SERVICES,
    CONF_RUN_HOURS,
    DEFAULT_MORNING_TIME,
    TYPE_NOTIFY_LOAD,
    CONF_CHARGE_SWITCH,
    CONF_NIGHT_ENABLED,
    CONF_NIGHT_FORECAST,
    CONF_NIGHT_KEEP_SOC,
    CONF_PRICE_BUY,
    CONF_PRICE_SELL,
    CONF_PRICE_SELL_SENSOR,
    CONF_PRICE_SENSOR,
    CONF_CHEAP_BELOW,
    CONF_NIGHT_MINUTES,
    CONF_NIGHT_REFILL_KWH,
    CONF_USE_NIGHT,
    CONF_BUFFER_DEGREES,
    CONF_FORECAST_TODAY,
    CONF_FORECAST_TOMORROW,
    CONF_FULL_OPTION,
    CONF_LEVEL_MAX,
    CONF_SOLAR_MIN_KW,
    CONF_LEVEL_SENSOR,
    CONF_LEVEL_UNIT,
    CONF_MODE_SELECT,
    CONF_PLUG_SENSOR,
    CONF_SOLAR_OPTION,
    DEFAULT_FULL_OPTION,
    DEFAULT_NIGHT_END,
    DEFAULT_NIGHT_START,
    DEFAULT_SOLAR_OPTION,
    REVERT_UNPLUG,
    TYPE_EV_LOAD,
    CONF_BATTERY_CHARGE_POSITIVE,
    CONF_BATTERY_POWER,
    CONF_BATTERY_SOC,
    CONF_COMPONENT_TYPE,
    CONF_CONTROL_SIGNAL,
    CONF_GRID_IMPORT_POSITIVE,
    CONF_GRID_SENSOR,
    CONF_HVAC_MODE,
    CONF_LANGUAGE,
    CONF_MIN_OFF_MINUTES,
    CONF_MIN_ON_MINUTES,
    CONF_NOMINAL_POWER_KW,
    CONF_OUTSIDE_SENSOR,
    CONF_POWER_SENSORS,
    CONF_REVERT,
    CONF_SOLAR_SENSORS,
    CONF_TARGET_ENTITIES,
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
    HVAC_COOL,
    HVAC_OPTIONS,
    LANGUAGE_AUTO,
    LANGUAGES,
    NAME,
    REVERT_MIDNIGHT,
    REVERT_OPTIONS,
    SIGNAL_SOLAR_POWER,
    SUBENTRY_COMPONENT,
    TYPE_CLIMATE_LOAD,
    TYPE_HEATPUMP_LOAD,
    TYPE_SWITCH_LOAD,
)

CONF_NAME = "name"


def _optional_entity(key: str, defaults: dict[str, Any]) -> vol.Optional:
    value = defaults.get(key)
    return vol.Optional(key, description={"suggested_value": value} if value else None)


def _optional_value(key: str, defaults: dict[str, Any]) -> vol.Optional:
    """Optional, and shown filled in when it has a value (0 included)."""
    value = defaults.get(key)
    return vol.Optional(key, description={"suggested_value": value} if value is not None else None)


def _price_number() -> NumberSelector:
    return NumberSelector(NumberSelectorConfig(min=-1, max=5, step=0.001, unit_of_measurement="/kWh", mode=NumberSelectorMode.BOX))


def _sources_schema(defaults: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_SOLAR_SENSORS, default=defaults.get(CONF_SOLAR_SENSORS, [])): EntitySelector(
                EntitySelectorConfig(domain="sensor", multiple=True)
            ),
            vol.Required(CONF_GRID_SENSOR, default=defaults.get(CONF_GRID_SENSOR, vol.UNDEFINED)): EntitySelector(
                EntitySelectorConfig(domain="sensor")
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
            _optional_entity(CONF_BATTERY_SOC, defaults): EntitySelector(EntitySelectorConfig(domain="sensor")),
            _optional_entity(CONF_BATTERY_POWER, defaults): EntitySelector(EntitySelectorConfig(domain="sensor")),
            vol.Required(
                CONF_BATTERY_CHARGE_POSITIVE, default=defaults.get(CONF_BATTERY_CHARGE_POSITIVE, True)
            ): BooleanSelector(),
            vol.Optional(CONF_BATTERY_FIRST_SOC, default=defaults.get(CONF_BATTERY_FIRST_SOC, 0)): NumberSelector(
                NumberSelectorConfig(min=0, max=100, step=5, unit_of_measurement="%", mode=NumberSelectorMode.SLIDER)
            ),
            vol.Optional(CONF_BATTERY_FULL_TODAY, default=defaults.get(CONF_BATTERY_FULL_TODAY, True)): BooleanSelector(),
            vol.Optional(CONF_BATTERY_CAPACITY, default=defaults.get(CONF_BATTERY_CAPACITY, 0)): NumberSelector(
                NumberSelectorConfig(min=0, max=200, step=0.1, unit_of_measurement="kWh", mode=NumberSelectorMode.BOX)
            ),
            _optional_entity(CONF_BATTERY_MAX_KW, defaults): NumberSelector(
                NumberSelectorConfig(min=0.1, max=50, step=0.1, unit_of_measurement="kW", mode=NumberSelectorMode.BOX)
            ),
            vol.Optional(CONF_BATTERY_FULL_MARGIN, default=defaults.get(CONF_BATTERY_FULL_MARGIN, 70)): NumberSelector(
                NumberSelectorConfig(min=30, max=100, step=5, unit_of_measurement="%", mode=NumberSelectorMode.SLIDER)
            ),
            _optional_entity(CONF_PAUSE_ENTITY, defaults): EntitySelector(
                EntitySelectorConfig(domain=["input_boolean", "binary_sensor", "switch"])
            ),
            vol.Optional(CONF_NOTIFY_DEFAULT, default=defaults.get(CONF_NOTIFY_DEFAULT, [])): TextSelector(
                TextSelectorConfig(multiple=True)
            ),
            vol.Optional(CONF_NIGHT_ENABLED, default=defaults.get(CONF_NIGHT_ENABLED, False)): BooleanSelector(),
            vol.Optional(CONF_NIGHT_KEEP_SOC, default=defaults.get(CONF_NIGHT_KEEP_SOC, 30)): NumberSelector(
                NumberSelectorConfig(min=0, max=100, step=5, unit_of_measurement="%", mode=NumberSelectorMode.BOX)
            ),
            _optional_entity(CONF_NIGHT_FORECAST, defaults): EntitySelector(EntitySelectorConfig(domain="sensor")),
            vol.Optional(CONF_NIGHT_REFILL_KWH, default=defaults.get(CONF_NIGHT_REFILL_KWH, 10)): NumberSelector(
                NumberSelectorConfig(min=0, max=100, step=0.5, unit_of_measurement="kWh", mode=NumberSelectorMode.BOX)
            ),
            vol.Optional(CONF_NIGHT_MINUTES, default=defaults.get(CONF_NIGHT_MINUTES, 120)): NumberSelector(
                NumberSelectorConfig(min=15, max=480, step=15, unit_of_measurement="min", mode=NumberSelectorMode.BOX)
            ),
            _optional_entity(CONF_PRICE_SENSOR, defaults): EntitySelector(EntitySelectorConfig(domain="sensor")),
            _optional_value(CONF_PRICE_BUY, defaults): _price_number(),
            _optional_entity(CONF_PRICE_SELL_SENSOR, defaults): EntitySelector(EntitySelectorConfig(domain="sensor")),
            _optional_value(CONF_PRICE_SELL, defaults): _price_number(),
            _optional_value(CONF_CHEAP_BELOW, defaults): _price_number(),
            vol.Required(CONF_LANGUAGE, default=defaults.get(CONF_LANGUAGE, LANGUAGE_AUTO)): SelectSelector(
                SelectSelectorConfig(options=LANGUAGES, translation_key=CONF_LANGUAGE)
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

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Change the energy sources without removing HomeSaldo (also possible in the panel)."""
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            return self.async_update_and_abort(
                entry, options=user_input, reason="reconfigure_successful"
            )
        current = entry_sources(entry)
        return self.async_show_form(step_id="reconfigure", data_schema=_sources_schema(current))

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
        current = entry_sources(self.config_entry)
        return self.async_show_form(step_id="init", data_schema=_sources_schema(current))


def _common_fields(defaults: dict[str, Any], window: tuple[str, str] | None = None) -> dict[Any, Any]:
    start, end = window or (DEFAULT_WINDOW_START, DEFAULT_WINDOW_END)
    return {
        vol.Optional(CONF_POWER_SENSORS, default=defaults.get(CONF_POWER_SENSORS, [])): EntitySelector(
            EntitySelectorConfig(domain="sensor", multiple=True)
        ),
        vol.Required(CONF_WINDOW_START, default=defaults.get(CONF_WINDOW_START, start)): TimeSelector(),
        vol.Required(CONF_WINDOW_END, default=defaults.get(CONF_WINDOW_END, end)): TimeSelector(),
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


def _switch_schema(defaults: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_TARGET_ENTITY, default=defaults.get(CONF_TARGET_ENTITY, vol.UNDEFINED)): EntitySelector(
                EntitySelectorConfig(domain=["switch", "input_boolean", "light"])
            ),
            vol.Optional(CONF_USE_NIGHT, default=defaults.get(CONF_USE_NIGHT, False)): BooleanSelector(),
            **_common_fields(defaults),
        }
    )


def _climate_schema(defaults: dict[str, Any]) -> vol.Schema:
    outside = defaults.get(CONF_OUTSIDE_SENSOR)
    return vol.Schema(
        {
            vol.Required(
                CONF_TARGET_ENTITIES, default=defaults.get(CONF_TARGET_ENTITIES, [])
            ): EntitySelector(EntitySelectorConfig(domain="climate", multiple=True)),
            vol.Required(CONF_HVAC_MODE, default=defaults.get(CONF_HVAC_MODE, HVAC_COOL)): SelectSelector(
                SelectSelectorConfig(options=HVAC_OPTIONS, translation_key=CONF_HVAC_MODE)
            ),
            vol.Optional(
                CONF_OUTSIDE_SENSOR, description={"suggested_value": outside} if outside else None
            ): EntitySelector(EntitySelectorConfig(domain="sensor")),
            vol.Optional(CONF_USE_NIGHT, default=defaults.get(CONF_USE_NIGHT, False)): BooleanSelector(),
            vol.Optional(CONF_BUFFER_DEGREES, default=defaults.get(CONF_BUFFER_DEGREES, 0)): NumberSelector(
                NumberSelectorConfig(min=0, max=3, step=0.5, unit_of_measurement="°C", mode=NumberSelectorMode.BOX)
            ),
            **_common_fields({CONF_NOMINAL_POWER_KW: 1.0, **defaults}),
        }
    )


def _heatpump_schema(defaults: dict[str, Any]) -> vol.Schema:
    """Heat pump: its thermostat goes a little further on the sun. Its power shows it runs by itself."""
    return vol.Schema(
        {
            vol.Required(
                CONF_TARGET_ENTITIES, default=defaults.get(CONF_TARGET_ENTITIES, [])
            ): EntitySelector(EntitySelectorConfig(domain="climate", multiple=True)),
            **_common_fields({CONF_NOMINAL_POWER_KW: 1.0, **defaults}, ("10:00:00", "16:00:00")),
        }
    )


def _ev_schema(defaults: dict[str, Any]) -> vol.Schema:
    """EV charger: the car's level, the charger's mode select and charge switch."""
    return vol.Schema(
        {
            vol.Required(CONF_LEVEL_SENSOR, default=defaults.get(CONF_LEVEL_SENSOR, vol.UNDEFINED)): EntitySelector(
                EntitySelectorConfig(domain="sensor")
            ),
            vol.Required(CONF_LEVEL_UNIT, default=defaults.get(CONF_LEVEL_UNIT, "%")): TextSelector(),
            vol.Required(CONF_LEVEL_MAX, default=defaults.get(CONF_LEVEL_MAX, 100)): NumberSelector(
                NumberSelectorConfig(min=1, max=2000, step=1, mode=NumberSelectorMode.BOX)
            ),
            vol.Required(CONF_MODE_SELECT, default=defaults.get(CONF_MODE_SELECT, vol.UNDEFINED)): EntitySelector(
                EntitySelectorConfig(domain="select")
            ),
            vol.Required(CONF_SOLAR_OPTION, default=defaults.get(CONF_SOLAR_OPTION, DEFAULT_SOLAR_OPTION)): TextSelector(),
            vol.Required(CONF_FULL_OPTION, default=defaults.get(CONF_FULL_OPTION, DEFAULT_FULL_OPTION)): TextSelector(),
            _optional_entity(CONF_CHARGE_SWITCH, defaults): EntitySelector(EntitySelectorConfig(domain="switch")),
            _optional_entity(CONF_PLUG_SENSOR, defaults): EntitySelector(
                EntitySelectorConfig(domain=["binary_sensor", "sensor"])
            ),
            _optional_entity(CONF_FORECAST_TODAY, defaults): EntitySelector(EntitySelectorConfig(domain="sensor")),
            _optional_entity(CONF_FORECAST_TOMORROW, defaults): EntitySelector(EntitySelectorConfig(domain="sensor")),
            _optional_entity(CONF_SOLAR_MIN_KW, defaults): NumberSelector(
                NumberSelectorConfig(min=1, max=22, step=0.1, mode=NumberSelectorMode.BOX, unit_of_measurement="kW")
            ),
            **_common_fields(
                {CONF_NOMINAL_POWER_KW: 11.0, CONF_REVERT: REVERT_UNPLUG, **defaults},
                (DEFAULT_NIGHT_START, DEFAULT_NIGHT_END),
            ),
        }
    )


def _notify_schema(defaults: dict[str, Any]) -> vol.Schema:
    """Notification: for appliances you start yourself, such as a washing machine or dryer."""
    return vol.Schema(
        {
            vol.Optional(CONF_NOTIFY_SERVICES, default=defaults.get(CONF_NOTIFY_SERVICES, [])): TextSelector(
                TextSelectorConfig(multiple=True)
            ),
            _optional_entity(CONF_BUSY_SENSOR, defaults): EntitySelector(
                EntitySelectorConfig(domain=["binary_sensor", "sensor"])
            ),
            _optional_entity(CONF_FORECAST_TODAY, defaults): EntitySelector(EntitySelectorConfig(domain="sensor")),
            vol.Required(CONF_RUN_HOURS, default=defaults.get(CONF_RUN_HOURS, 2)): NumberSelector(
                NumberSelectorConfig(min=0.5, max=8, step=0.5, unit_of_measurement="h", mode=NumberSelectorMode.BOX)
            ),
            vol.Required(CONF_MORNING, default=defaults.get(CONF_MORNING, True)): BooleanSelector(),
            vol.Required(CONF_MORNING_TIME, default=defaults.get(CONF_MORNING_TIME, DEFAULT_MORNING_TIME)): TimeSelector(),
            # Remote start: with a start button HomeSaldo starts it itself on the sun.
            _optional_entity(CONF_START_ENTITY, defaults): EntitySelector(EntitySelectorConfig(domain=START_DOMAINS)),
            _optional_entity(CONF_READY_SENSOR, defaults): EntitySelector(EntitySelectorConfig(domain="binary_sensor")),
            _optional_entity(CONF_LATEST_START, defaults): TimeSelector(),
            **_common_fields({CONF_NOMINAL_POWER_KW: 2.0, **defaults}, ("09:00:00", "17:00:00")),
        }
    )


SCHEMAS = {
    TYPE_SWITCH_LOAD: _switch_schema,
    TYPE_CLIMATE_LOAD: _climate_schema,
    TYPE_HEATPUMP_LOAD: _heatpump_schema,
    TYPE_EV_LOAD: _ev_schema,
    TYPE_NOTIFY_LOAD: _notify_schema,
}

# Set on the Holiday card of the panel, not in these forms: checked on their own, and kept when an appliance is changed.
HOLIDAY_KEYS = (CONF_HOLIDAY_KEEP, CONF_HOLIDAY_TEMP, CONF_HOLIDAY_HEAT_TEMP)
HOLIDAY_SCHEMA = vol.Schema(
    {
        vol.Optional(CONF_HOLIDAY_KEEP): vol.Coerce(bool),
        vol.Optional(CONF_HOLIDAY_TEMP): vol.Any(None, vol.All(vol.Coerce(float), vol.Range(min=5, max=35))),
        vol.Optional(CONF_HOLIDAY_HEAT_TEMP): vol.Any(None, vol.All(vol.Coerce(float), vol.Range(min=5, max=35))),
    }
)


def validate_appliance(ctype: str, data: dict[str, Any]) -> dict[str, Any]:
    """Check the settings of an appliance: the form fields, plus the holiday settings from the panel."""
    data = dict(data)
    holiday = {key: data.pop(key) for key in HOLIDAY_KEYS if key in data}
    cleaned = {**SCHEMAS[ctype]({})(data), **HOLIDAY_SCHEMA(holiday)}
    if _no_target(cleaned):
        raise vol.Invalid("choose at least one device", path=[CONF_TARGET_ENTITIES])
    return cleaned


def _no_target(data: dict[str, Any]) -> bool:
    """The list of devices is there but empty: such an appliance would do nothing."""
    return CONF_TARGET_ENTITIES in data and not data[CONF_TARGET_ENTITIES]


class ComponentSubentryFlow(ConfigSubentryFlow):
    """Add or change a component, such as a boiler on a smart plug or the air conditioners."""

    def __init__(self) -> None:
        self._name = ""
        self._type = TYPE_SWITCH_LOAD

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        if user_input is not None:
            self._name = user_input[CONF_NAME]
            self._type = user_input[CONF_COMPONENT_TYPE]
            return await self.async_step_details()
        schema = vol.Schema(
            {
                vol.Required(CONF_NAME): TextSelector(),
                vol.Required(CONF_COMPONENT_TYPE, default=TYPE_SWITCH_LOAD): SelectSelector(
                    SelectSelectorConfig(
                        options=COMPONENT_TYPES, translation_key=CONF_COMPONENT_TYPE, mode=SelectSelectorMode.LIST
                    )
                ),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema)

    async def async_step_details(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None and _no_target(user_input):
            errors[CONF_TARGET_ENTITIES] = "no_target"
        elif user_input is not None:
            return self.async_create_entry(
                title=self._name, data={CONF_COMPONENT_TYPE: self._type, **user_input}
            )
        return self.async_show_form(
            step_id="details",
            data_schema=SCHEMAS[self._type](user_input or {}),
            errors=errors,
            description_placeholders={"name": self._name},
        )

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> SubentryFlowResult:
        subentry = self._get_reconfigure_subentry()
        ctype = subentry.data.get(CONF_COMPONENT_TYPE, TYPE_SWITCH_LOAD)
        errors: dict[str, str] = {}
        if user_input is not None and _no_target(user_input):
            errors[CONF_TARGET_ENTITIES] = "no_target"
        elif user_input is not None:
            kept = {key: subentry.data[key] for key in HOLIDAY_KEYS if key in subentry.data}
            return self.async_update_and_abort(
                self._get_entry(), subentry, data={CONF_COMPONENT_TYPE: ctype, **user_input, **kept}
            )
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=SCHEMAS[ctype](dict(subentry.data)),
            description_placeholders={"name": subentry.title},
        )
