# Copyright OpenVoiceOS contributors.
# Absorbed from OpenVoiceOS/ovos-gui-plugin-shell-companion (Apache-2.0).
# Licensed under the Apache License, Version 2.0; see NOTICE.
"""Auto dim and night mode of the display.

The adapter decides when to dim and when the night clock shows. It does not
drive the backlight. The level goes either to the QML dim of ovos-shell
(phal.brightness.control.auto.dim.update, the default), or, with
brightness_plugin true, to the PHAL plugin that drives the backlight
(phal.brightness.control.set).

Sunrise and sunset come from chronologia (the "solar" extra) at the configured
location. Without chronologia, or where the sun does not rise or set that day,
they come from sunrise_time and sunset_time (HH:MM).
"""
import threading
from datetime import datetime, timedelta
from typing import Optional, Tuple

from ovos_bus_client import Message
from ovos_config import Configuration
from ovos_utils.log import LOG
from ovos_utils.time import now_local

from ovos_legacy_mycroft_gui.config_ui import update_config

try:
    from chronologia.solar import NoSunEvent, sun_events
except ImportError:
    sun_events = None


def configured_time(reference: datetime, value: str, default: str) -> datetime:
    hours, mins = (value if ":" in str(value) else default).split(":")
    return reference.replace(hour=int(hours), minute=int(mins), second=0, microsecond=0)


def solar_time(day: datetime, field: str) -> Optional[datetime]:
    """Sunrise or sunset of day at the configured location, or None."""
    if sun_events is None:
        return None
    try:
        coordinate = Configuration()["location"]["coordinate"]
        event = getattr(sun_events(day.date(), coordinate["latitude"],
                                   coordinate["longitude"], zone=day.tzinfo), field)
        return None if isinstance(event, NoSunEvent) else event.datetime()
    except Exception:
        LOG.exception("Could not compute the sun times")
        return None


class BrightnessManager:
    def __init__(self, bus, config: dict):
        self.bus = bus
        self.config = config
        self.lock = threading.RLock()
        self.timers = {}
        self.default_brightness = config.get("default_brightness", 100)
        self.level = self.default_brightness

        self.handlers = {
            "phal.brightness.control.get": self.handle_get_brightness,
            "phal.brightness.control.sync": self.handle_sync_brightness,
            "gui.page_interaction": self.handle_undim,
            "gui.page_gained_focus": self.handle_undim,
            "recognizer_loop:wakeword": self.handle_undim,
            "recognizer_loop:record_begin": self.handle_undim,
            "ovos.listener.wakeword": self.handle_undim,
        }
        for msg_type, handler in self.handlers.items():
            bus.on(msg_type, handler)
        if self.night_mode_enabled:
            self.start_auto_night_mode()
        if self.auto_dim_enabled:
            self.start_auto_dim()

    def _schedule(self, name: str, when: datetime, action):
        self._cancel(name)
        delay = max(0.0, (when - now_local()).total_seconds())
        timer = threading.Timer(delay, action)
        timer.daemon = True
        self.timers[name] = timer
        timer.start()

    def _cancel(self, name: str):
        timer = self.timers.pop(name, None)
        if timer:
            timer.cancel()

    # brightness
    def set_brightness(self, level: int):
        with self.lock:
            level = int(level)
            if level == self.level:
                return
            self.level = level
            if self.config.get("brightness_plugin", False):
                self.bus.emit(Message("phal.brightness.control.set", {"brightness": level}))
            else:
                self.bus.emit(Message("phal.brightness.control.auto.dim.update",
                                      {"brightness": level}))

    def handle_get_brightness(self, message: Message):
        # a brightness PHAL plugin answers for itself
        if not self.config.get("brightness_plugin", False):
            self.bus.emit(message.response({"brightness": self.level}))

    def handle_sync_brightness(self, message: Message):
        """The slider of ovos-shell moved."""
        self.level = int(message.data.get("brightness", 100))
        if message.data.get("make_default"):
            self.default_brightness = self.level

    # auto dim
    @property
    def auto_dim_enabled(self) -> bool:
        return self.config.get("auto_dim", False) or \
            (self.night_mode_enabled and self.is_night())

    def _schedule_dim(self):
        seconds = self.config.get("auto_dim_seconds", 60)
        self._schedule("dim", now_local() + timedelta(seconds=seconds), self.dim)

    def start_auto_dim(self):
        if not self.config.get("auto_dim"):
            self.config["auto_dim"] = True
            update_config("auto_dim", True)
        self._schedule_dim()

    def stop_auto_dim(self):
        self._cancel("dim")
        self.restore()
        if self.config.get("auto_dim"):
            self.config["auto_dim"] = False
            update_config("auto_dim", False)

    def dim(self):
        if self.auto_dim_enabled:
            self.set_brightness(self.config.get("low_brightness", 20))
            if self.night_mode_enabled and self.is_night():
                self.bus.emit(Message("phal.brightness.control.auto.night.mode.enabled"))

    def restore(self):
        if self.level < self.default_brightness:
            self.set_brightness(self.default_brightness)

    def handle_undim(self, message: Optional[Message] = None):
        if self.auto_dim_enabled:
            self.restore()
            self._schedule_dim()

    # night mode
    @property
    def night_mode_enabled(self) -> bool:
        return self.config.get("auto_nightmode", False)

    def sun_times(self) -> Tuple[datetime, datetime]:
        """The next sunrise and the next sunset, both in the future."""
        now = now_local()
        times = []
        for field, key, default in (("sunrise", "sunrise_time", "06:30"),
                                    ("sunset", "sunset_time", "20:30")):
            when = None
            for day in (now, now + timedelta(days=1)):
                when = solar_time(day, field) or \
                    configured_time(day, self.config.get(key, default), default)
                if when > now:
                    break
            times.append(when)
        return times[0], times[1]

    def is_night(self) -> bool:
        sunrise, sunset = self.sun_times()
        return sunrise < sunset

    def start_auto_night_mode(self):
        if not self.config.get("auto_nightmode"):
            self.config["auto_nightmode"] = True
            update_config("auto_nightmode", True)
        if self.is_night():
            self.sunset()
        else:
            self.sunrise()

    def stop_auto_night_mode(self):
        self._cancel("sunrise")
        self._cancel("sunset")
        if self.config.get("auto_nightmode"):
            self.config["auto_nightmode"] = False
            update_config("auto_nightmode", False)

    def sunrise(self):
        if not self.night_mode_enabled:
            return
        self.default_brightness = self.config.get("default_brightness", 100)
        self.bus.emit(Message("ovos.homescreen.main_view.current_index.set",
                              {"current_index": 1}))
        self._schedule("sunset", self.sun_times()[1], self.sunset)
        if not self.auto_dim_enabled:
            self._cancel("dim")
            self.restore()

    def sunset(self):
        if not self.night_mode_enabled:
            return
        self.default_brightness = self.config.get("night_default_brightness", 70)
        self.set_brightness(self.default_brightness)
        self.bus.emit(Message("phal.brightness.control.auto.night.mode.enabled"))
        self._schedule("sunrise", self.sun_times()[0], self.sunrise)
        self._schedule_dim()

    def shutdown(self):
        for name in list(self.timers):
            self._cancel(name)
        for msg_type, handler in self.handlers.items():
            self.bus.remove(msg_type, handler)
