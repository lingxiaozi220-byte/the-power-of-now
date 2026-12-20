#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""熙祺智书 · 文末「下一本读什么」推荐区
从 books.html 的 DATA 里按主题+篇幅挑 3 本，写进三本公网书的结尾。
幂等：页面已有 <!-- xzna --> 标记则跳过。
用法：python3 tools/next_read.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = '<!-- xzna -->'

PAGES = [
    {'file': 'index.html', 'slug': '.', 'bk': ''},
    {'file': 'biancheng/index.html', 'slug': 'biancheng', 'bk': '../'},
    {'file': 'tang/index.html', 'slug': 'tang', 'bk': '../'},
]


def load_data():
    html = open(os.path.join(ROOT, 'books.html'), encoding='utf-8').read()
    i = html.index('var DATA = ') + len('var DATA = ')
    j = html.index('\n', i)
    return json.loads(html[i:j].strip().rstrip(';'))


def esc(s):
    return (str(s or '').replace('&', '&amp;').replace('<', '&lt;')
            .replace('>', '&gt;').replace('"', '&quot;'))


def pick(data, me, n=3):
    cur = [b for b in data if b['s'] == me][0]
    theme = cur['t']
    same = sorted([b for b in data if b['t'] == theme and b['s'] != me],
                  key=lambda b: (-b['ch'], -b['aud']))
    rest = sorted([b for b in data if b['t'] != theme],
                  key=lambda b: (-b['ch'], -b['aud']))
    out = same[:n]
    if len(out) < n:
        for b in rest:
            if len(out) >= n:
                break
            out.append(b)
    return out


def block(data, total, page):
    bk = page['bk']
    cur = [b for b in data if b['s'] == page['slug']][0]
    cards = []
    for b in pick(data, page['slug']):
        tags = [b['t']]
        if b['ch']:
            tags.append('%d 字' % b['ch'])
        if b['aud']:
            tags.append('声 %d' % b['aud'])
        if b['img'] >= 8:
            tags.append('图 %d' % b['img'])
        cards.append(
            '<a class="xzna-c" href="{bk}{s}/index.html">'
            '<img loading="lazy" src="{bk}{c}" alt="">'
            '<div class="xzna-t"><b>\u300a{n}\u300b</b>'
            '<span>{d}</span><em>{tg}</em></div></a>'.format(
                bk=bk, s=esc(b['s']), c=esc(b['c']), n=esc(b['n']),
                d=esc(b['d']), tg=esc(' \u00b7 '.join(tags))))
    return '''{mark}
<style>
#xzna{{background:linear-gradient(180deg,#191613,#252019);color:#f2ece1;padding:30px 20px 34px;margin-top:36px;
font-family:system-ui,-apple-system,"PingFang SC","Noto Sans SC",sans-serif}}
#xzna .xzna-h{{max-width:1000px;margin:0 auto 16px;display:flex;flex-wrap:wrap;align-items:baseline;gap:10px;
font-size:19px;font-weight:700;letter-spacing:.5px;color:#f7f1e4}}
#xzna .xzna-h small{{font-size:12px;font-weight:400;color:#a89b86;letter-spacing:0}}
#xzna .xzna-h a{{margin-left:auto;font-size:12px;font-weight:400;color:#e8c98a;text-decoration:none;
border:1px solid rgba(232,201,138,.34);border-radius:999px;padding:5px 11px}}
#xzna .xzna-g{{max-width:1000px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px}}
#xzna .xzna-c{{display:flex;gap:12px;padding:10px;border-radius:12px;background:#221d18;
border:1px solid rgba(232,201,138,.16);text-decoration:none;color:inherit;transition:transform .15s,border-color .15s}}
#xzna .xzna-c:hover{{transform:translateY(-2px);border-color:rgba(232,201,138,.45)}}
#xzna .xzna-c img{{width:64px;height:86px;object-fit:cover;border-radius:6px;flex:0 0 auto;background:#2e2721}}
#xzna .xzna-t{{display:flex;flex-direction:column;gap:3px;min-width:0}}
#xzna .xzna-t b{{font-size:15px;color:#f7f1e4;line-height:1.35}}
#xzna .xzna-t span{{font-size:12.5px;line-height:1.5;color:#cbbfad;display:-webkit-box;-webkit-line-clamp:2;
-webkit-box-orient:vertical;overflow:hidden}}
#xzna .xzna-t em{{font-size:11px;font-style:normal;color:#948877}}
#xzna .xzna-ft{{max-width:1000px;margin:14px auto 0;font-size:11.5px;color:#7d7263}}
@media(max-width:520px){{#xzna{{padding:24px 14px 28px}}#xzna .xzna-g{{grid-template-columns:1fr}}}}
</style>
<div id="xzna">
  <div class="xzna-h">读完《{cur}》，下一本读什么<small>同主题精选 \u00b7 书库共 {total} 本</small>
    <a href="{bk}books.html">全部书库 \u2192</a></div>
  <div class="xzna-g">{cards}</div>
  <div class="xzna-ft">熙祺智书 \u00b7 一本书 15 分钟，图 \u00b7 文 \u00b7 声 \u00b7 影 \u00b7 测一体</div>
</div>'''.format(mark=MARK, cur=esc(cur['n']), total=total,
                 bk=bk, cards=''.join(cards))


def main():
    data = load_data()
    total = len(data)
    for page in PAGES:
        path = os.path.join(ROOT, page['file'])
        html = open(path, encoding='utf-8').read()
        if MARK in html:
            if len(sys.argv) < 2 or sys.argv[1] != '--force':
                print('skip(already) %s' % page['file'])
                continue
            st = html.index(MARK)
            en = html.index('<a class="xz-lib"', st)
            html = html[:st] + html[en:]
        blk = block(data, total, page)
        m = list(re.finditer(r'<a class="xz-lib"', html))
        if not m:
            print('!! 未找到书库胶囊插入点: %s' % page['file'])
            continue
        pos = m[-1].start()
        html = html[:pos] + blk + '\n\n' + html[pos:]
        open(path, 'w', encoding='utf-8').write(html)
        print('ok %s  +%d bytes' % (page['file'], len(blk)))


if __name__ == '__main__':
    sys.exit(main())
