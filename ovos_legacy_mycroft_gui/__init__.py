# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""GUI adapter for ovos-shell and the other mycroft-gui Qt5 clients.

ovos-gui loads this ``opm.gui_adapter`` plugin. It serves the mycroft-gui
WebSocket protocol, draws the GUI-1 templates with the QML pages of the
package, passes legacy skill pages through, and owns the pages of the shell:
the home screen and the device settings.
"""
from typing import Any, Dict, Optional, Tuple

from ovos_bus_client import Message
from ovos_plugin_manager.templates.gui import AbstractGUIPlugin
from ovos_utils.log import LOG

from ovos_legacy_mycroft_gui import settings
from ovos_legacy_mycroft_gui.homescreen import Homescreen
from ovos_legacy_mycroft_gui.page import legacy_page_path, template_path
from ovos_legacy_mycroft_gui.screen import QtScreen
from ovos_legacy_mycroft_gui.weather import HomescreenWeather
from ovos_legacy_mycroft_gui.websocket import (
    any_client_connected,
    create_gui_service,
    get_gui_websocket_config,
    send_to_all_clients,
    send_to_clients_for_session,
)

#: GUI-1 3.4: the reply event of each interactive template
REPLY_EVENTS = {"SYSTEM_confirm": "confirm", "SYSTEM_select": "select",
                "SYSTEM_input": "input"}
#: GUI-1 3.3: the keys that carry an image
IMAGE_KEYS = ("image", "icon", "media_image")
#: the keys whose list items carry an image
IMAGE_LISTS = ("items", "media_playlist", "media_search_results")


def _renderable_image(value: Any) -> bool:
    """GUI-1 3.5: an http(s) URL or an image data: URI, never a bare path."""
    return isinstance(value, str) and (value.startswith(("http://", "https://"))
                                       or value.startswith("data:image/"))


def drop_local_images(skill_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
    """A copy of data without the image values that GUI-1 3.5 refuses."""
    clean = dict(data)
    for key in IMAGE_KEYS:
        if key in clean and not _renderable_image(clean[key]):
            LOG.warning(f"{skill_id}: refused image '{key}' (GUI-1 3.5 allows "
                        f"only http(s) and data:image/ URIs)")
            del clean[key]
    for key in IMAGE_LISTS:
        if isinstance(clean.get(key), list):
            items = []
            for item in clean[key]:
                if isinstance(item, dict) and "image" in item \
                        and not _renderable_image(item["image"]):
                    LOG.warning(f"{skill_id}: refused an image in '{key}' (GUI-1 3.5)")
                    item = {k: v for k, v in item.items() if k != "image"}
                items.append(item)
            clean[key] = items
    return clean


class LegacyMycroftGuiPlugin(AbstractGUIPlugin):
    def __init__(self, config: Dict[str, Any], bus=None):
        super().__init__(config, bus)
        self.screen = QtScreen(send_to_clients_for_session, send_to_all_clients)
        # (session_id, skill_id) -> the template a namespace shows
        self.templates: Dict[Tuple[str, str], str] = {}
        self.own_dirs = {settings.SKILL_ID: settings.GUI_DIR}
        self.homescreen: Optional[Homescreen] = None
        self.settings: Optional[settings.DeviceSettings] = None
        self.weather: Optional[HomescreenWeather] = None
        self._ws_app = create_gui_service(self)
        if bus:
            bus.on("mycroft.gui.connected", self._on_qt_client_announced)
            # the home button of ovos-shell, and the home entry of the settings
            bus.on("system.display.homescreen", self.go_home)
            bus.on("homescreen.manager.show_active", self.go_home)
            if self.config.get("homescreen_weather", False):
                self.weather = HomescreenWeather(bus)
            self.homescreen = Homescreen(bus, self.screen, self.config)
            self.settings = settings.DeviceSettings(bus, self.config)

    def _on_qt_client_announced(self, message: Message):
        """Tell a Qt client on the core bus the port of the GUI WebSocket."""
        gui_id = message.data.get("gui_id")
        framework = message.data.get("framework")
        if framework is None:
            qt = message.data.get("qt_version") or self.config.get("default_qt_version", 5)
            framework = "qt6" if int(qt) == 6 else "qt5"
        port = get_gui_websocket_config().get("base_port", 18181)
        self.bus.emit(message.forward(
            "mycroft.gui.port", {"port": port, "gui_id": gui_id, "framework": framework}))

    def go_home(self, message: Optional[Message] = None):
        """Ask ovos-gui to remove every namespace above the home screen."""
        for session_id in list(self.screen.stacks):
            for skill_id in self.screen.namespaces(session_id):
                self.bus.emit(Message("gui.clear.namespace", {},
                                      {"skill_id": skill_id,
                                       "session": {"session_id": session_id}}))

    def synchronize(self, client):
        """Called by the WebSocket handler for a client that connected."""
        self.screen.synchronize(client)

    def change_session(self, client, session_id: str):
        """Called by the WebSocket handler for a client that names its session."""
        self.screen.change_session(client, session_id)

    def client_event(self, session_id: str, namespace: str, event_name: str,
                     data: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
        """The bus message for an event that a page sent.

        The reply of an interactive template is a gui.interaction (GUI-1 7.2).
        Any other event is <namespace>.<event_name>, as GUIInterface expects.
        """
        template = self.templates.get((session_id, namespace))
        if template and REPLY_EVENTS.get(template) == event_name:
            return "gui.interaction", {"namespace": namespace, "event": event_name,
                                       "data": data}
        return f"{namespace}.{event_name}", data

    # AbstractGUIPlugin
    def dispatch_template(self, template: str, skill_id: str, data: Dict[str, Any],
                          session_id: str = "default", index: int = 0,
                          page_count: int = 1) -> None:
        path = template_path(template)
        if path is None:
            LOG.warning(f"{skill_id}: no QML page for template '{template}'")
            return
        self.templates[(session_id, skill_id)] = template
        self.screen.show(session_id, skill_id, path, drop_local_images(skill_id, data))

    def on_legacy_page(self, skill_id: str, page: str, data: Dict[str, Any],
                       session_id: str = "default", index: int = 0,
                       page_count: int = 1) -> None:
        path = legacy_page_path(skill_id, page, self.own_dirs)
        if path is None:
            LOG.warning(f"{skill_id}: no QML file for legacy page '{page}'")
            return
        self.templates.pop((session_id, skill_id), None)
        self.screen.show(session_id, skill_id, path, data)

    def on_session_update(self, skill_id: str, data: Dict[str, Any],
                          session_id: str = "default") -> None:
        if (session_id, skill_id) in self.templates:
            data = drop_local_images(skill_id, data)
        self.screen.set_values(session_id, skill_id, data)

    def on_namespace_activated(self, skill_id: str, session_id: str = "default") -> None:
        self.screen.activate(session_id, skill_id)

    def on_namespace_deactivated(self, skill_id: str, session_id: str = "default") -> None:
        self.templates.pop((session_id, skill_id), None)
        self.screen.remove(session_id, skill_id)

    def on_idle(self, session_id: str = "default") -> None:
        self.screen.rest(session_id)

    def on_status_event(self, event_name: str, data: Dict[str, Any],
                        session_id: str = "default") -> None:
        send_to_all_clients({"type": "mycroft.events.triggered", "namespace": "system",
                             "event_name": event_name, "data": data})

    def any_client_connected(self) -> bool:
        return any_client_connected()

    def shutdown(self):
        for part in (self.homescreen, self.settings, self.weather):
            if part:
                part.shutdown()
