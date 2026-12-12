"""Pack app/img/*.jpg into app/pack/g{N}.js (base64 data URIs, one file per group).
Usage: py -I pack.py <app_dir> <img_dir>   (parse.py writes images to <app_dir>/img; move them to _img)
"""
import base64, io, json, os, sys
from PIL import Image

app = sys.argv[1]
src = sys.argv[2]
dst = os.path.join(app, 'pack')
os.makedirs(dst, exist_ok=True)
groups = {}
for f in os.listdir(src):
    g, n = f[:-4].split('_')
    im = Image.open(os.path.join(src, f)).convert('RGB')
    if im.width > 560:
        im = im.resize((560, round(im.height * 560 / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=64, optimize=True, progressive=True)
    groups.setdefault(int(g), {})[f'{g}-{n}'] = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
total = 0
for g in range(1, 11):
    d = groups.get(g, {})
    p = os.path.join(dst, f'g{g}.js')
    with open(p, 'w', encoding='ascii') as fh:
        fh.write('window.IMG=Object.assign(window.IMG||{},' + json.dumps(d, separators=(',', ':')) + ');')
    total += os.path.getsize(p)
    print(g, len(d), os.path.getsize(p) // 1024, 'KB')
print('total', total // 1024, 'KB')
