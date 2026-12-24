# Architecture

## Parts

| Part | Task |
| :--- | :--- |
| ovos-gui | Keeps the namespace stack of each session. Calls the hooks of each adapter. |
| This adapter | Changes the hook calls into mycroft-gui protocol messages. Owns the shell pages. |
| ovos-shell | Shows the pages. Connects to the core bus on port 8181 and to the adapter on port 18181. |
| PHAL plugins | Do the hardware and system tasks: power, SSH, factory reset, Wi-Fi, backlight. |

## Connection

1. ovos-shell sends `mycroft.gui.connected` on the core bus.
2. The adapter replies with `mycroft.gui.port`. The default port is 18181.
3. ovos-shell opens a WebSocket to `ws://<host>:18181/gui`.
4. The adapter sends the namespace stack of the client session to the client.

A client can send a `session_id` in its `mycroft.gui.connected` message on the GUI WebSocket. When it sends no `session_id`, its session is `default`. The adapter sends the messages of a session only to the clients of that session.

The adapter does not know the session before that message comes. Until then the client gets the stack of `default`, with its texts. Then the adapter removes that stack and sends the stack of the named session.

## Page paths

ovos-shell and the adapter run on the same device. The adapter sends the absolute path of a local QML file in each `mycroft.gui.list.insert` message.

| Page | QML file |
| :--- | :--- |
| A GUI-1 template | `ovos_legacy_mycroft_gui/ui/templates/<template>.qml` |
| A legacy page of a skill | `<XDG cache>/ovos_gui/<skill_id>/qt5/<page>.qml`. The `GUIInterface` of ovos-bus-client copies the QML files of a skill to this folder. |
| A settings page | `ovos_legacy_mycroft_gui/ui/settings/` |
| The home screen | `ovos_legacy_mycroft_gui/ui/homescreen/idle.qml` |

When no QML file exists, the adapter logs a warning and sends nothing.

## Namespace stack

Each namespace shows one page. Position 0 of the stack is the visible namespace.

The home screen is the resting namespace. It is at the bottom of the stack of each session, and it is not on the stack of ovos-gui. When ovos-gui removes the last namespace of a session, it calls `on_idle`, and the home screen shows.

| Hook from ovos-gui | Messages to the clients |
| :--- | :--- |
| `dispatch_template` | `mycroft.session.set` for each data key, then `mycroft.session.list.insert` or `mycroft.session.list.move` to position 0, then `mycroft.gui.list.insert` and `page_gained_focus`. |
| `on_legacy_page` | The same messages, with the QML file of the skill. |
| `on_session_update` | `mycroft.session.set` for each data key. |
| `on_namespace_deactivated` | `mycroft.session.list.remove` at the position of the namespace. |
| `on_idle` | `mycroft.session.list.move` of the home screen to position 0, when it is not at position 0. |
| `on_status_event` | `mycroft.events.triggered` in the `system` namespace, to all clients. |

## Events from the pages

The adapter puts each event from a client on the bus. The context of the message has the session of the client in `context["session"]["session_id"]`.

| Event from a page | Bus message |
| :--- | :--- |
| `confirm`, `select` or `input` from a `SYSTEM_confirm`, `SYSTEM_select` or `SYSTEM_input` page | `gui.interaction` with `namespace`, `event` and `data` (GUI-1 7.2). |
| Any other event | `<namespace>.<event_name>`. The `GUIInterface` of a skill receives this message. |

## Images

GUI-1 3.5 permits only `http(s)` URLs and `data:image/` URIs in an image key. The adapter removes all other values from `image`, `icon` and `media_image`, and from the `image` of the items in `items`, `media_playlist` and `media_search_results`. It logs a warning for each value that it removes.

## Home button

The home button of ovos-shell sends `system.display.homescreen`. The adapter then sends `gui.clear.namespace` to ovos-gui for each namespace above the home screen. ovos-gui removes the namespaces and calls the hooks of the adapter.
