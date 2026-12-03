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
# How long each scene stays on screen, in milliseconds. Dashboard scenes are
# recorded as several frames so the moving dots show in the GIF.
DURATIONS = [2200, 2200, 2400, 2600, 2600, 3200, 3400, 3400, 2400, 2400]
ANIMATED_SCENES = {0, 1, 2, 3, 4}
FRAME_MS = 120


def main(executable: str | None = None, lang: str = "en") -> None:
    frames: list[Image.Image] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=executable, args=["--allow-file-access-from-files"]
        )
        page = browser.new_page(viewport={"width": 1100, "height": 1140})
        page.goto(PAGE.as_uri() + ("?lang=nl" if lang == "nl" else ""))
        page.wait_for_timeout(800)
        durations: list[int] = []
        for index, total in enumerate(DURATIONS):
            page.evaluate(f"window.showScene({index})")
            page.wait_for_timeout(250)
            count = total // FRAME_MS if index in ANIMATED_SCENES else 1
            for _ in range(count):
                frames.append(Image.open(BytesIO(page.screenshot())).convert("RGB"))
                durations.append(FRAME_MS if count > 1 else total)
                if count > 1:
                    page.wait_for_timeout(FRAME_MS)
        browser.close()

    OUT.mkdir(exist_ok=True)
    suffix = "" if lang == "en" else f"-{lang}"
    frames[len(frames) // 3].save(OUT / f"preview{suffix}.png")
    palette = [frame.quantize(colors=128, method=Image.Quantize.MEDIANCUT) for frame in frames]
    palette[0].save(
        OUT / f"preview{suffix}.gif", save_all=True, append_images=palette[1:], duration=durations, loop=0, optimize=True
    )


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None, sys.argv[2] if len(sys.argv) > 2 else "en")
