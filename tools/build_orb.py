#!/usr/bin/env python3
"""Build orb/index.html from tools/orb_template.html and tools/series.py.
Usage (from the repo root):  python3 tools/build_orb.py
Rebuilt 29 Nov 2026 (the original was lost); it now reads series.py's parse()."""
import json, datetime as dt, os, sys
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
    ("2026-12-07T11:30", "White channel turned off again"),
]
ser = {k: sorted([ms(t), v, 1 if gt else 0] for t, v, gt in pts) for k, pts in parse().items()}
data = {"series": ser, "events": [{"t": ms(t), "txt": x} for t, x in EVENTS]}
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tpl = open(os.path.join(root, "tools", "orb_template.html")).read()
open(os.path.join(root, "orb", "index.html"), "w").write(tpl.replace("__DATA__", json.dumps(data, separators=(",", ":"))))
print("orb built:", {k: len(v) for k, v in ser.items()})
