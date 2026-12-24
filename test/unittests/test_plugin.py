"""Contract tests: what ovos-gui calls on the adapter, and what the Qt5 clients get."""
import os
from importlib.metadata import entry_points
from os.path import isfile, join

from ovos_bus_client import Message
from ovos_config.locations import get_xdg_cache_save_path
from ovos_plugin_manager.templates.gui import AbstractGUIPlugin

from ovos_legacy_mycroft_gui import LegacyMycroftGuiPlugin, page
from ovos_legacy_mycroft_gui.homescreen import SKILL_ID as HOME
from ovos_legacy_mycroft_gui.screen import ACTIVE_SKILLS


def test_entry_point():
    eps = {ep.name: ep.value for ep in entry_points(group="opm.gui_adapter")}
    assert eps["ovos-legacy-mycroft-gui"] == "ovos_legacy_mycroft_gui:LegacyMycroftGuiPlugin"
    assert issubclass(LegacyMycroftGuiPlugin, AbstractGUIPlugin)


def test_every_spec_template_has_a_page():
    for template in AbstractGUIPlugin._TEMPLATE_HANDLERS:
        assert template in page.TEMPLATES, template
        assert isfile(page.template_path(template)), template


def test_template_dispatch_shows_bundled_page_with_data(adapter, clients):
    adapter.dispatch_template("SYSTEM_text", "skill.a", {"text": "hello", "title": "T"},
                              "default")
    sets = [m["data"] for m in clients.of_type("mycroft.session.set")
            if m["namespace"] == "skill.a"]
    assert {"text": "hello"} in sets and {"title": "T"} in sets
    insert = clients.of_type("mycroft.session.list.insert")[-1]
    assert insert["namespace"] == ACTIVE_SKILLS
    assert insert["position"] == 0 and insert["data"] == [{"skill_id": "skill.a"}]
    shown = clients.of_type("mycroft.gui.list.insert")[-1]
    assert shown["namespace"] == "skill.a"
    assert shown["data"][0]["url"] == join(page.TEMPLATES_DIR, "SYSTEM_text.qml")
    assert isfile(shown["data"][0]["url"])
    focus = clients.of_type("mycroft.events.triggered")[-1]
    assert focus["event_name"] == "page_gained_focus" and focus["data"] == {"number": 0}


def test_messages_go_only_to_the_target_session(adapter, clients):
    adapter.dispatch_template("SYSTEM_clock", "skill.a", {}, "kitchen")
    sessions = {s for s, m in clients.sent if m.get("namespace") == "skill.a"
                or m.get("data") == [{"skill_id": "skill.a"}]}
    assert sessions == {"kitchen"}


def test_second_template_replaces_the_page(adapter, clients):
    adapter.dispatch_template("SYSTEM_loading", "skill.a", {}, "default")
    adapter.dispatch_template("SYSTEM_status", "skill.a", {"success": True}, "default")
    removed = clients.of_type("mycroft.gui.list.remove")
    assert removed == [{"type": "mycroft.gui.list.remove", "namespace": "skill.a",
                        "position": 0, "items_number": 1}]
    # the namespace is already on top: no second insert, no move
    assert len([m for m in clients.of_type("mycroft.session.list.insert")
                if m["data"] == [{"skill_id": "skill.a"}]]) == 1


def test_unknown_template_sends_nothing(adapter, clients):
    adapter.dispatch_template("SYSTEM_nope", "skill.a", {"x": 1}, "default")
    assert clients.sent == []


def test_local_image_paths_are_refused(adapter, clients):
    adapter.dispatch_template("SYSTEM_image", "skill.a",
                              {"image": "/etc/passwd", "caption": "c"}, "default")
    adapter.dispatch_template("SYSTEM_list", "skill.b", {"items": [
        {"title": "x", "image": "file:///tmp/a.png"},
        {"title": "y", "image": "https://example.org/y.png"}]}, "default")
    sets = [m["data"] for m in clients.of_type("mycroft.session.set")]
    assert {"caption": "c"} in sets
    assert not any("image" in d for d in sets)
    assert {"items": [{"title": "x"},
                      {"title": "y", "image": "https://example.org/y.png"}]} in sets


