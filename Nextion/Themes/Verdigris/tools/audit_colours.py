#!/usr/bin/env python3
"""Find touchscreen code that uses a colour attribute a themed component no longer has.

When a guide turns a component into a picture (sta = crop image, or a slider with a picture cursor), the Nextion
Editor removes its solid colours: bco/bco2 on buttons and boxes, and bco/bco1/pco on sliders. Any line in the HMI
that reads or sets one of those then stops the compile with "Invalid variable".

This reads every THEME_*_GUIDE.md to see which components become pictures, then scans all the code in Ed's
RE314.HMI (the Nextion2Text dump in re314/, every page and every event, including references from other pages) and
lists each line to change.

    python3 audit_colours.py            # print the list
    python3 audit_colours.py --json     # machine-readable, for the guide generator
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SCREENS = HERE.parent / 'screens'
DUMP = HERE / 're314'

GONE = {   # colour attributes that disappear when the component is a picture
    'Button': ['bco', 'bco2'], 'Dual-state Button': ['bco', 'bco2'],
    'Text': ['bco'], 'Number': ['bco'], 'XFloat': ['bco'], 'Scrolling Text': ['bco'],
    'Slider': ['bco', 'bco1', 'pco'],
}


def expand(token):
    """'r11–r15' -> r11..r15; 'b0–b9' -> b0..b9; otherwise the name itself."""
    m = re.fullmatch(r'([A-Za-z_]+)(\d+)[–-]\1?(\d+)', token)
    if m:
        p, a, b = m.group(1), int(m.group(2)), int(m.group(3))
        return [f'{p}{i}' for i in range(a, b + 1)]
    return [token]


def pictured_components():
    """{pageName: {component: guide}} for every component a guide turns into a picture."""
    out = {}
    for g in sorted(SCREENS.glob('*/THEME_*GUIDE.md')):
        text = g.read_text(encoding='utf-8')
        m = re.search(r'\((page\w+)\)', text) or re.search(r'^# .*?\b(page[A-Z]\w*)', text, re.M)
        if not m:
            continue
        page = m.group(1)
        for line in text.splitlines():
            if not line.startswith('| **'):
                continue
            cols = [c.strip() for c in line.split('|')]
            if len(cols) < 3 or 'image' not in cols[2]:
                continue
            names = re.search(r'\*\*(.+?)\*\*', cols[1]).group(1)
            for tok in re.split(r'[,\s]+', names):
                tok = tok.strip()
                if re.fullmatch(r'[A-Za-z_][\w–-]*', tok):
                    for n in expand(tok):
                        out.setdefault(page, {})[n] = g.parent.name
    return out


def load_pages():
    pages = {}
    for f in sorted(DUMP.glob('page*.json')):
        d = json.loads(f.read_text(encoding='utf-8'))
        name = f.stem
        comps = {}
        for key, v in d.items():
            typ, _, cname = key.rpartition(' ')
            comps[cname] = {'type': typ, 'events': v.get('Events', {}) or {}, 'attrs': v.get('Attributes', {}) or {}}
        pages[name] = comps
    return pages


def audit():
    pictured = pictured_components()
    pages = load_pages()
    finds = []
    for page, comps in pages.items():
        for owner, c in comps.items():
            for ev, code in c['events'].items():
                if not isinstance(code, str):
                    continue
                for ln, line in enumerate(code.splitlines(), 1):
                    body = line.split('//')[0]
                    for m in re.finditer(r'(?<![\w.])(?:(page\w+)\.)?(\w+)\.(bco2|bco1|bco|pco)\b(\s*=(?!=))?', body):
                        tpage = m.group(1) or page
                        target, attr, is_write = m.group(2), m.group(3), bool(m.group(4))
                        if target not in pictured.get(tpage, {}):
                            continue
                        tc = pages.get(tpage, {}).get(target)
                        if not tc or attr not in GONE.get(tc['type'], []):
                            continue
                        finds.append({
                            'page': page, 'where': f'{c["type"]} {owner}' if owner != page else 'the page',
                            'event': ev.replace(' Event', ''), 'line': ln, 'code': line.strip(),
                            'target_page': tpage, 'target': target, 'target_type': tc['type'], 'attr': attr,
                            'kind': 'write' if is_write and m.start() == len(body) - len(body.lstrip()) else 'read',
                            'guide': pictured[tpage][target],
                        })
    return finds


if __name__ == '__main__':
    f = audit()
    if '--json' in sys.argv:
        print(json.dumps(f, indent=1))
        sys.exit(0)
    by = {}
    for x in f:
        by.setdefault(x['guide'], []).append(x)
    for guide, xs in sorted(by.items()):
        print(f'== {guide}: {len(xs)} line(s)')
        for x in xs:
            loc = x['page'] + ' ' + x['where'] if x['page'] != x['target_page'] else x['where']
            print(f"   {x['kind']:5} {loc} / {x['event']} line {x['line']}: {x['code']}")
    print(f'\n{len(f)} lines in total')
