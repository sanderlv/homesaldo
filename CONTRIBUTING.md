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
2. Record a new preview of the panel: `python tools/preview/record.py` and `tools/preview/stills.py` (updates `images/preview.gif` and `images/preview.png`).
3. Push to `main`. When the Validate workflow passes, the Release workflow creates the GitHub release `vX.Y.Z` for the new version, with the notes from `CHANGELOG.md`.
