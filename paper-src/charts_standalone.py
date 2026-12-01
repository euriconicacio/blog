#!/usr/bin/env python3
"""Standalone, themeable SVG/HTML figures for the pwnloop field paper.

Adapted from the BHack deck (202611-BHack-pwnloop/deck/src/charts.py +
charts_data.py). Two changes from the deck version:
  1. Colors are CSS variables, not hardcoded hex, so one figure serves the
     light (default) and dark themes of the paper. See paper.css for the
     token sets.
  2. Titles and labels are in English.
Same datasets, same numbers as the talk. Reads the deck's data; writes each
figure into the blog post's fig/ directory.
"""
import json, os, html as H, math, random

DATA = '/Users/euriconicacio/Code/202611-BHack-pwnloop/deck/src/data'
SLUG = 'pwnloop-an-autonomous-offensive-engagement-loop-measured-over-one-hundred-lab-machines'
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'posts', SLUG, 'fig')

# CSS-variable tokens (defined for both themes in paper.css).
GRN, BLU, ORG, RED, PUR = 'var(--c-grn)', 'var(--c-blu)', 'var(--c-org)', 'var(--c-red)', 'var(--c-pur)'
DIM, TXT, LINE = 'var(--c-dim)', 'var(--c-ink)', 'var(--c-grid)'
BARSTROKE, BARNUM = 'var(--c-barstroke)', 'var(--c-barnum)'


def load(name):
    with open(os.path.join(DATA, name + '.json'), encoding='utf-8') as f:
        return json.load(f)


