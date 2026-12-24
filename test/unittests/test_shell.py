"""The pages of the shell: home screen, weather, settings, Wi-Fi, theme, night mode."""
import json
import os
import threading
from datetime import timedelta
from os.path import join

import pytest
from ovos_bus_client import Message
from ovos_gui.namespace import NamespaceManager
from ovos_utils.xdg_utils import xdg_config_home, xdg_data_home

from ovos_legacy_mycroft_gui import brightness, settings, weather
from ovos_legacy_mycroft_gui.homescreen import PAGE, SKILL_ID as HOME


def collect(bus, msg_type):
    seen = []
    bus.on(msg_type, lambda m: seen.append(m))
    return seen


# home screen
def test_home_screen_is_the_resting_page(adapter):
    assert adapter.screen.resting == HOME
    assert adapter.screen.pages[(None, HOME)] == PAGE
    assert os.path.isfile(PAGE)


def test_configured_wallpaper_is_shown_at_start(monkeypatch):
    from ovos_legacy_mycroft_gui import homescreen
    conf = {"PHAL": {"ovos-PHAL-plugin-wallpaper-manager": {
        "selected_wallpaper": "/home/u/.local/share/wallpapers/background-04.png"}}}
    monkeypatch.setattr(homescreen, "Configuration", lambda: conf)
    assert homescreen.configured_wallpaper({}) == "/home/u/.local/share/wallpapers/background-04.png"
    assert homescreen.configured_wallpaper({"wallpaper": "/w/a.jpg"}) == "/w/a.jpg"
    monkeypatch.setattr(homescreen, "Configuration", lambda: {})
    assert homescreen.configured_wallpaper({}) is None


def test_start_values_carry_the_configured_wallpaper(clients, bus):
    from ovos_legacy_mycroft_gui import LegacyMycroftGuiPlugin
    plugin = LegacyMycroftGuiPlugin({"homescreen_weather": False,
                                     "wallpaper": "/w/x/bg.png"}, bus=bus)
    try:
        data = [m["data"] for s, m in clients.sent if m.get("namespace") == HOME]
        assert {"wallpaper_path": "/w/x/"} in data
        assert {"selected_wallpaper": "bg.png"} in data
    finally:
        plugin.shutdown()


def test_registered_app_reaches_every_client(adapter, clients, bus):
    bus.emit(Message("homescreen.register.app", {"skill_id": "s", "icon": "i.png",
                                                  "event": "s.open", "name": "S"}))
    assert ("*", {"type": "mycroft.session.set", "namespace": HOME,
                  "data": {"applications_model": [{"name": "S", "thumbnail": "i.png",
                                                    "action": "s.open"}]}}) in clients.sent


def test_weather_answer_reaches_home_screen(adapter, clients, bus):
    bus.emit(Message(weather.RESPONSE, {"report": {"weather_code": 3, "weather_temp": 11}}))
    data = [m["data"] for s, m in clients.sent if m.get("namespace") == HOME]
    assert {"weather_code": 3} in data and {"weather_temp": 11} in data
    assert {"weather_api_enabled": True} in data


def test_timer_widget_is_a_page_event(adapter, clients, bus):
    bus.emit(Message("ovos.widgets.timer.display", {"widget": {"count": 1}}))
    assert ("*", {"type": "mycroft.events.triggered", "namespace": HOME,
                  "event_name": "ovos.timer.widget.manager.update",
                  "data": {"count": 1}}) in clients.sent


def test_wallpaper_name_without_a_folder_starts_the_adapter(clients, bus):
    from ovos_legacy_mycroft_gui import LegacyMycroftGuiPlugin
    plugin = LegacyMycroftGuiPlugin({"homescreen_weather": False,
                                     "wallpaper": "bg.png"}, bus=bus)
    try:
        data = [m["data"] for s, m in clients.sent if m.get("namespace") == HOME]
        assert {"selected_wallpaper": "bg.png"} in data
    finally:
        plugin.shutdown()


def test_swipe_changes_wallpaper(adapter, bus):
    asked = collect(bus, "ovos.wallpaper.manager.change.wallpaper")
    msg_type, data = adapter.client_event("default", HOME,
                                          "homescreen.swipe.change.wallpaper", {})
    bus.emit(Message(msg_type, data))
    assert len(asked) == 1