def test_legacy_page_passes_through_from_gui_cache(adapter, clients):
    qml_dir = join(get_xdg_cache_save_path("ovos_gui"), "skill.legacy", "qt5")
    os.makedirs(qml_dir, exist_ok=True)
    with open(join(qml_dir, "forecast.qml"), "w") as f:
        f.write("Item {}\n")
    adapter.on_legacy_page("skill.legacy", "forecast", {"temp": 3}, "default")
    shown = clients.of_type("mycroft.gui.list.insert")[-1]
    assert shown["data"][0]["url"] == join(qml_dir, "forecast.qml")
    assert {"temp": 3} in [m["data"] for m in clients.of_type("mycroft.session.set")]


def test_legacy_page_without_file_sends_nothing(adapter, clients):
    adapter.on_legacy_page("skill.none", "missing", {}, "default")
    assert clients.sent == []


def test_deactivate_removes_namespace_at_its_position(adapter, clients):
    adapter.dispatch_template("SYSTEM_text", "skill.a", {"text": "a"}, "default")
    adapter.dispatch_template("SYSTEM_text", "skill.b", {"text": "b"}, "default")
    clients.sent.clear()
    adapter.on_namespace_deactivated("skill.a", "default")
    assert clients.sent == [("default", {"type": "mycroft.session.list.remove",
                                         "namespace": ACTIVE_SKILLS, "position": 1,
                                         "items_number": 1})]
    assert adapter.screen.stacks["default"] == ["skill.b", HOME]


def test_idle_shows_the_home_screen(adapter, clients):
    adapter.dispatch_template("SYSTEM_text", "skill.a", {"text": "a"}, "default")
    adapter.on_namespace_deactivated("skill.a", "default")
    adapter.on_idle("default")
    assert adapter.screen.stacks["default"] == [HOME]


def test_idle_moves_the_home_screen_up(adapter, clients):
    adapter.screen.stacks["default"] = ["skill.stale", HOME]
    adapter.on_idle("default")
    assert clients.sent[-1] == ("default", {"type": "mycroft.session.list.move",
                                            "namespace": ACTIVE_SKILLS, "from": 1,
                                            "to": 0, "items_number": 1})


def test_session_update_reaches_clients(adapter, clients):
    adapter.dispatch_template("SYSTEM_timer", "skill.a", {"end_time": 10}, "default")
    clients.sent.clear()
    adapter.on_session_update("skill.a", {"label": "eggs"}, "default")
    assert clients.sent == [("default", {"type": "mycroft.session.set",
                                         "namespace": "skill.a",
                                         "data": {"label": "eggs"}})]


def test_reply_event_becomes_gui_interaction(adapter):
    adapter.dispatch_template("SYSTEM_confirm", "skill.a", {"question": "ok?"}, "default")
    assert adapter.client_event("default", "skill.a", "confirm", {"answer": True}) == \
        ("gui.interaction", {"namespace": "skill.a", "event": "confirm",
                             "data": {"answer": True}})
    # other events keep the GUIInterface name
    assert adapter.client_event("default", "skill.a", "other", {"x": 1}) == \
        ("skill.a.other", {"x": 1})


def test_status_event_is_broadcast(adapter, clients):
    adapter.on_status_event("ovos.listener.wakeword", {}, "kitchen")
    assert clients.sent == [("*", {"type": "mycroft.events.triggered", "namespace": "system",
                                   "event_name": "ovos.listener.wakeword", "data": {}})]


def test_home_button_clears_every_namespace_through_ovos_gui(adapter, bus):
    adapter.dispatch_template("SYSTEM_text", "skill.a", {"text": "a"}, "default")
    cleared = []
    bus.on("gui.clear.namespace", lambda m: cleared.append(
        (m.context["skill_id"], m.context["session"]["session_id"])))
    bus.emit(Message("system.display.homescreen"))
    assert cleared == [("skill.a", "default")]


def test_new_client_gets_the_stack(adapter):
    adapter.dispatch_template("SYSTEM_text", "skill.a", {"text": "a"}, "default")

    class Client:
        session_id = "default"
        sent = []

        def send(self, message):
            self.sent.append(message)

    client = Client()
    adapter.synchronize(client)
    inserts = [m for m in client.sent if m["type"] == "mycroft.session.list.insert"]
    assert [(m["position"], m["data"][0]["skill_id"]) for m in inserts] == \
        [(0, "skill.a"), (1, HOME)]
    assert {"type": "mycroft.session.set", "namespace": "skill.a",
            "data": {"text": "a"}} in client.sent
