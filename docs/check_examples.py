#!/usr/bin/env python3
"""Compare the tables and examples in the pages with the source. Standard library only."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "ovos_legacy_mycroft_gui"
failures = []


def check(label, page, code):
    print(f"compared: {label}")
    if page != code:
        failures.append(f"{label}\n  page: {page}\n  code: {code}")


def text(name):
    return (ROOT / name).read_text(encoding="utf-8")


def tree(name):
    return ast.parse((PKG / name).read_text(encoding="utf-8"))


def table(name, first_header):
    """Rows of the table whose first header cell is *first_header*."""
    rows, inside = [], False
    for line in text(name).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|"):
            inside = False
        elif cells[0] == first_header:
            inside = True
        elif inside and not cells[0].startswith(":"):
            rows.append(cells)
    if not rows:
        failures.append(f"{name}: no table '{first_header}'")
    return rows


def ticks(cell):
    return re.findall(r"`([^`]*)`", cell)


def json_blocks(name):
    """Each JSON object in the ```json fences of a page."""
    out = []
    for block in re.findall(r"^```json\n(.*?)^```", text(name), re.S | re.M):
        try:
            out.append(json.loads(block))
        except json.JSONDecodeError:
            out += [json.loads(line) for line in block.splitlines() if line.strip()]
    return out


def calls(node, attr):
    return [n for n in ast.walk(node) if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute) and n.func.attr == attr
            and n.args and isinstance(n.args[0], ast.Constant)]


def dicts(node):
    """(dict node, {constant key: value node})."""
    return [(n, {k.value: v for k, v in zip(n.keys, n.values) if isinstance(k, ast.Constant)})
            for n in ast.walk(node) if isinstance(n, ast.Dict)]


init, ws, home = tree("__init__.py"), tree("websocket.py"), tree("homescreen.py")

# -- entry point ------------------------------------------------------------
project = tomllib.loads(text("pyproject.toml"))["project"]
(entry_name,), = [tuple(project["entry-points"]["opm.gui_adapter"])]
conf = json_blocks("README.md")[0]
check("README adapter name in mycroft.conf", list(conf["gui"]["adapters"]), [entry_name])

# -- README configuration ---------------------------------------------------
ws_fallback = {}
for func in ws.body:
    if isinstance(func, ast.FunctionDef) and func.name == "get_gui_websocket_config":
        ws_fallback = next({k: v.value for k, v in d.items()} for _, d in dicts(func))

adapter_qt = next(c.args[1].value for c in calls(init, "get")
                  if c.args[0].value == "default_qt_version")
gui_qt = next(n.values[1].value for n in ast.walk(ws)
              if isinstance(n, ast.BoolOp) and isinstance(n.values[0], ast.Call)
              and n.values[0].args and getattr(n.values[0].args[0], "value", None) == "default_qt_version")
homescreen_defaults = {
    c.args[0].value: c.args[1].value for c in calls(home, "get")
    if isinstance(c.func.value, ast.Call) and c.func.value.args
    and getattr(c.func.value.args[0], "value", None) == "homescreen"
}
code = {
    "gui_websocket.base_port": ws_fallback["base_port"],
    "gui_websocket.route": ws_fallback["route"],
    f"gui.adapters.{entry_name}.default_qt_version": adapter_qt,
    "gui.default_qt_version": gui_qt,
    **{f"homescreen.{k}": v for k, v in homescreen_defaults.items()},
}
page = {}
for row in table("README.md", "Key"):
    key, value = ticks(row[0])[0], ticks(row[1])[0]
    if key == "gui_websocket.host":
        host = value
    else:
        page[key] = value if value.startswith("/") else json.loads(value)
check("README key table and defaults", page, code)


def lookup(data, dotted):
    head, _, rest = dotted.partition(".")
    if dotted.startswith("gui.adapters."):
        return data["gui"]["adapters"][entry_name][dotted.rsplit(".", 1)[1]]
    return lookup(data[head], rest) if rest else data[head]


check("README mycroft.conf block", {k: lookup(conf, k) for k in code}, code)
check("README host in block and table", conf["gui_websocket"]["host"], host)
check("README host fallback in code", re.search(r"code uses `([^`]+)`", text("README.md")).group(1),
      ws_fallback["host"])

# -- templates --------------------------------------------------------------
template_map = next(
    {k.value: v.value for k, v in zip(n.value.keys, n.value.values)}
    for n in ast.walk(init) if isinstance(n, ast.AnnAssign) and n.target.id == "_TEMPLATE_QML")
methods = {}
for func in ast.walk(init):
    if isinstance(func, ast.FunctionDef) and func.name.startswith("handle_show_"):
        methods[next(c.args[0].value for c in calls(func, "_show_template"))] = func.name
check("templates.md template table",
      {ticks(r[0])[0]: (ticks(r[1])[0], ticks(r[2])[0]) for r in table("docs/templates.md", "Template")},
      {t: (qml, methods.get(t)) for t, qml in template_map.items()})

# -- homescreen -------------------------------------------------------------
sent = {}
for node in ast.walk(home):
    if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "Message":
        fields = set()
        if len(node.args) > 1:
            fields = {k.value for k in node.args[1].keys if isinstance(k, ast.Constant)}
        sent.setdefault(node.args[0].value, set()).update(fields)
events = {name: fields for name, fields in sent.items()
          if name.startswith(("homescreen.data.", "homescreen.widget."))}
check("homescreen.md events and data fields",
      {ticks(r[0])[0]: set(ticks(r[1])) - {"widget"} if ".widget.media" not in r[0] else set(ticks(r[1]))
       for r in table("docs/homescreen.md", "Event")},
      events)
check("homescreen.md requests",
      sorted(ticks(r[0])[0] for r in table("docs/homescreen.md", "Message") if len(r) == 2),
      sorted(set(sent) - set(events)))
check("homescreen.md messages read",
      sorted(ticks(r[0])[0] for r in table("docs/homescreen.md", "Message") if len(r) == 3),
      sorted(c.args[0].value for c in calls(home, "on")))

intervals = {n.targets[0].id: n.value.value for n in ast.walk(home)
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "").endswith("_INTERVAL")}
rows = {ticks(r[0])[0]: r[-1] for name in ("Event", "Message")
        for r in table("docs/homescreen.md", name) if len(r) != 3 or name == "Event"}
