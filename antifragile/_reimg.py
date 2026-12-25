# -*- coding: utf-8 -*-
"""把第 2/3/6/7/8/10 章插画换成统一风格的新图（页面内嵌 JSON 与 book2.json 同步）。"""
import io, json, re, os

D = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(D, 'index.html')
BOOK = os.path.join(D, 'book2.json')

MAP = {2: 'art_dose.jpg', 3: 'art_wash.jpg', 6: 'art_subtract.jpg',
       7: 'art_barbell2.jpg', 8: 'art_olive.jpg', 10: 'art_storm.jpg'}


def apply(book):
    for c in book['chapters']:
        if c['n'] in MAP:
            c['img'] = MAP[c['n']]
    return book


book = apply(json.load(io.open(BOOK, encoding='utf-8')))
io.open(BOOK, 'w', encoding='utf-8', newline='').write(
    json.dumps(book, ensure_ascii=False, indent=1))

raw = io.open(PAGE, encoding='utf-8').read()
m = re.search(r'(<script id="bookData" type="application/json">)(.*?)(</script>)', raw, re.S)
data = apply(json.loads(m.group(2)))
js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
raw = raw[:m.start(2)] + js + raw[m.end(2):]
io.open(PAGE, 'w', encoding='utf-8', newline='').write(raw)

chars = sum(len(s['t']) for c in book['chapters'] for p in c['paras'] for s in p)
print('chars', chars, 'quiz', sum(len(g['qs']) for g in book['games']),
      'page', os.path.getsize(PAGE))
print('imgs', [(c['n'], c['img'], os.path.exists(c['img'])) for c in book['chapters']])
