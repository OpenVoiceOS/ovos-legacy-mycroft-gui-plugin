"""What the developer settings save in the user mycroft.conf."""
from ovos_bus_client import Message

from ovos_legacy_mycroft_gui import config_ui


def test_the_misc_group_is_saved(bus, monkeypatch):
    """Only the changed value is saved, never the other values of the group."""
    saved = []
    # ovos_config sets the path of the user file at its import, which can be
    # before conftest.py runs: a real save could reach the real file
    monkeypatch.setattr(config_ui, "update_mycroft_config", saved.append)
    config_ui.ConfigUIManager(bus)
    bus.emit(Message("ovos.phal.configuration.provider.set", {
        "group_name": "misc",
        "configuration": [{"field_name": "system_unit", "field_value": "imperial"}]}))
    assert saved == [{"system_unit": "imperial"}]
