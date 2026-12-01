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


def fig(name):
    for ext in ('.svg', '.html'):
        p = os.path.join(FIG, name + ext)
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                return f.read().strip()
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
