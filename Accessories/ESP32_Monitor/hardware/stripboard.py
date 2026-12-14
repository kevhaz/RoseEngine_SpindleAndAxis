#!/usr/bin/env python3
"""Stripboard (Veroboard) daughter board for the ELFOS cut monitor.

Holes are (x, y) on a 0.1" grid: x = column 1..COLS (left to right), y = strip 1..STRIPS (top to bottom).
Copper strips run left-right. A cut at (x, y) breaks strip y at hole x.

The script
  1. defines the layout (parts, wire links, cuts),
  2. works out which holes are electrically joined (strips minus cuts, plus links and part pins),
  3. checks every net against the intended circuit (and that nothing else is joined),
  4. draws stripboard.svg / stripboard.png (component side, strips shown faintly through the board).
Run: python3 stripboard.py
"""
import sys

COLS, STRIPS = 30, 31

# ---- headers -----------------------------------------------------------------------------------------------
# J21 on the controller is Tx, Rx, GND, V (V = the square pad, nearest the 5V/3.3V jumper).
NEXTION_ORDER = ['TX', 'RX', 'GND', 'V']
H1 = {'name': 'H1', 'label': 'From J21', 'col': 3, 'top': 2}      # short lead from the controller's J21
H2 = {'name': 'H2', 'label': 'To Nextion', 'col': 7, 'top': 2}    # the Nextion's own cable plugs on here
H3 = {'name': 'H3', 'label': 'From J20', 'col': 3, 'top': 8}     # Serial 1: the file link to the Teensy

# Heltec Wireless Stick Lite V1 in two socket strips, long side across the strips. Only the right-hand row is
# used. Per Heltec's V1 pin table that row reads 5V, 3.3V, GND, 16, 4, 0, 2, 15, 27, 32, 33, 13, 12, RST, ...
HELTEC_RIGHT_COL, HELTEC_LEFT_COL, HELTEC_TOP, HELTEC_PINS = 24, 16, 14, 17
HELTEC_RIGHT = ['5V', '3V3', 'GND', '16', '4', '0', '2', '15', '27', '32', '33', '13', '12', 'RST', 'r15', 'r16', 'r17']

# ---- parts with two leads ------------------------------------------------------------------------------------
PARTS = [
    # name, kind, hole a, hole b, label
    ('JP1', 'jumper', (22, 5), (22, 6), 'JP1 power link'),
    ('D1', 'diode', (26, 6), (26, 14), 'D1 1N5819'),         # anode a, cathode (band) b
    ('C1', 'cap', (28, 14), (28, 16), 'C1 470µF 10V'),       # + a, - b
    ('R1', 'resistor', (27, 25), (27, 28), 'R1 1k'),
    ('R2', 'resistor', (5, 9), (5, 13), 'R2 1k'),      # J20 Rx (Teensy RX1) <- ESP32 GPIO32
    ('R3', 'resistor', (1, 8), (1, 12), 'R3 1k'),      # J20 Tx (Teensy TX1) -> ESP32 GPIO33
]
LINKS = [  # insulated wire links: (a, b, label)
    ((29, 2), (29, 28), 'W1 Tx'),
    ((30, 4), (30, 16), 'W2 GND'),
    ((21, 13), (21, 23), 'W3 J20'),   # strip M (R2) -> GPIO32, under the Heltec
    ((22, 12), (22, 24), 'W4 J20'),   # strip L (R3) -> GPIO33, under the Heltec
    ((2, 10), (2, 4), 'W5 GND'),      # J20's GND -> the board's GND strip
]
CUTS = []
CUTS += [(20, y) for y in range(HELTEC_TOP, HELTEC_TOP + HELTEC_PINS)]   # separate the two Heltec rows
CUTS += [(6, y) for y in range(8, 12)]                                   # J20 strips end just past H3
CUTS += [(25, 28)]                                                        # free strip 28 for the Tx tap
MOUNT = (12, 9)   # suggested M3 hole (clear the copper round it)

# ---- intended circuit ---------------------------------------------------------------------------------------
def heltec_hole(label):
    return (HELTEC_RIGHT_COL, HELTEC_TOP + HELTEC_RIGHT.index(label))

