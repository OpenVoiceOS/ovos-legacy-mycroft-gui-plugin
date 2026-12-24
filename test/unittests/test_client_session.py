"""A real WebSocket client that names its own session."""
import asyncio
import json

import pytest
from tornado.httpserver import HTTPServer
from tornado.testing import bind_unused_port
from tornado.web import Application
from tornado.websocket import websocket_connect

from ovos_legacy_mycroft_gui.homescreen import SKILL_ID as HOME
from ovos_legacy_mycroft_gui.websocket import QtGUIWebSocketHandler


class Client:
    """Builds the stack, the pages and the data as mycroft-gui does."""

    def __init__(self, socket):
        self.socket, self.stack, self.pages, self.data = socket, [], {}, {}

    async def read(self):
        """Read until the server is silent."""
        while True:
            try:
                message = json.loads(await asyncio.wait_for(self.socket.read_message(), 0.5))
            except asyncio.TimeoutError:
                return
            kind, namespace = message["type"], message.get("namespace")
            if kind == "mycroft.session.list.insert":
                self.stack.insert(message["position"], message["data"][0]["skill_id"])
            elif kind == "mycroft.session.list.move":
                self.stack.insert(message["to"], self.stack.pop(message["from"]))
            elif kind == "mycroft.session.list.remove":
                for _ in range(message["items_number"]):
                    gone = self.stack.pop(message["position"])
                    self.pages.pop(gone, None)
                    self.data.pop(gone, None)
            elif kind == "mycroft.gui.list.insert":
                self.pages.setdefault(namespace, []).insert(0, message["data"][0]["page"])
            elif kind == "mycroft.session.set":
                self.data.setdefault(namespace, {}).update(message["data"])

    async def announce(self, **data):
        await self.socket.write_message(json.dumps({"type": "mycroft.gui.connected", "data": data}))
        await self.read()


@pytest.fixture
def plugin(monkeypatch, bus):
    import ovos_legacy_mycroft_gui as pkg
    monkeypatch.setattr(pkg, "create_gui_service", lambda plugin: None)
    monkeypatch.setattr(QtGUIWebSocketHandler, "clients", [])
    plugin = pkg.LegacyMycroftGuiPlugin({"homescreen_weather": False}, bus=bus)
    yield plugin
    plugin.shutdown()


def _with_client(plugin, scenario):
    async def run():
        socket, port = bind_unused_port()
        server = HTTPServer(Application([("/gui", QtGUIWebSocketHandler)], gui_plugin=plugin))
        server.add_socket(socket)
        client = Client(await websocket_connect(f"ws://127.0.0.1:{port}/gui"))
        await client.read()
        await scenario(client)
        client.socket.close()
        server.stop()

    asyncio.run(run())


def test_a_client_gets_the_stack_of_the_session_that_it_names(plugin):
    plugin.dispatch_template("SYSTEM_text", "d1", {"text": "of default"}, "default")
    plugin.dispatch_template("SYSTEM_text", "both", {"text": "of default"}, "default")
    plugin.dispatch_template("SYSTEM_text", "both", {"text": "of kitchen"}, "kitchen")
    plugin.dispatch_template("SYSTEM_text", "k1", {"text": "of kitchen"}, "kitchen")

    async def scenario(client):
        assert client.stack == ["both", "d1", HOME]
        await client.announce(session_id="kitchen")
        assert client.stack == ["k1", "both", HOME]
        assert {skill: len(pages) for skill, pages in client.pages.items()} == \
            {"k1": 1, "both": 1, HOME: 1}
        assert "of default" not in json.dumps(client.data)
        assert client.data["k1"]["text"] == client.data["both"]["text"] == "of kitchen"

        # later messages of each session
        plugin.on_namespace_deactivated("d1", "default")
        plugin.on_namespace_deactivated("k1", "kitchen")
        await client.read()
        assert client.stack == ["both", HOME]

    _with_client(plugin, scenario)


@pytest.mark.parametrize("announced", [{}, {"session_id": "default"}])
def test_a_client_of_the_default_session_gets_its_stack_once(plugin, announced):
    plugin.dispatch_template("SYSTEM_text", "d1", {"text": "of default"}, "default")

    async def scenario(client):
        await client.announce(**announced)
        assert client.stack == ["d1", HOME]
        assert len(client.pages["d1"]) == 1

    _with_client(plugin, scenario)
