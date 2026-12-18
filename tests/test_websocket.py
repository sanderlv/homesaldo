"""The panel's commands: what they do, and how they answer when something is off."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError

from .test_init import _setup

NOT_LOADED = [
    {"type": "homesaldo/appliance/save", "title": "X", "data": {"component_type": "switch_load"}},
    {"type": "homesaldo/sources/save", "data": {}},
    {"type": "homesaldo/order", "ids": []},
    {"type": "homesaldo/appliance/visible", "subentry_id": "x", "visible": True},
    {"type": "homesaldo/appliance/mode", "subentry_id": "x", "mode": "on"},
    {"type": "homesaldo/appliance/patch", "subentry_id": "x", "data": {}},
    {"type": "homesaldo/sources/patch", "data": {}},
    {"type": "homesaldo/config/export"},
    {"type": "homesaldo/config/import", "config": {"format": "homesaldo-config", "appliances": []}},
]


async def _send(client: Any, msg: dict[str, Any], counter: list[int]) -> dict[str, Any]:
    counter[0] += 1
    await client.send_json({"id": counter[0], **msg})
    return await client.receive_json()


async def test_commands_answer_clearly_when_homesaldo_is_not_set_up(hass: HomeAssistant, hass_ws_client) -> None:
    """No HomeSaldo yet: the state says so, every other command gives a clear error instead of a crash."""
    from homeassistant.setup import async_setup_component

    assert await async_setup_component(hass, "homesaldo", {})
    client = await hass_ws_client(hass)
    counter = [0]
    reply = await _send(client, {"type": "homesaldo/state"}, counter)
    assert reply["success"] and reply["result"] == {"configured": False}
    for msg in NOT_LOADED:
        reply = await _send(client, msg, counter)
        assert not reply["success"], msg["type"]


async def test_commands_refuse_wrong_input(hass: HomeAssistant, hass_ws_client) -> None:
    """Unknown types, bad values and unknown appliances are refused with a reason; nothing changes."""
    entry = await _setup(hass)
    client = await hass_ws_client(hass)
    counter = [0]
    before = dict(entry.subentries)
    checks = [
        ({"type": "homesaldo/appliance/save", "title": "X", "data": {"component_type": "rocket"}}, "invalid_type"),
        ({"type": "homesaldo/appliance/save", "title": "X", "data": {"component_type": "switch_load", "nominal_power_kw": "lots"}}, "invalid_data"),
        ({"type": "homesaldo/appliance/save", "subentry_id": "nope", "title": "X", "data": {"component_type": "switch_load", "target_entity": "input_boolean.boiler"}}, "not_found"),
        ({"type": "homesaldo/appliance/remove", "subentry_id": "nope"}, "not_found"),
        ({"type": "homesaldo/sources/save", "data": {"solar_sensors": "not a list", "control_signal": "magic"}}, "invalid_data"),
        ({"type": "homesaldo/appliance/patch", "subentry_id": "nope", "data": {}}, "not_found"),
        ({"type": "homesaldo/sources/patch", "data": {"control_signal": "magic"}}, "invalid"),
        ({"type": "homesaldo/config/import", "config": {"format": "homesaldo-config", "appliances": [{"type": "rocket"}]}}, "invalid"),
        ({"type": "homesaldo/config/import", "config": {"format": "homesaldo-config", "appliances": [
            {"type": "switch_load", "title": "Bad", "settings": {"nominal_power_kw": "lots"}}]}}, "invalid"),
        ({"type": "homesaldo/config/import", "config": {"format": "homesaldo-config", "appliances": [],
                                                         "sources": {"control_signal": "magic"}}}, "invalid"),
    ]
    for msg, code in checks:
        reply = await _send(client, msg, counter)
        assert not reply["success"] and reply["error"]["code"] == code, (msg, reply)
    assert dict(entry.subentries) == before


async def test_order_patch_sources_and_a_new_appliance_with_starting_rules(hass: HomeAssistant, hass_ws_client) -> None:
    """Order and a source patch are saved; a new appliance keeps the rules it was suggested with."""
    entry = await _setup(hass)
    client = await hass_ws_client(hass)
    counter = [0]
    boiler = next(iter(entry.runtime_data.components))
    assert (await _send(client, {"type": "homesaldo/order", "ids": [boiler]}, counter))["success"]
    assert entry.runtime_data.order == [boiler]
    reply = await _send(client, {"type": "homesaldo/sources/patch", "data": {"battery_first_soc": 70}}, counter)
    assert reply["success"]
    await hass.async_block_till_done()
    assert entry.options["battery_first_soc"] == 70
    hass.states.async_set("input_boolean.heater", "off")
    reply = await _send(client, {"type": "homesaldo/appliance/save", "title": "Heater", "data": {
        "component_type": "switch_load", "target_entity": "input_boolean.heater", "initial_rules": {"on_above": 2.2},
    }}, counter)
    assert reply["success"]
    await hass.async_block_till_done()
    heater = next(c for c in entry.runtime_data.components.values() if c.name == "Heater")
    assert heater.rules["on_above"] == 2.2


async def test_a_phone_that_fails_the_test_is_named(hass: HomeAssistant, hass_ws_client) -> None:
    """The test message goes to every phone; the one that fails is named, the others still get it."""
    await _setup(hass)
    received: list[str] = []

    def good(call: ServiceCall) -> None:
        received.append(call.data["message"])

    def bad(call: ServiceCall) -> None:
        raise HomeAssistantError("phone away")

    hass.services.async_register("notify", "good_phone", good)
    hass.services.async_register("notify", "bad_phone", bad)
    client = await hass_ws_client(hass)
    reply = await _send(client, {"type": "homesaldo/notify/test", "services": ["notify.good_phone", "notify.bad_phone"]}, [0])
    assert reply["success"] and received
    assert "notify.bad_phone" in str(reply["result"])


async def test_each_viewer_gets_the_sentences_in_their_own_language(hass: HomeAssistant, hass_ws_client) -> None:
    """On Automatic the panel's viewer decides the language; a chosen language holds for everyone."""
    entry = await _setup(hass)
    runtime = entry.runtime_data
    client = await hass_ws_client(hass)
    counter = [0]

    def reason(reply: dict[str, Any]) -> str:
        return str(reply["result"]["components"][0]["reason"])

    nl = await _send(client, {"type": "homesaldo/state", "language": "nl-NL"}, counter)
    assert nl["result"]["hub"]["lang"] == "nl"
    assert reason(nl).startswith("Net opgestart")
    en = await _send(client, {"type": "homesaldo/state", "language": "en-GB"}, counter)
    assert en["result"]["hub"]["lang"] == "en"
    assert reason(en).startswith("Just started")
    own = await _send(client, {"type": "homesaldo/state"}, counter)
    assert own["result"]["hub"]["lang"] == runtime.lang
    # The entity keeps HomeSaldo's own language, like the logbook.
    assert str(runtime.components[next(iter(runtime.components))].reason).startswith("Just started")

    runtime.fixed_lang = "en"
    fixed = await _send(client, {"type": "homesaldo/state", "language": "nl"}, counter)
    assert fixed["result"]["hub"]["lang"] == "en"
    assert reason(fixed).startswith("Just started")


