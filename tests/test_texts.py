"""Sentences in every language at once: as text they read in HomeSaldo's own language, the panel gets its viewer's."""

from __future__ import annotations

import copy
import pickle
from datetime import time

import pytest

from custom_components.homesaldo.texts import (
    Text,
    ev_simulation_prefix,
    explain_text,
    join_text,
    localize,
    notify_text,
    reason_text,
    simulation_prefix,
    text_for,
    tip_text,
)


def test_a_sentence_reads_in_its_own_language_and_knows_the_other() -> None:
    text = reason_text("nl", "above_on", {"signal": 2.5, "limit": 1.5})
    assert text == "Zon 2,5 kW, boven 1,5 kW: aan."
    assert isinstance(text, Text)
    assert text.in_lang("en") == "Sun at 2.5 kW, above 1.5 kW: on."
    assert text.in_lang("nl") == str(text)
    # A language it does not have falls back to its own.
    assert text.in_lang("de") == str(text)


def test_joining_keeps_both_languages() -> None:
    sim = simulation_prefix("en", True)
    reason = reason_text("en", "warmup")
    both = sim + reason + " (!)"
    assert both.in_lang("nl") == "Simulatie, zou aanzetten. Net opgestart: eerst twee minuten alleen kijken. (!)"
    assert ("> " + reason).in_lang("nl") == "> Net opgestart: eerst twee minuten alleen kijken."
    joined = join_text(" · ", [reason, "plain"], "en")
    assert isinstance(joined, Text) and joined.in_lang("nl").endswith(" · plain")
    assert join_text(", ", ["a", "b"], "en") == "a, b"
    assert not isinstance(join_text(", ", ["a", "b"], "en"), Text)


def test_a_sentence_inside_a_sentence_follows_the_language() -> None:
    when = explain_text("en", "day_today")
    line = explain_text("en", "night_window", when=when, sunrise=time(8, 30), start=time(6, 30))
    assert line.startswith("today: sunrise 08:30")
    assert line.in_lang("nl").startswith("vandaag: zonsopkomst 08:30")


def test_copies_keep_their_translations() -> None:
    text = tip_text("en", "settings_name")
    for copied in (copy.deepcopy(text), pickle.loads(pickle.dumps(text))):
        assert isinstance(copied, Text)
        assert copied == text and copied.in_lang("nl") == text.in_lang("nl")


def test_localize_picks_the_viewers_language_everywhere() -> None:
    reason = reason_text("en", "warmup")
    payload = {"a": [reason, {"b": (reason, 1)}], "c": None, "d": "plain"}
    nl = localize(payload, "nl")
    assert nl == {"a": ["Net opgestart: eerst twee minuten alleen kijken.", {"b": ["Net opgestart: eerst twee minuten alleen kijken.", 1]}],
                  "c": None, "d": "plain"}
    assert type(nl["a"][0]) is str


def test_the_other_kinds_of_sentences() -> None:
    assert notify_text("en", "test").in_lang("nl").startswith("Test: meldingen")
    with pytest.raises(KeyError):
        notify_text("en", "does_not_exist")
    prefix = ev_simulation_prefix("en", "solar")
    assert prefix == "Simulation, would choose solar charging. "
    assert prefix.in_lang("nl") == "Simulatie, zou kiezen voor zonneladen. "
    assert text_for("xx", lambda lang: lang) == "en"
