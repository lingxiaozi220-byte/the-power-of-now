#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""熙祺智书 · 封面缩略图
书库 101 张封面共 43MB（均 436KB，33 张 >500KB），首屏很重。
统一生成 260px 宽 WebP 缩略图到 thumbs/，书库与文末推荐区改用它。
用法：python3 tools/thumbs.py
"""
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'thumbs')
W = 260
Q = 80


def load_data():
    html = open(os.path.join(ROOT, 'books.html'), encoding='utf-8').read()
    i = html.index('var DATA = ') + len('var DATA = ')
    j = html.index('\n', i)
    return json.loads(html[i:j].strip().rstrip(';'))


EXT = 'jpg'          # Pages 上 .webp 曾被 SPA 回落挡住，改 JPG 最稳
def name_of(slug):
    return ('root.' if slug == '.' else slug.replace('/', '_') + '.') + EXT


def main():
    os.makedirs(OUT, exist_ok=True)
    data = load_data()
    old = new = 0
    made = skipped = 0
    for b in data:
        src = b['c']
        if not src:
            continue
        # 若 c 已是缩略图，回退到 cf 原图
        if src.startswith('thumbs/'):
            src = b.get('cf', src)
        p = os.path.join(ROOT, src)
        if not os.path.exists(p):
            skipped += 1
            continue
        dst = os.path.join(OUT, name_of(b['s']))
        try:
            with Image.open(p) as im:
                im = im.convert('RGB')
                w, h = im.size
                nh = max(1, int(h * W / w))
                im = im.resize((W, nh), Image.LANCZOS)
                im.save(dst, 'JPEG', quality=Q + 6, optimize=True, progressive=True)
            old += os.path.getsize(p)
            new += os.path.getsize(dst)
            made += 1
        except Exception as e:  # noqa: BLE001
            skipped += 1
            print('  !! %s %s' % (src, e))
    print('thumbs=%d skipped=%d  %.1fMB -> %.1fMB (%.0f%% 省)'
          % (made, skipped, old / 1048576, new / 1048576,
             100 * (1 - new / old) if old else 0))


if __name__ == '__main__':
    main()
