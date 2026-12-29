"""DBDC 3-cell demo (v0.4) -- Fritzing-style breadboard wiring view with A4988 drivers (hand-built SVG).
SPDX-License-Identifier: CERN-OHL-S-2.0
GPIO map matches hardware/electronics/dbdc_esp32s3_schematic.py (v0.4 draft B).
"""
P = 18                      # 0.1" pitch in px
BX, BY = 150, 420           # breadboard origin
NCOL = 57
ROWS = {'3V3': 0, 'GNDt': 1, 'a': 3, 'b': 4, 'c': 5, 'd': 6, 'e': 7,
        'f': 10, 'g': 11, 'h': 12, 'i': 13, 'j': 14, 'GNDb': 16, '5V': 17}
RAILS = ('3V3', 'GNDt', 'GNDb', '5V')

C = dict(red='#d0202a', black='#3a3a3a', blue='#2f7fd6', yellow='#f2c600', green='#2fa860',
         orange='#ee6a10', purple='#9a4fb0', white='#f4f4f4', brown='#8a4b16', gray='#8c8c8c',
         teal='#14a3a3', pink='#e2559b')

out = []
def add(s): out.append(s)
def cx(c): return BX + 22 + (c - 1) * P
def ry(r): return BY + 18 + ROWS[r] * P
def H(c, r): return (cx(c), ry(r))
def rail_ok(c): return c % 6 != 0
def rail_col(c): return c if rail_ok(c) else c + 1
def R(c, r): return H(rail_col(c), r)

