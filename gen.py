"""Electro theme generator for T3 Code.

Builds an animated SVG (three engineering drawings that draw themselves in turn),
wraps it as a CSS data URI, and writes the full theme CSS plus test pages.
Usage: python gen.py [seed]
"""
import random, re, sys, json, urllib.parse, os

W, H = 1920, 1080
SLOT = 480            # seconds per drawing
CHUNK = int(os.environ.get('E_CHUNK', 3))
CHUNK_PATHS = int(os.environ.get('E_CP', 2))  # strokes animated together
CYCLE = SLOT * 3      # full loop: three drawings
DRAW0, DRAW1 = 14, 405  # drawing window inside a slot (s)
OUT = os.path.dirname(os.path.abspath(__file__))


def f(v):
    v = round(v, 1)
    s = str(int(v)) if v == int(v) else '%.1f' % v
    if s.startswith('0.'):
        s = s[1:]
    elif s.startswith('-0.'):
        s = '-' + s[2:]
    return s


class P:
    """Path builder emitting compact relative commands."""
    def __init__(s, x=None, y=None):
        s.o = []; s.cx = s.cy = s.sx = s.sy = None
        if x is not None:
            s.M(x, y)

    def M(s, x, y):
        if s.cx is None:
            s.o.append('M%s %s' % (f(x), f(y)))
        else:
            s.o.append('m%s %s' % (f(x - s.cx), f(y - s.cy)))
        s.cx, s.cy, s.sx, s.sy = x, y, x, y
        return s

    def L(s, x, y):
        dx, dy = x - s.cx, y - s.cy
        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            return s
        if abs(dy) < 1e-6:
            s.o.append('h' + f(dx))
        elif abs(dx) < 1e-6:
            s.o.append('v' + f(dy))
        else:
            s.o.append('l%s %s' % (f(dx), f(dy)))
        s.cx, s.cy = x, y
        return s

    def l(s, dx, dy):
        return s.L(s.cx + dx, s.cy + dy)

    def A(s, r, x, y, sweep=1, large=0):
        s.o.append('a%s %s 0 %d %d %s %s' % (f(r), f(r), large, sweep, f(x - s.cx), f(y - s.cy)))
        s.cx, s.cy = x, y
        return s

    def Z(s):
        s.o.append('z'); s.cx, s.cy = s.sx, s.sy
        return s

    def circ(s, x, y, r):
        s.M(x - r, y); s.A(r, x + r, y); s.A(r, x - r, y)
        return s

    def rect(s, x, y, w, h):
        s.M(x, y); s.L(x + w, y); s.L(x + w, y + h); s.L(x, y + h); s.Z()
        return s

    def d(s):
        return re.sub(r' -', '-', ''.join(s.o))


