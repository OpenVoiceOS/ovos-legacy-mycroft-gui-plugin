# ovos-legacy-mycroft-gui-plugin documentation
<!-- agent-hint
covers: the reading order of the pages
source: ovos_legacy_mycroft_gui/__init__.py, ovos_legacy_mycroft_gui/websocket.py, ovos_legacy_mycroft_gui/homescreen.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md
-->

This plugin lets a mycroft-gui display client show what `ovos-gui` asks for. To install and configure it, see the [README](../README.md).

```mermaid
flowchart LR
    skill[Skill] -->|gui.page.show| gui[ovos-gui]
    gui -->|adapter methods| plugin[This plugin]
    plugin <-->|WebSocket| client[Display client]
    plugin -->|home screen events| bus[Message bus]
```

| Page | What you get there |
| :--- | :--- |
| [Templates](templates.md) | The page requests that the plugin shows, and those that it does not |
| [WebSocket protocol](protocol.md) | How a client connects, and each message in both directions |
| [Home screen](homescreen.md) | Each home screen event, its data, and the events that cause it |
