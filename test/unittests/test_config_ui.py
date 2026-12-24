"""The developer settings write the user mycroft.conf."""
import json
import os

from ovos_bus_client import Message
from ovos_utils.xdg_utils import xdg_config_home

from ovos_legacy_mycroft_gui.config_ui import ConfigUIManager


def test_the_misc_group_is_saved(bus):
    ConfigUIManager(bus)
    bus.emit(Message("ovos.phal.configuration.provider.set", {
        "group_name": "misc",
        "configuration": [{"field_name": "system_unit", "field_value": "imperial"}]}))
    with open(os.path.join(xdg_config_home(), "mycroft", "mycroft.conf")) as f:
        saved = json.load(f)
    assert saved["system_unit"] == "imperial"
    assert "date_format" not in saved, "a value that nobody changed is not stored"
