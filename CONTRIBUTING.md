# Contributing to HomeSaldo

Thank you for wanting to help.

## How it works

- The maintainer decides what goes into HomeSaldo. Please open an issue to discuss larger changes before you write code.
- Contributions are made through pull requests.
- By contributing, you agree that your contribution is licensed under the GPL-3.0, the same license as the project.
- Ideas that fall outside the principles in the README (for example price optimisation) may be declined. That is not personal; it keeps HomeSaldo focused.

## Code

- Code, comments and log messages are in English. User-facing text is translated in `translations/` (English and Dutch).
- Decision rules live in `engine.py` without Home Assistant imports, so they stay easy to read and test.
- A new appliance type gets its own rules and its own tests.
- Run the tests before you open a pull request:

```bash
pip install -r requirements_test.txt
pytest --cov=custom_components/homesaldo --cov-fail-under=95
```

- HomeSaldo follows the [Integration Quality Scale](https://developers.home-assistant.io/docs/core/integration-quality-scale/) up to Platinum (see `quality_scale.yaml`). Keep it that way: typed code that passes `mypy --strict` against the newest Home Assistant, texts in `strings.json` and both translations, and a test for every new path.

## Releasing

1. Bump `version` in `custom_components/homesaldo/manifest.json` and add the changes to `CHANGELOG.md`.
   A version with a letter, like `0.34.0b1`, becomes a pre-release: only users who turn on HomeSaldo's **Pre-release** switch in the Marketplace (HACS before 2026.11) get it. Put every change in a beta first (`b1`, `b2`, ...). Once testers are happy, set the version without a letter (`0.34.0`) with one CHANGELOG section that sums up the betas: that one is the release everyone gets.
2. Run `python tools/preview/consistency.py`. It must say `consistent`: every number agrees wherever it shows, parts add up to their totals, every percentage can be worked out from the numbers next to it, and every colour in every legend means one thing. A new legend or colour fails until its meaning is declared in `MEANINGS` there.
3. Look at every screen as someone who sees HomeSaldo for the first time, in Dutch and in English, in the dark and the light theme (`tools/preview/index.html?lang=nl&theme=light`), and go through this list:
   - Can I work out every number by hand from what is next to it? Does every sentence agree with the numbers on the same screen?
   - Does every colour mean one thing? Orange the sun, blue power from the grid, purple power back to the grid, pink the battery charging, teal the battery delivering, green runs. Nothing else gets those colours.
   - Does a word mean one thing? (*Room for the sun* is only the night feature.)
   - Are all words plain, from the user's side, without internal terms?
   - Do the demo scenes tell a story that adds up, so the stills do not show a contradiction?
4. Record a new preview of the panel: `python tools/preview/record.py` and `tools/preview/stills.py` (updates `images/preview.gif`, `images/preview.png` and the stills), and, only for a version without a letter, the website images and video in `website/site/img/` from them: the website and its demo show the tested version.
5. Push to `main`. When the Validate workflow passes, the Release workflow creates the GitHub release `vX.Y.Z` for the new version, with the notes from `CHANGELOG.md`.
