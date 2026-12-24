import os
import tempfile

import pytest

# isolate the GUI cache and the user config of every test run; ovos_config
# reads the paths when it is imported
_home = tempfile.mkdtemp(prefix="legacy-gui-test-")
os.environ["XDG_CACHE_HOME"] = os.path.join(_home, "cache")
os.environ["XDG_CONFIG_HOME"] = os.path.join(_home, "config")

from ovos_utils.fakebus import FakeBus  # noqa: E402


class Recorder:
    """Stands in for the WebSocket clients: records what each session gets."""

    def __init__(self):
        self.sent = []  # (session_id or "*", message)

    def send(self, session_id, message):
        self.sent.append((session_id, message))

    def send_all(self, message):
        self.sent.append(("*", message))

    def types(self, session="default"):
        return [m["type"] for s, m in self.sent if s in (session, "*")]

    def of_type(self, msg_type):
        return [m for _, m in self.sent if m["type"] == msg_type]


@pytest.fixture
def clients(monkeypatch):
    rec = Recorder()
    import ovos_legacy_mycroft_gui as pkg
    monkeypatch.setattr(pkg, "send_to_clients_for_session", rec.send)
    monkeypatch.setattr(pkg, "send_to_all_clients", rec.send_all)
    monkeypatch.setattr(pkg, "create_gui_service", lambda plugin: None)
    return rec


@pytest.fixture
def bus():
    return FakeBus()


@pytest.fixture
def adapter(clients, bus):
    from ovos_legacy_mycroft_gui import LegacyMycroftGuiPlugin
    plugin = LegacyMycroftGuiPlugin({"homescreen_weather": False}, bus=bus)
    clients.sent.clear()
    yield plugin
    plugin.shutdown()
