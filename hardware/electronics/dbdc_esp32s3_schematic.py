"""DBDC 3-cell controller -- ESP32-S3 + A4988 schematic, v0.4 draft B (schemdraw).
SPDX-License-Identifier: CERN-OHL-S-2.0
"""
import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=11, lw=1.1, font='DejaVu Sans')
FS_NET = 10
FS_SMALL = 9


def tag(d, pt, name, direction='left', stub=0.6, w=None):
    """Short wire from pt, then a net-name flag."""
    w = w or max(1.6, 0.17 * len(name) + 0.5)
    ln = d.add(getattr(elm.Line().at(pt).length(stub), direction)())
    t = getattr(elm.Tag(width=w), direction)()
    d.add(t.at(ln.end).label(name, loc='center', fontsize=FS_NET, rotate=0))
    return ln


def gnd(d, pt, direction='down', stub=0.5):
    ln = d.add(getattr(elm.Line().at(pt).length(stub), direction)())
    d.add(elm.Ground().at(ln.end))


def rail(d, pt, name, stub=0.5):
    ln = d.add(elm.Line().at(pt).length(stub).up())
    d.add(elm.Vdd().at(ln.end).label(name, fontsize=FS_NET))


def cap_gnd(d, pt, value, ref):
    c = d.add(elm.Capacitor().at(pt).down().length(2).label(f'{ref}\n{value}', loc='bottom', fontsize=FS_SMALL))
    d.add(elm.Ground().at(c.end))
    return c


def title(d, xy, text, sub=None):
    d.add(elm.Label().at(xy).label(text, fontsize=14, halign='left'))
    if sub:
        d.add(elm.Label().at((xy[0], xy[1] - 0.9)).label(sub, fontsize=FS_SMALL, halign='left', color='#555'))


def box(d, xy0, xy1):
    (x0, y0), (x1, y1) = xy0, xy1
    d.add(elm.Line().at((x0, y0)).to((x1, y0)).color('#999').linestyle(':'))
    d.add(elm.Line().at((x1, y0)).to((x1, y1)).color('#999').linestyle(':'))
    d.add(elm.Line().at((x1, y1)).to((x0, y1)).color('#999').linestyle(':'))
    d.add(elm.Line().at((x0, y1)).to((x0, y0)).color('#999').linestyle(':'))