check("homescreen.md time interval", f"each {intervals['_DT_INTERVAL']} seconds" in rows["homescreen.data.time"], True)
check("homescreen.md weather interval",
      f"each {intervals['_WEATHER_INTERVAL']} seconds" in rows["skill-ovos-weather.openvoiceos.weather.request"], True)
check("homescreen.md examples interval",
      f"after {intervals['_EXAMPLES_INTERVAL']} seconds" in text("docs/homescreen.md"), True)

register, apps = json_blocks("docs/homescreen.md")
app = apps["applications_model"][0]
app_keys = next(set(d) for _, d in dicts(home) if "thumbnail" in d)
check("homescreen.md app example fields", set(app), app_keys)
check("homescreen.md app example values",
      (app["name"], app["thumbnail"], app["action"]),
      tuple(register["data"][k] for k in ("name", "icon", "event")))

code_globals = {c.args[0].value: c.args[1].value for c in calls(home, "get")
                if c.args[0].value in ("lang", "date_format", "time_format")
                and getattr(c.func.value, "id", None) == "config"}
check("homescreen.md global keys, code defaults",
      {ticks(r[0])[0]: ticks(r[2])[0] for r in table("docs/homescreen.md", "Key")}, code_globals)

# -- protocol ---------------------------------------------------------------
shapes = {}
for module in (init, ws):
    for _, d in dicts(module):
        kind = d.get("type")
        if isinstance(kind, ast.Constant):
            shapes.setdefault(kind.value, set(d))
check("protocol.md messages from the plugin",
      sorted(ticks(r[0])[0] for r in table("docs/protocol.md", "Type") if "plugin sends" not in r[1]
             and not r[1].startswith("It puts") and not r[1].startswith("It records")),
      sorted(shapes))
read = sorted({n.comparators[0].value for n in ast.walk(ws) if isinstance(n, ast.Compare)
               and getattr(n.left, "attr", None) == "msg_type"})
check("protocol.md messages from a client",
      sorted(ticks(r[0])[0] for r in table("docs/protocol.md", "Type")
             if r[1].startswith(("It puts", "It records"))),
      read)
check("protocol.md example message fields",
      [(m["type"], set(m)) for m in json_blocks("docs/protocol.md")],
      [(m["type"], shapes.get(m["type"])) for m in json_blocks("docs/protocol.md")])
example_url = json_blocks("docs/protocol.md")[2]["data"][0]
check("protocol.md example page entry fields",
      set(example_url), next(set(d) for _, d in dicts(init) if "url" in d))
check("protocol.md example page address",
      example_url["url"], f"SYSTEM:{template_map['SYSTEM_text']}")
ws_events = {n.value for n in ast.walk(ws) if isinstance(n, ast.Constant)
             and isinstance(n.value, str) and n.value.startswith(("gui.page", "system.gui", "page_gained"))}
check("protocol.md event names",
      {t for r in table("docs/protocol.md", "`event_name`") for c in r for t in ticks(c)
       if t.startswith(("gui.page", "system.gui", "page_gained"))},
      ws_events)

client_fields = {}
for _, d in dicts(ws):
    for key in ("page_number", "skill_id"):
        if key in d:
            client_fields[key] = d[key].args[0].value
page_text = text("docs/protocol.md")
check("protocol.md parameters fields",
      {k: re.search(rf"`{k}` from the `(\w+)` field of `parameters`", page_text).group(1)
       for k in client_fields},
      client_fields)
check("protocol.md client example parameters",
      set(json.loads(re.search(r'For example: `(\{.*?\})`', page_text).group(1))["parameters"]),
      set(client_fields.values()))

if failures:
    print("\n".join(["", "DIFFERENCES:"] + failures))
    sys.exit(1)
print("pages match the source")