def hbars(rows, w=560, label_w=200, bar_h=26, gap=10, color=GRN, maxv=None, unit='', title=None, fs=16):
    maxv = maxv or max(r[1] for r in rows) or 1
    top = 36 if title else 4
    h = top + len(rows) * (bar_h + gap)
    out = ['<svg class="ch" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (w, h, H.escape(title or 'bar chart'))]
    if title:
        out.append('<text x="0" y="20" style="font-size:15px; letter-spacing:.12em; fill:%s">%s</text>' % (DIM, H.escape(title.upper())))
    bw = w - label_w - 70
    for i, r in enumerate(rows):
        lab, v = r[0], r[1]
        c = r[2] if len(r) > 2 and r[2] else color
        y = top + i * (bar_h + gap)
        L = max(2, bw * v / maxv)
        out.append('<text x="%d" y="%d" text-anchor="end" style="font-size:%dpx; fill:%s">%s</text>' % (label_w - 12, y + bar_h * .72, fs, TXT, H.escape(str(lab))))
        out.append('<rect x="%d" y="%d" width="%.1f" height="%d" rx="4" fill="%s" fill-opacity=".9"/>' % (label_w, y, L, bar_h, c))
        out.append('<text x="%.1f" y="%d" style="font-size:%dpx; font-weight:700; fill:%s">%s%s</text>' % (label_w + L + 9, y + bar_h * .72, fs, c, H.escape(str(v)), unit))
    out.append('</svg>')
    return '\n'.join(out)


def stacked(cats, series, w=560, bar_h=34, gap=14, label_w=120, title=None, fs=16):
    tot = [sum(s[2][i] for s in series) for i in range(len(cats))]
    maxv = max(tot) or 1
    top = 36 if title else 4
    leg_h = 34
    h = top + len(cats) * (bar_h + gap) + leg_h
    bw = w - label_w - 60
    out = ['']
    if title:
        out.append('<text x="0" y="20" style="font-size:15px; letter-spacing:.12em; fill:%s">%s</text>' % (DIM, H.escape(title.upper())))
    for i, c in enumerate(cats):
        y = top + i * (bar_h + gap)
        out.append('<text x="%d" y="%d" text-anchor="end" style="font-size:%dpx; fill:%s">%s</text>' % (label_w - 12, y + bar_h * .68, fs, TXT, H.escape(c)))
        x = label_w
        for name, col, vals in series:
            v = vals[i]
            if not v:
                continue
            L = bw * v / maxv
            out.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" fill="%s" fill-opacity=".9" stroke="%s" stroke-width="1.5"/>' % (x, y, L, bar_h, col, BARSTROKE))
            if L > 26:
                out.append('<text x="%.1f" y="%d" text-anchor="middle" style="font-size:16px; font-weight:700; fill:%s">%d</text>' % (x + L / 2, y + bar_h * .68, BARNUM, v))
            x += L
        out.append('<text x="%.1f" y="%d" style="font-size:%dpx; font-weight:700; fill:%s">%d</text>' % (x + 9, y + bar_h * .68, fs, TXT, tot[i]))
    ly = top + len(cats) * (bar_h + gap) + 14
    lx = label_w
    for name, col, _ in series:
        wd = 34 + 9.6 * len(name)
        if lx + wd > w:
            lx = label_w; ly += 26; h += 26
        out.append('<rect x="%d" y="%d" width="14" height="14" rx="3" fill="%s"/>' % (lx, ly - 2, col))
        out.append('<text x="%d" y="%d" style="font-size:15px; fill:%s">%s</text>' % (lx + 20, ly + 10, TXT, H.escape(name)))
        lx += wd
    out[0] = '<svg class="ch" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (w, h, H.escape(title or 'stacked bars'))
    out.append('</svg>')
    return '\n'.join(out)


def lines(xs, series, w=1060, h=330, title=None, ylabel_fmt='{:g}', xlabels=None):
    pl, pr, pt, pb = 70, 80, 42 if title else 14, 48
    out = ['<svg class="ch" viewBox="0 0 %d %d" role="img" aria-label="%s">' % (w, h, H.escape(title or 'time series'))]
    if title:
        out.append('<text x="0" y="20" style="font-size:15px; letter-spacing:.12em; fill:%s">%s</text>' % (DIM, H.escape(title.upper())))
    W, Hh = w - pl - pr, h - pt - pb
    n = len(xs)
    X = lambda i: pl + W * i / max(1, n - 1)
    for axis in ('l', 'r'):
        ss = [s for s in series if s[3] == axis]
        if not ss:
            continue
        mx = max(max(v for v in s[2] if v is not None) for s in ss) * 1.08
        for k in range(5):
            yv = mx * k / 4
            y = pt + Hh - Hh * k / 4
            if axis == 'l':
                out.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (pl, pl + W, y, y, LINE))
                out.append('<text x="%d" y="%.1f" text-anchor="end" style="font-size:15px; fill:%s">%s</text>' % (pl - 8, y + 5, ss[0][1], ylabel_fmt.format(round(yv))))
            else:
                out.append('<text x="%d" y="%.1f" style="font-size:15px; fill:%s">%s</text>' % (pl + W + 8, y + 5, ss[0][1], ylabel_fmt.format(round(yv))))
        for name, col, ys, _ in ss:
            pts = ['%.1f,%.1f' % (X(i), pt + Hh - Hh * v / mx) for i, v in enumerate(ys) if v is not None]
            out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="3"/>' % (' '.join(pts), col))
            for p in pts:
                a, b = p.split(',')
                out.append('<circle cx="%s" cy="%s" r="4" fill="%s"/>' % (a, b, col))
    lab = xlabels or xs
    for i in range(n):
        if not lab[i]:
            continue
        out.append('<text x="%.1f" y="%d" text-anchor="middle" style="font-size:15px; fill:%s">%s</text>' % (X(i), h - 16, DIM, H.escape(str(lab[i]))))
    lx = pl + 10
    for name, col, _, axis in series:
        out.append('<rect x="%d" y="%d" width="14" height="4" fill="%s"/>' % (lx, pt + 6, col))
        out.append('<text x="%d" y="%d" style="font-size:15px; fill:%s">%s</text>' % (lx + 20, pt + 12, col, H.escape(name)))
        lx += 40 + 9.2 * len(name)
    out.append('</svg>')
    return '\n'.join(out)


# ---- concrete figures ----

def models_turns():
    m = load('models'); t = m['turns']; tot = sum(t.values())
    rows = [('Opus 4.8', t['claude-opus-4-8'], GRN), ('Opus 5.5', t['claude-opus-5-5'], RED), ('Mythos 5.1', t['claude-mythos-5-1'], ORG)]
    return hbars(rows, w=600, label_w=160, bar_h=40, gap=22, title='turns by model · %d total' % tot, fs=19)


