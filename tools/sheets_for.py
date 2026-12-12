"""Render contact sheets for all image questions of a group. Usage: py -I sheets_for.py <g> <outdir> [per] [cols] [w]"""
import json, subprocess, sys
g, out = int(sys.argv[1]), sys.argv[2]
per = int(sys.argv[3]) if len(sys.argv) > 3 else 15
cols = sys.argv[4] if len(sys.argv) > 4 else '3'
w = sys.argv[5] if len(sys.argv) > 5 else '330'
L = json.loads(open('_src/questions.ru.js', encoding='utf-8').read()[len('window.QUESTIONS='):-1])
ns = [str(q['n']) for q in L[g - 1]['questions'] if 'img' in q]
for i in range(0, len(ns), per):
    subprocess.run(['py', '-I', 'tools/sheet.py', str(g), ','.join(ns[i:i + per]), f'{out}/g{g}_{i // per}.jpg', cols, w], check=True)
print(len(ns), (len(ns) + per - 1) // per)
