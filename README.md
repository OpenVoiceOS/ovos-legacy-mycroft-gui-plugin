# ovos-legacy-mycroft-gui-plugin

A GUI adapter (`opm.gui_adapter`) for [ovos-gui](https://github.com/OpenVoiceOS/ovos-gui). It connects ovos-shell and the other mycroft-gui Qt5 clients to ovos-gui.

The adapter does these tasks:

- It serves the mycroft-gui WebSocket protocol on port 18181.
- It shows the GUI-1 templates (`SYSTEM_*`) with QML pages in the package.
- It passes legacy skill pages through to the client.
- It shows the home screen, the device settings, the theme editor and the Wi-Fi page of ovos-shell.

## Install

```bash
uv pip install --prerelease=allow ovos-legacy-mycroft-gui-plugin
# sunrise and sunset for night mode
uv pip install --prerelease=allow "ovos-legacy-mycroft-gui-plugin[solar]"
```

ovos-gui finds the adapter through its entry point `ovos-legacy-mycroft-gui`.

## Documentation

See [docs/index.md](docs/index.md).

## License

Apache-2.0. See [NOTICE](NOTICE) for the code from ovos-gui-plugin-shell-companion and ovos-skill-homescreen.