def esc(t):
    return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class Sheet:
    def __init__(s, idx, title, dwg, rnd):
        s.idx, s.title, s.dwg, s.r = idx, title, dwg, rnd
        s.pens = {}

    def pen(s, k):
        return s.pens.setdefault(k, [])

    def path(s, k, p, cls=None):
        if isinstance(p, P):
            p = p.d()
        c = " class='%s'" % cls if cls else ''
        s.pen(k).append("<path pathLength='1'%s d='%s'/>" % (c, p))

    def text(s, k, x, y, t, anchor='', cls=''):
        cl = (anchor + ' ' + cls).strip()
        c = " class='%s'" % cl if cl else ''
        s.pen(k).append("<text x='%s' y='%s'%s>%s</text>" % (f(x), f(y), c, esc(t)))

    def dot(s, k, x, y):
        s.pen(k).append("<circle cx='%s' cy='%s' r='2.6'/>" % (f(x), f(y)))

    def frame(s, total):
        k = 'frame'
        p = P(16, 16).L(1904, 16).L(1904, 1064).L(16, 1064).Z()
        p.M(30, 30).L(1890, 30).L(1890, 1050).L(30, 1050).Z()
        s.path(k, p)
        t = P()
        for i in range(1, 8):
            x = 30 + i * 232.5
            t.M(x, 16).L(x, 30).M(x, 1050).L(x, 1064)
        for i in range(1, 4):
            y = 30 + i * 255
            t.M(16, y).L(30, y).M(1890, y).L(1904, y)
        s.path(k, t)
        for i in range(8):
            s.text(k, 30 + i * 232.5 + 116, 27, str(i + 1), 'c', 's')
        for i in range(4):
            s.text(k, 23, 30 + i * 255 + 131, 'ABCD'[i], 'c', 's')
        # title block
        x0, y0 = 1560, 968
        tb = P().rect(x0, y0, 330, 82)
        tb.M(x0, y0 + 30).L(x0 + 330, y0 + 30).M(x0, y0 + 56).L(x0 + 330, y0 + 56)
        tb.M(x0 + 110, y0 + 56).L(x0 + 110, y0 + 82).M(x0 + 220, y0 + 56).L(x0 + 220, y0 + 82)
        s.path(k, tb)
        s.text(k, x0 + 10, y0 + 21, 'ELECTRO', '', 'h')
        s.text(k, x0 + 320, y0 + 21, 'ISSUED FOR REVIEW', 'e', 's')
        s.text(k, x0 + 10, y0 + 48, s.title)
        s.text(k, x0 + 10, y0 + 74, 'DWG ' + s.dwg, '', 's')
        s.text(k, x0 + 120, y0 + 74, 'SCALE NTS', '', 's')
        s.text(k, x0 + 230, y0 + 74, 'SHT %d OF %d' % (s.idx + 1, total), '', 's')

    def svg(s):
        out = []
        start = s.idx * SLOT
        out.append("<g class='sh' style='animation-delay:%ds'>" % (-((CYCLE - start) % CYCLE)))
        for k, els in s.pens.items():
            if not els:
                continue
            if k == 'frame':
                o, st = start + 2, 0.5
            else:
                o = start + DRAW0
                st = (DRAW1 - DRAW0) / len(els)
            N = CHUNK
            if k == 'frame':
                chunks = [els[i:i + N] for i in range(0, len(els), N)]
            else:
                # a chunk = up to CHUNK_PATHS strokes plus the labels/dots that follow them
                chunks, cur, npath = [], [], 0
                for e in els:
                    if e.startswith('<path'):
                        if npath >= CHUNK_PATHS:
                            chunks.append(cur); cur, npath = [], 0
                        npath += 1
                    cur.append(e)
                if cur:
                    chunks.append(cur)
            if k != 'frame':
                st = max(TICK, (DRAW1 - DRAW0) / len(chunks) // TICK * TICK)
            else:
                st = st * N
            out.append("<g style='--o:%ss;--s:%ss'>" % (f(o), ('%.3f' % st).rstrip('0').rstrip('.')))
            for c in chunks:
                out.append('<g>' + ''.join(c) + '</g>')
            out.append('</g>')
        out.append('</g>')
        return ''.join(out)


# ---------------------------------------------------------------- symbols
def breaker(p, x, y, sz=16):
    """square breaker centred on (x,y) as subpath"""
    h = sz / 2
    return p.rect(x - h, y - h, sz, sz)


def xfmr(p, x, y1, y2, r):
    p.circ(x, y1, r); p.circ(x, y2, r)
    return p


def contact_v(p, x, y, w=14, nc=False):
    """vertical NO contact: plates at y and y+8"""
    p.M(x - w / 2, y).L(x + w / 2, y).M(x - w / 2, y + 8).L(x + w / 2, y + 8)
    if nc:
        p.M(x - w / 2 - 2, y + 11).L(x + w / 2 + 2, y - 3)
    return p


def zig_v(p, x, y, L=20, a=5, n=4):
    """continuous zigzag downward from current point (x,y)"""
    step = L / (n * 2)
    yy = y
    p.L(x, y)
    for i in range(n * 2):
        yy += step
        xx = x + (a if i % 2 == 0 else -a) if i < n * 2 - 1 else x
        p.L(xx, yy)
    return p


def zig_h(p, x, y, L=24, a=5, n=3):
    step = L / (n * 2)
    xx = x
    p.L(x, y)
    for i in range(n * 2):
        xx += step
        yy = y + (-a if i % 2 == 0 else a) if i < n * 2 - 1 else y
        p.L(xx, yy)
    return p


def ground(p, x, y):
    p.M(x - 10, y).L(x + 10, y).M(x - 6, y + 4).L(x + 6, y + 4).M(x - 2, y + 8).L(x + 2, y + 8)
    return p


def arrow_load(p, x, y):
    p.M(x - 6, y).L(x + 6, y).L(x, y + 10).Z()
    return p


# ---------------------------------------------------------------- sheet A: single line
def sheet_sld(sh):
    r = sh.r
    B1, B2 = 236, 652
    pens = ['a', 'b', 'c']
    def pen_x(x):
        return pens[0] if x < 640 else pens[1] if x < 1260 else pens[2]

    # sources
    k = 'a'; x = 190
    sh.text(k, x, 46, 'UTILITY 25 kV', 'c', 's')
    p = P(x, 52).L(x, 62); p.circ(x, 72, 10); sh.path(k, p)
    sh.text(k, x, 75.5, 'kWh', 'c', 't')
    p = P(x, 82).L(x, 96).M(x, 96).L(x + 9, 112).M(x, 116).L(x, 128); sh.path(k, p)
    sh.dot(k, x, 116)
    p = P(); xfmr(p, x, 140, 160, 12); sh.path(k, p)
    sh.text(k, x + 20, 146, 'T-1  2500 kVA', '', 's')
    sh.text(k, x + 20, 158, '25 kV - 600 V', '', 's')
    p = P(x + 12, 164).L(x + 32, 164).L(x + 32, 178); ground(p, x + 32, 178); sh.path(k, p)
    p = P(x, 172).L(x, 192); breaker(p, x, 200); sh.path(k, p)
    sh.text(k, x - 14, 204, '52-M', 'e', 's')
    sh.path(k, P(x, 208).L(x, B1))
    k = 'b'; x = 760
    p = P(); p.circ(x, 78, 18); sh.path(k, p)
    sh.text(k, x, 83, 'G', 'c', 'h')
    sh.text(k, x + 26, 76, 'GEN-1  1250 kW', '', 's')
    sh.text(k, x + 26, 88, '600 V  3PH', '', 's')
    p = P(x, 96).L(x, 130); contact_v(p, x, 130); p.M(x, 138).L(x, 192); breaker(p, x, 200); sh.path(k, p)
    sh.text(k, x + 18, 136, 'ATS-1', '', 's')
    sh.text(k, x - 14, 204, '52-G', 'e', 's')
    sh.path(k, P(x, 208).L(x, B1))
    k = 'c'; x = 1400
    sh.text(k, x, 46, 'UTILITY 25 kV  ALT', 'c', 's')
    p = P(x, 52).L(x, 120); xfmr(p, x, 132, 152, 12); sh.path(k, p)
    sh.text(k, x + 20, 140, 'T-2  2000 kVA', '', 's')
    p = P(x, 164).L(x, 192); breaker(p, x, 200); sh.path(k, p)
    sh.text(k, x - 14, 204, '52-A', 'e', 's')
    sh.path(k, P(x, 208).L(x, B1))
    # bus 1 segments
    sh.path('a', P(70, B1).L(640, B1), 'b')
    sh.text('a', 214, B1 - 8, 'SWBD-1  600 V  3PH 4W  3000 A', '', 's')
    sh.path('b', P(640, B1).L(1260, B1), 'b')
    sh.path('c', P(1260, B1).L(1850, B1), 'b')

    n = [1]
    def tag(pre):
        n[0] += 1
        return '%s-%d%02d' % (pre, sh.idx + 1, n[0])

    def fd_motor(k, x, y):
        p = P(x, y).L(x, y + 22); breaker(p, x, y + 30); sh.path(k, p)
        p = P(x, y + 38).L(x, y + 70); contact_v(p, x, y + 70); sh.path(k, p)
        p = P(x, y + 78).L(x, y + 104); zig_v(p, x, y + 104, 18, 4, 3); p.L(x, y + 150)
        vfd = r.random() < .45
        if vfd:
            p.rect(x - 16, y + 150, 32, 40); p.M(x - 16, y + 190).L(x + 16, y + 150); p.M(x, y + 190).L(x, y + 262)
        else:
            p.L(x, y + 262)
        sh.path(k, p)
        if vfd:
            sh.text(k, x + 21, y + 174, 'VFD', '', 's')
        p = P(); p.circ(x, y + 278, 16); sh.path(k, p)
        sh.text(k, x, y + 282.5, 'M', 'c', 'h')
        sh.text(k, x + 22, y + 276, tag('M'), '', 's')
        sh.text(k, x + 22, y + 288, '%d HP' % r.choice([5, 10, 15, 25, 40, 60, 75, 100, 150]), '', 's')

    def fd_cap(k, x, y):
        p = P(x, y).L(x, y + 22); breaker(p, x, y + 30); sh.path(k, p)
        p = P(x, y + 38).L(x, y + 86); p.M(x - 11, y + 86).L(x + 11, y + 86)
        p.M(x - 11, y + 94).L(x + 11, y + 94); p.M(x, y + 94).L(x, y + 130); ground(p, x, y + 130); sh.path(k, p)
        sh.text(k, x + 16, y + 88, 'PFC', '', 's')
        sh.text(k, x + 16, y + 100, '%d kVAR' % r.choice([100, 150, 200, 300]), '', 's')

    def fd_xp(k, x, y, w):
        p = P(x, y).L(x, y + 22); breaker(p, x, y + 30); sh.path(k, p)
        p = P(x, y + 38).L(x, y + 72); xfmr(p, x, y + 84, y + 104, 12); sh.path(k, p)
        sh.text(k, x + 18, y + 86, tag('T'), '', 's')
        sh.text(k, x + 18, y + 98, '%d kVA' % r.choice([45, 75, 112, 150, 225]), '', 's')
        p = P(x - 12, y + 108).L(x - 26, y + 108).L(x - 26, y + 120); ground(p, x - 26, y + 120); sh.path(k, p)
        sh.path(k, P(x, y + 116).L(x, y + 150))
        bx0, bx1 = x - w / 2 + 14, x + w / 2 - 14
        sh.path(k, P(bx0, y + 150).L(bx1, y + 150), 'b')
        sh.text(k, bx1, y + 142, tag('PNL'), 'e', 's')
        nd = max(2, int((bx1 - bx0) // 46))
        for i in range(nd):
            dx = bx0 + 18 + i * (bx1 - bx0 - 36) / max(1, nd - 1)
            p = P(dx, y + 150).L(dx, y + 172); breaker(p, dx, y + 177, 10); p.M(dx, y + 182).L(dx, y + 222)
            kind = r.choice(['arrow', 'lamp', 'heat', 'arrow'])
            if kind == 'arrow':
                arrow_load(p, dx, y + 222)
            elif kind == 'lamp':
                p.circ(dx, y + 229, 7); p.M(dx - 5, y + 224).L(dx + 5, y + 234).M(dx + 5, y + 224).L(dx - 5, y + 234)
            else:
                zig_v(p, dx, y + 222, 22, 4, 3)
            sh.path(k, p)
            if r.random() < .6:
                sh.text(k, dx, y + 256, '%d' % (2 * i + 1), 'c', 't')

    def fd_mcc(k, x, y, w):
        p = P(x, y).L(x, y + 22); breaker(p, x, y + 30); sh.path(k, p)
        sh.path(k, P(x, y + 38).L(x, y + 80))
        bx0, bx1 = x - w / 2 + 12, x + w / 2 - 12
        sh.path(k, P(bx0, y + 80).L(bx1, y + 80), 'b')
        sh.text(k, bx0, y + 72, tag('MCC'), '', 's')
        nd = max(2, int((bx1 - bx0) // 62))
        for i in range(nd):
            dx = bx0 + 22 + i * (bx1 - bx0 - 44) / max(1, nd - 1)
            p = P(dx, y + 80).L(dx, y + 100); breaker(p, dx, y + 105, 10); p.M(dx, y + 110).L(dx, y + 140)
            contact_v(p, dx, y + 140, 12); p.M(dx, y + 148).L(dx, y + 172); zig_v(p, dx, y + 172, 14, 3, 2); p.L(dx, y + 236)
            sh.path(k, p)
            p = P(); p.circ(dx, y + 250, 14); sh.path(k, p)
            sh.text(k, dx, y + 254, 'M', 'c', 'h')
            sh.text(k, dx, y + 280, tag('M'), 'c', 't')

    def fd_ups(k, x, y):
        p = P(x, y).L(x, y + 22); breaker(p, x, y + 30); p.M(x, y + 38).L(x, y + 80); p.rect(x - 26, y + 80, 52, 34)
        p.M(x - 26, y + 114).L(x + 26, y + 80); sh.path(k, p)
        sh.text(k, x + 32, y + 100, 'UPS', '', 's')
        sh.path(k, P(x, y + 114).L(x, y + 150))
        sh.path(k, P(x - 48, y + 150).L(x + 48, y + 150), 'b')
        for dx in (x - 32, x + 32):
            p = P(dx, y + 150).L(dx, y + 172); breaker(p, dx, y + 177, 10); p.M(dx, y + 182).L(dx, y + 214); arrow_load(p, dx, y + 214)
            sh.path(k, p)
        sh.text(k, x, y + 244, 'CRIT LOADS', 'c', 't')

    def fd_tie(k, x, y):
        p = P(x, y).L(x, y + 22); breaker(p, x, y + 30); p.M(x, y + 38).L(x, B2 - 38); breaker(p, x, B2 - 30); p.M(x, B2 - 22).L(x, B2)
        sh.path(k, p)
        sh.text(k, x + 14, y + 34, '52-T1', '', 's')
        sh.text(k, x + 14, B2 - 26, '52-T2', '', 's')

    TYPES = [('motor', 92, 4), ('cap', 84, 1), ('xp', 250, 2), ('mcc', 300, 2), ('ups', 130, 1)]

    def pack(y, x0, x1, tie_at=None):
        x = x0; out = []
        while True:
            t = r.choices(TYPES, weights=[w for _, _, w in TYPES])[0]
            w = t[1]
            if t[0] in ('xp', 'mcc'):
                w = r.choice([w - 40, w, w + 40])
            if x + w > x1:
                fit = [t2 for t2 in TYPES if x + t2[1] <= x1]
                if not fit:
                    break
                t = r.choice(fit); w = t[1]
            out.append((t[0], x + w / 2, w))
            x += w + 14
        if tie_at is not None:
            i = min(range(len(out)), key=lambda j: abs(out[j][1] - tie_at))
            if out[i][0] == 'motor' or out[i][0] == 'cap':
                out[i] = ('tie', out[i][1], out[i][2])
            else:
                out.insert(i, None)
                out = [o for o in out if o]
                # place tie between neighbours
                cx = out[i][1] - out[i][2] / 2 - 7 if i < len(out) else x1
                out.insert(i, ('tie', cx, 0))
        return out

    def place(feeds, y):
        for t, cx, w in feeds:
            k = pen_x(cx)
            if t == 'motor': fd_motor(k, cx, y)
            elif t == 'cap': fd_cap(k, cx, y)
            elif t == 'xp': fd_xp(k, cx, y, w)
            elif t == 'mcc': fd_mcc(k, cx, y, w)
            elif t == 'ups': fd_ups(k, cx, y)
            elif t == 'tie': fd_tie(k, cx, y)

    row1 = pack(B1, 80, 1850, tie_at=r.choice([500, 1000, 1500]))
    tiex = [cx for t, cx, w in row1 if t == 'tie'][0]
    place(row1, B1)
    sh.path('a', P(70, B2).L(640, B2), 'b')
    sh.text('a', 74, B2 - 8, 'SWBD-2  600 V  ESSENTIAL', '', 's')
    sh.path('b', P(640, B2).L(1260, B2), 'b')
    sh.path('c', P(1260, B2).L(1530, B2), 'b')
    row2 = pack(B2, 80, 1520)
    place(row2, B2)
    for xx in (70, 1850):
        pass


# ---------------------------------------------------------------- sheet B: ladder
def sheet_ladder(sh):
    r = sh.r
    cols = [(110, 560), (720, 1170), (1330, 1780)]
    rung_no = [100 + sh.idx * 0]
    coil_n = {'CR': 0, 'M': 0, 'TR': 0, 'SOL': 0, 'PL': 0}
    rung = [1]
    for ci, (x1, x2) in enumerate(cols):
        k = 'abc'[ci]
        y_top = 56
        y_end = 950 if ci < 2 else 930
        sh.text(k, x1, y_top - 8, 'L1', 'c', 's')
        sh.text(k, x2, y_top - 8, 'L2', 'c', 's')
        if ci == 0:
            p = P(x1, y_top).L(x1, 64); p.rect(x1 - 5, 64, 10, 20); p.M(x1, 64).L(x1, 84)
            sh.path(k, p)
            sh.text(k, x1 + 10, 78, 'FU1  2A', '', 't')
            prev = 84
        else:
            sh.path(k, P(x1, y_top).L(x1, 84).M(x2, y_top).L(x2, 84))
            prev = 84
        y = 112
        while y < y_end:
            # rails down to rung
            sh.path(k, P(x1, prev).L(x1, y).M(x2, prev).L(x2, y))
            prev = y
            sh.dot(k, x1, y)
            sh.text(k, x1 - 30, y + 4, '%d' % (100 * (ci + 1) + rung[0]), 'c', 't')
            rung[0] += 1
            ndev = r.choice([1, 2, 2, 3, 3])
            xs = x1 + 34
            span = (x2 - 120) - xs
            step = span / ndev
            cur = x1
            first_dev = None
            for j in range(ndev):
                dxl = xs + j * step + r.uniform(0, step - 40)
                kind = r.choice(['no', 'no', 'nc', 'pbno', 'pbnc', 'ol', 'tdo', 'ls'])
                p = P(cur, y).L(dxl, y)
                lbl = None
                if kind in ('no', 'nc', 'ol', 'tdo'):
                    p.M(dxl, y - 9).L(dxl, y + 9).M(dxl + 12, y - 9).L(dxl + 12, y + 9)
                    if kind in ('nc', 'ol'):
                        p.M(dxl - 3, y + 11).L(dxl + 15, y - 11)
                    if kind == 'tdo':
                        p.M(dxl, y - 14).A(6, dxl + 12, y - 14, 1)
                    p.M(dxl + 12, y)
                    end = dxl + 12
                    lbl = {'no': 'CR', 'nc': 'CR', 'ol': 'OL', 'tdo': 'TR'}[kind]
                elif kind in ('pbno', 'pbnc'):
                    p.circ(dxl + 2.5, y, 2.5); p.M(dxl + 21.5, y); p.A(2.5, dxl + 26.5, y); p.A(2.5, dxl + 21.5, y)
                    by = y - 7 if kind == 'pbno' else y + 5
                    p.M(dxl - 1, by).L(dxl + 29, by).M(dxl + 14, by).L(dxl + 14, y - 16).M(dxl + 9, y - 16).L(dxl + 19, y - 16)
                    p.M(dxl + 29, y)
                    end = dxl + 29
                    lbl = 'PB'
                else:  # limit switch
                    p.circ(dxl + 2.5, y, 2.5); p.M(dxl + 5, y).L(dxl + 24, y - 9); p.M(dxl + 24, y); p.A(2.5, dxl + 29, y); p.A(2.5, dxl + 24, y)
                    p.M(dxl + 24, y - 9).L(dxl + 30, y - 14)
                    p.M(dxl + 29, y)
                    end = dxl + 29
                    lbl = 'LS'
                sh.path(k, p)
                if first_dev is None:
                    first_dev = (dxl - 10, end + 10)
                if r.random() < .7:
                    sh.text(k, (dxl + end) / 2, y - 16 if kind not in ('pbno', 'pbnc', 'ls') else y - 22,
                            '%s%d' % (lbl, r.randint(1, 24)), 'c', 't')
                cur = end
            # seal-in branch
            if r.random() < .35 and first_dev and y + 34 < y_end:
                a, b = first_dev
                sh.dot(k, a, y)
                p = P(a, y).L(a, y + 30).L((a + b) / 2 - 6, y + 30)
                m = (a + b) / 2 - 6
                p.M(m, y + 21).L(m, y + 39).M(m + 12, y + 21).L(m + 12, y + 39).M(m + 12, y + 30).L(b, y + 30).L(b, y)
                sh.path(k, p)
                sh.dot(k, b, y)
            # output device
            ok = r.choice(['CR', 'CR', 'M', 'TR', 'PL', 'SOL'])
            coil_n[ok] += 1
            cx = x2 - 60
            if ok == 'PL':
                p = P(cur, y).L(cx - 11, y); p.circ(cx, y, 11)
                p.M(cx - 7.5, y - 7.5).L(cx + 7.5, y + 7.5).M(cx + 7.5, y - 7.5).L(cx - 7.5, y + 7.5)
            elif ok == 'SOL':
                p = P(cur, y).L(cx - 14, y)
                for q in range(4):
                    p.A(3.5, cx - 14 + 7 * (q + 1), y, 1)
                p.M(cx + 14, y)
                cx2 = cx + 14
            else:
                p = P(cur, y).L(cx - 11, y); p.circ(cx, y, 11)
            sh.path(k, p)
            if ok in ('CR', 'M', 'TR'):
                sh.text(k, cx, y + 3.5, ok, 'c', 't')
            sh.text(k, cx, y - 16, '%s%d' % (ok, coil_n[ok]), 'c', 't')
            sh.path(k, P(cx + (14 if ok == 'SOL' else 11), y).L(x2, y))
            sh.dot(k, x2, y)
            if ok in ('CR', 'M', 'TR') and r.random() < .7:
                refs = sorted(r.sample(range(100 * (ci + 1) + 1, 100 * (ci + 1) + 15), 2))
                sh.text(k, x2 + 10, y + 4, ','.join(map(str, refs)), '', 't')
            y += r.choice([56, 60, 64]) if True else 0
        sh.path(k, P(x1, prev).L(x1, y_end).M(x2, prev).L(x2, y_end))
        sh.text(k, x1 - 10, y_end + 16, 'N', '', 's')


# ---------------------------------------------------------------- sheet C: electronics
def sheet_elec(sh):
    r = sh.r
    CW, CH, X0, Y0 = 300, 236, 60, 52
    ncol, nrow = 6, 4
    pens = 'abc'
    for row in range(nrow):
        top = Y0 + row * CH
        vy, gy = top + 22, top + CH - 22
        sig = top + CH / 2
        lastcol = ncol if row < nrow - 1 else ncol - 1
        for col in range(lastcol):
            k = pens[col // 2]
            x0 = X0 + col * CW
            x1 = x0 + CW
            # rails for this cell
            rail = P(x0, vy).L(x1, vy).M(x0, gy).L(x1, gy)
            sh.path(k, rail, 'r')
            if col % 2 == 0:
                sh.text(k, x0 + 4, vy - 6, r.choice(['+5V', '+3V3', '+12V', '+15V', 'VCC']), '', 't')
                sh.text(k, x0 + 4, gy + 14, 'GND', '', 't')
            t = r.choice(['opamp', 'rc', 'npn', 'ic', 'div', 'lc', 'bridge', 'opamp', 'npn', 'ic'])
            CELLS[t](sh, k, x0, top, vy, gy, sig, r)
            if col > 0 or r.random() < .5:
                pass


def c_ref(r, pre, n=[0]):
    n[0] += 1
    return '%s%d' % (pre, n[0])


def c_opamp(sh, k, x0, top, vy, gy, sig, r):
    ax = x0 + 150; ay = sig
    # input resistor
    p = P(x0, sig).L(x0 + 40, sig); zig_h(p, x0 + 40, sig, 30, 5, 3); p.L(ax - 30, sig).L(ax - 30, ay - 12).L(ax, ay - 12)
    sh.path(k, p)
    sh.text(k, x0 + 55, sig - 12, c_ref(r, 'R'), 'c', 't')
    p = P(ax, ay - 30).L(ax, ay + 30).L(ax + 52, ay).Z()
    p.M(ax + 5, ay - 12).L(ax + 11, ay - 12).M(ax + 5, ay + 12).L(ax + 11, ay + 12).M(ax + 8, ay + 9).L(ax + 8, ay + 15)
    sh.path(k, p)
    sh.text(k, ax + 18, ay - 34, c_ref(r, 'U'), '', 't')
    # + input to ground
    p = P(ax, ay + 12).L(ax - 14, ay + 12).L(ax - 14, ay + 40); ground(p, ax - 14, ay + 40); sh.path(k, p)
    # feedback
    p = P(ax - 30, ay - 12).L(ax - 30, ay - 56).L(ax + 2, ay - 56); zig_h(p, ax + 2, ay - 56, 30, 5, 3)
    p.L(ax + 76, ay - 56).L(ax + 76, ay)
    sh.path(k, p)
    sh.dot(k, ax - 30, ay - 12)
    sh.text(k, ax + 17, ay - 66, c_ref(r, 'R'), 'c', 't')
    # feedback cap sometimes
    if r.random() < .5:
        p = P(ax - 30, ay - 56).L(ax - 30, ay - 80).L(ax + 14, ay - 80).M(ax + 14, ay - 90).L(ax + 14, ay - 70)
        p.M(ax + 20, ay - 90).L(ax + 20, ay - 70).M(ax + 20, ay - 80).L(ax + 76, ay - 80).L(ax + 76, ay - 56)
        sh.path(k, p)
    # power pins
    sh.path(k, P(ax + 22, ay - 20).L(ax + 22, vy).M(ax + 22, ay + 20).L(ax + 22, gy))
    sh.dot(k, ax + 22, vy); sh.dot(k, ax + 22, gy)
    sh.path(k, P(ax + 52, ay).L(x0 + 300, sig))
    sh.dot(k, ax + 76, ay)


def c_rc(sh, k, x0, top, vy, gy, sig, r):
    p = P(x0, sig).L(x0 + 30, sig); zig_h(p, x0 + 30, sig, 30, 5, 3); p.L(x0 + 110, sig)
    sh.path(k, p); sh.text(k, x0 + 45, sig - 12, c_ref(r, 'R'), 'c', 't')
    nodes = [x0 + 110]
    p = P(x0 + 110, sig).L(x0 + 110, sig + 30).M(x0 + 100, sig + 30).L(x0 + 120, sig + 30).M(x0 + 100, sig + 37).L(x0 + 120, sig + 37)
    p.M(x0 + 110, sig + 37).L(x0 + 110, gy)
    sh.path(k, p); sh.dot(k, x0 + 110, sig); sh.dot(k, x0 + 110, gy)
    sh.text(k, x0 + 126, sig + 38, c_ref(r, 'C'), '', 't')
    p = P(x0 + 110, sig).L(x0 + 150, sig); zig_h(p, x0 + 150, sig, 30, 5, 3); p.L(x0 + 220, sig)
    sh.path(k, p); sh.text(k, x0 + 165, sig - 12, c_ref(r, 'R'), 'c', 't')
    p = P(x0 + 220, sig).L(x0 + 220, sig + 30).M(x0 + 210, sig + 30).L(x0 + 230, sig + 30).M(x0 + 210, sig + 37).L(x0 + 230, sig + 37)
    p.M(x0 + 220, sig + 37).L(x0 + 220, gy)
    sh.path(k, p); sh.dot(k, x0 + 220, sig); sh.dot(k, x0 + 220, gy)
    # pull-up
    p = P(x0 + 260, vy).L(x0 + 260, sig - 50); zig_v(p, x0 + 260, sig - 50, 26, 5, 3); p.L(x0 + 260, sig)
    sh.path(k, p); sh.dot(k, x0 + 260, vy)
    sh.path(k, P(x0 + 220, sig).L(x0 + 300, sig)); sh.dot(k, x0 + 260, sig)


def c_npn(sh, k, x0, top, vy, gy, sig, r):
    tx, ty = x0 + 150, sig + 10
    p = P(x0, sig).L(x0 + 40, sig); zig_h(p, x0 + 40, sig, 30, 5, 3); p.L(x0 + 100, sig).L(x0 + 100, ty).L(tx - 8, ty)
    sh.path(k, p); sh.text(k, x0 + 55, sig - 12, c_ref(r, 'R'), 'c', 't')
    p = P(); p.circ(tx + 4, ty, 18); p.M(tx - 8, ty - 11).L(tx - 8, ty + 11)
    p.M(tx - 8, ty - 5).L(tx + 10, ty - 16).M(tx - 8, ty + 5).L(tx + 10, ty + 16).M(tx + 4, ty + 15).L(tx + 10, ty + 16).L(tx + 7, ty + 10)
    sh.path(k, p)
    sh.text(k, tx + 26, ty + 4, c_ref(r, 'Q'), '', 't')
    # collector load: relay coil + flyback diode
    cy0 = ty - 16
    p = P(tx + 10, cy0).L(tx + 10, cy0 - 18); p.rect(tx, cy0 - 48, 20, 30); p.M(tx + 10, cy0 - 48).L(tx + 10, vy)
    sh.path(k, p); sh.dot(k, tx + 10, vy)
    sh.text(k, tx - 6, cy0 - 30, c_ref(r, 'K'), 'e', 't')
    p = P(tx + 10, cy0 - 18).L(tx + 44, cy0 - 18).L(tx + 44, cy0 - 26).M(tx + 38, cy0 - 26).L(tx + 50, cy0 - 26)
    p.M(tx + 38, cy0 - 38).L(tx + 50, cy0 - 38).L(tx + 44, cy0 - 26).Z().M(tx + 44, cy0 - 38).L(tx + 44, cy0 - 52).L(tx + 10, cy0 - 52)
    sh.path(k, p); sh.dot(k, tx + 10, cy0 - 18); sh.dot(k, tx + 10, cy0 - 52)
    p = P(tx + 10, ty + 16).L(tx + 10, gy); sh.path(k, p); sh.dot(k, tx + 10, gy)
    sh.path(k, P(tx + 10, cy0 - 18).L(tx + 10, cy0 - 18).M(tx + 44, cy0 - 18).L(x0 + 300, cy0 - 18).L(x0 + 300, sig))


def c_ic(sh, k, x0, top, vy, gy, sig, r):
    ix, iy, iw, ih = x0 + 110, sig - 56, 86, 112
    p = P().rect(ix, iy, iw, ih); p.M(ix + 37, iy).A(6, ix + 49, iy, 0)
    sh.path(k, p)
    names = r.choice([['VDD', 'XI', 'XO', 'RST', 'GND'], ['VCC', 'SDA', 'SCL', 'INT', 'GND'], ['V+', 'IN', 'EN', 'FB', 'GND']])
    sh.text(k, ix + iw / 2, iy + ih / 2 + 4, c_ref(r, 'U'), 'c', 's')
    pins = P()
    for i in range(4):
        yy = iy + 18 + i * 25
        pins.M(ix, yy).L(ix - 16, yy).M(ix + iw, yy).L(ix + iw + 16, yy)
    sh.path(k, pins)
    for i in range(min(4, len(names))):
        sh.text(k, ix + 4, iy + 21 + i * 25, names[i], '', 'u')
    # crystal with load caps
    xx = ix - 16
    p = P(xx, iy + 43).L(x0 + 60, iy + 43).L(x0 + 60, iy + 52).M(x0 + 52, iy + 52).L(x0 + 68, iy + 52)
    p.rect(x0 + 54, iy + 56, 12, 14); p.M(x0 + 52, iy + 74).L(x0 + 68, iy + 74).M(x0 + 60, iy + 74).L(x0 + 60, iy + 84).L(xx, iy + 84).L(xx, iy + 68)
    sh.path(k, p)
    sh.text(k, x0 + 44, iy + 66, 'Y1', 'e', 't')
    for cx in (x0 + 80, x0 + 96):
        yy = iy + 43 if cx == x0 + 80 else iy + 84
        p = P(cx, yy).L(cx, gy - 30).M(cx - 7, gy - 30).L(cx + 7, gy - 30).M(cx - 7, gy - 25).L(cx + 7, gy - 25).M(cx, gy - 25).L(cx, gy)
        sh.path(k, p); sh.dot(k, cx, yy); sh.dot(k, cx, gy)
    sh.path(k, P(ix - 16, iy + 18).L(ix - 30, iy + 18).L(ix - 30, vy).M(ix - 16, iy + 93).L(ix - 40, iy + 93).L(ix - 40, gy))
    sh.dot(k, ix - 30, vy); sh.dot(k, ix - 40, gy)
    sh.path(k, P(x0, sig).L(x0 + 20, sig).L(x0 + 20, iy - 14).L(ix + iw + 30, iy - 14).L(ix + iw + 30, iy + 43).L(ix + iw + 16, iy + 43))
    p = P(ix + iw + 16, iy + 18).L(x0 + 300, iy + 18).L(x0 + 300, sig)
    sh.path(k, p)
    p = P(ix + iw + 16, iy + 68).L(ix + iw + 50, iy + 68).L(ix + iw + 50, iy + 80); p.M(ix + iw + 44, iy + 80).L(ix + iw + 56, iy + 80)
    p.L(ix + iw + 50, iy + 92).Z().M(ix + iw + 44, iy + 92).L(ix + iw + 56, iy + 92).M(ix + iw + 50, iy + 92).L(ix + iw + 50, gy)
    sh.path(k, p); sh.dot(k, ix + iw + 50, gy)
    sh.text(k, ix + iw + 60, iy + 90, c_ref(r, 'D'), '', 't')


def c_div(sh, k, x0, top, vy, gy, sig, r):
    x = x0 + 130
    p = P(x, vy).L(x, vy + 20); zig_v(p, x, vy + 20, 30, 5, 3); p.L(x, sig); zig_v(p, x, sig, 30, 5, 3); p.L(x, gy)
    sh.path(k, p); sh.dot(k, x, vy); sh.dot(k, x, gy); sh.dot(k, x, sig)
    sh.text(k, x + 10, vy + 38, c_ref(r, 'R'), '', 't'); sh.text(k, x + 10, sig + 18, c_ref(r, 'R'), '', 't')
    # zener
    zx = x0 + 200
    p = P(x, sig).L(zx, sig).L(zx, sig + 20).M(zx - 7, sig + 20).L(zx + 7, sig + 20).L(zx, sig + 32).Z()
    p.M(zx - 9, sig + 32).L(zx + 7, sig + 32).L(zx + 9, sig + 36).M(zx, sig + 32).L(zx, gy)
    sh.path(k, p); sh.dot(k, zx, gy); sh.text(k, zx + 12, sig + 30, c_ref(r, 'D'), '', 't')
    sh.path(k, P(x0, sig).L(x0 + 30, sig).L(x0 + 30, sig + 60).L(x0 + 70, sig + 60))
    p = P(x0 + 70, sig + 60).L(x0 + 70, sig + 52).M(x0 + 70, sig + 52).L(x0 + 92, sig + 52).L(x0 + 92, sig + 68).L(x0 + 70, sig + 68).Z()
    p.M(x0 + 92, sig + 60).L(x0 + 110, sig + 60).L(x0 + 110, gy)
    sh.path(k, p); sh.text(k, x0 + 81, sig + 82, 'TP', 'c', 't')
    sh.path(k, P(zx, sig).L(x0 + 300, sig)); sh.dot(k, zx, sig)


def c_lc(sh, k, x0, top, vy, gy, sig, r):
    p = P(x0, sig).L(x0 + 60, sig)
    sh.path(k, p)
    for cx in (x0 + 60, x0 + 200):
        p = P(cx, sig).L(cx, sig + 34).M(cx - 10, sig + 34).L(cx + 10, sig + 34).M(cx - 10, sig + 41).A(14, cx + 10, sig + 41, 0)
        p.M(cx, sig + 39).L(cx, gy)
        sh.path(k, p); sh.dot(k, cx, sig); sh.dot(k, cx, gy)
        sh.text(k, cx + 14, sig + 32, c_ref(r, 'C'), '', 't')
    p = P(x0 + 60, sig).L(x0 + 92, sig)
    for q in range(5):
        p.A(7, x0 + 92 + 14 * (q + 1), sig, 1)
    p.L(x0 + 200, sig)
    sh.path(k, p)
    sh.text(k, x0 + 127, sig - 14, c_ref(r, 'L'), 'c', 't')
    p = P(x0 + 200, sig).L(x0 + 300, sig)
    sh.path(k, p)
    p = P(x0 + 250, sig).L(x0 + 250, sig - 40); p.rect(x0 + 238, sig - 72, 24, 32); p.M(x0 + 250, sig - 72).L(x0 + 250, vy)
    sh.path(k, p); sh.dot(k, x0 + 250, sig); sh.dot(k, x0 + 250, vy)
    sh.text(k, x0 + 266, sig - 52, 'FB', '', 't')


def c_bridge(sh, k, x0, top, vy, gy, sig, r):
    cx, cy, s = x0 + 100, sig, 44
    p = P(cx - s, cy).L(cx, cy - s).L(cx + s, cy).L(cx, cy + s).Z()
    sh.path(k, p)
    dio = P()
    for (ax, ay, bx, by) in [(cx - s, cy, cx, cy - s), (cx, cy + s, cx + s, cy), (cx - s, cy, cx, cy + s), (cx, cy - s, cx + s, cy)]:
        mx, my = (ax + bx) / 2, (ay + by) / 2
        dio.M(mx - 5, my - 5).L(mx + 5, my + 5)
    sh.path(k, dio)
    sh.text(k, cx, cy + 4, c_ref(r, 'BR'), 'c', 't')
    p = P(x0, sig).L(x0 + 20, sig).L(x0 + 20, cy - 70).L(cx - s - 20, cy - 70)
    sh.path(k, P(x0 + 20, sig).L(cx - s, cy))
    sh.path(k, P(cx, cy - s).L(cx, vy + 30).L(cx + 80, vy + 30))
    sh.path(k, P(cx, cy + s).L(cx, gy)); sh.dot(k, cx, gy)
    rx = cx + 80
    p = P().rect(rx, vy + 16, 50, 30); sh.path(k, p)
    sh.text(k, rx + 25, vy + 35, '7805', 'c', 'u')
    sh.path(k, P(rx + 25, vy + 46).L(rx + 25, gy)); sh.dot(k, rx + 25, gy)
    sh.path(k, P(rx + 50, vy + 30).L(rx + 80, vy + 30).L(rx + 80, vy)); sh.dot(k, rx + 80, vy)
    for xx in (cx + 50, rx + 70):
        p = P(xx, vy + 30).L(xx, sig + 20).M(xx - 9, sig + 20).L(xx + 9, sig + 20).M(xx - 9, sig + 26).L(xx + 9, sig + 26).M(xx, sig + 26).L(xx, gy)
        sh.path(k, p); sh.dot(k, xx, vy + 30); sh.dot(k, xx, gy)


CELLS = {'opamp': c_opamp, 'rc': c_rc, 'npn': c_npn, 'ic': c_ic, 'div': c_div, 'lc': c_lc, 'bridge': c_bridge}


# ---------------------------------------------------------------- assemble
TICK = 0.125  # global repaint grid (s): every change lands on it, ~8 repaints/s
HEAD, BASE = 'rgb(80,200,255)', 'rgb(132,150,184)'


def pc(t):
    return ('%.6f' % (t / CYCLE * 100)).rstrip('0').rstrip('.') + '%'


def st(n):
    return 'animation-timing-function:steps(%d,end)' % n


KF = ('@keyframes w{'
      '0%%{stroke-dashoffset:1;opacity:0;color:%(H)s;stroke-width:2.4;animation-timing-function:step-end}'
      '%(p1)s{stroke-dashoffset:1;opacity:1;color:%(H)s;stroke-width:2.4;%(s15)s}'
      '%(p2)s{stroke-dashoffset:0;opacity:1;color:%(H)s;stroke-width:2.4;%(s48)s}'
      '%(p3)s{stroke-dashoffset:0;opacity:1;color:%(B)s;stroke-width:1.3;animation-timing-function:step-end}'
      '%(p4)s{stroke-dashoffset:0;opacity:1;color:%(B)s;stroke-width:1.3;animation-timing-function:step-end}'
      '%(p5)s,100%%{stroke-dashoffset:0;opacity:0;color:%(B)s;stroke-width:1.3}}'
      '@keyframes f{0%%{opacity:1;display:inline;animation-timing-function:step-end}'
      '%(f1)s{opacity:1;display:inline;%(s256)s}'
      '%(f2)s{opacity:0;display:inline;animation-timing-function:step-end}'
      '%(f3)s,100%%{opacity:0;display:none}}') % dict(
    H=HEAD, B=BASE, p1=pc(TICK), p2=pc(2.0), p3=pc(8.0), p4=pc(476.0), p5=pc(476.125),
    s15=st(15), s48=st(48), s256=st(256), f1=pc(440), f2=pc(472), f3=pc(478))

STYLE = (
    ".sh>g>g{animation:w %ds linear infinite both;"
    "animation-delay:calc(var(--o) + sibling-index()*var(--s))}"
    "svg{stroke-width:1.3}path{fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1 2}"
    "circle{fill:currentColor}"
    "text{fill:currentColor;font:10px Consolas,ui-monospace,monospace;letter-spacing:.04em}"
    ".s{font-size:11px}.t{font-size:9px}.u{font-size:8px}.h{font-size:15px;font-weight:700;letter-spacing:.12em}"
    ".c{text-anchor:middle}.e{text-anchor:end}"
    "path.b{stroke-width:3.2}path.r{stroke-width:1}"
    ".sh{animation:f %ds linear infinite both}"
    "svg{color:rgb(132,150,184)}" % (CYCLE, CYCLE)
    + KF
)

# note: path.b / path.r widths are overridden during drawing by the keyframe; acceptable (bus reads as thick once settled)


def build(seed):
    sheets = []
    R = random.Random(seed)
    a = Sheet(0, 'SINGLE LINE DIAGRAM', 'E-001', random.Random(R.random())); sheet_sld(a)
    b = Sheet(1, 'MOTOR CONTROL SCHEMATIC', 'E-201', random.Random(R.random())); sheet_ladder(b)
    c = Sheet(2, 'SENSOR INTERFACE BOARD', 'E-501', random.Random(R.random())); sheet_elec(c)
    for s in (a, b, c):
        s.frame(3)
        # frame drawn first
        s.pens = dict([('frame', s.pens.pop('frame'))] + list(s.pens.items()))
        sheets.append(s)
    body = ''.join(s.svg() for s in sheets)
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d' preserveAspectRatio='xMaxYMax slice'>"
           "<style>%s</style>%s</svg>") % (W, H, STYLE, body)
    stats = {s.title: {k: len(v) for k, v in s.pens.items()} for s in sheets}
    return svg, stats


def to_uri(svg):
    out = []
    for ch in svg:
        if ch in '%#<>"\n\r\t' or ord(ch) > 126:
            out.append(urllib.parse.quote(ch, safe=''))
        else:
            out.append(ch)
    return 'data:image/svg+xml,' + ''.join(out)


if __name__ == '__main__':
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    svg, stats = build(seed)
    uri = to_uri(svg)
    open(os.path.join(OUT, 'electro.svg'), 'w', encoding='utf8').write(svg)
    open(os.path.join(OUT, 'electro.uri.txt'), 'w', encoding='utf8').write(uri)
    print(json.dumps(stats))
    print('svg chars', len(svg), 'uri chars', len(uri))
