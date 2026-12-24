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
"""The namespace stack of the Qt5 clients, one stack for each session.

Each namespace shows one page. Index 0 of a stack is the visible namespace.
The resting namespace (the home screen) is at the bottom of every stack, so
it shows when the other namespaces are gone.

Protocol: https://github.com/MycroftAI/mycroft-gui/blob/master/transportProtocol.md
"""
from os.path import basename, splitext
from threading import RLock
from typing import Any, Callable, Dict, List, Optional, Tuple

ACTIVE_SKILLS = "mycroft.system.active_skills"

Key = Tuple[Optional[str], str]


class QtScreen:
    def __init__(self, send: Callable[[str, dict], None],
                 send_all: Callable[[dict], None]):
        """send(session_id, message) goes to the clients of one session;
        send_all(message) goes to every client."""
        self.send = send
        self.send_all = send_all
        self.lock = RLock()
        self.stacks: Dict[str, List[str]] = {}
        self.pages: Dict[Key, str] = {}
        self.data: Dict[Key, Dict[str, Any]] = {}
        self.resting: Optional[str] = None

    def _key(self, session_id: str, skill_id: str) -> Key:
        # the resting namespace has the same page and data in every session
        return (None, skill_id) if skill_id == self.resting else (session_id, skill_id)

    def _stack(self, session_id: str) -> List[str]:
        if session_id not in self.stacks:
            self.stacks[session_id] = [self.resting] if self.resting else []
        return self.stacks[session_id]

    def _raise(self, session_id: str, skill_id: str):
        stack = self._stack(session_id)
        if skill_id not in stack:
            stack.insert(0, skill_id)
            self.send(session_id, {"type": "mycroft.session.list.insert",
                                   "namespace": ACTIVE_SKILLS, "position": 0,
                                   "data": [{"skill_id": skill_id}]})
            return
        pos = stack.index(skill_id)
        if pos:
            stack.insert(0, stack.pop(pos))
            self.send(session_id, {"type": "mycroft.session.list.move",
                                   "namespace": ACTIVE_SKILLS, "from": pos,
                                   "to": 0, "items_number": 1})

    @staticmethod
    def _page_messages(skill_id: str, url: str) -> List[dict]:
        return [{"type": "mycroft.gui.list.insert", "namespace": skill_id,
                 "position": 0, "data": [{"url": url, "page": splitext(basename(url))[0]}]},
                {"type": "mycroft.events.triggered", "namespace": skill_id,
                 "event_name": "page_gained_focus", "data": {"number": 0}}]

    def show(self, session_id: str, skill_id: str, url: str, data: Dict[str, Any]):
        """Show the page at url as the only page of skill_id, on top of the stack."""
        with self.lock:
            key = self._key(session_id, skill_id)
            self.set_values(session_id, skill_id, data)
            self._raise(session_id, skill_id)
            if self.pages.get(key) == url:
                return
            if key in self.pages:
                self.send(session_id, {"type": "mycroft.gui.list.remove",
                                       "namespace": skill_id, "position": 0,
                                       "items_number": 1})
            self.pages[key] = url
            for message in self._page_messages(skill_id, url):
                self.send(session_id, message)

    def set_values(self, session_id: str, skill_id: str, data: Dict[str, Any]):
        with self.lock:
            key = self._key(session_id, skill_id)
            self.data.setdefault(key, {}).update(data)
            send = self.send_all if key[0] is None else \
                (lambda m: self.send(session_id, m))
            for name, value in data.items():
                send({"type": "mycroft.session.set", "namespace": skill_id,
                      "data": {name: value}})

    def activate(self, session_id: str, skill_id: str):
        with self.lock:
            if self._key(session_id, skill_id) in self.pages:
                self._raise(session_id, skill_id)

    def remove(self, session_id: str, skill_id: str):
        with self.lock:
            stack = self._stack(session_id)
            if skill_id == self.resting or skill_id not in stack:
                return
            pos = stack.index(skill_id)
            stack.remove(skill_id)
            self.pages.pop((session_id, skill_id), None)
            self.data.pop((session_id, skill_id), None)
            self.send(session_id, {"type": "mycroft.session.list.remove",
                                   "namespace": ACTIVE_SKILLS, "position": pos,
                                   "items_number": 1})

    def namespaces(self, session_id: str) -> List[str]:
        """The namespaces of a session above the resting namespace, top first."""
        with self.lock:
            return [s for s in self._stack(session_id) if s != self.resting]

    # the resting namespace
    def set_resting(self, skill_id: str, url: str):
        """Put skill_id at the bottom of every stack, with the page at url."""
        with self.lock:
            self.resting = skill_id
            self.pages[(None, skill_id)] = url
            for session_id, stack in self.stacks.items():
                stack.append(skill_id)
                self.send(session_id, {"type": "mycroft.session.list.insert",
                                       "namespace": ACTIVE_SKILLS,
                                       "position": len(stack) - 1,
                                       "data": [{"skill_id": skill_id}]})
                for message in self._page_messages(skill_id, url):
                    self.send(session_id, message)

    def rest(self, session_id: str):
        """Show the resting namespace of a session."""
        with self.lock:
            if self.resting:
                self._raise(session_id, self.resting)

    def event(self, skill_id: str, name: str, data: Dict[str, Any]):
        """A GUI event to the pages of skill_id, in every session."""
        self.send_all({"type": "mycroft.events.triggered", "namespace": skill_id,
                       "event_name": name, "data": data})

    def change_session(self, client, session_id: str):
        """Give a connected client the stack of session_id in place of its own."""
        with self.lock:
            shown = self._stack(client.session_id)
            if shown:
                client.send({"type": "mycroft.session.list.remove",
                             "namespace": ACTIVE_SKILLS, "position": 0,
                             "items_number": len(shown)})
            client.session_id = session_id
            self.synchronize(client)

    def synchronize(self, client):
        """Send the stack of the client's session to a client that connected."""
        with self.lock:
            stack = self._stack(client.session_id)
            for position, skill_id in enumerate(stack):
                client.send({"type": "mycroft.session.list.insert",
                             "namespace": ACTIVE_SKILLS, "position": position,
                             "data": [{"skill_id": skill_id}]})
                key = self._key(client.session_id, skill_id)
                for name, value in self.data.get(key, {}).items():
                    client.send({"type": "mycroft.session.set", "namespace": skill_id,
                                 "data": {name: value}})
                if key in self.pages:
                    for message in self._page_messages(skill_id, self.pages[key]):
                        client.send(message)
