# Documentation

| Page | Contents |
| :--- | :--- |
| [Architecture](architecture.md) | How ovos-gui, the adapter and ovos-shell work together. |
| [Configuration](configuration.md) | The settings of the adapter in `mycroft.conf`. |
| [Shell pages](shell-pages.md) | The home screen, the settings, the theme editor, Wi-Fi and night mode. |

## Agent hints

- The adapter class is `LegacyMycroftGuiPlugin` in `ovos_legacy_mycroft_gui/__init__.py`.
- `screen.py` keeps the namespace stack of each session and makes the protocol messages.
- `page.py` finds the QML file of a template or a legacy page.
- The tests in `test/unittests/` replace the WebSocket clients with a recorder. `test_shell.py` runs the adapter under the `NamespaceManager` of ovos-gui.
