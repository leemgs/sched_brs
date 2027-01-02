#!/usr/bin/env python3
"""Regenerate the SVG figures in docs/figures/ (run: python3 docs/figures/make_figures.py).
Values are copied from the camera-ready LaTeX in paper/ (abstract, 060-evaluation tables and text)
and cited next to each figure. Uses the vendored, dependency-free svgchart.py.
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import svgchart as S
from svgchart import E, _fmt

GREEN, BLUE, AMBER, RED, GREY = '#16a34a', '#2563eb', '#d97706', '#dc2626', '#64748b'
SRC_PAL = ['#0891b2', '#7c3aed', '#db2777', '#65a30d', '#ea580c', '#475569', '#2563eb', '#ca8a04']
EXTRA = ('<style>.pt{font-size:13px;font-weight:700}.tag{font-size:10px;fill:#6b7280}'
         '.big{font-size:28px;font-weight:800}.kl{font-size:12px}'
         '@media (prefers-color-scheme: dark){.tag{fill:#9ca3af}}</style>')


def kpi_panels(title, subtitle, kpis, panels, source, w=760):
    out = [EXTRA]; y = 44
    out.append(f'<text class="s" x="14" y="{y}">{E(subtitle)}</text>'); y += 14
    per = 4 if len(kpis) % 3 else 3; per = min(per, len(kpis)); gap = 10
    cw = (w - 28 - (per - 1) * gap) / per
    for i, (val, lab, tag) in enumerate(kpis):
        r, c = divmod(i, per); x = 14 + c * (cw + gap); yy = y + r * 86
        col = [GREEN, BLUE, AMBER, RED, GREY, '#0891b2', '#7c3aed', '#db2777'][i % 8]
        out.append(f'<rect class="card" x="{x:.1f}" y="{yy}" width="{cw:.1f}" height="76" rx="10"/>'
                   f'<rect x="{x:.1f}" y="{yy}" width="4" height="76" rx="2" fill="{col}"/>'
                   f'<text class="big" x="{x+14:.1f}" y="{yy+36}" style="fill:{col}">{E(str(val))}</text>'
                   f'<text class="kl" x="{x+14:.1f}" y="{yy+55}">{E(lab)}</text>'
                   f'<text class="tag" x="{x+14:.1f}" y="{yy+69}">{E(tag)}</text>')
    y += ((len(kpis) + per - 1) // per) * 86 + 6
    half = (w - 38) / 2

    def panel(x, yy, pw, pt, items):
        row = 26; ph = 40 + row * len(items) + 8
        out.append(f'<rect class="card" x="{x:.1f}" y="{yy:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="10"/>'
                   f'<text class="pt" x="{x+12:.1f}" y="{yy+22:.1f}">{E(pt)}</text>')
        items = [(it[0], it[1], it[2] if len(it) > 2 else '') for it in items]
        labw = min(pw * 0.48, max(70, 6.2 * max(len(l) for l, _, _ in items) + 12)); mx = max(n for _, n, _ in items) or 1; bw = pw - labw - 70
        for i, (lab, n, unit) in enumerate(items):
            ry = yy + 36 + i * row; bl = bw * n / mx; col = SRC_PAL[i % len(SRC_PAL)]
            txt = f'{n:g}' if isinstance(n, float) else _fmt(n)
            out.append(f'<text class="l" x="{x+labw:.1f}" y="{ry+14:.1f}" text-anchor="end">{E(lab)}</text>'
                       f'<rect x="{x+labw+8:.1f}" y="{ry+2:.1f}" width="{max(bl,2):.1f}" height="16" rx="4" fill="{col}"><title>{E(lab)}: {txt}{E(unit)}</title></rect>'
                       f'<text class="v" x="{x+labw+14+bl:.1f}" y="{ry+15:.1f}">{txt}{E(unit)}</text>')
        return ph

    while panels:
        if len(panels) >= 2:
            a, b = panels.pop(0), panels.pop(0)
            ha = panel(14, y, half, a[0], a[1]); hb = panel(24 + half, y, half, b[0], b[1]); y += max(ha, hb) + 10
        else:
            a = panels.pop(0); y += panel(14, y, w - 28, a[0], a[1]) + 10
    return S._wrap(w, y + 10, title, ''.join(out), source, subtitle)


if __name__ == '__main__':
    # 1. dashboard — paper/005-abstract.tex, paper/060-evaluation.tex tables 1-4 and text
    S.save(os.path.join(HERE, 'brs-dashboard.svg'), kpi_panels(
        'BRS evaluation dashboard — ARM big.LITTLE + x86_64 · Linux 6.8',
        '30 replicates with 95% CIs · baselines CFS, BFS, MuQSS, ULE, RT-Nice · defaults α=0.20, β=0.15, hybrid on both platforms',
        [
            ('−37.8%', 'ARM P95 latency', 'interactive workload vs CFS'),
            ('−35.2%', 'x86 P95 latency', 'interactive workload vs CFS'),
            ('+12%', 'Perf/W gain', 'BRS Hybrid vs CFS'),
            ('0.967', 'Jain fairness index', '±0.005 · CFS 0.982'),
            ('1.2%', 'starvation rate', '±0.2% · <100 ms target'),
            ('0.88×', 'wait variance', 'normalized to CFS'),
            ('1.18×', 'worst single-task slowdown', 'within 1/(1−α_max) = 1.54×'),
            ('3–5 s', 'controller settling', '3–5 control periods'),
        ],
        [
            ('Latency / jitter reduction vs CFS (%)', [
                ('ARM P95 latency', 37.8, '%'), ('x86 P95 latency', 35.2, '%'),
                ('ARM frame jitter', 28.4, '%'), ('x86 frame jitter', 27.1, '%'),
                ('ARM wake-up latency', 24.1, '%'), ('x86 wake-up latency', 23.6, '%'),
            ]),
            ('Jain fairness index (↑ better)', [
                ('CFS', 0.982), ('BFS', 0.914), ('MuQSS', 0.927), ('ULE', 0.940), ('RT-Nice', 0.955), ('BRS', 0.967),
            ]),
            ('Starvation rate (%) by scheduler (↓ better)', [
                ('CFS', 0.8, '%'), ('BFS', 3.4, '%'), ('MuQSS', 2.7, '%'), ('ULE', 1.9, '%'), ('RT-Nice', 2.2, '%'), ('BRS', 1.2, '%'),
            ]),
            ('Energy: average power (W, 3 h runtime)', [
                ('CFS', 35.2, ' W'), ('BFS', 36.7, ' W'), ('MuQSS', 36.5, ' W'), ('RT-Nice', 35.9, ' W'),
                ('BRS Static', 37.8, ' W'), ('BRS Hybrid', 35.8, ' W'),
            ]),
        ],
        'paper/005-abstract.tex · paper/060-evaluation.tex Tables 1–4 and text (values copied)'))

    # 2. mechanism diagram
    W, H = 760, 540
    o = [EXTRA, '<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 z" fill="#64748b"/></marker></defs>',
         '<text class="t" x="12" y="26">BRS mechanism — bounded bias, tie-break, and guardrails</text>',
         '<text class="s" x="12" y="44">Every block maps to a numbered step in Fig. 1 (fig_architecture.png) and to paper/050-design.tex.</text>']
    boxes = [
        (12, 58, 236, 112, '1 · Interactivity score B_i', 'amber', [
            's_i sleep ratio · w_i I/O-wait ratio',
            'h_i wake-up frequency (ref 50 Hz)',
            'B̃ = 0.5 s_i + 0.3 w_i + 0.2 h_i',
            'EWMA: ρ = 0.25, window W = 64 events',
            'O(1) per update, no new structures']),
        (250, 58, 250, 112, '2 · Bounded vruntime update', 'blue', [
            'vruntime_i += Δt · (1 − α·B_i)',
            '1 − α·B_i ∈ [0.65, 1.0]  (α_max = 0.35)',
            'interactive tasks accrue vruntime',
            'more slowly, never backwards',
            'per-task deviation ≤ 35%']),
        (512, 58, 236, 112, '3 · Interactivity-aware pick', 'green', [
            'argmin_i (vruntime_i − β·B_i)',
            're-ranks only near-equal vruntime',
            'CFS red-black tree kept: O(log n)',
            'β default 0.15']),
    ]
    for x, y, bw, bh, t, kind, lines in boxes:
        col = {'amber': AMBER, 'blue': BLUE, 'green': GREEN}[kind]
        o.append(f'<rect class="card" x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10"/>'
                 f'<rect x="{x}" y="{y}" width="{bw}" height="4" rx="2" fill="{col}"/>'
                 f'<text class="pt" x="{x+12}" y="{y+24}">{E(t)}</text>')
        for j, ln in enumerate(lines):
            o.append(f'<text class="l" x="{x+12}" y="{y+44+j*15}">{E(ln)}</text>')
    o.append('<line x1="248" y1="114" x2="250" y2="114" stroke="#64748b" stroke-width="1.6" marker-end="url(#ar)"/>'
             '<line x1="500" y1="114" x2="512" y2="114" stroke="#64748b" stroke-width="1.6" marker-end="url(#ar)"/>')
    o.append('<rect class="card" x="12" y="188" width="736" height="128" rx="10"/>'
             '<text class="pt" x="24" y="212">4 · Hybrid feedback controller (Phase 3, once per T_c = 1 s, O(1))</text>'
             '<text class="l" x="24" y="236">Monitors Jain\'s index J (10 s window) and starvation rate S (runnable but undispatched &gt; 100 ms):</text>'
             '<text class="v" x="24" y="260">α_t = α_max if J &gt; 0.97,  else  α_min + (1 − J)(α_max − α_min)</text>'
             '<text class="l" x="24" y="284">• Aging guardrail: a task whose wait exceeds S_max is force-promoted regardless of B_i</text>'
             '<text class="l" x="24" y="302">• /proc/sys/kernel/sched_brs: bias_alpha = 0.20 · bias_beta = 0.15 · mode = hybrid (defaults, same on ARM and x86)</text>')
    o.append('<line x1="380" y1="172" x2="380" y2="186" stroke="#64748b" stroke-width="1.6" marker-end="url(#ar)"/>')
    o.append('<rect class="card" x="12" y="330" width="360" height="118" rx="10"/>'
             '<text class="pt" x="24" y="354">What is provably bounded</text>'
             '<text class="l" x="24" y="376">• Per-step increment ∈ [0.65 Δt, Δt] (Def. 1)</text>'
             '<text class="l" x="24" y="394">• Share vs CFS ≤ 1/(1 − α_max) = 1.54× (Lemma 1)</text>'
             '<text class="l" x="24" y="412">• Starvation bounded by the aging guardrail</text>'
             '<text class="l" x="24" y="430">• Controller contracts to a residual neighborhood (Thm. 1)</text>')
    o.append('<rect class="card" x="388" y="330" width="360" height="118" rx="10"/>'
             '<text class="pt" x="400" y="354">What was observed</text>'
             '<text class="l" x="400" y="376">• Worst single-task slowdown 1.18× (≤ 1.54× bound)</text>'
             '<text class="l" x="400" y="394">• Median task 0.99×, 5th-percentile 0.82× of CFS share</text>'
             '<text class="l" x="400" y="412">• 99th-percentile per-task wait 42 ms</text>'
             '<text class="l" x="400" y="430">• Controller settles in 3–5 control periods</text>')
    o.append('<rect class="card" x="12" y="462" width="736" height="44" rx="10"/>'
             '<text class="s" x="24" y="482">Simulator reproduces the mechanism, not real-kernel numbers. Illustrative patches: code/kernel_patches_mvp/.</text>'
             '<text class="s" x="24" y="498">The artifact simulates the mechanism and trends; see code/README.md.</text>')
    S.save(os.path.join(HERE, 'mechanism-bounds.svg'), S._wrap(W, H, 'BRS mechanism and bounds', ''.join(o),
           'paper/050-design.tex (§vruntime-nudge, §hybrid, Def. 1, Lemma 1) · paper/060-evaluation.tex (per-task tail)'))

    # 3. energy vs fairness
    W, H = 760, 380
    o = [EXTRA]
    o.append('<text class="t" x="12" y="26">Fairness, starvation and energy efficiency by scheduler</text>')
    o.append('<text class="s" x="12" y="44">Mean over 30 replicates (95% CI in paper Table 2/4); Perf/W and wait variance normalized to CFS = 1.00×; power over 3 h runtime.</text>')
    left = [('Jain index', [('BFS', 0.914), ('MuQSS', 0.927), ('ULE', 0.940), ('RT-Nice', 0.955), ('BRS', 0.967), ('CFS', 0.982)])]
    # draw two horizontal panels manually
    def hpanel(x, y, pw, ttl, items, mx=None, fmt=lambda v: f'{v:g}'):
        row = 30; ph = 46 + row * len(items) + 8
        o.append(f'<rect class="card" x="{x}" y="{y}" width="{pw}" height="{ph}" rx="10"/>'
                 f'<text class="pt" x="{x+12}" y="{y+22}">{E(ttl)}</text>')
        mx = mx or max(v for _, v in items); labw = 96; bw = pw - labw - 66
        for i, (lab, v) in enumerate(items):
            ry = y + 38 + i * row; bl = bw * v / mx; col = SRC_PAL[i % len(SRC_PAL)]
            o.append(f'<text class="l" x="{x+labw}" y="{ry+14}" text-anchor="end">{E(lab)}</text>'
                     f'<rect x="{x+labw+8}" y="{ry+2}" width="{max(bl,2):.1f}" height="16" rx="4" fill="{col}"><title>{E(lab)}: {v}</title></rect>'
                     f'<text class="v" x="{x+labw+14+bl:.1f}" y="{ry+15}">{fmt(v)}</text>')
        return ph
    hp1 = hpanel(12, 58, 360, 'Jain fairness index (↑ better, paper Table 2)', left[0][1], mx=1.0, fmt=lambda v: f'{v:.3f}')
    hp2 = hpanel(388, 58, 360, 'Performance per watt (↑ better, CFS = 1.00×)', [('BFS', 0.94), ('MuQSS', 0.95), ('RT-Nice', 0.97), ('CFS', 1.00), ('BRS Static', 1.04), ('BRS Hybrid', 1.12)], mx=1.2, fmt=lambda v: f'{v:.2f}×')
    y2 = 58 + max(hp1, hp2) + 10
    hp3 = hpanel(12, y2, 360, 'Starvation rate (↓ better, %)', [('CFS', 0.8), ('BRS', 1.2), ('ULE', 1.9), ('RT-Nice', 2.2), ('MuQSS', 2.7), ('BFS', 3.4)], fmt=lambda v: f'{v:.1f}%')
    hp4 = hpanel(388, y2, 360, 'Wait variance (↓ better, CFS = 1.00×)', [('BRS', 0.88), ('CFS', 1.00), ('RT-Nice', 1.15), ('ULE', 1.21), ('MuQSS', 1.33), ('BFS', 1.42)], mx=1.5, fmt=lambda v: f'{v:.2f}×')
    S.save(os.path.join(HERE, 'fairness-energy.svg'), S._wrap(W, y2 + max(hp3, hp4) + 34, 'Fairness, starvation and energy efficiency by scheduler', ''.join(o),
           'paper/060-evaluation.tex Table 2 (fairness), Table 3 (x86), Table 4 (energy), text (wait variance 0.88×)'))

    # 4. adversarial gaming bound
    S.save(os.path.join(HERE, 'adversarial-gaming.svg'), S.bars(
        'Adversarial gaming — worst-case adversary CPU share',
        ['CFS (reference)', 'BRS (worst duty δ≈0.6)', 'BRS max over δ sweep'],
        [26.0, 31.0, 31.4], unit='%',
        source='paper/060-evaluation.tex §adversarial · 31.0%±0.6% vs 26.0%±0.5% · sweep max 31.4% · bound 1.54×',
        colors=[GREY, BLUE, '#7c3aed']))
    print('wrote brs-dashboard.svg mechanism-bounds.svg fairness-energy.svg adversarial-gaming.svg')
