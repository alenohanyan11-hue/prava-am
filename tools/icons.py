"""Draw app icons (steering wheel on road-sign blue). Usage: py -I icons.py <app_dir>"""
import os, sys
from PIL import Image, ImageDraw

out = sys.argv[1]
BLUE, WHITE, AMBER = (11, 63, 143), (255, 255, 255), (255, 179, 0)

def icon(size, maskable=False):
    s = 4 * size  # supersample
    im = Image.new('RGB', (s, s), BLUE)
    d = ImageDraw.Draw(im)
    c = s / 2
    r = s * (0.30 if maskable else 0.36)
    w = s * 0.07
    d.ellipse([c - r, c - r, c + r, c + r], outline=WHITE, width=round(w))
    hub = r * 0.28
    d.ellipse([c - hub, c - hub, c + hub, c + hub], fill=AMBER)
    d.rectangle([c - r + w / 2, c - w / 2, c - hub, c + w / 2], fill=WHITE)
    d.rectangle([c + hub, c - w / 2, c + r - w / 2, c + w / 2], fill=WHITE)
    d.rectangle([c - w / 2, c + hub, c + w / 2, c + r - w / 2], fill=WHITE)
    return im.resize((size, size), Image.LANCZOS)

icon(192).save(os.path.join(out, 'icon-192.png'))
icon(512).save(os.path.join(out, 'icon-512.png'))
icon(512, True).save(os.path.join(out, 'icon-maskable-512.png'))
icon(180).save(os.path.join(out, 'apple-touch-icon.png'))