def test_every_command_that_changes_something_is_for_admins_only() -> None:
    """Only reading, the preview and the modes (like the mode entity) are open to every user."""
    import ast
    import re
    from pathlib import Path

    open_to_all = {"homesaldo/state", "homesaldo/preview", "homesaldo/appliance/mode"}
    source = Path(__file__).parents[1] / "custom_components" / "homesaldo" / "websocket.py"
    commands: dict[str, bool] = {}
    for node in ast.parse(source.read_text()).body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        decorators = [ast.unparse(d) for d in node.decorator_list]
        for text in decorators:
            found = re.search(r"""['"](homesaldo/[a-z_/]+)['"]""", text)
            if "websocket_command" in text and found:
                commands[found.group(1)] = any("require_admin" in d for d in decorators)
    assert "homesaldo/feedback" in commands and len(commands) >= 17
    assert [c for c, admin in commands.items() if not admin and c not in open_to_all] == []


async def test_a_user_without_admin_rights_cannot_give_thumbs(hass, hass_ws_client, hass_read_only_access_token) -> None:
    entry = await _setup(hass)
    boiler = next(iter(entry.runtime_data.components.values()))
    client = await hass_ws_client(hass, hass_read_only_access_token)
    counter = [0]
    reply = await _send(client, {"type": "homesaldo/feedback", "subentry_id": boiler.subentry_id, "time": "x", "value": "up"}, counter)
    assert not reply["success"] and reply["error"]["code"] == "unauthorized"
