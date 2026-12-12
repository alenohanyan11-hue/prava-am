"""Parse roadpolice.am exam PDFs (ABC, Russian) into questions.json + images.
Usage: py -I parse.py <src_dir> <out_dir> [ru|hy]
"""
import io, json, re, sys, os
import pymupdf
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
lang = sys.argv[3] if len(sys.argv) > 3 else 'ru'
img_dir = os.path.join(out, 'img')
os.makedirs(img_dir, exist_ok=True)

Q_RE = re.compile(r'^(\d+)\.\s+(.*)')
OPT_RE = re.compile(r'^(\d+)\.\s*(.*)')
if lang == 'hy':
    ANS_RE = re.compile(r'^Պատ\.\s*\S?\s*(\d+)')
    SKIP_RE = re.compile(r'^(Էջ\s*\d+|ԽՈՒՄԲ\s*\d+|ABC կարգեր|\d+\s+հարց)')
    COUNT_RE = r'(\d+)\s+հարց'
else:
    ANS_RE = re.compile(r'^Ответ:\s*(\d+)')
    SKIP_RE = re.compile(r'^(стр\.\s*\d+|ГРУППА\s*\d+|Категории ABC|\d+\s+вопрос)')
    COUNT_RE = r'(\d+)\s+вопрос'

groups = []
problems = []
for g in range(1, 11):
    doc = pymupdf.open(os.path.join(src, f'{g}.pdf'))
    items = []  # (page, y, x, kind, payload)
    for pi, page in enumerate(doc):
        for b in page.get_text('dict')['blocks']:
            x0, y0 = b['bbox'][0], b['bbox'][1]
            if b['type'] == 1:
                if b['bbox'][2] - x0 < 40:  # tiny decorations
                    continue
                items.append((pi, y0, x0, 'img', b['image']))
            else:
                for l in b['lines']:
                    t = ''.join(s['text'] for s in l['spans']).strip()
                    if t:
                        items.append((pi, l['bbox'][1], l['bbox'][0], 'txt', t))
    items.sort(key=lambda i: (i[0], round(i[1]), i[2]))
    # merge text fragments on the same visual line (number + text are separate spans)
    merged = []
    for it in items:
        if (merged and it[3] == 'txt' and merged[-1][3] == 'txt' and merged[-1][0] == it[0]
                and abs(merged[-1][1] - it[1]) < 3):
            pi, y, x, k, t = merged[-1]
            merged[-1] = (pi, y, x, k, t + ' ' + it[4])
        else:
            merged.append(it)
    items = merged

    qs, cur, state = [], None, None
    for pi, y, x, kind, p in items:
        if kind == 'img':
            if cur is not None:
                cur['_imgs'].append(p)
            continue
        if SKIP_RE.match(p) or y > 800:
            continue
        m = ANS_RE.match(p)
        if m and cur is not None:
            cur['answer'] = int(m.group(1))
            state = 'done'
            continue
        m = Q_RE.match(p)
        if m and x < 60 and (cur is None or state == 'done'):
            cur = {'n': int(m.group(1)), 'q': m.group(2), 'opts': [], '_imgs': []}
            qs.append(cur)
            state = 'q'
            continue
        if cur is None:
            continue
        m = OPT_RE.match(p)
        if m and x >= 60 and state in ('q', 'opt') and int(m.group(1)) == len(cur['opts']) + 1:
            cur['opts'].append(m.group(2))
            state = 'opt'
            continue
        # continuation line
        if state == 'q':
            cur['q'] += ' ' + p
        elif state == 'opt':
            cur['opts'][-1] += ' ' + p

    out_q = []
    for q in qs:
        img = None
        if q['_imgs']:
            im = Image.open(io.BytesIO(q['_imgs'][0])).convert('RGB')
            if im.width > 640:
                im = im.resize((640, round(im.height * 640 / im.width)), Image.LANCZOS)
            img = f'img/{g}_{q["n"]}.jpg'
            im.save(os.path.join(out, img), 'JPEG', quality=72, optimize=True)
        fix = lambda s: re.sub(r'\s+', ' ', s).replace('- ', '-').strip()
        rec = {'id': f'{g}-{q["n"]}', 'n': q['n'], 'q': fix(q['q']),
               'o': [fix(o) for o in q['opts']], 'a': q.get('answer')}
        if img:
            rec['img'] = img
        if not rec['a'] or not rec['o'] or rec['a'] > len(rec['o']):
            problems.append(rec)
        if len(q['_imgs']) > 1:
            problems.append({'id': rec['id'], 'note': f'{len(q["_imgs"])} images'})
        out_q.append(rec)
    expected = int(re.search(COUNT_RE, doc[0].get_text()).group(1))
    print(f'group {g}: parsed {len(out_q)} / expected {expected}, with images {sum(1 for r in out_q if "img" in r)}')
    groups.append({'g': g, 'questions': out_q})

with open(os.path.join(out, 'questions.js'), 'w', encoding='utf-8') as f:
    f.write('window.QUESTIONS=' + json.dumps(groups, ensure_ascii=False, separators=(',', ':')) + ';')
print('problems:', len(problems))
for p in problems[:30]:
    print(p)
