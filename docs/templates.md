# Templates
<!-- agent-hint
covers: the SYSTEM_* templates, their page files and methods, page data, when pages close, requests that show no page
source: ovos_legacy_mycroft_gui/__init__.py, ovos_legacy_mycroft_gui/page.py
generated: no
verify: python3 docs/check_examples.py
see: protocol.md
-->

This page lists the page requests that the plugin handles. It also says what the plugin does with the page data.

A skill asks for a page with a `gui.page.show` message. `ovos-gui` calls the method of the adapter for that template. The plugin then sends the page address `SYSTEM:<file>` to the client. See [the message sequence](protocol.md#example-one-page).

## Template table

| Template | Page file | Method |
| :--- | :--- | :--- |
| `SYSTEM_idle` | `Idle.qml` | `handle_show_idle` |
| `SYSTEM_loading` | `Loading.qml` | `handle_show_loading` |
| `SYSTEM_status` | `Status.qml` | `handle_show_status` |
| `SYSTEM_error` | `Error.qml` | `handle_show_error` |
| `SYSTEM_text` | `Text.qml` | `handle_show_text` |
| `SYSTEM_image` | `Image.qml` | `handle_show_image` |
| `SYSTEM_animated_image` | `AnimatedImage.qml` | `handle_show_animated_image` |
| `SYSTEM_list` | `List.qml` | `handle_show_list` |
| `SYSTEM_grid` | `Grid.qml` | `handle_show_grid` |
| `SYSTEM_table` | `Table.qml` | `handle_show_table` |
| `SYSTEM_html` | `Html.qml` | `handle_show_html` |
| `SYSTEM_url` | `Url.qml` | `handle_show_url` |
| `SYSTEM_audio_player` | `AudioPlayer.qml` | `handle_show_audio_player` |
| `SYSTEM_video_player` | `VideoPlayer.qml` | `handle_show_video_player` |
| `SYSTEM_media_player` | `MediaPlayer.qml` | `handle_show_media_player` |
| `SYSTEM_clock` | `Clock.qml` | `handle_show_clock` |
| `SYSTEM_timer` | `Timer.qml` | `handle_show_timer` |
| `SYSTEM_weather` | `Weather.qml` | `handle_show_weather` |
| `SYSTEM_map` | `Map.qml` | `handle_show_map` |
| `SYSTEM_confirm` | `Confirm.qml` | `handle_show_confirm` |
| `SYSTEM_select` | `Select.qml` | `handle_show_select` |
| `SYSTEM_face` | `Face.qml` | `handle_show_face` |
| `SYSTEM_ocp_now_playing` | `OCPNowPlaying.qml` | `handle_show_ocp_now_playing` |
| `SYSTEM_ocp_search` | `OCPSearch.qml` | `handle_show_ocp_search` |
| `SYSTEM_ocp_playlist` | `OCPPlaylist.qml` | `handle_show_ocp_playlist` |

## Requests that show no page

| Request | Reason |
| :--- | :--- |
| `SYSTEM_ocp_now_playing`, `SYSTEM_ocp_search`, `SYSTEM_ocp_playlist` | `ovos-gui` calls `dispatch_template` of the base class, and that table has no entry for these names. Only a direct call of the method shows the page. |
| `SYSTEM_input` | The plugin has no page file and no method for this template. |
| A custom `.qml` page of a skill | The plugin has no `on_legacy_page` method, so `ovos-gui` skips it. |

## Page data

The plugin keeps the data of each skill. When a page shows, it sends one `mycroft.session.set` message for each key.

The plugin does not send the keys `__from`, `__idle` and `__animations`.

A `gui.value.set` message reaches the client immediately only when the page of that skill is on top of the stack. Otherwise, the client gets the data with the next page request of that skill. A client that connects gets the data of each skill on the stack.

A key that a skill removes with a `None` value stays in the data that the plugin keeps. The plugin sends no message that removes it from the client.

## When a page closes

`ovos-gui` calls `on_namespace_deactivated` when it closes the page of a skill. The plugin then removes the skill from the stack of each client. It also deletes the data that it keeps for the skill.

The bus message `mycroft.device.show.idle` removes all skills from the stack.

---
[← Prev](index.md) · [Home](index.md) · [Next →](protocol.md)