# weather
OPEN_METEO = {"current": {"temperature_2m": 12.5, "weather_code": 61, "is_day": 1},
              "daily": {"temperature_2m_max": [15.0], "temperature_2m_min": [8.0]}}


def test_open_meteo_report():
    assert weather.build_report(OPEN_METEO, "metric") == {
        "weather_temp": 12.5, "high_temperature": 15.0, "low_temperature": 8.0,
        "weather_code": 3, "condition_category": "rain",
        "condition_description": "rain", "system_unit": "metric"}


def test_adapter_answers_weather_request(clients, bus, monkeypatch):
    from ovos_legacy_mycroft_gui import LegacyMycroftGuiPlugin
    monkeypatch.setattr(weather, "fetch_report",
                        lambda: weather.build_report(OPEN_METEO, "metric"))
    answers = collect(bus, weather.RESPONSE)
    plugin = LegacyMycroftGuiPlugin({"homescreen_weather": True}, bus=bus)
    plugin.weather.answer(Message(weather.REQUEST))
    plugin.shutdown()
    assert answers[-1].data["report"]["weather_temp"] == 12.5


def test_no_weather_request_leaves_the_device_by_default(clients, bus, monkeypatch):
    from ovos_legacy_mycroft_gui import LegacyMycroftGuiPlugin
    asked = threading.Event()
    monkeypatch.setattr(weather, "urlopen", lambda *args, **kwargs: asked.set())
    plugin = LegacyMycroftGuiPlugin({}, bus=bus)
    try:
        bus.emit(Message(weather.REQUEST))
        assert not asked.wait(1)
    finally:
        plugin.shutdown()


# settings, end to end through the NamespaceManager of ovos-gui
@pytest.fixture
def gui(adapter, bus):
    return NamespaceManager(bus, adapters=[adapter])


def shown_url(clients, namespace):
    return [m["data"][0]["url"] for _, m in clients.sent
            if m["type"] == "mycroft.gui.list.insert" and m["namespace"] == namespace][-1]


def session_value(clients, namespace, key):
    return [m["data"][key] for _, m in clients.sent if m["type"] == "mycroft.session.set"
            and m["namespace"] == namespace and key in m["data"]][-1]


def test_settings_button_shows_settings_page(gui, clients, bus):
    bus.emit(Message("mycroft.device.settings"))
    assert shown_url(clients, settings.SKILL_ID) == join(settings.GUI_DIR, "AdditionalSettings.qml")
    assert session_value(clients, settings.SKILL_ID, "state") == "settings/settingspage"


def test_settings_navigation_event(gui, adapter, clients, bus):
    bus.emit(Message("mycroft.device.settings"))
    msg_type, data = adapter.client_event("default", settings.SKILL_ID,
                                          "mycroft.device.settings.ssh", {})
    bus.emit(Message(msg_type, data))
    assert session_value(clients, settings.SKILL_ID, "state") == "settings/ssh_settings"


def test_wifi_button_scans_and_lists_networks(gui, clients, bus):
    scans = collect(bus, "ovos.phal.nm.scan")
    bus.emit(Message("ovos.phal.wifi.plugin.user.activated"))
    assert len(scans) == 1
    assert session_value(clients, settings.SKILL_ID, "state") == "settings/wifi_settings"
    bus.emit(Message("ovos.phal.nm.scan.complete", {"networks": [
        {"ssid": "home", "security": "WPA2"}, {"ssid": "home", "security": "WPA2"},
        {"ssid": "cafe", "security": "--"}, {"ssid": "", "security": ""}]}))
    assert session_value(clients, settings.SKILL_ID, "networks") == [
        {"ssid": "home", "secured": True}, {"ssid": "cafe", "secured": False}]


def test_home_entry_of_settings_returns_home(gui, adapter, clients, bus):
    bus.emit(Message("mycroft.device.settings"))
    assert adapter.screen.stacks["default"][0] == settings.SKILL_ID
    msg_type, data = adapter.client_event("default", settings.SKILL_ID,
                                          "mycroft.device.show.idle", {})
    bus.emit(Message(msg_type, data))
    assert adapter.screen.stacks["default"] == [HOME]


