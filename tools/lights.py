import io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from playwright.sync_api import sync_playwright

plt.rcParams.update({'font.family': 'Inter', 'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': '#90a4ae', 'xtick.color': '#455a64', 'ytick.color': '#455a64'})

CH = {'B': ('Blue', '#1e63d6'), 'D': ('UV / violet', '#8e24aa'), 'A': ('White', '#e0a800'), 'C': ('Red / green', '#d84315')}
SLOTS = [(9, 10, 'Dawn', 'd'), (10, 11.5, 'Morning', 'm'), (11.5, 17.5, 'Peak', 'p'), (17.5, 19, 'Afternoon', 'm'), (19, 20, 'Dusk', 'd')]
STAGES = [
 ('0', 'Now', 'Times only; same brightness', {'d': {'B': 15}, 'm': {'B': 30}, 'p': {'B': 50}}),
 ('1', 'Add UV', 'When NO3 is steady 2–5 and corals look better', {'d': {'B': 15, 'D': 10}, 'm': {'B': 30, 'D': 15}, 'p': {'B': 50, 'D': 25}}),
 ('2', 'Add white', '4 days after Stage 1', {'d': {'B': 15, 'D': 10}, 'm': {'B': 30, 'D': 15, 'A': 5}, 'p': {'B': 50, 'D': 25, 'A': 10}}),
 ('3', 'Step up', '+4 days', {'d': {'B': 15, 'D': 10}, 'm': {'B': 35, 'D': 20, 'A': 10}, 'p': {'B': 55, 'D': 30, 'A': 15}}),
 ('4', 'Step up', '+4 days', {'d': {'B': 20, 'D': 15}, 'm': {'B': 35, 'D': 20, 'A': 10}, 'p': {'B': 60, 'D': 35, 'A': 20}}),
 ('5', 'Step up', '+4 days', {'d': {'B': 20, 'D': 15}, 'm': {'B': 40, 'D': 25, 'A': 15}, 'p': {'B': 65, 'D': 45, 'A': 25}}),
 ('6', 'Target', '+4 days', {'d': {'B': 20, 'D': 15}, 'm': {'B': 45, 'D': 30, 'A': 15, 'C': 5}, 'p': {'B': 70, 'D': 55, 'A': 30, 'C': 10}}),
]

def svg(fig):
    b = io.StringIO(); fig.savefig(b, format='svg', transparent=True); plt.close(fig)
    s = b.getvalue(); return s[s.index('<svg'):]

def day_chart(st, big=False):
    fig, ax = plt.subplots(figsize=(7.4, 2.6) if big else (3.5, 1.55), dpi=150)
    for ch in ['B', 'D', 'A', 'C']:
        xs, ys = [7], [0]
        for a, b_, _, k in SLOTS:
            v = st[k].get(ch, 0)
            xs += [a, a, b_, b_]; ys += [ys[-1], v, v, v]
        xs += [20, 22]; ys += [0, 0]
        if max(ys) == 0: continue
        name, c = CH[ch]
        ax.fill_between(xs, ys, step=None, color=c, alpha=.10)
        ax.plot(xs, ys, color=c, lw=2.4 if big else 1.8, label=name, solid_joinstyle='miter')
    ax.set_xlim(7.5, 21.5); ax.set_ylim(0, 75)
    ax.set_xticks([9, 10, 11.5, 17.5, 19, 20] if big else [9, 12, 15, 18, 20])
    ax.set_xticklabels(['09:00', '10:00', '11:30', '17:30', '19:00', '20:00'] if big else ['09', '12', '15', '18', '20'])
    ax.set_yticks([0, 25, 50, 75]); ax.grid(axis='y', color='#eceff1', lw=.8)
    if big:
        for a, b_, n, k in SLOTS:
            ax.axvspan(a, b_, color='#ffd54f' if k == 'p' else '#fff3c4', alpha=.35 if k == 'p' else .45, lw=0, zorder=0)
            ax.text((a + b_) / 2, 71, n, ha='center', fontsize=8, color='#6d5300', fontweight='bold')
        ax.axvspan(7.5, 9, color='#263238', alpha=.08, lw=0); ax.axvspan(20, 21.5, color='#263238', alpha=.08, lw=0)
        ax.text(8.25, 35, 'OFF', ha='center', color='#546e7a', fontweight='bold'); ax.text(20.75, 35, 'OFF', ha='center', color='#546e7a', fontweight='bold')
        ax.set_ylabel('%')
        ax.legend(loc='upper left', bbox_to_anchor=(0.0, -0.18), ncol=4, frameon=False, fontsize=8.5)
    fig.tight_layout(pad=.3)
    return svg(fig)

