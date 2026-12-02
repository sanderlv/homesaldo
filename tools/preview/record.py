"""Record the README preview of the HomeSaldo panel.

Needs Playwright with a Chromium browser and Pillow:
    pip install playwright pillow && playwright install chromium
Run from the repository root:
    python tools/preview/record.py
It writes images/preview.gif and images/preview.png.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "tools" / "preview" / "index.html"
OUT = ROOT / "images"
# How long each scene stays on screen, in milliseconds.
DURATIONS = [2200, 2200, 2400, 2600, 3000, 2600, 2600]


def main(executable: str | None = None) -> None:
    frames: list[Image.Image] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=executable, args=["--allow-file-access-from-files"]
        )
        page = browser.new_page(viewport={"width": 1100, "height": 760})
        page.goto(PAGE.as_uri())
        page.wait_for_timeout(800)
        for index in range(len(DURATIONS)):
            page.evaluate(f"window.showScene({index})")
            page.wait_for_timeout(250)
            frames.append(Image.open(BytesIO(page.screenshot())).convert("RGB"))
        browser.close()

    OUT.mkdir(exist_ok=True)
    frames[2].save(OUT / "preview.png")
    palette = [frame.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for frame in frames]
    palette[0].save(
        OUT / "preview.gif", save_all=True, append_images=palette[1:], duration=DURATIONS, loop=0, optimize=True
    )


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
