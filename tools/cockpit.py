#!/usr/bin/env python3
"""Reef Test Cockpit: a colourful two-page A4 PDF from tools/series.py.

Page 1: traffic-light table (latest value, previous, trend, status, retest due) and today's note.
Page 2: one trend chart per test with green/amber/red bands, plus the test kit's colour swatches.

Usage (from the repo root):  python3 tools/cockpit.py  [YYYY-MM-DD]
Writes Reef-Test-Cockpit.pdf in the current folder. Edit NOTE below for the day's message.
Rebuilt 29 Nov 2026 (the original was lost); reads series.py's parse()."""
import os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from series import parse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Rectangle
import matplotlib.dates as mdates

NOTE = ("Tested 23 Dec 09:00. NO3 is still 10: no KNO3 until it is back under 5. "
        "KH is 8.6, down from 9.3 on 11 Dec: still in the green band but below the 9-10 aim, so retest soon. "
        "Mg is back at 1350: stop the extra Mg dosing. Ca is 400, up from 390. RODI TDS is 1: watch the DI resin.")

# key, name, unit, target lo/hi, warning lo/hi, decimals, retest every n days, kit, swatches [(value, colour)]
P = [
 ("temp", "Temperature", "°C", 24.8, 26.5, 24.0, 27.5, 1, 1, "Thermometer", []),
 ("sal", "Salinity", "SG", 1.025, 1.027, 1.024, 1.028, 3, 7, "Refractometer", []),
 ("alk", "Alkalinity", "dKH", 8.5, 11.0, 8.0, 12.0, 1, 4, "Salifert KH Profi", []),
 ("ca", "Calcium", "ppm", 400, 450, 380, 470, 0, 14, "NT Labs", []),
 ("mg", "Magnesium", "ppm", 1300, 1450, 1250, 1500, 0, 14, "NT Labs", []),
 ("no3", "Nitrate", "ppm", 2, 5, 1, 10, 1, 3, "Salifert NO3",
  [(0, "#ffffff"), (2, "#f6eef6"), (5, "#eedbee"), (10, "#e8c6ea"), (25, "#e39ae0"), (50, "#d95fd0"), (100, "#c82bbd")]),
 ("po4", "Phosphate", "ppm", 0.03, 0.10, 0.02, 0.20, 2, 4, "NT Labs, diluted ×4 (card × 4)",
  [(0, "#ffffff"), (0.06, "#eef3f6"), (0.12, "#e3edf3"), (0.24, "#cfe2ee"), (0.32, "#a9d0e8")]),
 ("nh3", "Ammonia", "ppm", 0, 0.05, 0, 0.15, 2, 30, "Salifert NH3/NH4",
  [(0, "#ffffff"), (0.25, "#f6f5df"), (0.5, "#efeed0"), (1.0, "#ecea9c"), (1.5, "#e9c98a"), (2, "#e2a07c")]),
 ("cu", "Copper", "ppm", 0, 0.05, 0, 0.10, 2, 30, "Copper kit", []),
 ("tds", "RODI TDS", "ppm", 0, 2, 0, 5, 0, 7, "TDS meter", []),
]
OK, WARN, BAD = "#1f9a5a", "#d08a00", "#c8323c"
INK, MUTED, LINE = "#13282c", "#5b7074", "#d6e0e1"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": LINE, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED})

def light(p, v, gt):
    _, _, _, lo, hi, yl, yh, *_ = p
    if gt and v >= hi: return BAD, "Act"
    if lo <= v <= hi: return OK, "On target"
    if yl <= v <= yh: return WARN, "Watch"
    return BAD, "Act"

