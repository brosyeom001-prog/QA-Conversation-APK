"""Builds the Android launcher icons from icon-512.png (run by the GitHub workflow)."""
import os, shutil, sys
from PIL import Image, ImageDraw

SRC = 'icon-512.png'
RES = sys.argv[1] if len(sys.argv) > 1 else 'android/app/src/main/res'
BG = '#4338ca'

src = Image.open(SRC).convert('RGBA')

# 1) remove Capacitor's default launcher icon files
for d in os.listdir(RES):
    p = os.path.join(RES, d)
    if d.startswith('mipmap-') and os.path.isdir(p):
        for f in os.listdir(p):
            if f.startswith('ic_launcher'):
                os.remove(os.path.join(p, f))
shutil.rmtree(os.path.join(RES, 'mipmap-anydpi-v26'), ignore_errors=True)
for rel in ('drawable-v24/ic_launcher_foreground.xml', 'drawable/ic_launcher_background.xml',
            'values/ic_launcher_background.xml'):
    f = os.path.join(RES, rel)
    if os.path.exists(f):
        os.remove(f)

# 2) legacy square + round icons
for name, px in (('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)):
    d = os.path.join(RES, 'mipmap-' + name)
    os.makedirs(d, exist_ok=True)
    im = src.resize((px, px), Image.LANCZOS)
    im.save(os.path.join(d, 'ic_launcher.png'))
    big = src.resize((px * 4, px * 4), Image.LANCZOS)
    mask = Image.new('L', (px * 4, px * 4), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, px * 4 - 1, px * 4 - 1], fill=255)
    big.putalpha(mask)
    big.resize((px, px), Image.LANCZOS).save(os.path.join(d, 'ic_launcher_round.png'))

# 3) adaptive icon: solid background + foreground drawn inside the safe zone
S = 432 * 4
fg = Image.new('RGBA', (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(fg)
k = 0.8          # content scale (adaptive safe zone)
def X(v): return S * (0.5 + (v - 0.5) * k)
def Y(v): return S * (0.5 + (v - 0.57) * k)   # content centre is at y = 0.57 of the icon
d.rounded_rectangle([X(0.2), Y(0.24), X(0.8), Y(0.76)], radius=S * 0.07 * k, fill='white')
d.polygon([(X(0.43), Y(0.36)), (X(0.43), Y(0.64)), (X(0.68), Y(0.5))], fill='#4f46e5')
d.ellipse([X(0.36), Y(0.80), X(0.46), Y(0.90)], fill='#00e5ff')
d.ellipse([X(0.54), Y(0.80), X(0.64), Y(0.90)], fill='#ffd740')
os.makedirs(os.path.join(RES, 'drawable-nodpi'), exist_ok=True)
fg.resize((432, 432), Image.LANCZOS).save(os.path.join(RES, 'drawable-nodpi', 'qac_icon_fg.png'))

os.makedirs(os.path.join(RES, 'values'), exist_ok=True)
open(os.path.join(RES, 'values', 'qac_icon_bg.xml'), 'w').write(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="qac_icon_bg">%s</color>\n</resources>\n' % BG)
os.makedirs(os.path.join(RES, 'mipmap-anydpi-v26'), exist_ok=True)
xml = ('<?xml version="1.0" encoding="utf-8"?>\n'
       '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
       '    <background android:drawable="@color/qac_icon_bg"/>\n'
       '    <foreground android:drawable="@drawable/qac_icon_fg"/>\n'
       '</adaptive-icon>\n')
for n in ('ic_launcher.xml', 'ic_launcher_round.xml'):
    open(os.path.join(RES, 'mipmap-anydpi-v26', n), 'w').write(xml)
print('Launcher icons written to', RES)
