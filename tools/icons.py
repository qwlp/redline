"""Builds the icon font inside the program from the SVG files in assets/icons.

    python3 tools/icons.py            writes app/icons_data.blood (needs fontTools)
    python3 tools/icons.py PACKAGE    first copies the icons tools/icons.txt names from an unpacked
                                      @phosphor-icons/core package

Each icon is two glyphs in the private use area, its lines and 0x1000 further the soft shape behind
them, which may be empty: the usual drawings from U+E000, the lighter ones for large buttons from
U+E800. The outlines are CFF, which FreeType draws without reshaping them.
"""
import base64, io, os, re, shutil, sys
from fontTools.fontBuilder import FontBuilder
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
# Letters, lines and arrows are better without a shape behind them.
BARE = {'check', 'x', 'plus', 'minus', 'hash', 'dots-three', 'function', 'pi', 'radical', 'repeat', 'code', 'sort-ascending', 'swap', 'wave-sine', 'cursor-text', 'line-vertical', 'percent', 'sort-descending', 'hash', 'caret-right'}
def usual(n): return 'regular' if n in BARE or re.match('text-|caret-|list|arrow', n) and n != 'arrow-square-out' else 'duotone'
def file_of(n): return n + {'regular': '', 'duotone': '-duotone'}[usual(n)] + '.svg'
wanted = {file_of(n): usual(n) for n in names if n[0] != '*'} | {f'{n}-light.svg': 'light' for n in large if n[0] != '*'}
if len(sys.argv) > 1:
    for f in os.listdir(store):
        if f.endswith('.svg') and f not in wanted:
            os.remove(os.path.join(store, f))
    for f, kind in wanted.items():
        shutil.copyfile(os.path.join(sys.argv[1], 'assets', kind, f), os.path.join(store, f))

EM = 1000

def paths(file):
    """The lines and the soft shape of a file."""
    front = back = ''
    for tag in re.findall(r'<path[^>]*>', open(os.path.join(store, file)).read()):
        d = re.search(r'\bd="([^"]*)"', tag).group(1)
        if 'opacity=' in tag: back += d
        else: front += d
    return front, back

def both(name, big):
    if name[0] == '*': return own_icons.drawn(name[1:], 12 if big else 16)
    front, back = paths(file_of(name))
    return (paths(f'{name}-light.svg')[0] if big else front), back

def glyph(d):
    pen = T2CharStringPen(EM, None)
    k = EM / 256
    if d: parse_path(d, TransformPen(pen, (k, 0, 0, -k, 0, EM)))
    return pen.getCharString()

glyphs, cmap, shapes = ['.notdef'], {}, {'.notdef': glyph('')}
for base, some, big in ((0xE000, names, False), (0xE800, large, True)):
    for i, n in enumerate(some):
        for code, d in zip((base + i, base + i + 0x1000), both(n, big)):
            g = f'i{code:x}'
            glyphs.append(g)
            cmap[code] = g
            shapes[g] = glyph(d)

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
if os.environ.get('ICON_FONT_OUT'): open(os.environ['ICON_FONT_OUT'], 'wb').write(out.getvalue())
print(f'{len(names)} icons, {len(large)} of them large too; the font is {len(out.getvalue())} bytes')
