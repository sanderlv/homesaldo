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
# The height of the animation. Each scene is cut below its last whole card, so no card is cut in half.
HEIGHT = 1300
# Moving dots: every frame is set to exactly FRAME_MS later, so the GIF shows the true speed and direction.
# (Taking a screenshot takes longer than FRAME_MS; with free-running animations fast dots seemed to go backwards.)
STEP_JS = """(t) => { const root = document.querySelector('homesaldo-panel').shadowRoot;
  root.getAnimations().forEach((a) => { a.pause(); a.currentTime = t; });
  root.querySelectorAll('svg').forEach((s) => { if (s.pauseAnimations) { s.pauseAnimations(); s.setCurrentTime(t / 1000); } }); }"""
CUT_JS = """(() => { const root = document.querySelector('homesaldo-panel').shadowRoot;
  const els = [...root.querySelectorAll('.content > *, .content .cards > *')];
  const bottoms = els.map((e) => Math.ceil(e.getBoundingClientRect().bottom)).filter((b) => b > 0 && b <= %d - 16);
  return bottoms.length ? Math.max(...bottoms) + 8 : %d; })()""" % (HEIGHT, HEIGHT)


def main(executable: str | None = None, lang: str = "en") -> None:
    frames: list[Image.Image] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=executable, args=["--allow-file-access-from-files"]
        )
        page = browser.new_page(viewport={"width": 1100, "height": HEIGHT})
        page.goto(PAGE.as_uri() + ("?lang=nl" if lang == "nl" else ""))
        page.wait_for_timeout(800)
        durations: list[int] = []
        for index, total in enumerate(DURATIONS):
            page.evaluate(f"window.showScene({index})")
            page.wait_for_timeout(250)
            count = total // FRAME_MS if index in ANIMATED_SCENES else 1
            cut = min(HEIGHT, int(page.evaluate(CUT_JS)))
            for step in range(count):
                page.evaluate(STEP_JS, step * FRAME_MS)
                page.wait_for_timeout(30)
                frame = Image.open(BytesIO(page.screenshot())).convert("RGB")
                if cut < HEIGHT:
                    # Below the last whole card: the page background instead of half a card.
                    frame.paste(frame.getpixel((4, cut - 4)), (0, cut, frame.width, HEIGHT))
                frames.append(frame)
                durations.append(FRAME_MS if count > 1 else total)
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
