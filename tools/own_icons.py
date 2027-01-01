"""Icons a word processor needs that the icon sets don't have, drawn for this project on the same grid
of 256 with the same line: 16 wide, or 12 for the large ones. Each gives its lines and the soft
shape behind them, as SVG paths."""
import math

class Pen:
    def __init__(self, w): self.w, self.d, self.b = w, [], []
    def line(self, x1, y1, x2, y2):
        r = self.w / 2; a = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(a) * r, math.cos(a) * r
        self.d.append(f'M{x1-nx:.2f},{y1-ny:.2f}L{x2-nx:.2f},{y2-ny:.2f}A{r},{r},0,0,1,{x2+nx:.2f},{y2+ny:.2f}L{x1+nx:.2f},{y1+ny:.2f}A{r},{r},0,0,1,{x1-nx:.2f},{y1-ny:.2f}Z')
        return self
    def path(self, *p):
        for a, b in zip(p, p[1:]): self.line(*a, *b)
        return self
    def round(self, x, y, w, h, r, turn=1):
        if turn: return f'M{x+r:.2f},{y:.2f}H{x+w-r:.2f}A{r},{r},0,0,1,{x+w:.2f},{y+r:.2f}V{y+h-r:.2f}A{r},{r},0,0,1,{x+w-r:.2f},{y+h:.2f}H{x+r:.2f}A{r},{r},0,0,1,{x:.2f},{y+h-r:.2f}V{y+r:.2f}A{r},{r},0,0,1,{x+r:.2f},{y:.2f}Z'
        return f'M{x+r:.2f},{y:.2f}A{r},{r},0,0,0,{x:.2f},{y+r:.2f}V{y+h-r:.2f}A{r},{r},0,0,0,{x+r:.2f},{y+h:.2f}H{x+w-r:.2f}A{r},{r},0,0,0,{x+w:.2f},{y+h-r:.2f}V{y+r:.2f}A{r},{r},0,0,0,{x+w-r:.2f},{y:.2f}Z'
    def box(self, x, y, w, h, r=8):
        k = self.w / 2
        self.d.append(self.round(x - k, y - k, w + 2 * k, h + 2 * k, r + k) + self.round(x + k, y + k, w - 2 * k, h - 2 * k, max(r - k, 1), 0))
        return self
    def soft(self, x, y, w, h, r=6): self.b.append(self.round(x, y, w, h, r)); return self
    def dot(self, x, y, r=None): r = r or self.w * .75; self.d.append(self.round(x - r, y - r, 2 * r, 2 * r, r)); return self
    def lines(self, *rows):
        for x1, x2, y in rows: self.line(x1, y, x2, y)
        return self
    def tip(self, x, y, way, k=24):
        dx, dy = {'u': (0, 1), 'd': (0, -1), 'l': (1, 0), 'r': (-1, 0)}[way]
        s = [(x + dx * k + dy * k, y + dy * k + dx * k), (x, y), (x + dx * k - dy * k, y + dy * k - dx * k)]
        return self.path(*s)
    def page(self): return self.box(48, 32, 160, 192)
    def grid(self): return self.box(32, 48, 192, 160)
    def letter(self, x1, x2, top, low):
        m = (x1 + x2) / 2; k = (low - top) * .64; f = .64 * (m - x1)
        return self.path((x1, low), (m, top), (x2, low)).line(m - f, top + k, m + f, top + k)

def logo(p):
    """The app's own mark, as in assets/redline.svg: a drop with a W cut out of it."""
    w = Pen(24).path((80, 131), (104, 205), (128, 148), (152, 205), (176, 131))
    p.b.append('M128 7C111 46 39 106 39 163C39 212 78 249 128 249S217 212 217 163C217 106 145 46 128 7Z')
    p.d.extend(w.d)
    return p

def thick(p, w): p.w = w; return p

def ring(p, x, y, r):
    k = p.w / 2
    p.d.append(p.round(x - r - k, y - r - k, 2 * (r + k), 2 * (r + k), r + k) + p.round(x - r + k, y - r + k, 2 * (r - k), 2 * (r - k), r - k, 0))
    return p

def colored(p, *points):
    """Lines in the color of the icon."""
    p.b.extend(Pen(p.w + 2).path(*points).d)
    return p

def cut(p):
    p.path((76, 30), (160, 172)).path((180, 30), (96, 172))
    q = ring(ring(Pen(p.w + 1), 78, 196, 28), 178, 196, 28)
    p.b.extend(q.d)
    return p

