"""Builds the icon font inside the program from the SVG files in assets/icons.

    python3 tools/icons.py            writes app/icons_data.blood (needs fontTools)
    python3 tools/icons.py PACKAGE    first copies the icons tools/icons.txt names from an unpacked
                                      @fluentui/svg-icons package

Each icon is one glyph in the private use area: the 20-point drawings from U+E000, the 24-point ones,
for large buttons, from U+E800. The outlines are CFF, which FreeType draws without reshaping them.
"""
import base64, io, os, shutil, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import SVGPath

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
source = os.path.join(sys.argv[1], 'icons') if len(sys.argv) > 1 else store

def big_size(name):
    """Not every icon was drawn at 24 points."""
    return next(z for z in (24, 28, 32, 20) if os.path.exists(os.path.join(source, f'{name}_{z}_regular.svg')))

size_of = {n: big_size(n) for n in large}
wanted = [f'{n}_20_regular.svg' for n in names] + [f'{n}_{size_of[n]}_regular.svg' for n in large if size_of[n] != 20]
if len(sys.argv) > 1:
    os.makedirs(store, exist_ok=True)
    for f in os.listdir(store):
        if f.endswith('.svg') and f not in wanted:
            os.remove(os.path.join(store, f))
    for f in wanted:
        shutil.copyfile(os.path.join(source, f), os.path.join(store, f))

EM = 1000
glyphs, cmap = ['.notdef'], {}
shapes = {}

def drawn(file, size):
    pen = T2CharStringPen(EM, None)
    k = EM / size
    SVGPath(os.path.join(store, file)).draw(TransformPen(pen, (k, 0, 0, -k, 0, EM)))
    return pen.getCharString()

shapes['.notdef'] = T2CharStringPen(EM, None).getCharString()
for base, some in ((0xE000, names), (0xE800, large)):
    for i, n in enumerate(some):
        size = 20 if base == 0xE000 else size_of[n]
        g = f'i{base + i:x}'
        glyphs.append(g)
        cmap[base + i] = g
        shapes[g] = drawn(f'{n}_{size}_regular.svg', size)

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
    f.write(f'pub const ICON_FONT: str = "{data}"\n')
print(f'{len(names)} icons, {len(large)} of them large too; the font is {len(out.getvalue())} bytes')
