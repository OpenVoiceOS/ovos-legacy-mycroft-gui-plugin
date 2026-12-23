# AGENTS.md

A GUI adapter plugin (`opm.gui_adapter`) for `ovos-gui`. It serves the mycroft-gui WebSocket protocol and sends home screen data on the message bus.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_legacy_mycroft_gui/__init__.py` | `LegacyMycoftGuiPlugin` (spelled so), the template table and the display stack |
| `ovos_legacy_mycroft_gui/websocket.py` | Tornado server and the client messages |
| `ovos_legacy_mycroft_gui/page.py` | `GuiPage`, which builds the `SYSTEM:<file>` address |
| `ovos_legacy_mycroft_gui/homescreen.py` | `HomescreenManager`, the home screen events |
| `ovos_legacy_mycroft_gui/version.py` | The version. Do not edit it by hand. |
| `test/` | The entry point test and the requirements test |
| `docs/` | The user pages and `check_examples.py` |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e . pytest
.venv/bin/python -m pytest test       # build_tests.yml, coverage.yml
uvx ruff@0.15.22 check .              # lint.yml
python3 docs/check_examples.py        # docs tables against the code; no workflow runs it
```

The workflow files in `.github/workflows/` call the shared workflows of `OpenVoiceOS/gh-automations`. They run on pull requests to `dev` and `master`.

## Rules that a test or a workflow enforces

- Each third-party module that the package imports is in `dependencies` of `pyproject.toml` (`test/test_requirements.py`).
- The entry point `ovos-legacy-mycroft-gui` in `opm.gui_adapter` loads a subclass of `AbstractGUIPlugin` (`test/test_entry_point.py`).
- Each test file is under `test/` (`build_tests.yml` sets `test_path_strict`).

## Docs

A change to a template, a protocol message type, a home screen event or a setting needs a change in `docs/` or the README. Run `python3 docs/check_examples.py` after it.
