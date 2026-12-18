#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""修掉 126 页「开场段串书」：首屏放的是《心流》的通用开场文字和《心流》B 站视频。

病症（线上真实存在）：
    <div class="sec-t">🎬 开场视频 · 顶级快乐藏在专注里</div>
    <p>人最幸福的时刻不是躺着刷手机…<span class="q">心流，是主动掌控人生的方法。</span></p>
    <iframe src="…bvid=BV1uT7Q63EsU…">

改法（不编造新内容，只用页面里已有的书名 / 作者行）：
    1) 标题改为「📖 开场 · 本书速览」
    2) 正文换成 书名 + 页面自带作者行 + 真实的“10 节课 / 速测 / 徽章”事实
    3) 删掉属于《心流》的那个 iframe（别的视频不动），语音领读/背景音乐按钮保留
"""
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = '人最幸福的时刻不是躺着刷手机'
OLD_T = '🎬 开场视频 · 顶级快乐藏在专注里'
NEW_T = '📖 开场 · 本书速览'
FLOW_BVID = 'BV1uT7Q63EsU'


def author_line(h):
    m = re.search(r'<div class="hero">(.*?)</div>\s*</div>', h, re.S)
    if not m:
        return ''
    p = re.search(r'<p>(.*?)</p>', m.group(1), re.S)
    return re.sub(r'<[^>]+>', '', p.group(1)).strip() if p else ''


def title(h):
    t = re.search(r'<title>(.*?)</title>', h, re.S)
    if not t:
        return ''
    m = re.search(r'《(.+?)》', t.group(1))
    return m.group(1).strip() if m else ''


def main():
    changed = 0
    for f in sorted(glob.glob(os.path.join(ROOT, '*/index.html'))):
        h = open(f, encoding='utf-8', errors='ignore').read()
        if MARK not in h:
            continue
        new = h
        if OLD_T in new:
            new = new.replace(OLD_T, NEW_T, 1)
        nm, al = title(new) or '本书', author_line(new)
        intro = ('<p><span class="q">《%s》</span>%s</p>\n'
                 '    <p>共 10 节课：图 · 声 · 影 · 互动一体，每节课末有速测，'
                 '读完全书可收全部徽章。</p>' % (nm, ('　·　' + al) if al else ''))
        new = re.sub(r'<p>人最幸福的时刻不是躺着刷手机.*?</p>', intro, new, count=1, flags=re.S)
        # 只删《心流》那个视频块（video 里只有一个 iframe，紧随 </div>）
        new = re.sub(r'[ \t]*<div class="video"><iframe[^>]*%s[^>]*></iframe></div>\n?' % FLOW_BVID,
                     '', new, count=1)
        if new != h:
            open(f, 'w', encoding='utf-8').write(new)
            changed += 1
    # 第二轮：SEO 批量提交把《心流》开场段写进了 meta description / og / twitter
    meta_fixed = 0
    for f in sorted(glob.glob(os.path.join(ROOT, '*/index.html'))) + [os.path.join(ROOT, 'index.html')]:
        h = open(f, encoding='utf-8', errors='ignore').read()
        if MARK not in h:
            continue
        nm, al = title(h) or '本书', author_line(h)
        desc = ('《%s》多媒体精读%s。10 节课，图·声·影·互动一体，每节课末有速测。'
                % (nm, ('：' + al) if al else '，一本 15 分钟'))
        new = re.sub(r'(<meta(?: name="description"| property="og:description"| name="twitter:description") content=")[^"]*(">)',
                     lambda m: m.group(1) + desc + m.group(2), h)
        # 结构化数据里的 description 同样是串书内容
        new = re.sub(r'("description":")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), new)
        if new != h:
            open(f, 'w', encoding='utf-8').write(new)
            meta_fixed += 1
    print('meta 描述修复: %d 页' % meta_fixed)
    print('开场段修复: %d 页' % changed)
    left = [f for f in glob.glob(os.path.join(ROOT, '*/index.html'))
            if MARK in open(f, encoding='utf-8').read()]
    print('残留串书: %d 页' % len(left))
    return 0


if __name__ == '__main__':
    sys.exit(main())