def peak_chart():
    fig, ax = plt.subplots(figsize=(7.4, 2.4), dpi=150)
    xs = range(len(STAGES))
    for ch in ['B', 'D', 'A', 'C']:
        name, c = CH[ch]
        ys = [s[3]['p'].get(ch, 0) for s in STAGES]
        ax.plot(xs, ys, color=c, lw=2.6, marker='o', ms=6, mfc=c, mec='white', mew=1.2, label=name)
        ax.annotate(f'{ys[-1]}%', (xs[-1], ys[-1]), xytext=(7, -3), textcoords='offset points', color=c, fontweight='bold')
    ax.set_xticks(list(xs)); ax.set_xticklabels([f'Stage {s[0]}\n{s[1]}' for s in STAGES], fontsize=7.6)
    ax.set_ylim(0, 78); ax.set_xlim(-.3, len(STAGES) - .4); ax.grid(axis='y', color='#eceff1', lw=.8); ax.set_ylabel('Peak %')
    ax.legend(loc='upper left', ncol=4, frameon=False, fontsize=8.5)
    fig.tight_layout(pad=.3)
    return svg(fig)

def chips(d):
    return ''.join(f'<span class="chip" style="--c:{CH[k][1]}">{k} {v}</span>' for k, v in d.items())

cards = ''
for i, st in enumerate(STAGES):
    n, title, when, s = st
    cls = 'card now' if i == 0 else ('card goal' if i == len(STAGES) - 1 else 'card')
    cards += f'''<div class="{cls}"><div class="ch"><span class="num">{n}</span><div><b>{title}</b><small>{when}</small></div><span class="box"></span></div>
<div class="mini">{day_chart(s)}</div>
<table class="vals"><tr><th>Dawn &amp; dusk</th><td>{chips(s['d'])}</td></tr><tr><th>Morning &amp; aft.</th><td>{chips(s['m'])}</td></tr><tr><th>Peak</th><td>{chips(s['p'])}</td></tr></table>
<div class="date">Started: ____ / ____</div></div>'''

slotbar = ''.join(f'<div class="sl {"pk" if k=="p" else ""}" style="flex:{(b-a)}"><b>{n}</b><span>{int(a):02d}:{int((a%1)*60):02d}–{int(b):02d}:{int((b%1)*60):02d}</span></div>' for a, b, n, k in SLOTS)

css = '''
@page { size: A4; margin: 10mm 11mm; }
* { box-sizing: border-box; }
body { font-family: Inter, sans-serif; color:#17202a; margin:0; font-size:9.5pt; }
.page { page-break-after: always; display:flex; flex-direction:column; gap:3mm; }
.page:last-child { page-break-after:auto; }
.hero { background: linear-gradient(120deg,#0b1f6b,#1e63d6 55%,#8e24aa); color:#fff; border-radius:4mm; padding:4mm 6mm; display:flex; justify-content:space-between; align-items:flex-end; }
.hero h1 { margin:0; font-size:21pt; font-weight:800; } .hero .k { font-size:8.5pt; letter-spacing:.14em; text-transform:uppercase; opacity:.85; font-weight:700; }
.hero .r { text-align:right; font-size:9pt; opacity:.92; }
h2 { font-size:12.5pt; margin:0 0 1mm; font-weight:800; display:flex; align-items:center; gap:2mm; }
h2::before { content:""; width:3.2mm; height:3.2mm; border-radius:1mm; background:var(--c,#1e63d6); }
.slots { display:flex; gap:1mm; } .sl { background:#fff3c4; border-radius:2mm; padding:1.5mm 2mm; text-align:center; font-size:8.5pt; }
.sl b { display:block; color:#6d5300; } .sl span { color:#5d4a00; } .sl.pk { background:#ffd54f; }
.off { background:#eceff1; border-radius:2mm; padding:1.5mm 2mm; text-align:center; font-size:8.5pt; color:#455a64; }
.panel { border:1.5px solid #e0e6ea; border-radius:3mm; padding:2mm 3mm; }
.panel svg { width:100%; height:auto; display:block; }
.legendch { display:grid; grid-template-columns:repeat(4,1fr); gap:2mm; }
.lc { border-radius:2.5mm; padding:2mm 2.5mm; border:2px solid var(--c); background:color-mix(in srgb, var(--c) 9%, white); font-size:8.6pt; }
.lc b { color:var(--c); font-size:10pt; display:block; }
.rules { display:grid; grid-template-columns:1fr 1fr; gap:2mm; }
.rule { background:#f6f8fa; border-left:4px solid var(--c); border-radius:1.5mm; padding:1.8mm 2.5mm; font-size:8.8pt; }
.stop { background:#c62828; color:#fff; border-radius:3mm; padding:2mm 4mm; font-weight:700; font-size:10pt; }
.stop span { background:#fff; color:#c62828; font-weight:800; padding:.4mm 2mm; border-radius:1mm; margin-right:2mm; }
.cards { display:grid; grid-template-columns:repeat(2,1fr); gap:2.6mm; }
.card { border:2px solid #cfd8dc; border-radius:3mm; padding:2mm 2.5mm; break-inside:avoid; }
.card.now { border-color:#1e63d6; background:#f2f6fe; } .card.goal { border-color:#2e7d32; background:#f1f8f1; }
.ch { display:flex; align-items:center; gap:2.5mm; } .ch small { display:block; color:#55636e; font-size:8pt; }
.num { width:8mm; height:8mm; border-radius:50%; background:linear-gradient(135deg,#1e63d6,#8e24aa); color:#fff; font-weight:800; display:flex; align-items:center; justify-content:center; font-size:11pt; flex:none; }
.box { margin-left:auto; width:6mm; height:6mm; border:2.2px solid #17202a; border-radius:1mm; background:#fff; flex:none; }
.mini svg { width:100%; height:auto; display:block; }
table.vals { width:100%; border-collapse:collapse; font-size:8.4pt; } .vals th { text-align:left; color:#55636e; font-weight:600; width:26mm; padding:.5mm 0; } .vals td { padding:.5mm 0; }
.chip { display:inline-block; color:#fff; background:var(--c); border-radius:3mm; padding:.2mm 1.8mm; margin-right:1mm; font-weight:800; font-size:8pt; }
.date { font-size:8pt; color:#55636e; margin-top:1mm; }
.foot { font-size:7.6pt; color:#78909c; border-top:1px solid #cfd8dc; padding-top:1.2mm; display:flex; justify-content:space-between; margin-top:auto; }
'''
legend = ''.join(f'<div class="lc" style="--c:{c}"><b>{k} · {n}</b>{d}</div>' for k, (n, c), d in zip(CH.keys(), CH.values(), [
 'The main coral light. Running now.', 'Boosts glow and growth. Added first, gently.', 'Strongest for corals. Added slowly, never at dawn or dusk.', 'Mostly for our eyes. Last and low; too much feeds algae.']))

