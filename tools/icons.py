"""Builds the icon font inside the program from the SVG files in assets/icons.

    python3 tools/icons.py                    writes app/icons_data.blood (needs fontTools)
    python3 tools/icons.py FLUENT PHOSPHOR    first copies the icons tools/icons.txt names from unpacked
                                              @fluentui/svg-icons and @phosphor-icons/core packages; the
                                              second can be left out if those are already there

Each icon is up to three glyphs in the private use areas, its lines, 0x1000 further the part of it that
has a color, and 0xe2000 further a second color under both: the usual drawings from U+E000, the large ones from U+E800. The outlines
are CFF, which FreeType draws without reshaping them.
"""
import base64, io, os, re, shutil, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import own_icons

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
store = os.path.join(root, 'assets', 'icons')
rows, large = [], set()
for line in open(os.path.join(root, 'tools', 'icons.txt')):
    if line.strip() and not line.startswith('#'):
        key, name = line.split()
        if name.endswith('!'):
            name = name[:-1]
            large.add(name)
        rows.append((key, name))
names = sorted({n for _, n in rows})
large = sorted(large)
def own(n): return n[0] == '*'
def ph(n): return n.startswith('ph:')
have = set(os.listdir(os.path.join(sys.argv[1], 'icons') if len(sys.argv) > 1 else store))
def sized(n, big):
    """The file of an icon without its ending, in the best size there is."""
    n = n.removeprefix('flip:')
    if ph(n): return n[3:]
    for z in (28, 32, 24, 20) if big else (20, 24, 16):
        if f'{n}_{z}_regular.svg' in have: return f'{n}_{z}'
    sys.exit(f'there is no icon called {n}')
def file_of(n, big): return sized(n, big) + ('.svg' if ph(n) else '_regular.svg')
if len(sys.argv) > 1:
    wanted = {(file_of(n, b), ph(n)) for some, b in ((names, False), (large, True)) for n in some if not own(n)}
    for f in os.listdir(store):
        if f.endswith('.svg') and f not in {w[0] for w in wanted}: os.remove(os.path.join(store, f))
    for f, other in wanted:
        if not other: shutil.copyfile(os.path.join(sys.argv[1], 'icons', f), os.path.join(store, f))
        elif len(sys.argv) > 2: shutil.copyfile(os.path.join(sys.argv[2], 'assets', 'regular', f), os.path.join(store, f))

tints = {}
for line in open(os.path.join(root, 'tools', 'tints.txt')):
    if line.strip() and not line.startswith('#'):
        n, color, *parts = line.split()
        tints.setdefault(n, []).append((color, parts))

EM = 1000

def parts_of(ds):
    """Each closed line of some paths by itself, as pen calls."""
    out = []
    for d in ds:
        pen = RecordingPen()
        parse_path(d, pen)
        for call in pen.value:
            if call[0] == 'moveTo': out.append([])
            out[-1].append(call)
    return out

def both(name, big):
    """Lines of an icon, its colored layers from the top down, and the side of its square."""
    if own(name):
        front, back = own_icons.drawn(name[1:], 10 if big else 13)
        return parts_of([front]), [(tints.get(name, [('soft',)])[0][0], parts_of([back]))] if back else [], 256
    text = open(os.path.join(store, file_of(name, big))).read()
    side = float(re.search(r'viewBox="0 0 ([\d.]+)', text).group(1))
    all = parts_of(re.findall(r'\bd="([^"]*)"', text))
    layers = tints.get(sized(name, big), [])
    gone = {p for _, some in layers for p in some}
    lines = [p for i, p in enumerate(all) if str(i) not in gone]
    return lines, [(color, [q for p in some for q in (parts_of([p[2:]]) if p[0] == 'd' else [all[int(p)]])]) for color, some in layers if color != 'none'], side

def glyph(parts, side=1, flip=False):
    pen = T2CharStringPen(EM, None)
    k = EM / side
    to = TransformPen(pen, (-k if flip else k, 0, 0, -k, EM if flip else 0, EM))
    for p in parts:
        for call, points in p: getattr(to, call)(*points)
    return pen.getCharString()

glyphs, cmap, shapes = ['.notdef'], {}, {'.notdef': glyph([])}
colored = []
for base, some, big in ((0xE000, names, False), (0xE800, large, True)):
    for i, n in enumerate(some):
        front, layers, side = both(n, big)
        if layers: colored.append('|'.join([str(base + i)] + [c for c, _ in layers]))
        for code, d in ((base + i, front), *((base + i + up, l[1]) for up, l in zip((0x1000, 0xe2000), layers))):
            g = f'i{code:x}'
            glyphs.append(g)
            cmap[code] = g
            shapes[g] = glyph(d, side, n.startswith('flip:'))

b = FontBuilder(EM, isTTF=False)
b.setupGlyphOrder(glyphs)
b.setupCharacterMap(cmap)
b.setupCFF('RedlineIcons', {'FullName': 'Redline Icons'}, shapes, {})
b.setupHorizontalMetrics({g: (EM, 0) for g in glyphs})
b.setupHorizontalHeader(ascent=EM, descent=0, lineGap=0)
b.setupNameTable({'familyName': 'Redline Icons', 'styleName': 'Regular'})
b.setupOS2(sTypoAscender=EM, sTypoDescender=0, sTypoLineGap=0, usWinAscent=EM, usWinDescent=0, sCapHeight=EM)
b.setupPost(keepGlyphNames=False)
b.font['head'].created = b.font['head'].modified = 0
b.font.recalcTimestamp = False
out = io.BytesIO()
b.font.save(out)
data = base64.b64encode(out.getvalue()).decode()

at = {n: 0xE000 + i for i, n in enumerate(names)}
big = {n: 0xE800 + i for i, n in enumerate(large)}
table = '\n'.join(f'{k}|{at[n]}|{big.get(n, 0)}' for k, n in rows)
with open(os.path.join(root, 'app', 'icons_data.blood'), 'w') as f:
    f.write('/// Made by tools/icons.py from assets/icons; change those instead of this file.\nnamespace app\n\n')
    f.write('/// What each command shows: its id, then the small and the large glyph in the icon font.\n')
    f.write(f'pub const ICON_TABLE: str = "\n{table}\n"\n\n')
    f.write('/// The color of each glyph that has one.\n')
    f.write('pub const ICON_TINTS: str = "' + ' '.join(colored) + '"\n\n')
    f.write(f'pub const ICON_FONT: str = "{data}"\n')
if os.environ.get('ICON_FONT_OUT'): open(os.environ['ICON_FONT_OUT'], 'wb').write(out.getvalue())
print(f'{len(names)} icons, {len(large)} of them large too; the font is {len(out.getvalue())} bytes')
