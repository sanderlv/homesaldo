"""Check that every number the panel shows agrees with the same number elsewhere, and that parts add up.

Run before a release, next to the tests:  python3 tools/preview/consistency.py [chrome-path]

It opens the demo page (index.html) in several situations: the demo scenes, little sun in the evening,
a battery charging from the grid, exporting while the battery runs, and a day where the grid filled
the battery. In each it reads the values the panel marks with data-c="key=value" on the dashboard,
in every appliance window and on Now & next, in English and in Dutch, and checks:

- the same key always has the same value (the sun now, who goes next and at what time, the trial);
- today's use, as a ring and as a bar, and the line with where the sun went: their parts add up to the
  totals shown;
- the home balance: each bar's total is the sum of its parts, "used yourself" is the sun to the
  house plus the battery, export and import hold at least the bars' grid parts, and the balance is
  their difference;
- trials that are on day 1 add up to what the dashboard says simulation gave today;
- any total shown with its parts shown (key and key-part) is exactly the sum of those parts;
- every percentage marked with data-p="percent|part|total" is the part of the total as shown, so
  you can work it out by hand from the numbers next to it;
- the system status card has one picture (today's use), and in it every number shows once;
- every reason, check and attention point on the demo page is a sentence HomeSaldo itself can write (texts.py);
- with a meter away the dashboard says so, instead of showing zeros or "all good";
- every colour in every legend means one thing, for swatches and for the icons next to the numbers:
  its label is one of the words declared for that colour below. A new legend, or a colour with a second meaning, fails until it is declared here.

It looks at the dashboard in both views (flows and circles) and both looks (ring and bar), every appliance window,
Appliances and Now & next.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from collections import defaultdict
from pathlib import Path

from playwright.sync_api import sync_playwright

PAGE = Path(__file__).with_name("index.html")
TEXTS = Path(__file__).parents[2] / "custom_components" / "homesaldo" / "texts.py"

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
    ("the circles", 2, {}, {}, False, {}),
    ("an appliance set by hand", 4, {}, {}, False, {}),
    ("on holiday", 10, {}, {}, False, {}),
    ("the next one goes after others", 0, {"signal_kw": 2.4, "next": {"id": "boiler", "name": "Kitchen boiler", "limit": 1.5,
                                                                        "signal": 0.8, "simulation": True}}, {}, False, LATER),
]

# Every reason and check on the demo page must be a sentence HomeSaldo itself can write, or the pictures
# in the README promise something else than people get.
SPOKEN = """() => document.querySelector('homesaldo-panel')._data.components.flatMap((c) =>
  [c.reason, ...(c.checks || []).map((k) => k.text), ...(c.history || []).map((h) => h.reason)])
  .concat((document.querySelector('homesaldo-panel')._data.tips || []).map((t) => t.text)).filter(Boolean)"""

# A solar or grid sensor that is away: the panel says so, and draws no zeros.
AWAY = """() => {
  const p = document.querySelector('homesaldo-panel');
  Object.assign(p._data.hub, { measured: false, solar_kw: null, house_kw: null, signal_kw: null, next: null });
  p._data.tips = []; p._dialog = null; p._tab = 'dashboard'; p._load = async () => {}; p._render();
  const root = p.shadowRoot;
  return [...(root.querySelector('.health.ok') ? ['says all is good'] : []),
    ...(root.querySelector('.sankey svg, .flowsvg svg') ? ['still draws where the power goes'] : []),
    ...([...root.querySelectorAll('[data-c^="sun-now"]')].length ? ['still shows a number for the sun'] : [])];
}"""


def sentence_patterns(lang: str) -> re.Pattern[str]:
    """All sentences of texts.py in one pattern: perhaps a prefix, a sentence, and the parts that may follow."""
    spec = importlib.util.spec_from_file_location("homesaldo_texts", TEXTS)
    assert spec and spec.loader
    texts = importlib.util.module_from_spec(spec)
    sys.modules["homesaldo_texts"] = texts
    spec.loader.exec_module(texts)

    def pattern(template: str) -> str:
        parts = re.split(r"\{(\w+)\}", template)
        return "".join(".+?" if index % 2 else re.escape(part) for index, part in enumerate(parts))

    reasons = texts.REASONS[lang]
    whole = "|".join(pattern(t) for t in [*reasons.values(), *texts.NOTIFY[lang].values(), *texts.TIPS[lang].values()] if not t.startswith(" "))
    after = "|".join(pattern(t) for t in reasons.values() if t.startswith(" "))
    prefix = "|".join(re.escape(t) for t in [*texts.SIMULATION_PREFIX[lang].values(), reasons["sim_note"]])
    return re.compile(rf"(?:{prefix})?(?:{whole})(?:{after})*")


COLLECT = """() => {
  const p = document.querySelector('homesaldo-panel');
  // The go-live advice comes as a sentence: its kWh must be the trial's.
  const tips = (p._data.tips || []).filter((t) => t.id.startsWith('live:')).map((t) => `tip-${t.id}=${t.text}`);
  return [...[...p.shadowRoot.querySelectorAll('[data-c]')].map((el) => el.dataset.c), ...tips];
}"""


# What each colour means, with the words its legends may use. The colours are Home Assistant's
# energy colours (the panel's fallbacks, used when the theme has none) and HomeSaldo's green for "runs".
MEANINGS = {
    (255, 152, 0): ("the sun", {"zon", "sun", "huis", "house", "verwachting zon", "sun forecast", "zonoverschot",
                                "solar surplus", "zon (verwachting)", "sun (forecast)", "nodig om te starten", "needed to start"}),
    (72, 143, 194): ("power from the grid", {"net", "grid"}),
    (131, 83, 209): ("power back to the grid", {"terug", "export"}),
    (240, 98, 146): ("the battery charging", {"batterij", "battery", "thuisbatterij eerst tot", "home battery first up to"}),
    (77, 182, 172): ("the battery delivering", {"batterij", "battery"}),
    (76, 175, 80): ("runs, or may run", {"draait", "runs", "draaide", "ran", "waarschijnlijk", "probably", "nog vrij voor hem",
                                         "left for it", "zon over voor hem", "sun left for it", "uur waarin de auto op zon kan laden", "hour the car can charge on sun"}),
}
NEUTRAL = {"rest van het huis", "rest of the house", "boven deze lijn laadt de auto op zon", "the car charges on sun above this line"}

SWATCHES = """() => {
  const p = document.querySelector('homesaldo-panel');
  const out = [];
  for (const ei of p.shadowRoot.querySelectorAll('.ei')) {
    out.push([getComputedStyle(ei.querySelector('svg')).fill, (ei.dataset.l || '').trim().toLowerCase()]);
  }
  for (const sw of p.shadowRoot.querySelectorAll('.sw')) {
    const cs = getComputedStyle(sw);
    let color = cs.backgroundColor;
    if (!color || color === 'rgba(0, 0, 0, 0)' || color === 'transparent') {
      color = parseFloat(cs.borderTopWidth) > 0 && cs.borderTopStyle !== 'none' ? cs.borderTopColor : '';
    }
    const label = (sw.parentElement?.textContent || '').replace(/[0-9.,%]+/g, ' ').replace(/\\s+/g, ' ').trim().toLowerCase();
    if (color) out.push([color, label]);
  }
  return out;
}"""

ONCE = """() => {
  const card = document.querySelector('homesaldo-panel').shadowRoot.querySelector('.status')?.closest('.card');
  if (!card) return [];
  const problems = [];
  const pictures = card.querySelectorAll('svg.ring, .sb-bar').length;
  if (pictures > 1) problems.push(`the status card has ${pictures} pictures`);
  const seen = {};
  for (const el of card.querySelectorAll('[data-c]')) {
    const key = el.dataset.c.split('=')[0];
    seen[key] = (seen[key] || 0) + 1;
  }
  for (const [key, n] of Object.entries(seen)) if (n > 1) problems.push(`${key} shows ${n} times in the status card`);
  return problems;
}"""

PERCENTS = """() => [...document.querySelector('homesaldo-panel').shadowRoot.querySelectorAll('[data-p]')].map((el) => el.dataset.p)"""


def rgb(css: str) -> tuple[int, int, int] | None:
    """The colour without its transparency, from rgb(), rgba() or color(srgb ...)."""
    nums = [float(x) for x in re.findall(r"[0-9.]+", css)]
    if css.startswith("color(srgb") and len(nums) >= 3:
        return tuple(round(v * 255) for v in nums[:3])
    if css.startswith("rgb") and len(nums) >= 3:
        return tuple(round(v) for v in nums[:3])
    return None


def check_colours(pairs: list[list[str]], where: str) -> list[str]:
    problems: list[str] = []
    for css, label in pairs:
        colour = rgb(css)
        if colour is None:
            continue
        if max(colour) - min(colour) < 12:  # grey or white: no meaning of its own
            if label not in NEUTRAL:
                problems.append(f"{where}: grey swatch for '{label}' is not declared")
            continue
        meaning = MEANINGS.get(colour)
        if meaning is None:
            problems.append(f"{where}: colour {colour} for '{label}' means nothing declared")
        elif label not in meaning[1]:
            problems.append(f"{where}: colour {colour} means {meaning[0]}, but its legend says '{label}'")
    return problems


def check_percents(marks: list[str], where: str) -> list[str]:
    problems: list[str] = []
    for mark in marks:
        shown, part, total = mark.split("|")
        if number(total) > 0 and round(100 * number(part) / number(total)) != int(shown):
            problems.append(f"{where}: {shown}% is not {part} of {total}")
    return problems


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

    # Any total shown with its parts: key and key-part.
    for key in one:
        if ":" in key:
            continue
        parts = [k for k in one if k.startswith(f"{key}-") and "-" not in k[len(key) + 1:] and ":" not in k]
        if parts and not near(val(key), sum(val(k) for k in parts)):
            problems.append(f"{where}: {key} {one[key]} is not the sum of {', '.join(f'{k} {one[k]}' for k in sorted(parts))}")
    for a, b in (("batt-charge-sun", "real-battery"),):
        if a in one and b in one and one[a] != one[b]:
            problems.append(f"{where}: {a} {one[a]} differs from {b} {one[b]}")
    if "ring-house-sun" in one and "ring-sun-house" in one and one["ring-house-sun"] != one["ring-sun-house"]:
        problems.append(f"{where}: sun to the house is {one['ring-house-sun']} in the ring, {one['ring-sun-house']} under it")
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
            spoken = sentence_patterns(lang)
            for scene in range(page.evaluate("window.SCENES.length")):
                page.evaluate(f"window.showScene({scene})")
                page.wait_for_timeout(150)
                problems += [f"{lang} · scene {scene}: HomeSaldo never says '{line}'"
                             for line in page.evaluate(SPOKEN) if not spoken.fullmatch(line)]
            page.evaluate("window.showScene(0)")
            page.wait_for_timeout(150)
            problems += [f"{lang} · a meter is away: the dashboard {what}" for what in page.evaluate(AWAY)]
            page.evaluate("() => { delete document.querySelector('homesaldo-panel')._load; }")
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
                where = f"{lang} · {name}"
                dashboards = ["dashboard:flows:ring", "dashboard:circles:bar"]
                for view in [*dashboards, *[f"dialog:{i}" for i in ids], "appliances", "plan"]:
                    tab = "dashboard" if view.startswith(("dialog:", "dashboard:")) else view
                    dialog = view.split(":", 1)[1] if view.startswith("dialog:") else ""
                    flows, look = view.split(":")[1:] if view.startswith("dashboard:") else ("flows", "ring")
                    page.evaluate(
                        "([tab, dialog, flows, look]) => { const p = document.querySelector('homesaldo-panel'); p._tab = tab; p._view = flows; p._look = look; p._dialog = dialog || null; p._render(); }",
                        [tab, dialog, flows, look],
                    )
                    for item in page.evaluate(COLLECT):
                        key, _, value = item.partition("=")
                        values[key].add(value)
                    problems += check_percents(page.evaluate(PERCENTS), f"{where} · {view}")
                    problems += [f"{where} · {view}: {p}" for p in page.evaluate(ONCE)]
                    problems += check_colours(page.evaluate(SWATCHES), f"{where} · {view}")
                problems += check(values, where)
            page.close()
        browser.close()
    for problem in problems:
        print("✗", problem)
    print("consistent" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