# theme
def test_theme_editor_writes_color_scheme(adapter, bus):
    done = collect(bus, "ovos.shell.gui.color.scheme.generated")
    bus.emit(Message("ovos.shell.gui.color.scheme.generate", {
        "theme_name": "Deep Sea", "primaryColor": "#001122",
        "secondaryColor": "#334455", "textColor": "#ffffff"}))
    path = join(xdg_data_home(), "OVOS", "ColorSchemes", "deep_sea.json")
    with open(path) as f:
        assert json.load(f) == {"name": "Deep Sea", "primaryColor": "#001122",
                                "secondaryColor": "#334455", "textColor": "#ffffff"}
    assert done[-1].data["theme_name"] == "Deep Sea"


def test_theme_get_reports_selected_scheme(adapter, bus):
    os.makedirs(xdg_config_home(), exist_ok=True)
    with open(join(xdg_config_home(), "OvosTheme"), "w") as f:
        f.write("[ColorScheme]\nname=Deep Sea\nprimaryColor=#001122\n"
                "secondaryColor=#334455\ntextColor=#ffffff\n")
    answers = collect(bus, "ovos.theme.get.response")
    bus.emit(Message("ovos.theme.get"))
    assert answers[-1].data == {"name": "Deep Sea", "primaryColor": "#001122",
                                "secondaryColor": "#334455", "textColor": "#ffffff"}


# night mode and dim
def test_configured_sun_times_without_chronologia(bus, monkeypatch):
    monkeypatch.setattr(brightness, "sun_events", None)
    manager = brightness.BrightnessManager(bus, {"sunrise_time": "07:00",
                                                 "sunset_time": "19:00"})
    sunrise, sunset = manager.sun_times()
    assert (sunrise.hour, sunrise.minute, sunset.hour, sunset.minute) == (7, 0, 19, 0)
    now = brightness.now_local()
    assert now < sunrise <= now + timedelta(days=1)
    assert now < sunset <= now + timedelta(days=1)
    assert manager.is_night() == (not (7 <= now.hour < 19))
    manager.shutdown()


def test_solar_sun_times_at_lisbon_midsummer(monkeypatch):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    monkeypatch.setattr(brightness, "Configuration", lambda: {
        "location": {"coordinate": {"latitude": 38.72, "longitude": -9.14}}})
    day = datetime(2026, 6, 21, 12, 0, tzinfo=ZoneInfo("Europe/Lisbon"))
    # timeanddate.com, Lisbon, 21 June: sunrise 06:12, sunset 21:05 (minute precision)
    for field, expected in (("sunrise", (6, 12)), ("sunset", (21, 5))):
        when = brightness.solar_time(day, field)
        target = when.replace(hour=expected[0], minute=expected[1], second=0, microsecond=0)
        assert abs((when - target).total_seconds()) <= 120, (field, when)


def test_polar_night_falls_back_to_config(monkeypatch):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    monkeypatch.setattr(brightness, "Configuration", lambda: {
        "location": {"coordinate": {"latitude": 78.22, "longitude": 15.65}}})
    day = datetime(2026, 12, 21, 12, 0, tzinfo=ZoneInfo("Arctic/Longyearbyen"))
    assert brightness.solar_time(day, "sunrise") is None


def test_dim_goes_to_phal_brightness_plugin(bus):
    sets = collect(bus, "phal.brightness.control.set")
    shell = collect(bus, "phal.brightness.control.auto.dim.update")
    manager = brightness.BrightnessManager(bus, {"brightness_plugin": True,
                                                 "low_brightness": 20})
    manager.set_brightness(20)
    assert [m.data for m in sets] == [{"brightness": 20}] and shell == []
    manager.shutdown()


def test_dim_goes_to_shell_by_default(bus):
    shell = collect(bus, "phal.brightness.control.auto.dim.update")
    manager = brightness.BrightnessManager(bus, {})
    manager.set_brightness(30)
    assert [m.data for m in shell] == [{"brightness": 30}]
    manager.shutdown()