def darker(hexc, f=0.62):
    h = hexc.lstrip('#'); rgb = [int(h[i:i+2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(int(v * f) for v in rgb)

def text(x, y, s, size=10, fill='#222', anchor='middle', weight='normal', rot=None, family='Helvetica, Arial, sans-serif'):
    tr = f' transform="rotate({rot} {x} {y})"' if rot is not None else ''
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
        f'font-weight="{weight}" font-family="{family}"{tr}>{s}</text>')

wires = []   # drawn after parts
def wire(p0, p1, color, path=None, bow=None, w=5):
    """Jumper wire. Default: smooth S-curve; path: explicit list of points (rounded polyline)."""
    if path:
        pts = [p0] + path + [p1]
        d = f'M{pts[0][0]:.1f},{pts[0][1]:.1f}'
        for k in range(1, len(pts) - 1):
            (xa, ya), (xb, yb), (xc, yc) = pts[k-1], pts[k], pts[k+1]
            r = 14
            def toward(x1, y1, x2, y2, dist):
                import math
                L = math.hypot(x2 - x1, y2 - y1) or 1
                return x1 + (x2 - x1) * min(dist, L/2) / L, y1 + (y2 - y1) * min(dist, L/2) / L
            s = toward(xb, yb, xa, ya, r); e = toward(xb, yb, xc, yc, r)
            d += f' L{s[0]:.1f},{s[1]:.1f} Q{xb:.1f},{yb:.1f} {e[0]:.1f},{e[1]:.1f}'
        d += f' L{pts[-1][0]:.1f},{pts[-1][1]:.1f}'
    else:
        (x0, y0), (x1, y1) = p0, p1
        k = bow if bow is not None else max(24, abs(y1 - y0) * 0.45)
        sgn = 1 if y1 >= y0 else -1
        d = f'M{x0:.1f},{y0:.1f} C{x0:.1f},{y0 + sgn*k:.1f} {x1:.1f},{y1 - sgn*k:.1f} {x1:.1f},{y1:.1f}'
    wires.append((d, color, p0, p1, w))

def draw_wires():
    for d, color, p0, p1, w in wires:
        add(f'<path d="{d}" fill="none" stroke="{darker(color)}" stroke-width="{w+2}" stroke-linecap="round" stroke-linejoin="round"/>')
        add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
        for (x, y) in (p0, p1):
            add(f'<rect x="{x-3.5:.1f}" y="{y-3.5:.1f}" width="7" height="7" rx="1" fill="#b8b8b8" stroke="#666" stroke-width="0.8"/>')

# ---------------------------------------------------------------- breadboard
def breadboard():
    W = 22 * 2 + (NCOL - 1) * P
    Hh = 18 * 2 + 17 * P
    add(f'<rect x="{BX}" y="{BY}" width="{W}" height="{Hh}" rx="6" fill="#ecebe4" stroke="#bdbbb0"/>')
    # centre channel
    add(f'<rect x="{BX+6}" y="{ry("e")+P*0.9:.1f}" width="{W-12}" height="{P*1.2:.1f}" fill="#d9d7cd"/>')
    # rail stripes
    for r, col in (('3V3', C['red']), ('GNDt', C['blue']), ('GNDb', C['blue']), ('5V', C['red'])):
        off = -11 if r in ('3V3', '5V') and r == '3V3' else None
    add(f'<line x1="{BX+14}" y1="{ry("3V3")-11}" x2="{BX+W-14}" y2="{ry("3V3")-11}" stroke="{C["red"]}" stroke-width="2"/>')
    add(f'<line x1="{BX+14}" y1="{ry("GNDt")+11}" x2="{BX+W-14}" y2="{ry("GNDt")+11}" stroke="{C["blue"]}" stroke-width="2"/>')
    add(f'<line x1="{BX+14}" y1="{ry("GNDb")-11}" x2="{BX+W-14}" y2="{ry("GNDb")-11}" stroke="{C["blue"]}" stroke-width="2"/>')
    add(f'<line x1="{BX+14}" y1="{ry("5V")+11}" x2="{BX+W-14}" y2="{ry("5V")+11}" stroke="{C["red"]}" stroke-width="2"/>')
    # rail labels
    for r, lab, colr in (('3V3', '+3V3', C['red']), ('GNDt', 'GND', C['blue']), ('GNDb', 'GND', C['blue']), ('5V', '+9V  (VMOT)', C['red'])):
        text(BX - 14, ry(r) + 4, lab, 10, colr, 'end', 'bold')
        text(BX + W + 8, ry(r) + 4, lab, 10, colr, 'start', 'bold')
    # holes
    for c in range(1, NCOL + 1):
        for r in ROWS:
            if r in RAILS and not rail_ok(c):
                continue
            x, y = H(c, r)
            add(f'<rect x="{x-2.6:.1f}" y="{y-2.6:.1f}" width="5.2" height="5.2" fill="#55534c"/>')
        if c == 1 or c % 5 == 0:
            text(cx(c), ry('a') - 9, str(c), 8, '#888')
            text(cx(c), ry('j') + 15, str(c), 8, '#888')
    for r in 'abcdefghij':
        text(BX + 9, ry(r) + 3, r, 8, '#888')
        text(BX + W - 9, ry(r) + 3, r, 8, '#888')

# ---------------------------------------------------------------- ESP32-S3-DevKitC-1
J1 = ['3V3', '3V3', 'RST', '4', '5', '6', '7', '15', '16', '17', '18', '8', '3', '46', '9', '10', '11',
      '12', '13', '14', '5V', 'GND']
J3 = ['GND', 'TX', 'RX', '1', '2', '42', '41', '40', '39', '38', '37', '36', '35', '0', '45', '48', '47',
      '21', '20', '19', 'GND', 'GND']
DJ1 = BY - 78           # J1 header row (faces the breadboard)
DJ3 = DJ1 - 9 * P        # J3 header row
def j1(i): return (cx(i + 1), DJ1)
def j3(i): return (cx(i + 1), DJ3)
USED = {'3V3', 'GND', '4', '5', '6', '7', '15', '16', '8', '10', '11', '12', '13', '14', '21', '38', '39'}

def devkit():
    x0, x1 = cx(1) - 92, cx(22) + 44
    y0, y1 = DJ3 - 22, DJ1 + 22
    add(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="5" fill="#1d1d1f" stroke="#000"/>')
    # WROOM module (shield + antenna) at the pin-1 end
    mx0, mx1 = x0 + 6, cx(9)
    add(f'<rect x="{mx0}" y="{y0+20}" width="{mx1-mx0}" height="{y1-y0-40}" rx="2" fill="#2a2a2c" stroke="#444"/>')
    add(f'<rect x="{mx0+46}" y="{y0+26}" width="{mx1-mx0-52}" height="{y1-y0-52}" rx="2" fill="#c9cdd2" stroke="#8a8f96"/>')
    zz = ' '.join(f'{mx0+8+(k%2)*22},{y0+30+k*12}' for k in range(10))
    add(f'<polyline points="{zz}" fill="none" stroke="#c49a3a" stroke-width="2.5"/>')
    text((mx0 + 46 + mx1 - 6) / 2, (y0 + y1) / 2 - 4, 'ESP32-S3-WROOM-1', 10, '#333', weight='bold')
    text((mx0 + 46 + mx1 - 6) / 2, (y0 + y1) / 2 + 10, 'N8R2 / N8', 9, '#444')
    # USB-C ports at the far end
    for k, lab in enumerate(('USB', 'UART')):
        yy = y0 + 40 + k * 70
        add(f'<rect x="{x1-24}" y="{yy}" width="30" height="34" rx="6" fill="#b9bdc2" stroke="#777"/>')
        text(x1 - 32, yy + 21, lab, 8, '#ddd', 'end')
    text(cx(14), (y0 + y1) / 2 - 2, 'ESP32-S3-DevKitC-1', 15, '#fff', weight='bold')
    text(cx(14), (y0 + y1) / 2 + 16, 'plug the USB port (native) into the computer', 9, '#aaa')
    # buttons
    for k, lab in enumerate(('RST', 'BOOT')):
        bx = cx(17) + k * 36
        add(f'<rect x="{bx}" y="{y1-58}" width="18" height="14" rx="2" fill="#ddd"/><circle cx="{bx+9}" cy="{y1-51}" r="4" fill="#555"/>')
        text(bx + 9, y1 - 62, lab, 7, '#bbb')
    # header pins + labels
    for i, n in enumerate(J1):
        x, y = j1(i)
        col = '#f5c542' if n in USED else '#a08a50'
        add(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="#111" stroke="#666"/><rect x="{x-2.5}" y="{y-2.5}" width="5" height="5" fill="{col}"/>')
        text(x, y - 10, n, 8.5, '#fff' if n in USED else '#888', rot=-90 if len(n) > 2 else None, anchor='start' if len(n) > 2 else 'middle')
    for i, n in enumerate(J3):
        x, y = j3(i)
        col = '#f5c542' if n in USED else '#a08a50'
        add(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="#111" stroke="#666"/><rect x="{x-2.5}" y="{y-2.5}" width="5" height="5" fill="{col}"/>')
        text(x, y + 18, n, 8.5, '#fff' if n in USED else '#888')
    text(x0 + 4, DJ1 + 4, 'J1', 8, '#999', 'start'); text(x0 + 4, DJ3 + 4, 'J3', 8, '#999', 'start')

# ---------------------------------------------------------------- DRV8833 breakout
LOGIC = ['AIN1', 'AIN2', 'BIN1', 'BIN2', 'SLP', 'FLT']
POWER = ['VM', 'GND', 'AO1', 'AO2', 'BO1', 'BO2']
def drv(c0, name):
    x0, x1 = cx(c0) - 12, cx(c0 + 5) + 12
    y0, y1 = ry('e') - 26, ry('f') + 33
    add(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="3" fill="#7b2d8e" stroke="#4e1a5c"/>')
    add(f'<rect x="{cx(c0+2)-8}" y="{(y0+y1)/2-9}" width="34" height="18" rx="1" fill="#222"/>')
    text((x0 + x1) / 2, (y0 + y1) / 2 + 3, 'DRV8833', 7, '#ccc')
    text((x0 + x1) / 2, y1 - 6, name, 9, '#fff', weight='bold')
    for k in range(6):
        for r, labs, dy in (('e', LOGIC, 14), ('f', POWER, -9)):
            x, y = H(c0 + k, r)
            add(f'<circle cx="{x}" cy="{y}" r="4.2" fill="#d8b44a" stroke="#8b6b1c"/>')
            text(x, y + dy, labs[k], 6.5, '#fff', rot=-90 if r == 'e' else -90, anchor='end' if r == 'e' else 'start') if False else \
                text(x, y + dy, labs[k], 6.3, '#fff')


# ---------------------------------------------------------------- A4988 module (Pololu / StepStick pinout)
A_LOGIC = ['EN', 'MS1', 'MS2', 'MS3', 'RST', 'SLP', 'STEP', 'DIR']
A_POWER = ['VMOT', 'GND', '2B', '2A', '1A', '1B', 'VDD', 'GND']
def a4988(c0, name, sub, heatsink=False):
    x0, x1 = cx(c0) - 12, cx(c0 + 7) + 12
    y0, y1 = ry('d') - 13, ry('g') + 13
    add(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="3" fill="#c8212b" stroke="#7d1018"/>')
    ym = (y0 + y1) / 2
    # chip, sense resistors, trimpot (Vref)
    add(f'<rect x="{cx(c0+2)-4}" y="{ym-15}" width="34" height="30" rx="2" fill="#1b1b1b"/>')
    text(cx(c0 + 2) + 13, ym + 3, 'A4988', 6.5, '#aaa')
    for k in range(2):
        add(f'<rect x="{cx(c0+4)+6+k*16}" y="{ym-22}" width="11" height="6" fill="#222" stroke="#ddd" stroke-width="0.6"/>')
    text(cx(c0 + 5) + 4, ym - 25, 'R100', 5.5, '#fff')
    add(f'<rect x="{cx(c0+6)-4}" y="{ym-13}" width="26" height="26" rx="2" fill="#e8e8e8" stroke="#999"/>')
    add(f'<circle cx="{cx(c0+6)+9}" cy="{ym}" r="8" fill="#cfcfcf" stroke="#777"/>')
    add(f'<line x1="{cx(c0+6)+3}" y1="{ym}" x2="{cx(c0+6)+15}" y2="{ym}" stroke="#555" stroke-width="2"/>')
    text(cx(c0 + 6) + 9, ym + 22, 'Vref', 6.5, '#fff')
    if heatsink:
        hx0 = cx(c0 + 1) - 4
        add(f'<rect x="{hx0}" y="{ym-19}" width="44" height="38" rx="2" fill="#c9ccd0" stroke="#8a8f96"/>')
        for k in range(5):
            add(f'<rect x="{hx0+3+k*8.5}" y="{ym-19}" width="4" height="38" fill="#e4e6e9" stroke="#9aa0a6" stroke-width="0.5"/>')
    for k in range(8):
        for r, labs, dy in (('d', A_LOGIC, 14), ('g', A_POWER, -8)):
            x, y = H(c0 + k, r)
            add(f'<circle cx="{x}" cy="{y}" r="4.4" fill="#b9b9b9" stroke="#666"/>')
            text(x, y + dy, labs[k], 6, '#fff')
    text((x0 + x1) / 2, y0 - 6 if False else y1 + 0, '', 1)
    labx = (x0 + x1) / 2
    add(f'<rect x="{labx-62}" y="{ry("j")+22}" width="124" height="0" />')
    return x0, x1, y0, y1

def ecap_below(c, label):
    (x0, y0), (x1, y1) = R(c, 'GNDb'), R(c + 1, '5V')
    xm = (x0 + x1) / 2
    top = ry('5V') + 30
    add(f'<path d="M{x0},{y0} L{x0},{top+2}" stroke="#9a9a9a" stroke-width="2"/>')
    add(f'<path d="M{x1},{y1} L{x1},{top+2}" stroke="#9a9a9a" stroke-width="2"/>')
    add(f'<rect x="{xm-15}" y="{top}" width="30" height="40" rx="5" fill="#1f4fa0" stroke="#123366"/>')
    add(f'<rect x="{xm-15}" y="{top}" width="8" height="40" fill="#cfd7e6"/>')
    text(xm - 11, top + 24, '–', 10, '#123366', weight='bold')
    for i, l in enumerate(label.split('\n')):
        text(xm, top + 52 + i * 11, l, 8.5, '#123366', weight='bold')
    for (x, y) in ((x0, y0), (x1, y1)):
        add(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#9a9a9a"/>')

# ---------------------------------------------------------------- resistor, button, cap
def resistor(p0, p1, label='10k'):
    (x0, y0), (x1, y1) = p0, p1
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    add(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="#9a9a9a" stroke-width="2"/>')
    add(f'<rect x="{xm-11}" y="{ym-5}" width="22" height="10" rx="4" fill="#e3c99a" stroke="#a08355"/>')
    for k, colr in enumerate(('#8a4b16', '#111', '#e46b0e')):   # brown black orange = 10k
        add(f'<rect x="{xm-7+k*4.5}" y="{ym-5}" width="2.4" height="10" fill="{colr}"/>')
    add(f'<rect x="{xm+6}" y="{ym-5}" width="2.4" height="10" fill="#c9a227"/>')
    for (x, y) in (p0, p1):
        add(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#9a9a9a"/>')

def button(c, label):
    xa, xb = cx(c), cx(c + 2)
    ya, yb = ry('e'), ry('f')
    add(f'<rect x="{xa-6}" y="{ya-6}" width="{xb-xa+12}" height="{yb-ya+12}" rx="3" fill="#2b2b2b" stroke="#111"/>')
    add(f'<circle cx="{(xa+xb)/2}" cy="{(ya+yb)/2}" r="13" fill="#5a5a5a" stroke="#222"/>')
    for x in (xa, xb):
        for y in (ya, yb):
            add(f'<circle cx="{x}" cy="{y}" r="3" fill="#b8b8b8"/>')
    text((xa + xb) / 2, ya - 12, label, 9.5, '#222', weight='bold')

def ecap(p0, p1, label):
    (x0, y0), (x1, y1) = p0, p1
    xm = (x0 + x1) / 2
    top = y0 - 52
    add(f'<path d="M{x0},{y0} L{x0},{top+40}" stroke="#9a9a9a" stroke-width="2"/>')
    add(f'<path d="M{x1},{y1} L{x1},{top+40}" stroke="#9a9a9a" stroke-width="2"/>')
    add(f'<rect x="{xm-15}" y="{top}" width="30" height="42" rx="5" fill="#1f4fa0" stroke="#123366"/>')
    add(f'<rect x="{xm+5}" y="{top}" width="7" height="42" fill="#cfd7e6"/>')
    text(xm + 8.5, top + 24, '–', 10, '#123366', weight='bold')
    text(xm + 20, top + 18, label, 9, '#123366', 'start', 'bold')
    for (x, y) in (p0, p1):
        add(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#9a9a9a"/>')

# ---------------------------------------------------------------- off-board parts
def n20(x, y, label, sub):
    # gearbox (gold) on top, can (silver), solder tabs at the bottom
    add(f'<rect x="{x-3}" y="{y-28}" width="6" height="14" fill="#c0c0c0" stroke="#888"/>')     # D-shaft + worm
    add(f'<rect x="{x-18}" y="{y-16}" width="36" height="26" rx="2" fill="#d8b04a" stroke="#8b6b1c"/>')
    for k in range(4):
        add(f'<line x1="{x-18}" y1="{y-10+k*6}" x2="{x+18}" y2="{y-10+k*6}" stroke="#a5822c" stroke-width="0.8"/>')
    add(f'<rect x="{x-21}" y="{y+10}" width="42" height="52" rx="8" fill="#b9bcc0" stroke="#74777b"/>')
    add(f'<rect x="{x-21}" y="{y+10}" width="42" height="52" rx="8" fill="url(#can)"/>')
    add(f'<rect x="{x-13}" y="{y+62}" width="5" height="8" fill="#d8b04a"/><rect x="{x+8}" y="{y+62}" width="5" height="8" fill="#d8b04a"/>')
    add(f'<rect x="{x-6}" y="{y+58}" width="12" height="7" fill="#e9e3d0" stroke="#999" stroke-width="0.6"/>')
    text(x, y + 88, label, 11, '#222', weight='bold')
    text(x, y + 101, sub, 8.5, '#555')
    return (x - 10.5, y + 70), (x + 10.5, y + 70)

def hall(x, y, label, sub):
    add(f'<path d="M{x-11},{y} L{x+11},{y} L{x+11},{y-14} Q{x},{y-24} {x-11},{y-14} Z" fill="#202020" stroke="#000"/>')
    text(x, y - 6, '23A', 6, '#999')
    pins = []
    for k in range(3):
        px = x - 8 + k * 8
        add(f'<line x1="{px}" y1="{y}" x2="{px}" y2="{y+14}" stroke="#aaa" stroke-width="2"/>')
        pins.append((px, y + 14))
    text(x, y - 30, label, 10, '#222', weight='bold')
    text(x, y - 41, sub, 8, '#555')
    return pins

# =================================================================== layout
breadboard()
devkit()

# A4988 stepper-driver modules, used as dual DC H-bridges
a4988(4, 'DRIVER 1 · A4988', 'coil 1 → M1 · coil 2 → M2', heatsink=True)
a4988(14, 'DRIVER 2 · A4988', 'coil 1 → M3 · coil 2 spare')

# ESP32 -> driver logic (row d pins: EN MS1 MS2 MS3 RST SLP STEP DIR)
for pin, col, colr in (('4', 10, C['orange']), ('5', 11, C['yellow']), ('6', 4, C['white']),
                       ('7', 20, C['orange']), ('15', 21, C['yellow']), ('16', 14, C['white'])):
    wire(j1(J1.index(pin)), H(col, 'a'), colr)
wire(j1(J1.index('8')), H(8, 'a'), C['purple'])                       # RST+SLP, driver 1
wire(H(8, 'b'), H(18, 'b'), C['purple'], path=[(cx(8), ry('b') - 9), (cx(18), ry('b') - 9)])
for c0 in (4, 14):
    wire(H(c0 + 4, 'c'), H(c0 + 5, 'c'), C['gray'], path=[(cx(c0 + 4), ry('c') - 7), (cx(c0 + 5), ry('c') - 7)], w=3.5)  # RST-SLP link
    wire(H(c0 + 1, 'b'), R(c0 + 1, '3V3'), C['red'], bow=12, w=4)    # MS1 high = half step
    resistor(R(c0, '3V3'), H(c0, 'b'))                                # 10k EN pull-up: outputs off at boot

# power
wire(j1(0), R(1, '3V3'), C['red'])
wire(j1(21), R(22, 'GNDt'), C['black'])
for c0 in (4, 14):
    wire(H(c0, 'j'), R(c0, '5V'), C['red'], bow=10)                   # VMOT
    wire(H(c0 + 1, 'j'), R(c0 + 1, 'GNDb'), C['black'], bow=8)        # motor GND
    wire(H(c0 + 7, 'j'), R(c0 + 7, 'GNDb'), C['black'], bow=8)        # logic GND
    xg = cx(c0 + 8.5)
    wire(H(c0 + 6, 'h'), R(c0 + 9, '3V3'), C['red'],                  # VDD 3.3 V
         path=[(xg, ry('h')), (xg, ry('3V3'))], w=4)
# tie the two GND rails together around the left end
wire(R(2, 'GNDt'), R(2, 'GNDb'), C['black'],
     path=[(cx(2), ry('GNDt') - 0.1), (BX - 3, ry('GNDt')), (BX - 3, ry('GNDb')), (cx(1) - 4, ry('GNDb'))])
ecap_below(1, '100 µF\n≥ 25 V')
ecap_below(22, '100 µF\n≥ 25 V')

# external 9 V supply (right end of the bottom rails)
sx, sy = cx(28), ry('5V') + 48
add(f'<rect x="{sx-30}" y="{sy}" width="160" height="62" rx="6" fill="#2d2d2d" stroke="#000"/>')
text(sx + 50, sy + 22, '9 V / 2 A supply', 11, '#fff', weight='bold')
text(sx + 50, sy + 38, 'A4988 needs VMOT ≥ 8 V', 8.5, '#bbb')
text(sx + 50, sy + 50, 'wall adapter + DC jack', 8.5, '#bbb')
wire((sx - 8, sy), R(27, '5V'), C['red'], bow=20)
wire((sx + 8, sy), R(29, 'GNDb'), C['black'], bow=24)

# motors (row g pins: VMOT GND 2B 2A 1A 1B VDD GND)
m2 = n20(cx(5) - 6, ry('5V') + 130, 'M2  cell 2', 'coil 2: 2A / 2B')
m1 = n20(cx(9) + 22, ry('5V') + 130, 'M1  cell 1', 'coil 1: 1A / 1B')
m3 = n20(cx(18.5) + 24, ry('5V') + 130, 'M3  cell 3', 'coil 1: 1A / 1B')
for (mp, ca, cb) in ((m1, 8, 9), (m2, 7, 6), (m3, 18, 19)):
    wire(H(ca, 'i'), mp[0], C['red'], w=3.5)
    wire(H(cb, 'i'), mp[1], C['black'], w=3.5)
text(cx(26), ry('5V') + 258, 'Solder a 100 nF ceramic across each N20’s tabs. 12 V N20s suit a 9 V supply; with 6 V N20s keep EN PWM ≤ 65 %.', 9, '#555', 'start')

# hall switches
halls = [('IDX1', 'cell 1 index', '10'), ('IDX2', 'cell 2 index', '11'), ('IDX3', 'cell 3 index', '12'),
         ('HOME1', 'cell 1 home', '13'), ('HOME2', 'cell 2 home', '14'), ('HOME3', 'cell 3 home', '21')]
sig_colors = [C['green'], C['teal'], C['green'], C['teal'], C['green'], C['teal']]
for k, (lab, sub, gpio) in enumerate(halls):
    c0 = 24 + 4 * k
    # pull-up 10k from VCC column to OUT column (row d)
    resistor(H(c0, 'd'), H(c0 + 2, 'd'))
    # VCC / GND columns to rails
    wire(H(c0, 'b'), R(c0, '3V3'), C['red'], bow=12, w=4)
    wire(H(c0 + 1, 'b'), R(c0 + 1, 'GNDt'), C['black'], bow=10, w=4)
    # signal to ESP32
    if gpio == '21':
        p0 = j3(J3.index('21'))
        wire(p0, H(c0 + 2, 'c'), sig_colors[k],
             path=[(p0[0], DJ3 - 40), (cx(47.5), DJ3 - 40), (cx(47.5), ry('3V3') - 26), (cx(c0 + 2), ry('3V3') - 26)])
    else:
        wire(j1(J1.index(gpio)), H(c0 + 2, 'c'), sig_colors[k])

# hall sensors on leads (placed above the board, right of the DevKit)
for k, (lab, sub, gpio) in enumerate(halls):
    c0 = 24 + 4 * k
    hx = cx(29) + k * 62
    pins = hall(hx, DJ3 + 40, lab, f'IO{gpio}')
    for pc, (px, py), colr in zip((c0, c0 + 1, c0 + 2), pins, (C['red'], C['black'], C['yellow'])):
        wire((px, py), H(pc, 'a'), colr, w=3)

# buttons (IO38 / IO39 from J3, other side to GND)
for k, (c, lab, gpio) in enumerate(((50, 'PAN L', '38'), (54, 'PAN R', '39'))):
    button(c, lab)
    p0 = j3(J3.index(gpio))
    yy = DJ3 - 52 - 12 * k
    xr = cx(c) + 0
    wire(p0, H(c, 'a'), C['blue'], path=[(p0[0], yy), (cx(49) + k * 14 + 12 * (1 - k), yy), (cx(49) + k * 14 + 12 * (1 - k), ry('3V3') - 40 + 6 * k), (cx(c), ry('3V3') - 40 + 6 * k)])
    wire(H(c + 2, 'j'), R(c + 2, 'GNDb'), C['black'], bow=10, w=4)

# annotations
def note(x, y, lines, size=10, colr='#333', anchor='start'):
    for i, l in enumerate(lines):
        text(x, y + i * (size + 4), l, size, colr, anchor)

note(cx(26), ry('5V') + 145, [
    '<tspan font-weight="bold">Power</tspan>',
    'Top rail: +3V3 from the DevKit (logic, halls).',
    'Bottom rail: +9V motor supply (VMOT).',
    'A4988 VDD takes 3.3 V, so its logic matches the ESP32.',
    'GND rails tied together and to the DevKit GND.',
    'Never join the 3V3 and 9V rails.'], 10)
note(cx(41), ry('5V') + 145, [
    '<tspan font-weight="bold">Firmware notes</tspan>',
    'IO10–12: PCNT counters (one pulse per position).',
    'IO13, 14, 21: home interrupts (active low).',
    'STEP/DIR set each motor direction (half-step table);',
    'EN low = run, high = coast; PWM EN for speed.',
    'IO8 low resets both translators to Home.',
    '10k pull-ups hold EN high (motors off) at boot.',
    'IO38/39: INPUT_PULLUP, pressed = low.'], 10)

# title
text(BX - 40, 40, 'DBDC / TunnyBraille 3-cell demo v0.4: breadboard wiring (A4988 drivers)', 22, '#111', 'start', 'bold')
text(BX - 40, 62, 'ESP32-S3-DevKitC-1 · 2 × A4988 stepper-driver module (used as dual DC H-bridges) · 3 × N20 gearmotor · 6 × DRV5023 hall switch',
     11, '#555', 'start')

draw_wires()

W = BX + 22 * 2 + (NCOL - 1) * P + 110
Hh = ry('5V') + 280
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W}" height="{Hh}">'
       '<defs><linearGradient id="can" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.35"/>'
       '<stop offset="0.5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.15"/></linearGradient></defs>'
       f'<rect width="{W}" height="{Hh}" fill="#ffffff"/>' + '\n'.join(out) + '</svg>')
open('dbdc_breadboard.svg', 'w').write(svg)
print(W, Hh)
