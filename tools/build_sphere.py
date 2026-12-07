#!/usr/bin/env python3
"""Refresh the data inside sphere/index.html (the 3D Reef Planet) from tools/series.py.
Usage (from the repo root):  python3 tools/build_sphere.py
Replaces the `const SER=...;` and `const EVENTS=...;` lines. Salinity is shown as SG."""
import json, re, os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from series import parse

TZ = dt.timezone(dt.timedelta(hours=2))
ms = lambda s: int(dt.datetime.fromisoformat(s).replace(tzinfo=TZ).timestamp() * 1000)
EVENTS = [
    ("2026-10-24T12:00", "450 L water change after the borehole water"),
    ("2026-11-12T10:00", "Corroded brass valves found · carbon added"),
    ("2026-11-14T09:30", "Saturday water change"),
    ("2026-11-16T17:30", "Wavemaker moved and turned up"),
    ("2026-11-17T21:30", "Mantis reactor with PhosBond started"),
    ("2026-11-18T10:28", "New nitrate rule: aim for 4"),
    ("2026-11-20T07:55", "Nitrate reaches 4"),
    ("2026-11-23T12:40", "Monday water change · new DI resin"),
    ("2026-11-24T12:10", "Fresh carbon in the reactor"),
    ("2026-11-25T15:40", "Lights Stage 1: UV added"),
    ("2026-11-28T18:30", "Saturday water change"),
    ("2026-11-29T17:50", "Lights Stage 2: white added"),
]
ser = {k: sorted([ms(t), v, 1 if gt else 0] for t, v, gt in pts) for k, pts in parse().items()}
ev = [{"t": ms(t), "txt": x} for t, x in EVENTS]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(root, "sphere", "index.html")
s = open(p, encoding="utf-8").read()
s, n1 = re.subn(r"const SER=\{.*?\};\n", lambda m: "const SER=" + json.dumps(ser) + ";\n", s, count=1, flags=re.S)
s, n2 = re.subn(r"const EVENTS=\[.*?\];\n", lambda m: "const EVENTS=" + json.dumps(ev) + ";\n", s, count=1, flags=re.S)
assert n1 == 1 and n2 == 1, (n1, n2)
# salinity as SG
old = '{k:"sal",n:"Salinity",u:"ppt",lo:34.5,hi:35.5,yl:34,yh:36,d:1,rt:4,w:1,c:"#3fe0ff",kit:"Refractometer (35 ppt = SG 1.026)"}'
new = '{k:"sal",n:"Salinity",u:"SG",lo:1.025,hi:1.027,yl:1.024,yh:1.028,d:3,rt:4,w:1,c:"#3fe0ff",kit:"Refractometer"}'
if old in s: s = s.replace(old, new)
open(p, "w", encoding="utf-8").write(s)
print("sphere built:", {k: len(v) for k, v in ser.items()})
