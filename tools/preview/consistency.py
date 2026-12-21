"""Check that every number the panel shows agrees with the same number elsewhere, and that parts add up.

Run before a release, next to the tests:  python3 tools/preview/consistency.py [chrome-path]

It opens the demo page (index.html) in several situations: the demo scenes, little sun in the evening,
a battery charging from the grid, exporting while the battery runs, and a day where the grid filled
the battery. In each it reads the values the panel marks with data-c="key=value" on the dashboard,
in every appliance window and on Now & next, in English and in Dutch, and checks:

- the same key always has the same value (the sun now, who goes next and at what time, the trial);
- the ring and the sun bar under it: their parts add up to the house and the sun shown, the sun to the
  house is the same number in both, and the middle is sun plus battery of the house, as a share of it;
- the home balance: each bar's total is the sum of its parts, "used yourself" is the sun to the
  house plus the battery, export and import hold at least the bars' grid parts, and the balance is
  their difference;
- trials that are on day 1 add up to what the dashboard says simulation gave today.
"""

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGE = Path(__file__).with_name("index.html")

# (name, scene, changes to the hub, changes to today's energy, put every trial on day 1, later sun windows)
LATER = {"boiler": [["15:00", "18:00"]], "aircos": [["15:30", "17:00"]]}
SITUATIONS = [
    ("demo scene", 0, {}, {}, False, {}),
    ("demo scene, every trial on day 1", 1, {}, {}, True, {}),
    ("evening, a little sun", 0, {"solar_kw": 0.1, "grid_kw": 0.58, "battery_kw": 0.0, "signal_kw": 0.1}, {}, False, {}),
    ("battery charging from the grid", 0, {"solar_kw": 0.0, "grid_kw": 2.0, "battery_kw": 1.5, "signal_kw": 0.0}, {}, False, {}),
    ("exporting while the battery runs", 2, {"solar_kw": 3.0, "grid_kw": -2.0, "battery_kw": -0.5, "signal_kw": 3.0}, {}, False, {}),
    ("night", 0, {"solar_kw": 0.0, "grid_kw": 0.4, "battery_kw": -0.3, "signal_kw": 0.0}, {}, False, {}),
    ("the grid filled the battery today", 0, {}, {"grid_battery": 1.2, "battery_grid": 0.4, "imported": 4.4, "exported": 5.9,
                                                    "sun_grid": 5.5, "grid_house": 3.2}, False, {}),
    ("sun comes later today", 0, {}, {}, False, LATER),
    ("the next one goes after others", 0, {"signal_kw": 2.4, "next": {"id": "boiler", "name": "Kitchen boiler", "limit": 1.5,
                                                                        "signal": 0.8, "simulation": True}}, {}, False, LATER),
]

COLLECT = """() => {
  const p = document.querySelector('homesaldo-panel');
  // The go-live advice comes as a sentence: its kWh must be the trial's.
  const tips = (p._data.tips || []).filter((t) => t.id.startsWith('live:')).map((t) => `tip-${t.id}=${t.text}`);
  return [...[...p.shadowRoot.querySelectorAll('[data-c]')].map((el) => el.dataset.c), ...tips];
}"""


def number(text: str) -> float:
    return float(text.replace(",", ".")) if text else 0.0