EXPECT = {
    'TX':      [('H1', 'TX'), ('H2', 'TX'), ('W1', 0), ('W1', 1), ('R1', 1)],   # W1 carries Tx down to R1
    'RX':      [('H1', 'RX'), ('H2', 'RX')],
    'GND':     [('H1', 'GND'), ('H2', 'GND'), ('W2', 0), ('W2', 1), ('HEL', 'GND'), ('C1', 1), ('H3', 'GND1'), ('W5', 0), ('W5', 1)],
    'V':       [('H1', 'V'), ('H2', 'V'), ('JP1', 0)],
    '5V_SW':   [('JP1', 1), ('D1', 0)],
    '5V_ESP':  [('D1', 1), ('C1', 0), ('HEL', '5V')],
    'GPIO13':  [('R1', 0), ('HEL', '13')],
    'J20_RX':  [('H3', 'RX1'), ('R2', 0)],
    'GPIO32':  [('R2', 1), ('W3', 0), ('W3', 1), ('HEL', '32')],
    'J20_TX':  [('H3', 'TX1'), ('R3', 0)],
    'GPIO33':  [('R3', 1), ('W4', 0), ('W4', 1), ('HEL', '33')],
}


def pin_holes():
    """every connection point: (ref, pin) -> hole"""
    P = {}
    for h in (H1, H2):
        for i, n in enumerate(NEXTION_ORDER):
            P[(h['name'], n)] = (h['col'], h['top'] + i)
    for i, n in enumerate(['TX1', 'RX1', 'GND1', 'V1']):
        P[('H3', n)] = (H3['col'], H3['top'] + i)
    for i, n in enumerate(HELTEC_RIGHT):
        P[('HEL', n)] = (HELTEC_RIGHT_COL, HELTEC_TOP + i)
        P[('HELL', i)] = (HELTEC_LEFT_COL, HELTEC_TOP + i)
    for name, kind, a, b, _ in PARTS:
        P[(name, 0)], P[(name, 1)] = a, b
    for i, (a, b, lab) in enumerate(LINKS):
        nm = lab.split()[0]
        P[(nm, 0)], P[(nm, 1)] = a, b
    return P


