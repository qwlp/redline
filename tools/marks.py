"""Puts the colored icons for kinds of files inside the program.

    python3 tools/marks.py    writes app/marks_data.blood from assets/marks (needs rsvg-convert and Pillow)
"""
import base64, io, os, subprocess
from PIL import Image, ImageFilter

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
out = ['/// Made by tools/marks.py from assets/marks; change those instead of this file.\nnamespace app\n']
for name in ('document', 'sheet', 'slides'):
    png = subprocess.run(['rsvg-convert', '-w', '160', os.path.join(root, 'assets', 'marks', name + '.svg')], check=True, capture_output=True).stdout
    im = Image.open(io.BytesIO(png)).convert('RGBA')
    # Around the shape the color goes on, unseen, so that its edge doesn't darken when it is made smaller.
    around = Image.new('RGBA', im.size)
    for r in (12, 6, 3, 1):
        b = im.convert('RGBa').filter(ImageFilter.BoxBlur(r)).convert('RGBA')
        around.paste(b.convert('RGB'), mask=b.getchannel('A').point(lambda a: 255 if a > 8 else 0))
    around.paste(im.convert('RGB'), mask=im.getchannel('A').point(lambda a: 255 if a > 128 else 0))
    around.putalpha(im.getchannel('A'))
    b = io.BytesIO(); around.save(b, 'PNG', optimize=True)
    out.append(f'pub const MARK_{name.upper()}: str = "{base64.b64encode(b.getvalue()).decode()}"\n')
    print(name, len(b.getvalue()), 'bytes')
open(os.path.join(root, 'app', 'marks_data.blood'), 'w').write('\n'.join(out))
