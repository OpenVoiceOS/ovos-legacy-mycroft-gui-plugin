"""The installed package gives ovos-gui its adapter class."""
from importlib.metadata import entry_points

from ovos_plugin_manager.templates.gui import AbstractGUIPlugin


def test_the_entry_point_loads_a_gui_adapter():
    entry, = entry_points(group="opm.gui_adapter", name="ovos-legacy-mycroft-gui")
    assert issubclass(entry.load(), AbstractGUIPlugin)