html = f'''<!doctype html><html><head><meta charset="utf-8"><title>Zetlight Ramp-up Plan</title><style>{css}</style></head><body>
<section class="page">
<div class="hero"><div><div class="k">2 × Zetlight Qmaven II · Horizon Aqua</div><h1>Light ramp-up plan</h1></div><div class="r">11 h light day · 6 stages over ~3 weeks<br>Set both lights the same</div></div>
<h2 style="--c:#e0a800">The 5 time slots (same in every stage)</h2>
<div class="slots"><div class="off" style="flex:1.2"><b>Off</b><br>20:00–09:00</div>{slotbar}</div>
<h2 style="--c:#1e63d6">Target day (Stage 6)</h2>
<div class="panel">{day_chart(STAGES[-1][3], big=True)}</div>
<h2 style="--c:#8e24aa">How peak brightness grows, stage by stage</h2>
<div class="panel">{peak_chart()}</div>
<div class="legendch">{legend}</div>
<div class="rules">
<div class="rule" style="--c:#1e63d6"><b>One stage at a time.</b> Wait at least 4 days between stages.</div>
<div class="rule" style="--c:#00897b"><b>Never on a water-change day</b>, so you know what corals react to.</div>
<div class="rule" style="--c:#e0a800"><b>Start Stage 1</b> only when nitrate holds 2–5 and corals open better for ~a week.</div>
<div class="rule" style="--c:#8e24aa"><b>Group both lights</b> in the app so they always match.</div>
</div>
<div class="stop"><span>BACK OFF</span> Corals close up during the peak → go back one stage and stay a week.</div>
<div class="foot"><span>Light ramp-up plan · 6 Nov 2026</span><span>Page 1 of 2</span></div>
</section>
<section class="page">
<h2 style="--c:#1e63d6">Stage by stage · tick the box and write the date when you set it</h2>
<div class="cards">{cards}</div>
<div class="foot"><span>Channels: A white · B blue · C red/green · D UV/violet · values in %, channels not shown = 0</span><span>Page 2 of 2</span></div>
</section></body></html>'''
open('/home/claude/wc/lights.html', 'w').write(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page()
    pg.goto('file:///home/claude/wc/lights.html'); pg.wait_for_timeout(500)
    pg.pdf(path='/home/claude/wc/Light-Rampup-Plan.pdf', print_background=True, prefer_css_page_size=True)
    b.close()
