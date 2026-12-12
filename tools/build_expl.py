"""Combine tools/expl/g{N}.json ({"n": "text"}) into app/expl.js. Usage: py -I tools/build_expl.py"""
import json, os
base = os.path.dirname(os.path.abspath(__file__))
out, total = {}, 0
for g in range(1, 11):
    p = os.path.join(base, 'expl', f'g{g}.json')
    if os.path.exists(p):
        d = json.load(open(p, encoding='utf-8'))
        for n, t in d.items():
            out[f'{g}-{n}'] = t.strip()
        print(f'group {g}: {len(d)}')
        total += len(d)
with open(os.path.join(base, '..', 'app', 'expl.js'), 'w', encoding='utf-8') as f:
    f.write('window.EXPL=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';')
print('total', total)
