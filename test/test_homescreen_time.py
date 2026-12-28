"""The time event of the home screen, each value written by hand.

Forms: Unicode CLDR 47. Aragonese names: English Wiktionary, chueves and aviento.
"""
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest

from ovos_legacy_mycroft_gui import homescreen

EVENING = datetime(2026, 12, 24, 18, 30)
NIGHT = datetime(2026, 6, 1, 0, 5)


def _event(now, **config):
    manager = MagicMock()
    with patch.object(homescreen, "Configuration", return_value=config), \
            patch.object(homescreen, "now_local", return_value=now):
        homescreen.HomescreenManager._push_datetime(manager)
    if not manager.bus.emit.called:
        return None
    message, = manager.bus.emit.call_args.args
    assert message.msg_type == "homescreen.data.time"
    return [message.data[f"{key}_string"]
            for key in ("time", "date", "weekday", "day", "month", "year")]


@pytest.mark.parametrize("now,lang,order,clock,expected", [
    (EVENING, "en-US", "MDY", "half", ["6:30", "12/24/2026", "Thursday", "24", "December", "2026"]),
    (EVENING, "en-US", "YMD", "full", ["18:30", "2026/12/24", "Thursday", "24", "December", "2026"]),
    (NIGHT, "en-US", "MDY", "half", ["12:05", "6/1/2026", "Monday", "01", "June", "2026"]),
    (EVENING, "pt-PT", "DMY", "full", ["18:30", "24/12/2026", "quinta-feira", "24", "dezembro", "2026"]),
    (EVENING, "de-DE", "DMY", "full", ["18:30", "24.12.2026", "Donnerstag", "24", "Dezember", "2026"]),
    (EVENING, "de-DE", "DMY", "half", ["6:30", "24.12.2026", "Donnerstag", "24", "Dezember", "2026"]),
    (EVENING, "da-DK", "DMY", "full", ["18.30", "24.12.2026", "torsdag", "24", "december", "2026"]),
    (EVENING, "fr-FR", "DMY", "full", ["18:30", "24/12/2026", "jeudi", "24", "décembre", "2026"]),
    (EVENING, "ru-RU", "DMY", "full", ["18:30", "24.12.2026", "четверг", "24", "декабрь", "2026"]),
    (EVENING, "hi-IN", "DMY", "full", ["18:30", "24/12/2026", "गुरुवार", "24", "दिसंबर", "2026"]),
    (EVENING, "an-ES", "MDY", "full", ["18:30", "2026-12-24", "chueves", "24", "aviento", "2026"]),
])
def test_the_strings_of_the_event(now, lang, order, clock, expected):
    assert _event(now, lang=lang, date_format=order, time_format=clock) == expected


@pytest.mark.parametrize("config", [
    {"lang": "en-US", "date_format": "XYZ"},
    {"lang": "tlh", "date_format": "DMY"},
])
def test_an_unknown_order_or_language_sends_no_event(config):
    assert _event(EVENING, **config) is None
