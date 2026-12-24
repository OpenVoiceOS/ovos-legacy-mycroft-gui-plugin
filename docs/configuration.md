# Configuration

The settings of the adapter are in `mycroft.conf`, under `gui.adapters.ovos-legacy-mycroft-gui`.

```json
{
  "gui": {
    "adapters": {
      "ovos-legacy-mycroft-gui": {
        "homescreen_weather": false,
        "examples_enabled": false,
        "auto_dim": false,
        "auto_nightmode": false,
        "sunrise_time": "06:30",
        "sunset_time": "20:30",
        "brightness_plugin": false
      }
    }
  }
}
```

| Key | Default | Meaning |
| :--- | :--- | :--- |
| `wallpaper` | the `selected_wallpaper` of `ovos-PHAL-plugin-wallpaper-manager` | The path of the home screen wallpaper at start. A later `homescreen.wallpaper.set` message replaces it. |
| `homescreen_weather` | `false` | Get the home screen weather from Open-Meteo. This sends the configured location to Open-Meteo. Set `true` only when no weather skill answers `skill-ovos-weather.openvoiceos.weather.request`. |
| `examples_enabled` | `false` | Show the utterance examples that skills register. |
| `randomize_examples` | `true` | Show the examples in random order. |
| `examples_prefix` | `false` | Show a prefix before each example. |
| `persistent_menu_hint` | `false` | Always show the hint for the pull-down menu. |
| `auto_dim` | `false` | Dim the display after `auto_dim_seconds` with no interaction. |
| `auto_dim_seconds` | `60` | The time before the display dims. |
| `default_brightness` | `100` | The brightness by day. |
| `low_brightness` | `20` | The brightness when dimmed. |
| `auto_nightmode` | `false` | Show the night clock and dim the display between sunset and sunrise. |
| `night_default_brightness` | `70` | The brightness by night. |
| `sunrise_time`, `sunset_time` | `06:30`, `20:30` | The times (HH:MM) that night mode uses without the `solar` extra, or on a day with no sunrise or sunset. |
| `brightness_plugin` | `false` | Send the brightness level to a PHAL plugin that drives the backlight. When `false`, ovos-shell dims its own pages. |

The display settings page writes `auto_dim` and `auto_nightmode` to the user `mycroft.conf`.

The GUI WebSocket uses the `gui_websocket` section of `mycroft.conf`: `host` (default `0.0.0.0`), `base_port` (default `18181`) and `route` (default `/gui`).

The home screen weather and the night mode use the `location` section of `mycroft.conf`: `coordinate.latitude`, `coordinate.longitude` and `timezone.code`.
