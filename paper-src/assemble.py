#!/usr/bin/env python3
"""Assemble the paper post: inline the figures into the body and write the
Jekyll post. Figures must be inlined (not <img>) so the SVG inherits the
page's CSS variables and themes with the toggle.

Reads paper-src/body.html (front matter + content with <!--FIG:name-->
placeholders), replaces each placeholder with the contents of
fig/<name>.svg (or .html), and writes the post to _posts/.
"""
import os, re

HERE = os.path.dirname(__file__)
SLUG = 'pwnloop-an-autonomous-offensive-engagement-loop-measured-over-one-hundred-lab-machines'
FIG = os.path.join(HERE, '..', 'assets', 'images', 'posts', SLUG, 'fig')
BODY = os.path.join(HERE, 'body.html')
OUT = os.path.join(HERE, '..', 'all_collections', '_posts', '2026-12-01-' + SLUG + '.html')


def cap_width(svg):
    """Cap a chart at its natural viewBox width so a small chart is never
    upscaled past the size it was drawn for; a wider chart still shrinks to
    the text column via the width:100% rule. Centering is handled by the
    figure (text-align:center) and the .ch margin:auto in paper.css."""
    head = svg[:svg.find('>') + 1]
    if 'style=' in head:
        return svg
    m = re.search(r'viewBox="0 0 ([0-9.]+) [0-9.]+"', head)
    if not m:
        return svg
    w = float(m.group(1))
    return re.sub(r'<svg ', '<svg style="max-width:%gpx" ' % w, svg, count=1)


def fig(name):
    for ext in ('.svg', '.html'):
        p = os.path.join(FIG, name + ext)
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                c = f.read().strip()
            return cap_width(c) if ext == '.svg' else c
    raise SystemExit('missing figure: ' + name)


def main():
    with open(BODY, encoding='utf-8') as f:
        s = f.read()
    missing = []
    def rep(m):
        name = m.group(1)
        try:
            return fig(name)
        except SystemExit:
            missing.append(name); return m.group(0)
    s = re.sub(r'<!--FIG:([a-z0-9_]+)-->', rep, s)
    if missing:
        raise SystemExit('missing figures: ' + ', '.join(missing))
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(s)
    print('wrote', os.path.normpath(OUT))


if __name__ == '__main__':
    main()
