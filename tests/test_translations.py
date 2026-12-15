"""Every text exists in English and Dutch, with the same placeholders: a translation never loses a value."""

from __future__ import annotations

import json
import re
from pathlib import Path

from custom_components.homesaldo import texts

FIELD = re.compile(r"\{(\w+)")
ROOT = Path(__file__).parent.parent / "custom_components" / "homesaldo"


def _flat(tree: dict, prefix: str = "") -> dict[str, str]:
    out: dict[str, str] = {}
    for key, value in tree.items():
        if isinstance(value, dict):
            out.update(_flat(value, f"{prefix}{key}."))
        else:
            out[f"{prefix}{key}"] = str(value)
    return out


def _same(en: dict[str, str], nl: dict[str, str], where: str) -> None:
    assert en.keys() == nl.keys(), f"{where}: keys differ {set(en) ^ set(nl)}"
    for key, text in en.items():
        assert set(FIELD.findall(text)) == set(FIELD.findall(nl[key])), f"{where} {key}: placeholders differ"


def test_python_texts_match() -> None:
    for name in dir(texts):
        table = getattr(texts, name)
        if name.isupper() and isinstance(table, dict) and {"en", "nl"} <= table.keys():
            en, nl = table["en"], table["nl"]
            if isinstance(en, dict):
                _same(_flat({str(k): v for k, v in en.items()}), _flat({str(k): v for k, v in nl.items()}), name)
            else:
                _same({name: en}, {name: nl}, name)


def test_translation_files_match() -> None:
    en = _flat(json.loads((ROOT / "translations" / "en.json").read_text()))
    nl = _flat(json.loads((ROOT / "translations" / "nl.json").read_text()))
    strings = _flat(json.loads((ROOT / "strings.json").read_text()))
    _same(en, nl, "translations")
    assert strings == en