def nets():
    """union-find over holes: strips (minus cuts) and links/2-lead parts that are plain conductors"""
    parent = {}
    def f(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    def u(a, b): parent[f(a)] = f(b)
    cut = set(CUTS)
    for y in range(1, STRIPS + 1):
        for x in range(1, COLS):
            if (x, y) in cut or (x + 1, y) in cut:
                continue
            u((x, y), (x + 1, y))
    for a, b, _ in LINKS:
        u(a, b)
    return f


def check():
    P = pin_holes()
    f = nets()
    ok = True
    # holes used must be unique
    used = {}
    for k, h in P.items():
        if h in used:
            print('Two parts in one hole:', k, used[h], h); ok = False
        used[h] = k
        x, y = h
        if not (1 <= x <= COLS and 1 <= y <= STRIPS):
            print('Off board:', k, h); ok = False
        if h in set(CUTS):
            print('Pin in a cut hole:', k, h); ok = False
    roots = {}
    for net, members in EXPECT.items():
        rs = {f(P[m]) for m in members}
        if len(rs) != 1:
            print('NET SPLIT', net, [(m, P[m]) for m in members]); ok = False
        roots[net] = rs.pop()
    if len(set(roots.values())) != len(roots):
        print('NETS SHORTED TOGETHER:', roots); ok = False
    # every other connection point must not touch an intended net
    expected_pins = {m for ms in EXPECT.values() for m in ms}
    for k, h in P.items():
        if k in expected_pins:
            continue
        r = f(h)
        for net, rr in roots.items():
            if r == rr:
                print(f'UNINTENDED: {k} at {h} is joined to {net}'); ok = False
    # the mounting hole must sit in copper we can clear (no net)
    r = f(MOUNT)
    for net, rr in roots.items():
        if r == rr:
            print('Mounting hole on net', net); ok = False
    # the unused Heltec pins (and the left row) must each be on their own
    hel = [P[('HEL', n)] for n in HELTEC_RIGHT] + [P[('HELL', i)] for i in range(HELTEC_PINS)]
    if len({f(h) for h in hel}) != len(hel):
        print('Heltec pins shorted together'); ok = False
    print('Layout check:', 'PASS' if ok else 'FAIL')
    return ok


# ---- drawing --------------------------------------------------------------------------------------------------
S = 26           # px per 0.1"
M = 60           # margin


def X(x): return M + (x - 1) * S
def Y(y): return M + (y - 1) * S


def draw(path_svg):
    P = pin_holes()
    o = []
    W, H = X(COLS) + M + 330, Y(STRIPS) + M + 40
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="DejaVu Sans, Arial, sans-serif">')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    o.append(f'<rect x="{X(1)-S*0.6}" y="{Y(1)-S*0.6}" width="{(COLS-1)*S+S*1.2}" height="{(STRIPS-1)*S+S*1.2}" rx="6" fill="#e9dcc0" stroke="#8a7a5a"/>')
    # strips
    for y in range(1, STRIPS + 1):
        o.append(f'<rect x="{X(1)-S*0.45}" y="{Y(y)-S*0.36}" width="{(COLS-1)*S+S*0.9}" height="{S*0.72}" fill="#e3a56b" opacity=".55"/>')
    # cuts
    for (x, y) in CUTS:
        o.append(f'<rect x="{X(x)-S*0.42}" y="{Y(y)-S*0.4}" width="{S*0.84}" height="{S*0.8}" fill="#e9dcc0"/>')
        o.append(f'<path d="M{X(x)-7} {Y(y)-7}l14 14M{X(x)+7} {Y(y)-7}l-14 14" stroke="#c0182a" stroke-width="2.6"/>')
    # holes
    for y in range(1, STRIPS + 1):
        for x in range(1, COLS + 1):
            o.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="2.6" fill="#5a4630"/>')
    # axis labels
    for x in range(1, COLS + 1):
        if x % 5 == 0 or x == 1:
            o.append(f'<text x="{X(x)}" y="{Y(1)-S*1.1}" font-size="11" text-anchor="middle" fill="#555">{x}</text>')
    for y in range(1, STRIPS + 1):
        o.append(f'<text x="{X(1)-S*1.15}" y="{Y(y)+4}" font-size="11" text-anchor="end" fill="#555">{chr(64+y) if y <= 26 else "A"+chr(64+y-26)}</text>')
    # mounting hole
    mx, my = MOUNT
    o.append(f'<circle cx="{X(mx)}" cy="{Y(my)}" r="{S*0.9}" fill="#e9dcc0" stroke="#888" stroke-dasharray="3 3"/>')
    o.append(f'<circle cx="{X(mx)}" cy="{Y(my)}" r="{S*0.62}" fill="#fff" stroke="#333" stroke-width="1.5"/>')
    o.append(f'<text x="{X(mx)}" y="{Y(my)+S*1.5}" font-size="11" text-anchor="middle">M3 (optional)</text>')
    # headers
    def header(h, names, col='#222'):
        x, top = h['col'], h['top']
        o.append(f'<rect x="{X(x)-S*0.45}" y="{Y(top)-S*0.45}" width="{S*0.9}" height="{S*(len(names)-1)+S*0.9}" fill="#222" rx="2"/>')
        for i, n in enumerate(names):
            o.append(f'<rect x="{X(x)-4}" y="{Y(top+i)-4}" width="8" height="8" fill="#e8c860"/>')
            o.append(f'<rect x="{X(x)+S*0.5}" y="{Y(top+i)-7}" width="{len(n)*7+4}" height="13" fill="#fff" opacity=".9"/>')
            o.append(f'<text x="{X(x)+S*0.6}" y="{Y(top+i)+4}" font-size="10" fill="#222">{n}</text>')
        o.append(f'<text x="{X(x)}" y="{Y(top)-S*0.7}" font-size="11" font-weight="bold" text-anchor="middle">{h["name"]}</text>')
    header(H1, NEXTION_ORDER); header(H2, NEXTION_ORDER); header(H3, ['TX', 'RX', 'GND', 'V'])
    o.append(f'<text x="{X(9)}" y="{Y(3)+4}" font-size="11" text-anchor="start" fill="#333">H1 from J21 · H2 to Nextion</text>')
    o.append(f'<text x="{X(7)}" y="{Y(13)+4}" font-size="11" text-anchor="start" fill="#333">H3 from J20 (file link)</text>')
    # links
    for a, b, lab in LINKS:
        o.append(f'<path d="M{X(a[0])} {Y(a[1])}L{X(b[0])} {Y(b[1])}" stroke="#1d6f2a" stroke-width="5" stroke-linecap="round" opacity=".85"/>')
        o.append(f'<circle cx="{X(a[0])}" cy="{Y(a[1])}" r="5" fill="#1d6f2a"/><circle cx="{X(b[0])}" cy="{Y(b[1])}" r="5" fill="#1d6f2a"/>')
    # Heltec outline and socket rows
    t, n = HELTEC_TOP, HELTEC_PINS
    o.append(f'<rect x="{X(HELTEC_LEFT_COL)-S*0.9}" y="{Y(t)-S*1.6}" width="{(HELTEC_RIGHT_COL-HELTEC_LEFT_COL)*S+S*1.8}" height="{(n-1)*S+S*3.2}" rx="6" fill="#1b3f8a" opacity=".12" stroke="#1b3f8a" stroke-dasharray="6 4"/>')
    o.append(f'<text x="{(X(HELTEC_LEFT_COL)+X(HELTEC_RIGHT_COL))/2}" y="{Y(t)-S*0.8}" font-size="12" font-weight="bold" text-anchor="middle" fill="#1b3f8a">Heltec WSL V1 (USB end up)</text>')
    for col in (HELTEC_LEFT_COL, HELTEC_RIGHT_COL):
        o.append(f'<rect x="{X(col)-S*0.45}" y="{Y(t)-S*0.45}" width="{S*0.9}" height="{S*(n-1)+S*0.9}" fill="#333" rx="2"/>')
        for i in range(n):
            o.append(f'<circle cx="{X(col)}" cy="{Y(t+i)}" r="4" fill="#111" stroke="#e8c860" stroke-width="1.5"/>')
    for i, nm in enumerate(HELTEC_RIGHT[:14]):
        bold = nm in ('5V', 'GND', '13', '32', '33')
        o.append(f'<rect x="{X(HELTEC_RIGHT_COL)-S*0.6-len(nm)*7-3}" y="{Y(t+i)-7}" width="{len(nm)*7+4}" height="13" fill="#fff" opacity=".9"/>')
        o.append(f'<text x="{X(HELTEC_RIGHT_COL)-S*0.65}" y="{Y(t+i)+4}" font-size="10" text-anchor="end" fill="{"#c0182a" if bold else "#1b3f8a"}" font-weight="{"bold" if bold else "normal"}">{nm}</text>')
    o.append(f'<text x="{(X(HELTEC_LEFT_COL)+X(HELTEC_RIGHT_COL))/2}" y="{Y(t+n)+8}" font-size="10" text-anchor="middle" fill="#1b3f8a">left row: not connected</text>')
    # parts
    for name, kind, a, b, lab in PARTS:
        ax, ay, bx, by = X(a[0]), Y(a[1]), X(b[0]), Y(b[1])
        o.append(f'<path d="M{ax} {ay}L{bx} {by}" stroke="#777" stroke-width="2"/>')
        mx_, my_ = (ax + bx) / 2, (ay + by) / 2
        if kind == 'resistor':
            o.append(f'<rect x="{mx_-7}" y="{my_-18}" width="14" height="36" rx="5" fill="#d9c08a" stroke="#555"/>')
            for k, c in enumerate(('#8b4513', '#000', '#c00', '#c9a227')):
                o.append(f'<rect x="{mx_-7}" y="{my_-12+k*7}" width="14" height="3" fill="{c}"/>')
        elif kind == 'diode':
            o.append(f'<rect x="{mx_-8}" y="{my_-24}" width="16" height="48" rx="3" fill="#222"/>')
            o.append(f'<rect x="{mx_-8}" y="{my_+16}" width="16" height="5" fill="#ddd"/>')
        elif kind == 'cap':
            o.append(f'<circle cx="{mx_+8}" cy="{my_}" r="22" fill="#1c3f7a" stroke="#0d2246"/>')
            o.append(f'<text x="{mx_+8}" y="{my_-6}" font-size="12" fill="#fff" text-anchor="middle">+</text>')
            o.append(f'<rect x="{mx_+20}" y="{my_-14}" width="5" height="28" fill="#bbb"/>')
        elif kind == 'jumper':
            o.append(f'<rect x="{ax-6}" y="{ay-6}" width="12" height="{by-ay+12}" fill="#111" rx="2"/>')
            o.append(f'<rect x="{ax-5}" y="{ay-5}" width="10" height="{by-ay+10}" fill="#c0182a" rx="2" opacity=".85"/>')
        for (hx, hy) in ((ax, ay), (bx, by)):
            o.append(f'<circle cx="{hx}" cy="{hy}" r="4" fill="#666"/>')
    # reference tags beside the parts, and a legend to the right of the board
    tags = {'JP1': (22, 5.5, -1), 'D1': (26, 10, 1), 'C1': (28, 13.2, -1), 'R1': (27, 26.5, -1), 'W1': (29, 22, -1), 'W2': (30, 9, -1),
            'R2': (5, 11, 1), 'R3': (1, 10, -1), 'W3': (21, 12.3, -1), 'W4': (22, 11.2, 1), 'W5': (2, 6.5, 1)}
    for ref, (hx, hy, side) in tags.items():
        tx = X(hx) + side * 14
        o.append(f'<rect x="{tx - (30 if side < 0 else 0)}" y="{Y(hy)-9}" width="30" height="16" rx="3" fill="#fff" stroke="#333" stroke-width=".8"/>')
        o.append(f'<text x="{tx - 15 if side < 0 else tx + 15}" y="{Y(hy)+3}" font-size="11" font-weight="bold" text-anchor="middle">{ref}</text>')
    legend = ['JP1  2-pin header + jumper cap: 5 V feed on/off',
              'D1   1N5819: band (cathode) end on strip N',
              'C1   470 µF 10 V: + on strip N, − on strip P',
              'R1   1 kΩ: Tx tap into GPIO13',
              'W1   insulated link: strip B (Tx) → strip AB',
              'W2   insulated link: strip D (GND) → strip P',
              'R2   1 kΩ: J20 Rx ← GPIO32 (strip I → M)',
              'R3   1 kΩ: J20 Tx → GPIO33 (strip H → L)',
              'W3   insulated link: strip M → strip W (GPIO32)',
              'W4   insulated link: strip L → strip X (GPIO33)',
              'W5   insulated link: strip J (J20 GND) → strip D',
              f'✕    track cut ({len(CUTS)} cuts)']
    ly = Y(2)
    for i, line in enumerate(legend):
        o.append(f'<text x="{X(COLS)+30}" y="{ly}" font-size="11.5" fill="{"#c0182a" if line.startswith("✕") else "#222"}" xml:space="preserve">{line}</text>')
        ly += 22
    o.append(f'<text x="{X(1)}" y="{Y(STRIPS)+S*1.4}" font-size="12" fill="#222">Component side, copper strips shown through the board · 0.1" grid · {COLS} × {STRIPS} holes ({COLS*2.54:.0f} × {STRIPS*2.54:.0f} mm)</text>')
    o.append('</svg>')
    open(path_svg, 'w').write('\n'.join(o))


if __name__ == '__main__':
    good = check()
    draw('stripboard.svg')
    try:
        import cairosvg
        cairosvg.svg2png(url='stripboard.svg', write_to='stripboard.png', output_width=1500)
    except Exception as e:
        print('PNG not written:', e)
    sys.exit(0 if good else 1)
