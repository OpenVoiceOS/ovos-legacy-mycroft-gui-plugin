# ovos-legacy-mycroft-gui-plugin
<!-- agent-hint
covers: what the plugin does, install from source, mycroft.conf keys, known limits
source: pyproject.toml, ovos_legacy_mycroft_gui/__init__.py, ovos_legacy_mycroft_gui/websocket.py, ovos_legacy_mycroft_gui/homescreen.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) GUI adapter plugin connects [ovos-gui](https://github.com/OpenVoiceOS/ovos-gui) to display clients that use the mycroft-gui WebSocket protocol. `ovos-gui` passes each `SYSTEM_*` page request to the plugin. The plugin tells the client which page to show, and sends the data of that page. It also puts the data for a home screen on the message bus.

The plugin ships no QML file. It sends a page address such as `SYSTEM:Text.qml`, and the client must find that file. The default branches of [mycroft-gui-qt6](https://github.com/OpenVoiceOS/mycroft-gui-qt6), [mycroft-gui-qt5](https://github.com/OpenVoiceOS/mycroft-gui-qt5) and [ovos-shell](https://github.com/OpenVoiceOS/ovos-shell) have no code for these addresses. Thus these clients do not show the pages.

## Install

PyPI has no release of this package. Install it from the `dev` branch, into the environment that runs `ovos-gui`:

```bash
git clone -b dev https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin
uv pip install --prerelease=allow ./ovos-legacy-mycroft-gui-plugin 'ovos-gui>=1.6.1a1'
```

The `--prerelease=allow` option is necessary because only prereleases of `ovos-gui` and `ovos-plugin-manager` load GUI adapter plugins. The version floor makes uv replace an older `ovos-gui` that is already installed.

Restart `ovos-gui`. Its log holds this text:

```text
Loaded GUI adapter plugin: ovos-legacy-mycroft-gui
```

`ovos-gui` loads each installed adapter, and no setting selects one. To stop the use of this adapter, uninstall the package.

## Configuration

All keys are optional. This `mycroft.conf` block shows the default values:

```json
{
  "gui": {
    "default_qt_version": 5,
    "adapters": {
      "ovos-legacy-mycroft-gui": {
        "default_qt_version": 5
      }
    }
  },
  "gui_websocket": {
    "host": "127.0.0.1",
    "base_port": 18181,
    "route": "/gui"
  },
  "homescreen": {
    "examples_enabled": true,
    "examples_prefix": false,
    "randomize_examples": true
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `gui_websocket.host` | `127.0.0.1` (`0.0.0.0` before ovos-config 2.3.8a2) | The address on which the WebSocket server listens. |
| `gui_websocket.base_port` | `18181` | The port of the server. |
| `gui_websocket.route` | `/gui` | The URL path of the server. |
| `gui.adapters.ovos-legacy-mycroft-gui.default_qt_version` | `5` | The framework name in the `mycroft.gui.port` reply, when the client names none. `6` gives `qt6`, and other numbers give `qt5`. |
| `gui.default_qt_version` | `5` | The framework name that the plugin records for a client, when its `mycroft.gui.connected` message on the WebSocket names none. |
| `homescreen.examples_enabled` | `true` | With `false`, the examples event sets `skill_info_enabled` to `false`. |
| `homescreen.examples_prefix` | `false` | The value of `skill_info_prefix` in the examples event. |
| `homescreen.randomize_examples` | `true` | Shuffle the example utterances. |

The default of `host` comes from the `mycroft.conf` of [ovos-config](https://github.com/OpenVoiceOS/ovos-config). It is `127.0.0.1` from ovos-config 2.3.8a2. In earlier releases, the stable 2.1.1 included, it is `0.0.0.0`. Without a `gui_websocket` section, the code uses `0.0.0.0`. The value `0.0.0.0` opens the server to the whole network. Set `127.0.0.1` in your `mycroft.conf` unless a display client runs on another computer.

The server does not read `gui_websocket.ssl`. It serves `ws://` only.

The home screen data also uses the `lang`, `date_format` and `time_format` keys. See [Home screen](docs/homescreen.md#settings).

The framework name does not change the page addresses.

## Limits

| Limit | Effect |
| :--- | :--- |
| The plugin keeps one display stack for all sessions ([issue 12](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin/issues/12)) | With more than one session, a client can keep a page that closed |
| The plugin has no `any_client_connected` method ([issue 11](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin/issues/11)) | `gui.status.request` answers `connected: false` while a client is connected |
| Some page requests have no page in this plugin | See [Requests that show no page](docs/templates.md#requests-that-show-no-page) |

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Templates](docs/templates.md) | The page requests that the plugin shows, and those that it does not |
| [WebSocket protocol](docs/protocol.md) | The messages between the plugin and a display client |
| [Home screen](docs/homescreen.md) | The home screen events on the message bus |
| [OVOS technical manual: GUI adapters](https://openvoiceos.github.io/beta-technical-manual/gui-adapters/) | How `ovos-gui` uses adapter plugins |

## Related projects

- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) defines the `AbstractGUIPlugin` base class and the `opm.gui_adapter` entry point group.
- The shell in [mycroft-gui-qt6](https://github.com/OpenVoiceOS/mycroft-gui-qt6) reads the home screen events.

## License

Apache-2.0. See the `license` field in [pyproject.toml](pyproject.toml).
