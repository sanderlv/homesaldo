"""Record sharp stills of the HomeSaldo panel for the README and the forum.

Run from the repository root after record.py:
    python tools/preview/stills.py
It writes images/stills/*.png at twice the screen resolution.
"""

from __future__ import annotations

from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "tools" / "preview" / "index.html"
OUT = ROOT / "images" / "stills"

# (file name, scene, view, what to photograph)
STILLS = [
    ("status.png", 1, "flows", "homesaldo-panel .grid2"),
    ("flows.png", 3, "flows", "homesaldo-panel .sankey"),
    ("circles.png", 3, "circles", "homesaldo-panel .flowsvg"),
    ("ev-charger.png", 3, "dialog:car", "homesaldo-panel .dlg"),
    ("sun-chart.png", 5, "flows", "homesaldo-panel .content > .card >> nth=0"),
    ("order.png", 5, "flows", "homesaldo-panel .content > .card >> nth=1"),
    ("appliance.png", 5, "dialog:heatpump", "homesaldo-panel .dlg"),
    ("discover.png", 6, "flows", "homesaldo-panel .discover"),
    ("now-next.png", 7, "flows", "homesaldo-panel .content > .card >> nth=0"),
    ("settings.png", 8, "flows", "homesaldo-panel .settings"),
    ("logbook.png", 9, "flows", "homesaldo-panel .content > .card >> nth=0"),
    ("welcome.png", 11, "flows", "homesaldo-panel .welcome"),
]


def main(executable: str | None = None, lang: str = "en") -> None:
    out = OUT if lang == "en" else OUT / lang
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=executable, args=["--allow-file-access-from-files"])
        page = browser.new_page(viewport={"width": 1100, "height": 900}, device_scale_factor=2)
        page.goto(PAGE.as_uri() + ("?lang=nl" if lang == "nl" else ""))
        page.wait_for_timeout(800)
        for name, scene, view, selector in STILLS:
            page.evaluate(f"window.showScene({scene})")
            # "dialog:<id>" opens that appliance's window, where the sliders are.
            dialog = view.split(":", 1)[1] if view.startswith("dialog:") else ""
            view = "flows" if dialog else view
            page.evaluate(f"(() => {{ const p = document.querySelector('homesaldo-panel'); p._view = '{view}'; p._dialog = '{dialog}' || null; p._render(); }})()")
            page.wait_for_timeout(400)
            page.locator(selector).first.screenshot(path=str(out / name))
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None, sys.argv[2] if len(sys.argv) > 2 else "en")