I = {
    'launch': lambda p: p.path((56, 168), (56, 56), (168, 56)).line(112, 112, 200, 200).path((200, 128), (200, 200), (128, 200)),
    'logo': logo,
    'down': lambda p: thick(p, 22).path((60, 98), (128, 166), (196, 98)),
    'cut': cut,
    'struck': lambda p: ring(ring(p, 82, 160, 32), 174, 160, 32).line(114, 126, 114, 194).line(142, 70, 142, 194).line(26, 138, 230, 138),
    'borders': lambda p: [p.box(38, 38, 180, 180, 22)] + [p.dot(*q, 7) for k in range(72, 200, 28) for q in {(k, 128), (128, k)}],
    'outdent': lambda p: colored(p.lines((28, 136, 68), (28, 108, 128), (28, 136, 188)), (228, 84), (176, 128), (228, 172)),
    'indent': lambda p: colored(p.lines((120, 228, 68), (148, 228, 128), (120, 228, 188)), (28, 84), (80, 128), (28, 172)),
    'copy': lambda p: p.box(88, 28, 124, 156, 18).path((56, 60), (48, 72), (48, 212), (60, 226), (168, 226)),
    'special': lambda p: colored(p.lines((60, 228, 60), (124, 228, 128), (124, 228, 196)), (28, 108), (72, 152), (28, 196)),
    'pilcrow': lambda p: p.path(*[(108 - 46 * math.sin(math.pi * i / 12), 90 - 46 * math.cos(math.pi * i / 12)) for i in range(13)], (136, 136)).path((136, 212), (136, 44)).path((172, 212), (172, 44)).line(108, 44, 196, 44),
    'line-spacing': lambda p: p.line(56, 48, 56, 208).tip(56, 48, 'u').tip(56, 208, 'd').lines((120, 224, 64), (120, 224, 128), (120, 224, 192)),
    'space-before': lambda p: p.line(128, 32, 128, 88).tip(128, 88, 'd').lines((40, 216, 128), (40, 216, 168), (40, 168, 208)),
    'space-after': lambda p: p.line(128, 224, 128, 168).tip(128, 168, 'u').lines((40, 216, 48), (40, 216, 88), (40, 168, 128)),
    'multilevel': lambda p: p.dot(44, 64).dot(84, 128).dot(124, 192).lines((80, 216, 64), (120, 216, 128), (160, 216, 192)),
    'letter-a': lambda p: p.letter(56, 200, 48, 208),
    'grow': lambda p: p.letter(28, 156, 64, 208).path((172, 88), (200, 56), (228, 88)),
    'shrink': lambda p: p.letter(40, 144, 88, 208).path((172, 56), (200, 88), (228, 56)),
    'letter-glow': lambda p: p.soft(72, 60, 112, 148, 40).letter(56, 200, 48, 208).line(216, 40, 216, 80).line(196, 60, 236, 60),
    'letter-box': lambda p: p.box(40, 40, 176, 176).letter(88, 168, 80, 176),
    'double-underline': lambda p: p.path((72, 40), (72, 112), (92, 144), (128, 156), (164, 144), (184, 112), (184, 40)).lines((64, 192, 188), (64, 192, 220)),
    'merge-cells': lambda p: p.soft(36, 96, 184, 64).grid().lines((32, 224, 96), (32, 224, 160)).line(128, 48, 128, 96).line(128, 160, 128, 208),
    'split-cells': lambda p: p.soft(36, 96, 184, 64).grid().lines((32, 224, 96), (32, 224, 160)).line(128, 104, 128, 116).line(128, 140, 128, 152),
    'split-table': lambda p: p.box(32, 32, 192, 72).box(32, 152, 192, 72).line(128, 32, 128, 104).line(128, 152, 128, 224).soft(36, 36, 184, 64),
    'row-delete': lambda p: p.box(32, 40, 192, 64).soft(36, 44, 184, 56).line(100, 148, 156, 204).line(156, 148, 100, 204),
    'column-delete': lambda p: p.box(40, 32, 64, 192).soft(44, 36, 56, 184).line(148, 100, 204, 156).line(204, 100, 148, 156),
    'cell-delete': lambda p: p.grid().line(128, 48, 128, 208).line(32, 128, 224, 128).soft(132, 132, 88, 72),
    'table-row': lambda p: p.grid().soft(36, 96, 184, 60).lines((32, 224, 96), (32, 224, 160)),
    'table-column': lambda p: p.grid().soft(96, 52, 64, 152).line(96, 48, 96, 208).line(160, 48, 160, 208),
    'table-cell': lambda p: p.grid().soft(100, 100, 56, 56).lines((32, 224, 100), (32, 224, 156)).line(100, 48, 100, 208).line(156, 48, 156, 208),
    'table-head': lambda p: p.grid().soft(36, 52, 184, 48).lines((32, 224, 100), (32, 224, 156)).line(128, 100, 128, 208),
    'border-all': lambda p: p.box(40, 40, 176, 176).line(128, 40, 128, 216).line(40, 128, 216, 128),
    'border-outside': lambda p: p.box(40, 40, 176, 176).soft(44, 44, 168, 168).dot(128, 128, 8).dot(128, 92, 8).dot(128, 164, 8).dot(92, 128, 8).dot(164, 128, 8),
    'page-header': lambda p: p.page().soft(52, 36, 152, 44).line(48, 84, 208, 84),
    'page-footer': lambda p: p.page().soft(52, 176, 152, 44).line(48, 172, 208, 172),
    'page-margins': lambda p: p.page().soft(84, 68, 88, 120).line(84, 40, 84, 216).line(172, 40, 172, 216).line(56, 68, 200, 68).line(56, 188, 200, 188),
    'page-break': lambda p: p.path((56, 32), (56, 88), (200, 88), (200, 32)).path((56, 224), (56, 168), (200, 168), (200, 224)).soft(60, 32, 136, 52).lines((32, 56, 128), (96, 160, 128), (200, 224, 128)),
    'page-number': lambda p: p.page().soft(52, 36, 152, 184).path((108, 108), (132, 92), (132, 168)),
    'page-border': lambda p: p.page().soft(80, 64, 96, 128).box(80, 64, 96, 128, 4),
    'page-mark': lambda p: p.page().soft(52, 36, 152, 184).line(92, 164, 164, 92).line(92, 124, 124, 92).line(132, 164, 164, 132),
    'page-notes': lambda p: p.page().soft(52, 160, 152, 60).lines((84, 172, 76), (84, 172, 112), (48, 208, 156), (84, 132, 190)),
    'page-end': lambda p: p.page().soft(52, 36, 152, 56).lines((48, 208, 96), (84, 172, 132), (84, 172, 160), (84, 132, 188)),
    'page-full': lambda p: p.page().soft(52, 36, 152, 184).path((88, 148), (88, 108)).path((116, 108), (116, 148)).path((160, 108), (160, 148)).dot(138, 118, 8).dot(138, 140, 8),
    'orientation': lambda p: p.box(32, 40, 104, 152).soft(36, 44, 96, 144).path((168, 112), (224, 112), (224, 216), (104, 216)),
    'text-wrap': lambda p: p.box(92, 88, 72, 72).soft(96, 92, 64, 64).lines((32, 224, 48), (32, 60, 104), (196, 224, 104), (32, 60, 148), (196, 224, 148), (32, 224, 204)),
    'text-place': lambda p: p.box(40, 40, 84, 84).soft(44, 44, 76, 76).lines((160, 216, 56), (160, 216, 108), (40, 216, 164), (40, 216, 208)),
    'text-inline': lambda p: p.box(88, 80, 80, 88).soft(92, 84, 72, 80).lines((32, 56, 168), (200, 224, 168), (32, 224, 212)),
    'drop-cap': lambda p: p.soft(36, 44, 88, 96).letter(40, 120, 48, 136).lines((156, 216, 56), (156, 216, 96), (156, 216, 136), (40, 216, 176), (40, 168, 212)),
    'text-down': lambda p: p.line(64, 40, 64, 216).line(112, 40, 112, 216).line(184, 40, 184, 208).tip(184, 216, 'd', 28),
    'caption': lambda p: p.box(40, 40, 176, 120).soft(44, 44, 168, 112).path((56, 144), (100, 96), (136, 132), (160, 108), (200, 148)).line(72, 204, 184, 204),
    'columns-text': lambda p: p.lines((40, 108, 56), (40, 108, 104), (40, 108, 152), (40, 108, 200), (148, 216, 56), (148, 216, 104), (148, 216, 152), (148, 216, 200)),
    'justify-wide': lambda p: p.lines((40, 216, 64), (72, 184, 128), (40, 216, 192)).dot(48, 128, 8).dot(208, 128, 8),
    'first-line': lambda p: p.soft(36, 44, 184, 40).lines((40, 216, 64)).dot(48, 128, 8).dot(96, 128, 8).dot(144, 128, 8).dot(48, 192, 8).dot(96, 192, 8),
    'hanging': lambda p: p.lines((40, 216, 56), (104, 216, 104), (104, 216, 152), (104, 216, 200)).tip(72, 152, 'r', 28),
    'compare': lambda p: p.box(32, 40, 80, 176).box(144, 40, 80, 176).soft(148, 44, 72, 168).lines((56, 88, 88), (168, 200, 88), (56, 88, 128), (168, 200, 168)),
}