def models_refusals():
    m = load('models'); t, r = m['turns'], m['refusals']
    rate = lambda k: round(1000 * r[k] / t[k], 1)
    rows = [('Opus 4.8', rate('claude-opus-4-8'), GRN), ('Opus 5.5', rate('claude-opus-5-5'), RED), ('Mythos 5.1', rate('claude-mythos-5-1'), ORG)]
    return hbars(rows, w=640, label_w=160, bar_h=40, gap=22, title='refusals per 1,000 turns', fs=19)


def refs_growth():
    e = load('evolution')['releases']
    keep = {'1.0.0', '1.4.0', '1.8.0', '1.14.0', '1.18.0', '1.25.1'}
    lab = [('v%s · %s' % (r['v'][:-2] if r['v'].endswith('.0') else r['v'], r['d'][3:] + '/' + r['d'][:2])) if r['v'] in keep else '' for r in e]
    return lines([r['v'] for r in e], [('lines in references (left axis)', GRN, [r['refs'] for r in e], 'l'),
                      ('write-ups published (right axis)', BLU, [r['wu'] for r in e], 'r')],
                 w=1060, h=320, xlabels=lab, title='36 releases · 1 Aug → 21 Nov 2026')


AREAS = [('web · API · LLM · source', ['web', 'api', 'llm-apps', 'source-review'], GRN),
         ('Linux privesc', ['privesc-linux'], GRN),
         ('AD · AD CS · relay', ['ad', 'adcs', 'relay'], BLU),
         ('services (incl. OT)', ['services'], BLU),
         ('foothold · pivot · C2 · evasion', ['foothold', 'pivoting', 'c2-ops', 'evasion'], ORG),
         ('containers · k8s · cloud · devops', ['containers', 'kubernetes', 'cloud', 'devops'], PUR),
         ('Windows privesc', ['privesc-windows'], BLU),
         ('cracking · artifacts · binary', ['cracking', 'artifacts', 'binary'], DIM),
         ('wireless · blockchain', ['wireless', 'blockchain'], PUR),
         ('recon · report · write-up', ['recon', 'reporting', 'writeup'], DIM)]


def refs_by_area():
    r = load('evolution')['refs_now']
    rows = [(a, sum(r[f] for f in fs), c) for a, fs, c in AREAS]
    tot = sum(v for _, v, _ in rows)
    return hbars(rows, w=720, label_w=330, bar_h=27, gap=11, title='lines by area · 26 files · %s lines' % f'{tot:,}', fs=16)


def scen_total():
    c = load('machines')['scen_rec']
    return stacked(['all'], [('black-box · IP only', GRN, [c['bb']]), ('assumed breach · credential given by the platform', ORG, [c['ab']])],
                   w=1060, bar_h=58, gap=0, label_w=70, fs=18)


def os_by_diff():
    m = load('machines')['os_by_diff']
    ds = [('Easy', 'Easy'), ('Medium', 'Medium'), ('Hard', 'Hard'), ('Insane', 'Insane')]
    return stacked([a for a, _ in ds], [('Linux', GRN, [m[d]['Linux'] for _, d in ds]), ('Windows', BLU, [m[d]['Windows'] for _, d in ds])],
                   w=760, bar_h=40, gap=16, label_w=120, title='101 distinct machines rooted · difficulty × OS', fs=17)


