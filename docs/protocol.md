# WebSocket protocol
<!-- agent-hint
covers: client connection, message order for one page, messages in both directions, session routing
source: ovos_legacy_mycroft_gui/__init__.py, ovos_legacy_mycroft_gui/websocket.py, ovos_legacy_mycroft_gui/page.py
generated: no
verify: python3 docs/check_examples.py
see: templates.md, homescreen.md
-->

This page is for a developer of a display client. It gives the messages that the plugin sends and reads.

## Example: one page

A skill with the ID `my.skill` shows `SYSTEM_text` for the first time, with one data key `text`. A connected client of the same session gets these messages in this order:

```json
{"type": "mycroft.session.set", "namespace": "my.skill", "data": {"text": "Hello"}}
{"type": "mycroft.session.list.insert", "namespace": "mycroft.system.active_skills", "position": 0, "data": [{"skill_id": "my.skill"}]}
{"type": "mycroft.gui.list.insert", "namespace": "my.skill", "position": 0, "data": [{"url": "SYSTEM:Text.qml", "page": "Text.qml"}]}
{"type": "mycroft.events.triggered", "namespace": "my.skill", "event_name": "page_gained_focus", "data": {"number": 0}}
```

## Connect a client

1. The client sends `mycroft.gui.connected` on the message bus, with a `gui_id` in the data.
2. The plugin replies with `mycroft.gui.port`. The data holds `port`, `gui_id` and `framework`.
3. The client opens a WebSocket to the port and the path of [`gui_websocket`](../README.md#configuration).
4. The plugin sends the skills on the stack, with their pages and data.

The `framework` value is the `framework` field of step 1. Without it, the `qt_version` field of the data gives the value. Without both, the `default_qt_version` setting of the adapter gives it.

## Messages from the plugin

| Type | When the plugin sends it |
| :--- | :--- |
| `mycroft.session.set` | It sends one data key of a skill. |
| `mycroft.session.list.insert` | A skill enters the stack. |
| `mycroft.session.list.move` | A skill on the stack moves to the top. |
| `mycroft.session.list.remove` | A skill leaves the stack. |
| `mycroft.gui.list.insert` | It shows a page of a skill. |
| `mycroft.events.triggered` | A page gets the focus, or a status event arrives. |

Each show inserts the page at position 0. The plugin sends no message that removes the page below it.

A status event from `ovos-gui` has the namespace `system`. Its `event_name` is the bus message type, and its `data` is the message data.

## Messages from a client

A message from a client is one JSON object. The plugin reads its fields from the top level of the object, next to `type`. For example, `mycroft.session.set` has the fields `namespace` and `data`.

| Type | What the plugin does |
| :--- | :--- |
| `mycroft.events.triggered` | It puts an event on the message bus. See the next table. |
| `mycroft.session.set` | It puts `<namespace>.set` on the message bus, with the `data` of the message. |
| `mycroft.gui.connected` | It records the `framework` and the `site_id` of the client, and puts the message on the message bus. |

The plugin logs a warning for each other type and drops the message.

| `event_name` | Bus message |
| :--- | :--- |
| `page_gained_focus` | `gui.page_gained_focus` |
| `system.gui.user.interaction` | `gui.page_interaction` |
| Other names | `<namespace>.<event_name>`, with the `parameters` as data |

For the first two events, the data holds `namespace`, `page_number` and `skill_id`. The plugin takes `page_number` from the `number` field of `parameters`. It takes `skill_id` from the `skillId` field of `parameters`. It does not read a `data` object for these events. A field that is absent gives `null`. For example: `{"type": "mycroft.events.triggered", "namespace": "my.skill", "event_name": "system.gui.user.interaction", "parameters": {"number": 0, "skillId": "my.skill"}}`.

The plugin adds `gui_framework` to the context of each of these bus messages.

A `mycroft.gui.connected` message that arrives on the WebSocket also causes a `mycroft.gui.port` reply. The plugin sends this reply on the message bus, not on the WebSocket.

## Sessions

The plugin calls the routing value of a client `site_id`. A client sets it in a `mycroft.gui.connected` message on the WebSocket. Put `site_id` at the top level of the JSON object, not in a `data` object: `{"type": "mycroft.gui.connected", "framework": "qt6", "site_id": "kitchen"}`. The default is `default`.

`ovos-gui` passes the `session_id` of a page request to the adapter. The plugin sends the page and its data only to clients with the same `site_id`. It sends a removal and a status event to all clients.

The plugin keeps one stack for all sessions. A new connection gets the whole stack. See [issue 12](https://github.com/OpenVoiceOS/ovos-legacy-mycroft-gui-plugin/issues/12).

## Reference

The server module names the [mycroft-gui transport protocol](https://github.com/MycroftAI/mycroft-gui/blob/master/transportProtocol.md) as its reference.

---
[← Prev](templates.md) · [Home](index.md) · [Next →](homescreen.md)
