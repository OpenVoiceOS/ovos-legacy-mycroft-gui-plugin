# Home screen
<!-- agent-hint
covers: home screen events, their data fields, intervals, the bus messages that the plugin reads, settings
source: ovos_legacy_mycroft_gui/homescreen.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, protocol.md
-->

This page lists the home screen events of the plugin. A display uses them to draw an idle screen with the time, the weather, notifications, apps and examples.

`HomescreenManager` sends these events on the message bus. The plugin makes one when `ovos-gui` gives it a bus connection.

## Example: register an app

A skill sends this message:

```json
{"type": "homescreen.register.app", "data": {"skill_id": "my.skill", "name": "Timer", "icon": "/path/icon.png", "event": "my.skill.open"}}
```

The plugin then sends `homescreen.data.apps` with this data, when no other skill has an app:

```json
{"applications_model": [{"name": "Timer", "thumbnail": "/path/icon.png", "action": "my.skill.open"}]}
```

`skill_id` is necessary. Without `name`, the plugin uses the skill ID.

## Events that the plugin sends

| Event | Data fields | When |
| :--- | :--- | :--- |
| `homescreen.data.time` | `time_string`, `date_string`, `weekday_string`, `day_string`, `month_string`, `year_string` | At start, then each 10 seconds |
| `homescreen.data.weather` | `weather_api_enabled`, `weather_code`, `weather_temp` | When the weather skill replies |
| `homescreen.data.wallpaper` | `wallpaper_path`, `selected_wallpaper` | On `homescreen.wallpaper.set` |
| `homescreen.data.notifications` | `notification_counter`, `notification_model` | On each notification update |
| `homescreen.data.apps` | `applications_model` | On an app registration, and when a skill with an app detaches |
| `homescreen.data.examples` | `skill_examples`, `skill_info_enabled`, `skill_info_prefix` | See [Examples](#examples) |
| `homescreen.data.connectivity` | `system_connectivity` | On a connectivity change |
| `homescreen.widget.timer` | `count` and the fields of `widget` | On a timer widget message |
| `homescreen.widget.alarm` | `count` and the fields of `widget` | On an alarm widget message |
| `homescreen.widget.media` | `enabled`, `widget`, `state` | On a player state change or a track information reply |

## Requests that the plugin sends

| Message | When |
| :--- | :--- |
| `homescreen.metadata.get` | At start, so that skills can register again |
| `skill-ovos-weather.openvoiceos.weather.request` | 5 seconds after start, then each 900 seconds |
| `ovos.notification.api.request.storage.model` | On a new notification count |
| `ovos.common_play.track_info` | When the player plays or pauses |

The [weather skill](https://github.com/OpenVoiceOS/ovos-skill-weather) answers the weather request. Without a reply, the plugin sends no weather event. A reply with no `report` field gives `weather_api_enabled: false`, `weather_code: 0` and an empty `weather_temp`.

## Messages that the plugin reads

| Message | Data that it reads | What the plugin does |
| :--- | :--- | :--- |
| `homescreen.register.app` | `skill_id`, `name`, `icon`, `event` | It stores the app and sends the apps event. |
| `homescreen.register.examples` | `skill_id`, `lang`, `utterances` | It stores the examples and sends the examples event. |
| `detach_skill` | `skill_id` | It removes the app and the examples of the skill. |
| `homescreen.wallpaper.set` | `url` | It splits the value at the last `/` and sends the wallpaper event. |
| `ovos.notification.update_counter` | `notification_counter` | It stores the count, asks for the list and sends the notifications event. |
| `ovos.notification.update_storage_model` | `notification_model` | It stores the list and sends the notifications event. |
| `skill-ovos-weather.openvoiceos.weather.response` | `report` | It sends the weather event. |
| `mycroft.network.connected` | | It sends connectivity `network`. |
| `mycroft.internet.connected` | | It sends connectivity `online`. |
| `enclosure.notify.no_internet` | | It sends connectivity `offline`. |
| `ovos.widgets.timer.update` | `widget`, `count` | It sends the timer widget event. |
| `ovos.widgets.timer.display` | `widget`, `count` | It sends the timer widget event. |
| `ovos.widgets.timer.remove` | `widget`, `count` | It sends the timer widget event. |
| `ovos.widgets.alarm.update` | `widget`, `count` | It sends the alarm widget event. |
| `ovos.widgets.alarm.display` | `widget`, `count` | It sends the alarm widget event. |
| `ovos.widgets.alarm.remove` | `widget`, `count` | It sends the alarm widget event. |
| `gui.player.media.service.sync.status` | `state` | State 1 is `playing`, state 2 is `paused`, and other values are `stopped`. |
| `ovos.common_play.track_info.response` | All fields | It sends the media widget event with these fields as `widget`. |
| `mycroft.ready` | | It sends the apps and connectivity events again, and the wallpaper and notifications that it has. |

The connectivity value is `offline` until a connectivity message arrives.

## Examples

The examples event holds only the utterances in the `lang` of the configuration. A registration without `lang` counts as `en-US`. The plugin drops empty utterances.

The plugin sends the event:

- 5 seconds after start
- on each examples registration
- when a skill with examples and no app detaches

Each send, also a timed one, starts a timer that sends the event again after 900 seconds.

`skill_info_enabled` is `true` only when `homescreen.examples_enabled` is `true` and the list is not empty.

## Settings

The examples keys are in the [README](../README.md#configuration). The time event also reads these global keys of `mycroft.conf`:

| Key | Default of ovos-config | Default in this code | Effect |
| :--- | :--- | :--- | :--- |
| `lang` | `en-US` | `en-US` | The language of the date and time strings, and of the examples. |
| `date_format` | `MDY` | `DMY` | The order of the date: `MDY`, `DMY`, `YMD` or `YDM`. |
| `time_format` | `half` | `full` | `full` gives a 24-hour clock. Other values give a 12-hour clock. |

[chronologia](https://github.com/TigreGotico/chronologia) builds the date and time strings in the format of the language: the date is `24/12/2026` in pt-PT and `24.12.2026` in de-DE. The 12-hour time has no AM or PM. The month is the form beside a day, with no preposition: "декабря" in Russian, "desembre" in Catalan. In Aragonese and Mirandese, the date is the ISO date, `2026-12-24`.

In a language with no names in chronologia, the event has the 24-hour time, the ISO date and the number of the month. `weekday_string` is then one space, because the page hides the date line when it is empty.

With another `date_format` value, the plugin logs an error and sends no time event.

---
[← Prev](protocol.md) · [Home](index.md)
