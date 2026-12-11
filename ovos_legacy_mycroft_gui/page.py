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
"""Where the QML file of a page is.

The Qt5 client runs on the same device as ovos-gui, so the adapter sends the
absolute path of a local QML file. The archived mycroft-gui-qt5 has no other
way to resolve a page.
"""
from os.path import dirname, isfile, join
from typing import Dict, Optional

from ovos_config.locations import get_xdg_cache_save_path

UI_DIR = join(dirname(__file__), "ui")
TEMPLATES_DIR = join(UI_DIR, "templates")

TEMPLATES = frozenset({
    "SYSTEM_idle", "SYSTEM_loading", "SYSTEM_status", "SYSTEM_error",
    "SYSTEM_text", "SYSTEM_image", "SYSTEM_animated_image", "SYSTEM_list",
    "SYSTEM_grid", "SYSTEM_table", "SYSTEM_html", "SYSTEM_url",
    "SYSTEM_audio_player", "SYSTEM_video_player", "SYSTEM_media_player",
    "SYSTEM_clock", "SYSTEM_timer", "SYSTEM_weather", "SYSTEM_map",
    "SYSTEM_face", "SYSTEM_confirm", "SYSTEM_select", "SYSTEM_input",
})


def template_path(template: str) -> Optional[str]:
    """The bundled QML file of a GUI-1 template, or None for an unknown name."""
    return join(TEMPLATES_DIR, f"{template}.qml") if template in TEMPLATES else None


def legacy_page_path(skill_id: str, page: str,
                     own_dirs: Dict[str, str]) -> Optional[str]:
    """The QML file of a legacy page, or None when no file exists.

    The adapter's own namespaces resolve in the package. Other skills resolve
    in the GUI cache, where ovos-bus-client GUIInterface copies the
    ui_directories of a skill: <XDG cache>/ovos_gui/<skill_id>/qt5/<page>.qml.
    """
    name = page if page.endswith(".qml") else f"{page}.qml"
    if skill_id in own_dirs:
        path = join(own_dirs[skill_id], name)
    else:
        path = join(get_xdg_cache_save_path("ovos_gui"), skill_id, "qt5", name)
    return path if isfile(path) else None
