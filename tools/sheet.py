"""Make a contact sheet of question images. Usage: py -I sheet.py <group> <n1,n2,...> <out.jpg> [cols] [width]"""
import sys
from PIL import Image, ImageDraw
g, ns, out = sys.argv[1], sys.argv[2].split(','), sys.argv[3]
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 2
w = int(sys.argv[5]) if len(sys.argv) > 5 else 420
ims = []
for n in ns:
    im = Image.open(f'_img/{g}_{n}.jpg').convert('RGB')
    im = im.resize((w, round(im.height * w / im.width)))
    d = ImageDraw.Draw(im); d.rectangle([0, 0, 44, 26], fill='black'); d.text((5, 6), n, fill='yellow')
    ims.append(im)
h = max(i.height for i in ims)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (cols * w, rows * h), 'white')
for k, im in enumerate(ims):
    sheet.paste(im, ((k % cols) * w, (k // cols) * h))
sheet.save(out, quality=82)