def main():
    today = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today()
    S = parse()
    out = "Reef-Test-Cockpit.pdf"
    with PdfPages(out) as pdf:
        # ---------------- page 1 ----------------
        f = plt.figure(figsize=(8.27, 11.69)); ax = f.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 141.4); ax.axis("off")
        ax.add_patch(FancyBboxPatch((4, 126), 92, 12, boxstyle="round,pad=0,rounding_size=2.2", fc="#0d6f7a", ec="none"))
        ax.add_patch(FancyBboxPatch((60, 126), 36, 12, boxstyle="round,pad=0,rounding_size=2.2", fc="#43a047", ec="none", alpha=.55))
        ax.text(7, 134.6, "REEF 850 L · TEST COCKPIT", color="white", fontsize=8, weight="bold", alpha=.85)
        ax.text(7, 129, "How is the water today?", color="white", fontsize=20, weight="bold")
        ax.text(93, 129.5, today.strftime("%a %d %b %Y"), color="white", fontsize=11, ha="right", weight="bold")
        counts = {OK: 0, WARN: 0, BAD: 0}; rows = []
        for p in P:
            pts = S.get(p[0], [])
            if not pts: continue
            t, v, gt = pts[-1]; prev = pts[-2][1] if len(pts) > 1 else None
            d = dt.date.fromisoformat(t[:10]); age = (today - d).days
            c, word = light(p, v, gt); counts[c] += 1
            rows.append((p, v, gt, prev, d, age, c, word))
        x = 4
        for c, lab in ((OK, "on target"), (WARN, "watch"), (BAD, "act")):
            ax.add_patch(FancyBboxPatch((x, 117.5), 28, 5.5, boxstyle="round,pad=0,rounding_size=2.7", fc="white", ec=c, lw=2))
            ax.text(x + 14, 120.2, f"●  {counts[c]} {lab}", color=c, ha="center", va="center", fontsize=11, weight="bold"); x += 31
        y = 110
        for p, v, gt, prev, d, age, c, word in rows:
            key, name, unit, lo, hi, *_r = p; dec, rt = p[7], p[8]
            ax.add_patch(FancyBboxPatch((4, y - 3.6), 92, 8.2, boxstyle="round,pad=0,rounding_size=1.8", fc="white", ec=c, lw=1.8))
            ax.add_patch(plt.Circle((8.6, y + .5), 2.4, color=c))
            ax.text(13, y + 1.6, name, fontsize=12.5, weight="bold", color=INK)
            ax.text(13, y - 1.9, f"{word} · target {lo:g}–{hi:g} {unit}", fontsize=8, color=MUTED)
            tr = "→" if prev is None or abs(prev - v) < 1e-9 else ("↑" if v > prev else "↓")
            ax.text(72, y + 1.4, f"{'>' if gt else ''}{v:.{dec}f} {tr}", fontsize=14, weight="bold", color=c, ha="right", family="DejaVu Sans Mono")
            ax.text(72, y - 2.0, unit + ("" if prev is None else f" · was {prev:.{dec}f}"), fontsize=7.5, color=MUTED, ha="right")
            due = age >= rt
            ax.text(93, y + 1.4, "RETEST DUE" if due else ("today" if age == 0 else f"{age} d ago"), fontsize=9.5, weight="bold",
                    color=BAD if due else INK, ha="right")
            ax.text(93, y - 2.0, d.strftime("%d %b") + f" · every {rt} d", fontsize=7.5, color=MUTED, ha="right")
            y -= 9.6
        ax.add_patch(FancyBboxPatch((4, 4), 92, y - 1, boxstyle="round,pad=0,rounding_size=2", fc="#fff8e7", ec="#d08a00", lw=1.6))
        import textwrap
        ax.text(7, y - 4.5, "NOTE FOR TODAY", fontsize=8.5, weight="bold", color="#a8620b")
        ax.text(7, y - 7.5, "\n".join(textwrap.wrap(NOTE, 95)), fontsize=9.2, color=INK, va="top", linespacing=1.5)
        pdf.savefig(f); plt.close(f)

        # ---------------- page 2: trends with swatches ----------------
        f = plt.figure(figsize=(8.27, 11.69))
        f.text(.05, .965, "Trends since 19 October", fontsize=17, weight="bold", color=INK)
        f.text(.05, .948, "Green band = target · amber = watch · red = act. Swatches show the kit card colours for each value.", fontsize=8, color=MUTED)
        shown = [p for p in P if S.get(p[0])]
        cols, rows_n = 2, (len(shown) + 1) // 2
        h = .9 / rows_n
        for n, p in enumerate(shown):
            key, name, unit, lo, hi, yl, yh, dec, rt, kit, sw = p
            r, cidx = divmod(n, cols)
            x0, y0 = .07 + cidx * .47, .93 - (r + 1) * h + .025
            a = f.add_axes([x0, y0, .38 if sw else .41, h - .055])
            pts = S[key]; ts = [dt.datetime.fromisoformat(t) for t, _, _ in pts]; vs = [max(v, yh) if g else v for _, v, g in pts]
            vmin = min(min(vs), yl if yl > 0 else lo); vmax = max(max(vs), yh); pad = (vmax - vmin) * .1 or 1
            a.set_ylim(max(0, vmin - pad), vmax + pad)
            a.axhspan(-1e9, 1e9, color=BAD, alpha=.07); a.axhspan(yl, yh, color=WARN, alpha=.12); a.axhspan(lo, hi, color=OK, alpha=.2)
            a.plot(ts, vs, color="#0d6f7a", lw=1.8, zorder=3)
            for t_, v_, (_, raw, g) in zip(ts, vs, pts):
                a.scatter([t_], [v_], s=16, color=light(p, raw, g)[0], zorder=4, edgecolor="white", lw=.6)
            last = pts[-1]
            a.annotate(f"{'>' if last[2] else ''}{last[1]:.{dec}f}", (ts[-1], vs[-1]), xytext=(4, 5), textcoords="offset points", fontsize=8.5, weight="bold", color=light(p, last[1], last[2])[0])
            a.set_title(f"{name} ({unit})", loc="left", fontsize=10.5, weight="bold", color=INK, pad=3)
            a.text(1, 1.02, kit, transform=a.transAxes, ha="right", fontsize=6.5, color=MUTED)
            a.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=0)); a.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
            a.tick_params(labelsize=7); a.grid(axis="y", color=LINE, lw=.5)
            for s_ in ("top", "right"): a.spines[s_].set_visible(False)
            if sw:
                b = f.add_axes([x0 + .39, y0, .025, h - .055]); b.set_xlim(0, 1); b.set_ylim(a.get_ylim()); b.axis("off")
                rng = a.get_ylim()[1] - a.get_ylim()[0]
                for val, colr in sw:
                    if a.get_ylim()[0] <= val <= a.get_ylim()[1]:
                        b.add_patch(Rectangle((0, val - rng * .035), 1, rng * .07, fc=colr, ec="#888", lw=.4))
                        b.text(1.15, val, f"{val:g}", fontsize=5.5, va="center", color=MUTED)
        pdf.savefig(f); plt.close(f)
    print("written", out)

if __name__ == "__main__":
    main()
