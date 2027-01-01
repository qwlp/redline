"""Puts the icon, the launcher entry, the licenses and the version inside the program.

    python3 tools/bundle.py            writes app/bundle_data.blood
    python3 tools/bundle.py --check    fails if that file is out of date
"""
import os, re, sys

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def read(*p): return open(os.path.join(root, *p), encoding='utf-8').read()
def quoted(t): return '"' + t.replace('\\', '\\\\').replace('"', '\\"').replace('$', '$$') + '"'

parts = [
    ('Redline', 'LICENSE'),
    ("Blood's window toolkit", 'assets/licences/blood-ui.txt'),
    ('GridCraft (the spreadsheet follows it)', 'assets/licences/gridcraft-MIT.txt'),
    ('DeckCraft (the slides follow it)', 'assets/licences/deckcraft-MIT.txt'),
    ('Fluent UI System Icons, from Microsoft', 'assets/licences/fluent-ui-system-icons.txt'),
    ('Phosphor icons', 'assets/licences/phosphor-icons.txt'),
    ('wgpu-native (MIT or Apache 2.0)', 'assets/licences/wgpu-native-MIT.txt'),
    ('wgpu-native, Apache 2.0', 'assets/licences/wgpu-native-APACHE.txt'),
    ('Khmer words', 'assets/khmer-words-license.txt'),
    ('English words', 'assets/english-words-license.txt'),
]
rule = '=' * 78
licences = '\n'.join(f'{rule}\n{name}\n{rule}\n\n{read(path).strip()}\n' for name, path in parts)
version = re.search(r'version: "([^"]+)"', read('package.blood')).group(1)
out = f'''/// Made by tools/bundle.py from package.blood and assets; change those instead of this file.
namespace app

pub const VERSION: str = {quoted(version)}

/// The icon, as an SVG file.
pub const ICON: str = {quoted(read('assets/redline.svg'))}

/// The entry in the app launcher.
pub const ENTRY: str = {quoted(read('assets/redline.desktop'))}

/// The licenses of everything inside the program.
pub const LICENCES: str = {quoted(licences)}
'''
if '--check' in sys.argv:
    try: same = read('app/bundle_data.blood') == out
    except FileNotFoundError: same = False
    if not same: sys.exit('app/bundle_data.blood is out of date')
else:
    open(os.path.join(root, 'app', 'bundle_data.blood'), 'w', encoding='utf-8').write(out)