def curve(f, n=24): return [f(i / n) for i in range(n + 1)]
def oval(cx, cy, rx, ry): return curve(lambda u: (cx + rx * math.cos(2 * math.pi * u), cy + ry * math.sin(2 * math.pi * u)), 40)
def star(n, far, near): return [(128 + r * math.sin(math.pi * i / n), 128 - r * math.cos(math.pi * i / n)) for i in range(2 * n + 1) for r in [near if i % 2 else far]]
def rows(p, step):
    y = 128 - step * 1.5
    while y <= 128 + step * 1.5 + 1: p.line(40, y, 216, y); y += step
    return p
def key(p, x, y, w, h, *cut): return p.box(32, 40, 192, 176).soft(x, y, w, h).line(*cut)
def margins(p, m): return p.page().soft(48 + m, 32 + m, 160 - 2 * m, 192 - 2 * m).lines(*[(56 + m, 200 - m, y) for y in (100, 128, 156)])
def brace(p, k):
    x = lambda d: 128 + k * d
    return p.path((x(32), 36), (x(8), 44), (x(0), 64), (x(0), 104), (x(-8), 120), (x(-28), 128), (x(-8), 136), (x(0), 152), (x(0), 192), (x(8), 212), (x(32), 220))
def edges(p, on):
    for i in range(5):
        for j in range(5):
            if i % 4 == 0 or j % 4 == 0 or i == 2 or j == 2: p.dot(48 + 40 * i, 48 + 40 * j, 7)
    side = {'top': (48, 48, 208, 48), 'bottom': (48, 208, 208, 208), 'left': (48, 48, 48, 208), 'right': (208, 48, 208, 208), 'mid': (48, 128, 208, 128), 'half': (128, 48, 128, 208)}
    for s in on.split(): p.line(*side[s])
    return p