def check(values: dict[str, set[str]], where: str) -> list[str]:
    problems: list[str] = []
    one: dict[str, str] = {}
    for key, found in values.items():
        if len(found) > 1:
            problems.append(f"{where}: {key} shows {sorted(found)}")
        one[key] = sorted(found)[0]

    def val(key: str) -> float:
        return number(one.get(key, "0"))

    def near(a: float, b: float) -> bool:
        return abs(a - b) < 0.051

    for ring, total in (("house", "ring-house"), ("sun", "sun-now")):
        parts = [key for key in one if key.startswith(f"ring-{ring}-")]
        if parts and not near(val(total), sum(val(k) for k in parts)):
            problems.append(f"{where}: {ring} {one.get(total)} kW is not the sum of its parts")
    if "ring-house-sun" in one and "ring-sun-house" in one and one["ring-house-sun"] != one["ring-sun-house"]:
        problems.append(f"{where}: sun to the house is {one['ring-house-sun']} in the ring, {one['ring-sun-house']} under it")
    if one.get("ring-own") and val("ring-house") > 0:
        own = round(100 * (val("ring-house-sun") + val("ring-house-battery")) / val("ring-house"))
        if round(val("ring-own")) != own:
            problems.append(f"{where}: ring middle {one['ring-own']}% is not sun + battery of the house ({own}%)")
    for bar in ("sun", "use"):
        parts = [key for key in one if key.startswith(f"saldo-{bar}-")]
        if parts and not near(val(f"saldo-{bar}"), sum(val(k) for k in parts)):
            problems.append(f"{where}: {bar} bar {one[f'saldo-{bar}']} is not the sum of its parts")
    if "saldo-self" in one:
        if "saldo-sun-house" in one and not near(val("saldo-self"), val("saldo-sun-house") + val("saldo-sun-battery")):
            problems.append(f"{where}: used yourself {one['saldo-self']} is not sun to house + battery")
        if val("saldo-out") + 0.05 < val("saldo-sun-export") or val("saldo-in") + 0.05 < val("saldo-use-grid"):
            problems.append(f"{where}: export or import is less than the grid part of its bar")
        if not near(val("saldo-net"), abs(val("saldo-out") - val("saldo-in"))):
            problems.append(f"{where}: the balance {one['saldo-net']} is not export minus import")
    for key, text in one.items():
        if key.startswith("tip-live:"):
            trial = one.get(f"trial-sun:{key.split(':', 1)[1]}")
            if trial and f"{trial.split('|')[1]} kWh" not in text:
                problems.append(f"{where}: the go-live advice says '{text}', the trial {trial.split('|')[1]} kWh")
    trials = {k: v for k, v in one.items() if k.startswith("trial-sun:")}
    if trials and "sim-today" in one and all(v.split("|")[0] == "1" for v in trials.values()):
        total = sum(number(v.split("|")[1]) for v in trials.values())
        if abs(total - val("sim-today")) > 0.1:
            problems.append(f"{where}: the trials of today give {total:.1f} kWh, the dashboard {one['sim-today']}")
    return problems


def main(executable: str | None = None) -> int:
    problems: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=executable, args=["--allow-file-access-from-files"])
        for lang in ("en", "nl"):
            page = browser.new_page(viewport={"width": 1100, "height": 900})
            page.goto(PAGE.as_uri() + ("?lang=nl" if lang == "nl" else ""))
            page.wait_for_timeout(800)
            for name, scene, hub, today, day_one, later in SITUATIONS:
                page.evaluate("() => { delete document.querySelector('homesaldo-panel')._load; }")
                page.evaluate(f"window.showScene({scene})")
                page.wait_for_timeout(200)
                page.evaluate(
                    """([hub, today, dayOne, later]) => {
                      const p = document.querySelector('homesaldo-panel');
                      Object.assign(p._data.hub, hub);
                      Object.assign(p._data.energy.today, today);
                      for (const [id, windows] of Object.entries(later)) {
                        p._data.plan.appliances[id].expected = windows;
                        const c = p._data.components.find((x) => x.id === id);
                        c.on = false; c.mode = "auto";
                      }
                      if (dayOne) {
                        p._data.components.forEach((c) => { if (c.trial) { c.trial.days = 1; c.trial.since = p._data.energy.today.day; } });
                        p._data.tips = (p._data.tips || []).filter((t) => !t.id.startsWith('live:'));  // its fixed text is for day 3
                      }
                      p._load = async () => {};  // keep the changed numbers while we look
                    }""",
                    [hub, today, day_one, later],
                )
                values: dict[str, set[str]] = defaultdict(set)
                ids = page.evaluate("() => document.querySelector('homesaldo-panel')._data.components.map((c) => c.id)")
                for view in ["dashboard", *[f"dialog:{i}" for i in ids], "plan"]:
                    tab = "dashboard" if view.startswith("dialog:") else view
                    dialog = view.split(":", 1)[1] if view.startswith("dialog:") else ""
                    page.evaluate(
                        "([tab, dialog]) => { const p = document.querySelector('homesaldo-panel'); p._tab = tab; p._dialog = dialog || null; p._render(); }",
                        [tab, dialog],
                    )
                    for item in page.evaluate(COLLECT):
                        key, _, value = item.partition("=")
                        values[key].add(value)
                problems += check(values, f"{lang} · {name}")
            page.close()
        browser.close()
    for problem in problems:
        print("✗", problem)
    print("consistent" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
