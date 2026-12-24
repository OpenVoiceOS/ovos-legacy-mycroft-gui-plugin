"""What ovos-gui and the clients of one session see of the adapter."""
from ovos_legacy_mycroft_gui.websocket import QtGUIWebSocketHandler


def _stack(clients, session_id):
    """The stack that a client of the session builds from its messages."""
    stack = []
    for target, message in clients.sent:
        if target not in (session_id, "*"):
            continue
        if message["type"] == "mycroft.session.list.insert":
            stack.insert(message["position"], message["data"][0]["skill_id"])
        elif message["type"] == "mycroft.session.list.move":
            stack.insert(message["to"], stack.pop(message["from"]))
        elif message["type"] == "mycroft.session.list.remove":
            del stack[message["position"]]
    return stack


def test_a_client_removes_the_namespace_that_it_shows(clients):
    from ovos_legacy_mycroft_gui import LegacyMycroftGuiPlugin
    adapter = LegacyMycroftGuiPlugin({})
    adapter.dispatch_template("SYSTEM_text", "first.skill", {"text": "a"}, "default")
    adapter.dispatch_template("SYSTEM_text", "second.skill", {"text": "b"}, "kitchen")
    assert _stack(clients, "default") == ["first.skill"]
    adapter.on_namespace_deactivated("first.skill", "default")
    assert _stack(clients, "default") == []
    assert _stack(clients, "kitchen") == ["second.skill"]


def test_the_adapter_reports_a_connected_client(adapter, monkeypatch):
    monkeypatch.setattr(QtGUIWebSocketHandler, "clients", [])
    assert adapter.any_client_connected() is False
    monkeypatch.setattr(QtGUIWebSocketHandler, "clients", [object()])
    assert adapter.any_client_connected() is True
