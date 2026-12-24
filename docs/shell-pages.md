# Shell pages

The adapter owns the pages that ovos-shell needs and that no skill shows.

## Home screen

The home screen is the page `idle.qml` in the namespace `ovos-skill-homescreen.openvoiceos`. The page and the namespace come from ovos-skill-homescreen, so ovos-shell needs no change. No skill is necessary.

The adapter sends the same data to the home screen of each session.

| Bus message | Effect on the home screen |
| :--- | :--- |
| `homescreen.register.app` | Adds an app to the apps bar. |
| `homescreen.register.examples` | Adds utterance examples, when `examples_enabled` is `true`. |
| `detach_skill` | Removes the apps and examples of the skill. |
| `homescreen.wallpaper.set` | Sets the wallpaper. At start the adapter shows the configured wallpaper: the adapter key `wallpaper`, else `PHAL.ovos-PHAL-plugin-wallpaper-manager.selected_wallpaper` in mycroft.conf. It then sends `homescreen.metadata.get`, and the wallpaper manager replies. |
| `skill-ovos-weather.openvoiceos.weather.response` | Sets the weather. The adapter sends the request every 15 minutes. |
| `ovos.notification.update_counter`, `ovos.notification.update_storage_model` | Sets the notifications. |
| `ovos.widgets.timer.*`, `ovos.widgets.alarm.*` | Updates the timer and alarm widgets. |
| `gui.player.media.service.sync.status`, `ovos.common_play.track_info.response` | Updates the media widget. |
| `mycroft.network.connected`, `mycroft.internet.connected`, `enclosure.notify.no_internet` | Sets the connectivity state. |

The time and the date update every 10 seconds, with `ovos-date-parser`.

## Weather

A weather skill answers the weather request. On a device with no weather skill, set `homescreen_weather` to `true`: then the adapter itself answers `skill-ovos-weather.openvoiceos.weather.request` with the current weather from Open-Meteo, at the location in `mycroft.conf`. The latitude and the longitude of the device go to Open-Meteo. The adapter keeps an answer for 10 minutes. It uses `urllib` of the Python standard library.

## Settings

The Settings button of the pull-down menu sends `mycroft.device.settings`. The Wi-Fi button sends `ovos.phal.wifi.plugin.user.activated`. The adapter shows the settings pages in the namespace `ovos-legacy-mycroft-gui.settings`, through the `GUIInterface` of ovos-bus-client. ovos-gui keeps this namespace on its stack, so the back gesture and the timeouts of ovos-gui apply.

| Page | Bus messages |
| :--- | :--- |
| Home screen | Shows the one home screen of the adapter. |
| Customize, theme editor | `ovos.shell.gui.color.scheme.generate` writes a color scheme to `<XDG data>/OVOS/ColorSchemes/<name>.json`. `ovos.theme.get` reads the selected scheme from the `OvosTheme` file in `/etc/xdg` and `<XDG config>`. |
| Display | Auto dim and night mode. See [Night mode and dim](#night-mode-and-dim). |
| Wallpapers | `ovos.wallpaper.manager.*`, to ovos-PHAL-plugin-wallpaper-manager. |
| Wi-Fi | `ovos.phal.nm.scan`, `ovos.phal.nm.connect`, `ovos.phal.nm.disconnect` and `ovos.phal.nm.get.info`, to ovos-PHAL-plugin-network-manager. |
| SSH | `system.ssh.enable`, `system.ssh.disable`, to ovos-PHAL-plugin-system. |
| Developer | `ovos.phal.configuration.provider.*`: the adapter lists and edits the groups of `mycroft.conf`. |
| Factory reset | `system.factory.reset`, to ovos-PHAL-plugin-system. |
| About | Host name, IP address, kernel, Python, and the versions of the OVOS and HiveMind packages. |

The power entries of the pull-down menu send `system.reboot` and `system.shutdown` to ovos-PHAL-plugin-system. The adapter does not handle these messages.

## Night mode and dim

The adapter decides when to dim and when the night clock shows. It does not drive the backlight, because the backlight is hardware and a PHAL plugin owns it.

- With `brightness_plugin` set to `false`, the adapter sends `phal.brightness.control.auto.dim.update`. ovos-shell then dims its own pages.
- With `brightness_plugin` set to `true`, the adapter sends `phal.brightness.control.set` to the PHAL plugin that drives the backlight.

With the `solar` extra, the adapter gets sunrise and sunset from chronologia at the location in `mycroft.conf`. Without the extra, or on a day when the sun does not rise or set, it uses `sunrise_time` and `sunset_time`.

At sunset, the adapter sets the night brightness and sends `phal.brightness.control.auto.night.mode.enabled`. The home screen then shows the night clock. At sunrise, the adapter sends `ovos.homescreen.main_view.current_index.set` and the home screen shows the day view.