I |= {
    'text-across': lambda p: p.lines((40, 216, 64), (40, 216, 112), (40, 192, 184)).tip(208, 184, 'r', 28),
    'text-up': lambda p: p.line(64, 40, 64, 216).line(112, 40, 112, 216).line(184, 48, 184, 216).tip(184, 40, 'u', 28),
    'gap-none': lambda p: rows(p, 32), 'gap-tight': lambda p: rows(p, 40), 'gap-usual': lambda p: rows(p, 48), 'gap-open': lambda p: rows(p, 58),
    'gap-double': lambda p: p.lines((40, 216, 40), (40, 216, 128), (40, 216, 216)),
    'chart-column-stacked': lambda p: p.line(32, 208, 224, 208).box(56, 96, 48, 112, 4).box(152, 48, 48, 160, 4).lines((56, 104, 152), (152, 200, 128)).soft(60, 152, 40, 52).soft(156, 128, 40, 76),
    'chart-bar-stacked': lambda p: p.line(48, 32, 48, 224).box(48, 56, 112, 48, 4).box(48, 152, 160, 48, 4).line(104, 56, 104, 104).line(128, 152, 128, 200).soft(52, 60, 52, 40).soft(52, 156, 76, 40),
    'chart-area': lambda p: p.path((32, 208), (224, 208), (224, 72), (160, 128), (96, 80), (32, 144), (32, 208)).soft(40, 144, 176, 60),
    'chart-area-stacked': lambda p: p.path((32, 208), (224, 208), (224, 48), (160, 96), (96, 56), (32, 112), (32, 208)).path((32, 168), (96, 128), (160, 160), (224, 120)).soft(40, 164, 176, 40),
    'key-below': lambda p: key(p, 36, 164, 184, 48, 32, 160, 224, 160), 'key-above': lambda p: key(p, 36, 44, 184, 48, 32, 96, 224, 96),
    'key-left': lambda p: key(p, 36, 44, 56, 168, 96, 40, 96, 216), 'key-right': lambda p: key(p, 164, 44, 56, 168, 160, 40, 160, 216),
    'wrap-between': lambda p: p.box(88, 92, 80, 72).soft(92, 96, 72, 64).lines((32, 224, 48), (32, 224, 208)),
    'frame-white': lambda p: p.box(32, 40, 192, 176).box(64, 72, 128, 112, 4).soft(68, 76, 120, 104),
    'frame-thick': lambda p: p.box(36, 44, 184, 168).box(48, 56, 160, 144, 4).box(56, 64, 144, 128, 2),
    'frame-shadow': lambda p: p.box(36, 44, 160, 144).soft(40, 48, 152, 136).path((72, 220), (228, 220), (228, 80)),
    'shape-rounded': lambda p: p.box(32, 56, 192, 144, 48).soft(36, 60, 184, 136, 44),
    'shape-ellipse': lambda p: p.path(*oval(128, 128, 100, 68)).soft(56, 80, 144, 96, 46),
    'shape-right-triangle': lambda p: p.path((48, 40), (48, 208), (216, 208), (48, 40)).soft(56, 136, 72, 68),
    'shape-trapezoid': lambda p: p.path((80, 64), (176, 64), (224, 192), (32, 192), (80, 64)).soft(76, 68, 104, 120),
    'shape-cross': lambda p: p.path((96, 40), (160, 40), (160, 96), (216, 96), (216, 160), (160, 160), (160, 216), (96, 216), (96, 160), (40, 160), (40, 96), (96, 96), (96, 40)).soft(100, 44, 56, 168),
    'shape-star8': lambda p: p.path(*star(8, 100, 66)).soft(80, 80, 96, 96, 44),
    'shape-chevron': lambda p: p.path((48, 56), (144, 56), (212, 128), (144, 200), (48, 200), (112, 128), (48, 56)).soft(116, 64, 40, 128),
    'shape-line': lambda p: p.line(48, 208, 208, 48),
    'shape-ring': lambda p: p.path(*oval(128, 128, 96, 96)).path(*oval(128, 128, 48, 48)),
    'shape-brace-left': lambda p: brace(p, 1), 'shape-brace-right': lambda p: brace(p, -1),
    'bend-arch': lambda p: p.path(*curve(lambda u: (128 - 96 * math.cos(math.pi * u), 176 - 96 * math.sin(math.pi * u)))),
    'bend-bulge': lambda p: p.path(*curve(lambda u: (32 + 192 * u, 96 - 48 * math.sin(math.pi * u)))).path(*curve(lambda u: (32 + 192 * u, 160 + 48 * math.sin(math.pi * u)))),
    'bend-fade': lambda p: p.path((40, 48), (216, 100), (216, 156), (40, 208), (40, 48)).soft(48, 72, 72, 112),
    'columns-1': lambda p: p.lines(*[(56, 200, y) for y in (56, 104, 152, 200)]),
    'columns-2': lambda p: I['columns-text'](p),
    'columns-3': lambda p: p.lines(*[(x, x + 40, y) for x in (32, 108, 184) for y in (56, 104, 152, 200)]),
    'columns-4': lambda p: p.lines(*[(x, x + 22, y) for x in (28, 87, 146, 205) for y in (56, 104, 152, 200)]),
    'margin-narrow': lambda p: margins(p, 12), 'margin-medium': lambda p: margins(p, 24), 'margin-usual': lambda p: margins(p, 34), 'margin-wide': lambda p: margins(p, 48),
    'wide-1': lambda p: p.lines(*[(92, 164, y) for y in (56, 104, 152, 200)]), 'wide-2': lambda p: p.lines(*[(64, 192, y) for y in (56, 104, 152, 200)]),
    'wide-3': lambda p: p.lines(*[(32, 224, y) for y in (56, 104, 152, 200)]),
    'drop-margin': lambda p: p.soft(24, 44, 72, 88).letter(28, 92, 48, 128).lines(*[(128, 224, y) for y in (56, 96, 136, 176, 212)]),
    'table-striped': lambda p: p.soft(32, 40, 192, 40, 2).soft(32, 128, 192, 40, 2).lines((32, 224, 40), (32, 224, 84), (32, 224, 212)),
    'table-ruled': lambda p: p.lines((32, 224, 48), (32, 224, 96), (32, 224, 152), (32, 224, 208)),
    'table-boxed': lambda p: p.box(32, 48, 192, 160).soft(36, 52, 184, 44).line(32, 100, 224, 100),
    'table-solid': lambda p: p.box(32, 48, 192, 160).soft(36, 52, 184, 152).lines((32, 224, 100), (32, 224, 156)),
    'edge-box': lambda p: edges(p, 'top bottom left right'), 'edge-all': lambda p: edges(p, 'top bottom left right mid half'), 'edge-inside': lambda p: edges(p, 'mid half'),
    'edge-none': lambda p: edges(p, ''), 'edge-top': lambda p: edges(p, 'top'), 'edge-bottom': lambda p: edges(p, 'bottom'), 'edge-left': lambda p: edges(p, 'left'), 'edge-right': lambda p: edges(p, 'right'),
}

def drawn(name, w):
    p = Pen(w); I[name](p); return ''.join(p.d), ''.join(p.b)