def times():
    t = load('machines')['times']
    ds = [('Easy', GRN), ('Medium', BLU), ('Hard', ORG), ('Insane', RED)]
    w, h = 1060, 300
    pl, pr, pt, pb = 120, 40, 20, 50
    W = w - pl - pr
    lo, hi = math.log10(2), math.log10(420)
    X = lambda v: pl + W * (math.log10(max(v, 2)) - lo) / (hi - lo)
    out = ['<svg class="ch" viewBox="0 0 %d %d" role="img" aria-label="time to root by difficulty">' % (w, h)]
    rowh = (h - pt - pb) / len(ds)
    for tick in (5, 10, 15, 30, 60, 120, 240, 360):
        x = X(tick)
        out.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s"/>' % (x, x, pt, h - pb, LINE))
        out.append('<text x="%.1f" y="%d" text-anchor="middle" style="font-size:15px; fill:%s">%s</text>' % (x, h - pb + 24, DIM, ('%d min' % tick) if tick < 60 else ('%dh' % (tick // 60))))
    for i, (d, col) in enumerate(ds):
        y = pt + rowh * i + rowh / 2
        T = t[d]
        out.append('<text x="%d" y="%.1f" text-anchor="end" style="font-size:18px; fill:%s">%s</text>' % (pl - 14, y + 6, TXT, d))
        for j, v in enumerate(T['all']):
            jit = ((j * 7) % 5 - 2) * 4
            out.append('<circle cx="%.1f" cy="%.1f" r="6" fill="%s" fill-opacity=".55"/>' % (X(v), y + jit, col))
        if T['median'] is not None:
            x = X(T['median'])
            out.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s" stroke-width="3"/>' % (x, x, y - 20, y + 20, TXT))
            out.append('<text x="%.1f" y="%.1f" text-anchor="middle" style="font-size:16px; font-weight:700; fill:%s">%d min · n=%d</text>' % (x, y - 26, TXT, T['median'], T['n']))
    out.append('</svg>')
    return '\n'.join(out)


LBL = {'cred-in-file': 'credential in file', 'password-reuse': 'password reuse', 'hash-crack': 'hash cracked', 'known-cve': 'known CVE',
       'auth-bypass': 'authentication bypass', 'lfi/path-traversal': 'LFI / path traversal', 'file-upload': 'file upload', 'default/weak-creds': 'default/weak credentials',
       'cmd-injection': 'command injection', 'acl/dacl-abuse': 'ACL/DACL abuse', 'logic-flaw': 'logic flaw', 'deserialization': 'deserialization',
       'sudo-misconfig': 'sudo misconfig', 'cron/timer': 'cron / timer', 'container-escape': 'container escape', 'dcsync': 'DCSync',
       'race-condition': 'race condition', 'path-hijack': 'PATH hijack', 'token-privilege/potato': 'token / potato', 'adcs-escn': 'AD CS ESCn'}


def foot_classes():
    f = load('machines')['foot'][:10]
    return hbars([(LBL.get(k, k), v, GRN) for k, v in f], w=560, label_w=250, bar_h=24, gap=9, title='foothold · machines with the class', fs=16)


def priv_classes():
    f = load('machines')['priv'][:10]
    return hbars([(LBL.get(k, k), v, BLU) for k, v in f], w=560, label_w=250, bar_h=24, gap=9, title='privesc · machines with the class', fs=16)


def names_cloud():
    names = load('names'); rnd = random.Random(7); names = names[:]; rnd.shuffle(names)
    col = {'Easy': GRN, 'Medium': BLU, 'Hard': ORG, 'Insane': RED}
    size = {'Easy': 19, 'Medium': 21, 'Hard': 25, 'Insane': 29}
    out = ['<div class="namecloud">']
    for n, d in names:
        c = col.get(d, DIM); s = size.get(d, 19) + rnd.choice((0, 0, 1, 2))
        wt = 700 if d in ('Hard', 'Insane') else 560
        out.append('<span style="font-size:%dpx; font-weight:%d; color:%s">%s</span>' % (s, wt, c, H.escape(n)))
    out.append('</div>')
    return '\n'.join(out)


SVG_CHARTS = ['models_turns', 'models_refusals', 'refs_growth', 'refs_by_area',
              'scen_total', 'os_by_diff', 'times', 'foot_classes', 'priv_classes']
HTML_CHARTS = ['names_cloud']


def main():
    os.makedirs(OUT, exist_ok=True)
    g = globals()
    for name in SVG_CHARTS:
        with open(os.path.join(OUT, name + '.svg'), 'w', encoding='utf-8') as f:
            f.write(g[name]() + '\n')
    for name in HTML_CHARTS:
        with open(os.path.join(OUT, name + '.html'), 'w', encoding='utf-8') as f:
            f.write(g[name]() + '\n')
    print('wrote %d figures to %s' % (len(SVG_CHARTS) + len(HTML_CHARTS), os.path.normpath(OUT)))


if __name__ == '__main__':
    main()