with schemdraw.Drawing(show=False) as d:
    d.config(unit=2.5)

    # ================================================================
    # 1. POWER + USB  (x 0..34, y 0..-26)
    # ================================================================
    box(d, (-1, 2), (35, -29.5))
    title(d, (0, 1), '1  Power and USB',
          'USB-C 5 V feeds the logic only; the motors run from J2 (9–12 V)')

    usb = d.add(elm.Ic(theta=0, pins=[
        elm.IcPin(name='GND', pin='A1/B1', side='right'),
        elm.IcPin(name='CC2', pin='B5', side='right'),
        elm.IcPin(name='CC1', pin='A5', side='right'),
        elm.IcPin(name='D-', pin='A7/B7', side='right'),
        elm.IcPin(name='D+', pin='A6/B6', side='right'),
        elm.IcPin(name='VBUS', pin='A4/B4', side='right'),
    ], pinspacing=1.3, edgepadH=0.6, size=(2.6, 8.2), label='J1\nUSB-C\nreceptacle', lblsize=FS_SMALL)
        .anchor('center').at((3, -10)))

    # VBUS -> polyfuse -> +5V
    l = d.add(elm.Line().at(usb.VBUS).right(1))
    f = d.add(elm.Fuse().right().label('F1 PTC\n1.5 A hold', loc='top', fontsize=FS_SMALL))
    l = d.add(elm.Line().right(1.5))
    p5 = d.add(elm.Dot())
    d.add(elm.Line().up(1))
    d.add(elm.Vdd().label('+5V', fontsize=FS_NET))
    d.add(elm.Vdd().at((27, -4)).label('+VM', fontsize=FS_NET))
    c = d.add(elm.Capacitor(polar=True).at((27, -4)).down().length(2).label('C1\n470 µF 25 V\nbulk, near J2', loc='bottom', fontsize=FS_SMALL))
    d.add(elm.Ground().at(c.end))

    # CC pull-downs
    r = d.add(elm.Resistor().at(usb.CC1).right().length(3).label('R1 5.1k', fontsize=FS_SMALL))
    d.add(elm.Ground().at(r.end).right())
    r = d.add(elm.Resistor().at(usb.CC2).right().length(3).label('R2 5.1k', loc='bottom', fontsize=FS_SMALL))
    d.add(elm.Ground().at(r.end).right())
    gnd(d, usb.GND, 'right', 1)

    # ESD on D+/D-
    esd = d.add(elm.Ic(theta=0, pins=[
        elm.IcPin(name='I/O2', pin='3', side='left'),
        elm.IcPin(name='I/O1', pin='1', side='left'),
        elm.IcPin(name='I/O2', pin='4', side='right', anchorname='O2'),
        elm.IcPin(name='I/O1', pin='6', side='right', anchorname='O1'),
        elm.IcPin(name='VBUS', pin='5', side='top'),
        elm.IcPin(name='GND', pin='2', side='bottom'),
    ], pinspacing=1.3, size=(3, 2.6), label='U5\nUSBLC6-2SC6', lblsize=FS_SMALL, lblofst=0)
        .anchor('I/O1').at((16, usb['D+'][1])))
    for a, b in (('D+', 'I/O1'), ('D-', 'I/O2')):
        d.add(elm.Line().at(usb[a]).to(esd[b]))
    tag(d, esd.O1, 'USB_D+  (IO20)', 'right', 0.8)
    tag(d, esd.O2, 'USB_D-  (IO19)', 'right', 0.8)
    rail(d, esd.VBUS, '+5V')
    gnd(d, esd.GND)

    # LDO 3.3 V
    ldo = d.add(elm.Ic(theta=0, pins=[
        elm.IcPin(name='VIN', pin='1', side='left'),
        elm.IcPin(name='EN', pin='3', side='left'),
        elm.IcPin(name='VOUT', pin='5', side='right'),
        elm.IcPin(name='GND', pin='2', side='bottom'),
    ], pinspacing=1.3, size=(5, 2.6), label='U4\nAP2112K-3.3', lblsize=FS_SMALL)
        .anchor('center').at((24, -22)))
    vin = d.add(elm.Line().at(ldo.VIN).left(2.5))
    dv = d.add(elm.Dot())
    d.add(elm.Line().up(1))
    d.add(elm.Vdd().label('+5V', fontsize=FS_NET))
    d.add(elm.Line().at(ldo.EN).left(1.2))
    d.add(elm.Line().toy(ldo.VIN[1]))
    d.add(elm.Dot())
    cap_gnd(d, (dv.center[0] - 0, dv.center[1]), '1 µF', 'C2') if False else None
    c2 = d.add(elm.Line().at(dv.center).left(1.5))
    cap_gnd(d, c2.end, '1 µF', 'C2')
    gnd(d, ldo.GND)
    vo = d.add(elm.Line().at(ldo.VOUT).right(1.5))
    d.add(elm.Dot())
    d.add(elm.Line().up(1))
    d.add(elm.Vdd().label('+3V3', fontsize=FS_NET))
    cap_gnd(d, vo.end, '10 µF', 'C3')
    l = d.add(elm.Line().at(vo.end).right(2.5))
    cap_gnd(d, l.end, '100 nF', 'C4')

    # Motor supply
    d.add(elm.Label().at((0, -19.5)).label('Motor supply  +VM', fontsize=12, halign='left'))
    j2 = d.add(elm.Ic(theta=0, pins=[elm.IcPin(name='–', pin='2', side='right'),
                            elm.IcPin(name='+', pin='1', side='right')],
                      pinspacing=1.2, size=(1.6, 2.4), label='J2\nVM in', lblsize=FS_SMALL)
           .anchor('center').at((2, -22.4)))
    tag(d, j2['+'], '+VM', 'right', 0.8)
    gnd(d, j2['–'], 'right', 0.8)
    d.add(elm.Label().at((-0.5, -25.6)).label('9–12 V, 2 A. The A4988 needs VMOT ≥ 8 V,\nso USB 5 V cannot run the motors.',
                                             fontsize=FS_SMALL, halign='left', color='#555'))

    # ================================================================
    # 2. ESP32-S3  (x 37..71)
    # ================================================================
    box(d, (36, 2), (74, -29.5))
    title(d, (37, 1), '2  Microcontroller', 'ESP32-S3-WROOM-1-N8 (or -N8R2). Module pin numbers shown.')

    L = [('3V3', '2'), ('EN', '3'), ('IO0', '27'), ('IO19', '13'), ('IO20', '14'),
         ('IO43/TX', '37'), ('IO44/RX', '36'), ('IO1', '39'), ('IO38', '31'), ('IO39', '32'),
         ('IO40', '33'), ('IO41', '34'), ('IO42', '35'), ('IO47', '24'), ('GND', '1,40,41')]
    R = [('IO4', '4'), ('IO5', '5'), ('IO6', '6'), ('IO7', '7'), ('IO15', '8'), ('IO16', '9'),
         ('IO8', '12'), ('IO10', '18'),
         ('IO11', '19'), ('IO12', '20'), ('IO13', '21'), ('IO14', '22'), ('IO21', '23')]
    pins = [elm.IcPin(name=n, pin=p, side='left', anchorname=n.split('/')[0]) for n, p in L[::-1]]
    pins += [elm.IcPin(name=n, pin=p, side='right') for n, p in R[::-1]]
    mcu = d.add(elm.Ic(theta=0, pins=pins, pinspacing=1.1, edgepadH=0.5, size=(5.5, 17.0),
                       label='U1\nESP32-S3\nWROOM-1', lblsize=12).anchor('center').at((55, -12.5)))

    # left side: 3V3 pin
    l = d.add(elm.Line().at(mcu['3V3']).left(1.2))
    d.add(elm.Dot())
    d.add(elm.Line().up(0.6)); d.add(elm.Vdd().label('+3V3', fontsize=FS_NET))
    # decoupling, placed at pin 2
    d.add(elm.Label().at((37, -2.4)).label('at U1\npin 2:', fontsize=FS_SMALL, halign='left', color='#555'))
    v = d.add(elm.Vdd().at((40.5, -1.8)).label('+3V3', fontsize=FS_NET))
    lc = d.add(elm.Line().at((40.5, -1.8)).right(3.0))
    for x, val, ref in ((40.5, '10 µF', 'C5'), (43.5, '100 nF', 'C6')):
        c = d.add(elm.Capacitor().at((x, -1.8)).down().length(1.6).label(f'{ref}\n{val}', loc='bottom', fontsize=FS_SMALL))
        d.add(elm.Ground().at(c.end))
    d.add(elm.Dot().at((40.5, -1.8)))

    # EN: 10k pull-up, 1 µF delay, reset button
    en = d.add(elm.Line().at(mcu.EN).to((43.5, mcu.EN[1])))
    r3 = d.add(elm.Resistor().at((47.5, mcu.EN[1])).up().length(2.6).label('R3\n10k', loc='bottom', fontsize=FS_SMALL))
    d.add(elm.Vdd().at(r3.end).label('+3V3', fontsize=FS_NET))
    d.add(elm.Dot().at((47.5, mcu.EN[1])))
    ce = d.add(elm.Capacitor().at((45.5, mcu.EN[1])).down().length(2.5).label('C15\n1 µF', loc='bottom', fontsize=FS_SMALL))
    d.add(elm.Ground().at(ce.end))
    d.add(elm.Dot().at((45.5, mcu.EN[1])))
    sw = d.add(elm.Button().at((43.5, mcu.EN[1])).down().length(2.5).label('SW1\nRESET', loc='bottom', fontsize=FS_SMALL))
    d.add(elm.Ground().at(sw.end))

    tag(d, mcu.IO0, 'BOOT', 'left', 1.0)
    tag(d, mcu.IO19, 'USB_D-', 'left', 1.0)
    tag(d, mcu.IO20, 'USB_D+', 'left', 1.0)
    tag(d, mcu.IO43, 'DBG_TX', 'left', 1.0)
    tag(d, mcu.IO44, 'DBG_RX', 'left', 1.0)
    tag(d, mcu.IO1, 'VM_SENSE', 'left', 1.0)
    tag(d, mcu.IO38, 'BTN_L', 'left', 1.0)
    tag(d, mcu.IO39, 'BTN_R', 'left', 1.0)
    tag(d, mcu.IO40, 'EXP_SDA', 'left', 1.0)
    tag(d, mcu.IO41, 'EXP_SCL', 'left', 1.0)
    tag(d, mcu.IO42, 'IDX4', 'left', 1.0)
    tag(d, mcu.IO47, 'HOME4', 'left', 1.0)
    gnd(d, mcu.GND, 'left', 1.0)

    # right side
    rnets = {'IO4': 'STEP1', 'IO5': 'DIR1', 'IO6': 'EN1', 'IO7': 'STEP2',
             'IO15': 'DIR2', 'IO16': 'EN2', 'IO8': 'DRV_RST', 'IO10': 'IDX1', 'IO11': 'IDX2',
             'IO12': 'IDX3', 'IO13': 'HOME1', 'IO14': 'HOME2', 'IO21': 'HOME3'}
    for p, n in rnets.items():
        tag(d, mcu[p], n, 'right', 1.0)

    # sleep pull-down / fault pull-up
    d.add(elm.Label().at((37, -25.2)).label(
        'Avoid: IO0/3/45/46 (strapping), IO19/20 (USB), IO26–37 (flash/PSRAM).\n'
        'IO10–12 → PCNT units 0–2 (index counting). Free: IO2, IO9, IO17, IO18, IO48.',
        fontsize=FS_SMALL, halign='left', color='#555'))

    # ================================================================
    # 3. MOTOR DRIVERS (x 76..124)
    # ================================================================
    box(d, (76, 2), (124, -29.5))
    title(d, (77, 1), '3  Motor drivers',
          '2 × A4988 stepper-driver carrier (StepStick pinout), each used as two current-limited DC H-bridges.')

    def a4988(ref, cx0, cy0, en, step, dirn, ma, mb, cref):
        L4 = ['EN', 'MS1', 'MS2', 'MS3', 'RST', 'SLP', 'STEP', 'DIR']
        R4 = ['1A', '1B', '2A', '2B', 'VMOT', 'VDD']
        pins = [elm.IcPin(name=n, side='left') for n in L4[::-1]]
        pins += [elm.IcPin(name=n, side='right') for n in R4[::-1]]
        pins += [elm.IcPin(name='GND', side='bottom', anchorname='GND1'), elm.IcPin(name='GND', side='bottom', anchorname='GND2')]
        u = d.add(elm.Ic(theta=0, pins=pins, pinspacing=0.95, edgepadH=0.35, size=(4.4, 7.9),
                         label=f'{ref}\nA4988\ncarrier', lblsize=FS_SMALL).anchor('center').at((cx0, cy0)))
        tag(d, u.EN, en, 'left', 0.8)
        tag(d, u.MS1, '+3V3', 'left', 0.8)
        for p in ('MS2', 'MS3'):
            d.add(elm.Line().at(u[p]).left(0.4)); d.add(elm.NoConnect())
        # RST and SLP tied together, driven by DRV_RST
        xj = u.RST[0] - 0.7
        d.add(elm.Line().at(u.RST).to((xj, u.RST[1])))
        d.add(elm.Line().at(u.SLP).to((xj, u.SLP[1])))
        d.add(elm.Line().at((xj, u.RST[1])).to((xj, u.SLP[1])))
        d.add(elm.Dot().at((xj, (u.RST[1] + u.SLP[1]) / 2)))
        tag(d, (xj, (u.RST[1] + u.SLP[1]) / 2), 'DRV_RST', 'left', 0.3)
        tag(d, u.STEP, step, 'left', 0.8)
        tag(d, u.DIR, dirn, 'left', 0.8)
        tag(d, u.VMOT, '+VM', 'right', 0.8)
        tag(d, u.VDD, '+3V3', 'right', 0.8)
        gnd(d, u.GND1); gnd(d, u.GND2)
        for (o1, o2, m) in ((u['1A'], u['1B'], ma), (u['2A'], u['2B'], mb)):
            x = o1[0] + 2.6
            mo = d.add(elm.Motor().at((x, o1[1])).down().length(abs(o1[1] - o2[1])))
            d.add(elm.Line().at(o1).to(mo.start))
            d.add(elm.Line().at(o2).to(mo.end))
            d.add(elm.Label().at((x + 0.9, (o1[1] + o2[1]) / 2)).label(m, fontsize=FS_SMALL, halign='left'))
        return u

    a4988('U2', 86, -7.2, 'EN1', 'STEP1', 'DIR1', 'J3  M1 (cell 1), coil 1', 'J4  M2 (cell 2), coil 2', None)
    a4988('U3', 86, -21.4, 'EN2', 'STEP2', 'DIR2', 'J5  M3 (cell 3), coil 1', 'J6  spare (cell 4), coil 2', None)

    # decoupling at each module, and EN pull-ups
    xg = 108.5
    for k, (cu, cn) in enumerate((('C7', 'C8'), ('C9', 'C10'))):
        x0 = xg + k * 4.2
        d.add(elm.Label().at((x0 - 0.6, -2.0)).label(f'at U{2+k}:', fontsize=FS_SMALL, halign='left', color='#555'))
        d.add(elm.Vdd().at((x0, -4.0)).label('+VM', fontsize=FS_NET))
        c = d.add(elm.Capacitor(polar=True).at((x0, -4.0)).down().length(1.8).label(f'{cu}\n100 µF\n25 V', loc='bottom', fontsize=FS_SMALL))
        d.add(elm.Ground().at(c.end))
        d.add(elm.Vdd().at((x0 + 2.0, -4.0)).label('+3V3', fontsize=FS_NET))
        c = d.add(elm.Capacitor().at((x0 + 2.0, -4.0)).down().length(1.8).label(f'{cn}\n100 nF', loc='bottom', fontsize=FS_SMALL))
        d.add(elm.Ground().at(c.end))
    for k, (rr, net) in enumerate((('R4', 'EN1'), ('R5', 'EN2'))):
        x0 = xg + k * 4.2
        rf = d.add(elm.Resistor().at((x0, -13.4)).up().length(2).label(f'{rr}\n10k', loc='bottom', fontsize=FS_SMALL))
        d.add(elm.Vdd().at(rf.end).label('+3V3', fontsize=FS_NET))
        tag(d, rf.start, net, 'down', 0.4, w=1.2)
    d.add(elm.Label().at((107.5, -17.4)).label(
        'R4/R5 hold EN high (outputs off) at boot:\nEN has an internal pull-down.\n'
        'MS1 high, MS2/MS3 low = half step.\n'
        'Control: EN high, pulse STEP to the\n state that gives the wanted pair of\n directions, then EN low (PWM = speed).\n'
        'DRV_RST low resets both to Home.\n\n'
        'I_max = Vref / (8 × R_sense);\nR100 sense → 1.25 × Vref.\nStart at Vref ≈ 0.4 V (0.5 A).',
        fontsize=FS_SMALL, halign='left', color='#555'))

    # ================================================================
    # 4. HALL SWITCHES (y -30..-50)
    # ================================================================
    box(d, (-1, -31), (124, -50))
    title(d, (0, -31.8), '4  Position sensing',
          '6 × DRV5023 (TO-92, open-drain) on 3-pin JST-PH leads. INDEX = 1 pulse per braille position (worm collar magnet); HOME = disc magnet.')

    halls = [('J7', 'IDX1', 'cell 1 index'), ('J8', 'IDX2', 'cell 2 index'), ('J9', 'IDX3', 'cell 3 index'),
             ('J10', 'HOME1', 'cell 1 home'), ('J11', 'HOME2', 'cell 2 home'), ('J12', 'HOME3', 'cell 3 home')]
    for i, (ref, net, desc) in enumerate(halls):
        x0 = 1 + i * 20.5
        y0 = -38
        h = d.add(elm.Ic(theta=0, pins=[
            elm.IcPin(name='GND', pin='2', side='right'),
            elm.IcPin(name='OUT', pin='3', side='right'),
            elm.IcPin(name='VCC', pin='1', side='right'),
        ], pinspacing=1.2, size=(2.2, 4.0))
            .anchor('center').at((x0 + 1.5, y0)))
        # VCC
        lv = d.add(elm.Line().at(h.VCC).right(2.5))
        d.add(elm.Dot())
        d.add(elm.Line().up(1.2)); d.add(elm.Vdd().label('+3V3', fontsize=FS_NET))
        # pull-up from VCC node to OUT node
        lo = d.add(elm.Line().at(h.OUT).right(5.5))
        d.add(elm.Dot())
        pu = d.add(elm.Resistor().at((lv.end[0] + 3.0, lv.end[1])).down().length(lo.end[1] - lv.end[1]) ) if False else None
        d.add(elm.Line().at(lv.end).right(3.0))
        d.add(elm.Resistor().down().toy(lo.end[1]).label(f'R{10+i}\n10k', loc='bottom', fontsize=FS_SMALL))
        tag(d, lo.end, net, 'right', 0.8)
        # filter cap on OUT
        lf = d.add(elm.Line().at((lo.end[0] - 1.6, lo.end[1])).down(0.0)) if False else None
        cf = d.add(elm.Capacitor().at((lo.end[0] - 1.6, lo.end[1])).down().length(3).label(f'C{22+i}\n1 nF', loc='bottom', fontsize=FS_SMALL))
        d.add(elm.Dot().at((lo.end[0] - 1.6, lo.end[1])))
        d.add(elm.Ground().at(cf.end))
        gnd(d, h.GND, 'right', 1.2)
        d.add(elm.Label().at((x0 + 0.4, y0 + 2.6)).label(f'{ref}  {desc}', fontsize=FS_SMALL, halign='left'))
        cv = d.add(elm.Capacitor().at((x0 + 1.5, -42.6)).down().length(1.6).label(f'C{16+i} 100 nF\nat {ref}', loc='bottom', fontsize=8))
        d.add(elm.Vdd().at(cv.start).label('+3V3', fontsize=8))
        d.add(elm.Ground().at(cv.end))

    d.add(elm.Label().at((0, -48.7)).label(
        'Hall supply 3.3 V (DRV5023 runs from 2.5 V), so OUT idles at 3.3 V and pulls low when the magnet passes. '
        '10k + 1 nF = 10 µs filter (index pulse is ~10 ms at 600 rpm). Use a south-pole-facing magnet toward the branded face.',
        fontsize=FS_SMALL, halign='left', color='#555'))

    # ================================================================
    # 5. USER INPUT, SENSE, EXPANSION (y -52..-70)
    # ================================================================
    box(d, (-1, -52), (124, -70))
    title(d, (0, -53), '5  Buttons, supply sense, debug and expansion')

    # buttons
    for i, (net, ref, txt) in enumerate((('BTN_L', 'SW3', 'pan left'), ('BTN_R', 'SW4', 'pan right'))):
        x = 2 + i * 9
        t = tag(d, (x + 2.5, -57), net, 'left', 0.6) if False else None
        sw = d.add(elm.Button().at((x, -57)).down().length(2.2).label(f'{ref}\n{txt}', loc='bottom', fontsize=FS_SMALL))
        d.add(elm.Ground().at(sw.end))
        tag(d, sw.start, net, 'right', 0.6)
        c = d.add(elm.Line().at(sw.start).left(1.6))
        d.add(elm.Capacitor().down().length(2.2).label(f'C{28+i}\n100 nF', loc='top', fontsize=8))
        d.add(elm.Ground())
    swb = d.add(elm.Button().at((18, -57)).down().length(2.2).label('SW2\nBOOT', loc='bottom', fontsize=FS_SMALL))
    d.add(elm.Ground().at(swb.end))
    tag(d, swb.start, 'BOOT', 'right', 0.6)
    d.add(elm.Label().at((0, -64.5)).label('Internal pull-ups enabled in firmware.\nLarge tactile caps, findable by touch.',
                                           fontsize=FS_SMALL, halign='left', color='#555'))

    # VM sense divider
    rt = d.add(elm.Resistor().at((30, -55.5)).down().length(2.5).label('R16\n100k', loc='bottom', fontsize=FS_SMALL))
    d.add(elm.Vdd().at(rt.start).label('+VM', fontsize=FS_NET))
    dm = d.add(elm.Dot().at(rt.end))
    rb = d.add(elm.Resistor().at(rt.end).down().length(2.5).label('R17\n33k', loc='bottom', fontsize=FS_SMALL))
    d.add(elm.Ground())
    tag(d, rt.end, 'VM_SENSE', 'right', 1.0)
    d.add(elm.Capacitor().at((rt.end[0] + 0.6, rt.end[1])).down().length(2.5).label('C29 100 nF', loc='bottom', fontsize=8)) if False else None
    d.add(elm.Label().at((27, -64.5)).label('VM ÷ 4.03 → ADC1_CH0.\n12 V → 2.98 V (13 V max).',
                                            fontsize=FS_SMALL, halign='left', color='#555'))

    # debug header
    dbg = d.add(elm.Ic(theta=0, pins=[elm.IcPin(name='RX', pin='3', side='left'),
                             elm.IcPin(name='TX', pin='2', side='left'),
                             elm.IcPin(name='GND', pin='1', side='left')],
                       pinspacing=1.2, size=(2.2, 3.8), label='J13\nUART\ndebug', lblsize=8)
          .anchor('center').at((49, -58.5)))
    gnd(d, dbg.GND, 'left', 1.0)
    tag(d, dbg.TX, 'DBG_TX', 'left', 0.8)
    tag(d, dbg.RX, 'DBG_RX', 'left', 0.8)

    # expansion header
    ex = d.add(elm.Ic(theta=0, pins=[elm.IcPin(name='GND', pin='6', side='left'),
                            elm.IcPin(name='HOME4', pin='5', side='left'),
                            elm.IcPin(name='IDX4', pin='4', side='left'),
                            elm.IcPin(name='SCL', pin='3', side='left'),
                            elm.IcPin(name='SDA', pin='2', side='left'),
                            elm.IcPin(name='3V3', pin='1', side='left')],
                      pinspacing=1.1, size=(2.4, 7.2), label='J14\nExpansion', lblsize=8)
         .anchor('center').at((70, -60)))
    tag(d, ex['3V3'], '+3V3', 'left', 0.8)
    tag(d, ex.SDA, 'EXP_SDA', 'left', 0.8)
    tag(d, ex.SCL, 'EXP_SCL', 'left', 0.8)
    tag(d, ex.IDX4, 'IDX4', 'left', 0.8)
    tag(d, ex.HOME4, 'HOME4', 'left', 0.8)
    gnd(d, ex.GND, 'left', 1.0)
    d.add(elm.Label().at((76, -56)).label(
        'Cell 4 on this board: J6 (U3 coil 2) + IDX4/HOME4.\n'
        'For 20 cells, share STEP/DIR lines and give each\nA4988 its own EN via 74HC595 chains or I²C GPIO\n'
        'expanders; index pulses then need\ninterrupt-capable expanders (e.g. MCP23017).',
        fontsize=FS_SMALL, halign='left', color='#555'))

    # title block
    d.add(elm.Label().at((96, -67.6)).label(
        'DBDC 3-cell controller  ·  v0.4 draft B (A4988)  ·  2026-12-30\nCERN-OHL-S-2.0  ·  github.com/saadcaffeine/dbdc',
        fontsize=10, halign='left'))

    d.save('dbdc_esp32s3_schematic.svg')
print('ok')
