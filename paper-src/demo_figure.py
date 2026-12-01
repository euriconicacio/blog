#!/usr/bin/env python3
"""Demo-run figure: the phase timeline of one full engagement (the machine
'Code', HTB Easy, retired), from the deck replay (replay.json). The run is a
replay of a real transcript; flag, hash and key values are already redacted in
the source data. Colors are CSS variables so the figure themes with the page.
Writes fig/demo.svg.
"""
import json, os, html as H

DATA = '/Users/euriconicacio/Code/202611-BHack-pwnloop/deck/src/data'
SLUG = 'pwnloop-an-autonomous-offensive-engagement-loop-measured-over-one-hundred-lab-machines'
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'images', 'posts', SLUG, 'fig', 'demo.svg')

GRN, BLU, ORG, RED, DIM, INK, GRID = (
    'var(--c-grn)', 'var(--c-blu)', 'var(--c-org)', 'var(--c-red)',
    'var(--c-dim)', 'var(--c-ink)', 'var(--c-grid)')

# phase -> color band (recon/enumeration green, access blue, escalation orange,
# post orange-muted, the write-back red to mark that the run does not end at root)
PCOL = {'setup': DIM, 'recon': GRN, 'web': GRN, 'foothold': BLU, 'user': BLU,
        'lateral': BLU, 'privesc': ORG, 'root': ORG, 'cleanup': DIM, 'report': DIM,
        'write-back': RED}

# milestones to call out above the band: (seconds, label)
MILES = [(322, 'user flag'), (526, 'root · 8:46'), (737, 'write-back')]


def mmss(s):
    return '%d:%02d' % (s // 60, s % 60)


def main():
    d = json.load(open(os.path.join(DATA, 'replay.json'), encoding='utf-8'))
    phases = d['phases']
    T = max(e[0] for e in d['events'])
    T = max(T, phases[-1][0] + 20)
    w, h = 1060, 196
    pl, pr, pt = 8, 8, 66
    band_y, band_h = pt, 40
    W = w - pl - pr
    X = lambda s: pl + W * s / T
    out = ['<svg class="ch" viewBox="0 0 %d %d" role="img" aria-label="phase timeline of one engagement, IP to write-back">' % (w, h)]
    out.append('<text x="%d" y="20" style="font-size:15px; letter-spacing:.12em; fill:%s">%s</text>' % (pl, DIM,
               'ONE ENGAGEMENT · CODE (HTB EASY, LINUX, RETIRED) · IP TO WRITE-BACK'))
    # phase segments
    for i, (s0, name) in enumerate(phases):
        s1 = phases[i + 1][0] if i + 1 < len(phases) else T
        x0, x1 = X(s0), X(s1)
        col = PCOL.get(name, DIM)
        out.append('<rect x="%.1f" y="%d" width="%.1f" height="%d" fill="%s" fill-opacity=".85" stroke="var(--c-barstroke)" stroke-width="1"/>' % (x0, band_y, max(1, x1 - x0), band_h, col))
        if x1 - x0 > 44:
            out.append('<text x="%.1f" y="%d" text-anchor="middle" style="font-size:15px; fill:%s">%s</text>' % ((x0 + x1) / 2, band_y + band_h + 20, INK, H.escape(name)))
        # segments too narrow to label are carried by color and by the milestone callouts
    # milestone callouts above the band
    for s, lab in MILES:
        x = X(s)
        out.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s" stroke-width="2"/>' % (x, x, pt - 18, band_y + band_h, INK))
        out.append('<circle cx="%.1f" cy="%d" r="4" fill="%s"/>' % (x, pt - 18, INK))
        out.append('<text x="%.1f" y="%d" text-anchor="middle" style="font-size:15px; font-weight:700; fill:%s">%s</text>' % (x, pt - 26, INK, H.escape(lab)))
    # time axis ticks every 2 minutes
    tick = 120
    s = 0
    while s <= T:
        x = X(s)
        out.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s"/>' % (x, x, band_y, band_y + band_h, GRID))
        out.append('<text x="%.1f" y="%d" text-anchor="middle" style="font-size:13px; fill:%s">%s</text>' % (x, h - 8, DIM, mmss(s)))
        s += tick
    out.append('</svg>')
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')
    print('wrote', os.path.normpath(OUT), '· total run %s' % mmss(T))


if __name__ == '__main__':
    main()
