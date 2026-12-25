# -*- coding: utf-8 -*-
"""把正文里的半角双引号成对替换为中文引号，页面内嵌 JSON 与 book2.json 同步。"""
import io, json, re, os

D = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(D, 'index.html')
BOOK = os.path.join(D, 'book2.json')


def fixq(t):
    out, open_q = [], True
    for ch in t:
        if ch == '"':
            out.append('“' if open_q else '”')
            open_q = not open_q
        else:
            out.append(ch)
    return ''.join(out)


def walk(o):
    if isinstance(o, str):
        return fixq(o)
    if isinstance(o, list):
        return [walk(x) for x in o]
    if isinstance(o, dict):
        return {k: walk(v) for k, v in o.items()}
    return o


book = json.load(io.open(BOOK, encoding='utf-8'))
fixed = walk(book)
io.open(BOOK, 'w', encoding='utf-8', newline='').write(
    json.dumps(fixed, ensure_ascii=False, indent=1))

raw = io.open(PAGE, encoding='utf-8').read()
m = re.search(r'(<script id="bookData" type="application/json">)(.*?)(</script>)', raw, re.S)
data = json.loads(m.group(2))
fixed2 = walk(data)
js = json.dumps(fixed2, ensure_ascii=False).replace('</', '<\\/')
raw = raw[:m.start(2)] + js + raw[m.end(2):]
io.open(PAGE, 'w', encoding='utf-8', newline='').write(raw)

chars = sum(len(s['t']) for c in fixed['chapters'] for p in c['paras'] for s in p)
print('chars', chars, 'quiz', sum(len(g['qs']) for g in fixed['games']),
      'page_bytes', os.path.getsize(PAGE))
left = sum(t.count('"') for c in fixed['chapters'] for p in c['paras'] for s in p for t in [s['t']])
print('leftover ascii quotes in body:', left)
