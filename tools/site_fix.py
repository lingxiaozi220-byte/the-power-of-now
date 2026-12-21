#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""熙祺智书 · 站点两件修复 + 书库首页生成

1) 封面标题修复：全站 126 个页面的 <h1> 被硬编码成「心流」，按 <title> 里的书名回填。
2) 书库入口：每个书页右下角加一枚「📚 书库」胶囊，指向 ../books.html（根页指向 books.html）。
3) 生成 books.html：去重后的全站书库首页（搜索 + 标签筛选 + 随机一本）。

用法：python3 tools/site_fix.py [--no-pill] [--dry]
"""
import argparse
import glob
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PILL = ('<a class="xz-lib" href="%s" title="熙祺智书 · 书库"'
        ' style="position:fixed;right:12px;bottom:70px;z-index:9999;display:inline-flex;'
        'align-items:center;gap:5px;padding:7px 11px;border-radius:999px;'
        'background:rgba(18,16,14,.84);color:#e8c98a;font:12px/1 system-ui,-apple-system,'
        '\'PingFang SC\',sans-serif;text-decoration:none;border:1px solid rgba(232,201,138,.34);'
        'box-shadow:0 6px 18px rgba(0,0,0,.3)">📚 书库</a>')

TAGS = re.compile(r'<span class="tag">([^<]+)</span>')


def book_meta(path):
    h = open(path, encoding='utf-8', errors='ignore').read()
    t = re.search(r'<title>(.*?)</title>', h, re.S)
    name = ''
    if t:
        tt = t.group(1).strip()
        m = re.search(r'《(.+?)》', tt)
        if m:
            name = m.group(1).strip()
        else:
            # 无书名号的页面（唐诗 / 外研英语 / 深夜加油站）用标题首段兜底
            seg = tt.split(' · ')[0].strip()
            seg = re.sub(r'(多媒体书|多媒体课|熙祺智书)', '', seg).strip(' -·|')
            name = seg
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    h1txt = re.sub(r'<[^>]+>', '', h1.group(1)).strip() if h1 else ''
    og = re.search(r'property=["\']og:image["\'] content=["\']([^"\']+)', h)
    if not og:
        og = re.search(r'content=["\']([^"\']+)["\'] property=["\']og:image', h)
    tags = [x.strip() for x in TAGS.findall(h)]
    desc = re.search(r'name="description" content="([^"]*)"', h)
    return {'path': path, 'html': h, 'name': name, 'h1': h1txt,
            'cover': og.group(1) if og else '', 'tags': tags,
            'desc': html.unescape(desc.group(1)) if desc else '',
            'bytes': len(h)}


def fix_pages(dry=False):
    fixed_h1 = added = 0
    for f in sorted(glob.glob(os.path.join(ROOT, '*/index.html'))):
        m = book_meta(f)
        h = m['html']
        new = h
        if m['name'] and m['h1'] in ('心流', '') and m['h1'] != m['name']:
            new = re.sub(r'(<h1[^>]*>)\s*(?:心流|)\s*(</h1>)',
                         lambda mm: mm.group(1) + m['name'] + mm.group(2), new, count=1)
            if new != h:
                fixed_h1 += 1
        if 'class="xz-lib"' not in new and '</body>' in new:
            new = new.replace('</body>', PILL % '../books.html' + '\n</body>', 1)
            added += 1
        if new != h and not dry:
            open(f, 'w', encoding='utf-8').write(new)
    # 根页（《当下的力量》）单独处理：链接不加 ../
    root = os.path.join(ROOT, 'index.html')
    h = open(root, encoding='utf-8').read()
    if 'class="xz-lib"' not in h and '</body>' in h:
        h = h.replace('</body>', PILL % 'books.html' + '\n</body>', 1)
        if not dry:
            open(root, 'w', encoding='utf-8').write(h)
        added += 1
    print('h1 修复: %d 页 | 书库入口新增: %d 页' % (fixed_h1, added))


LIB_TPL = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>熙祺智书 · 书库</title>
<meta name="description" content="熙祺智书书库：__COUNT__ 本多媒体书，图、文、声、影、互动一体，15 分钟通勤精读。">
<meta property="og:title" content="熙祺智书 · 书库">
<meta property="og:description" content="__COUNT__ 本多媒体书，一本 15 分钟，读完有徽章、有成绩单。">
<style>
*{box-sizing:border-box}
:root{--ink:#14120f;--pa:#f3ece0;--gold:#e8c98a;--dim:#a89c88}
html,body{margin:0;background:var(--ink);color:var(--pa);
  font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif;
  -webkit-font-smoothing:antialiased}
body{padding:0 0 60px}
.wrap{max-width:1180px;margin:0 auto;padding:0 clamp(14px,4vw,32px)}
header{padding:clamp(28px,6vw,56px) 0 18px}
.kicker{color:var(--gold);letter-spacing:.32em;font-size:11px;margin-bottom:14px;text-transform:uppercase}
h1{margin:0 0 12px;font-family:"Songti SC","Noto Serif CJK SC",Georgia,serif;
  font-size:clamp(28px,5.6vw,46px);font-weight:600;letter-spacing:.02em;text-wrap:balance}
.sub{color:var(--dim);font-size:14px;line-height:1.8;max-width:36em}
.sub b{color:var(--gold);font-weight:600}
.search{margin:22px 0 10px;position:relative}
#q{width:100%;padding:14px 46px 14px 16px;border-radius:14px;border:1px solid rgba(255,255,255,.14);
  background:rgba(255,255,255,.045);color:var(--pa);font-size:15px;outline:none}
#q:focus{border-color:rgba(232,201,138,.55);box-shadow:0 0 0 3px rgba(232,201,138,.1)}
#qClear{position:absolute;right:8px;top:50%;transform:translateY(-50%);border:0;background:transparent;
  color:var(--dim);font-size:18px;cursor:pointer;padding:6px 10px;display:none}
.chips{display:flex;gap:8px;overflow-x:auto;padding:6px 0 14px;scrollbar-width:none}
.chips::-webkit-scrollbar{display:none}
.chip{flex:0 0 auto;padding:7px 13px;border-radius:999px;border:1px solid rgba(255,255,255,.14);
  background:transparent;color:var(--dim);font-size:13px;cursor:pointer;white-space:nowrap;transition:.18s}
.chip:hover{border-color:rgba(232,201,138,.45);color:var(--pa)}
.chip.on{background:rgba(232,201,138,.16);border-color:rgba(232,201,138,.6);color:var(--gold)}
.bar{display:flex;align-items:center;justify-content:space-between;gap:12px;
  padding:4px 2px 14px;color:var(--dim);font-size:12.5px}
.bar b{color:var(--gold);font-weight:600}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:clamp(12px,2.4vw,20px)}
.card{position:relative;display:block;text-decoration:none;color:inherit;border-radius:14px;overflow:hidden;
  background:#1c1915;border:1px solid rgba(255,255,255,.07);transition:transform .18s,border-color .18s}
.card:hover{transform:translateY(-3px);border-color:rgba(232,201,138,.4)}
.cv{position:relative;aspect-ratio:3/4;overflow:hidden;background:#221f1a}
.cv img{width:100%;height:100%;object-fit:cover;display:block}
.cv .ph{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
  font-family:"Songti SC",Georgia,serif;font-size:22px;color:rgba(232,201,138,.5);padding:12px;text-align:center}
.meta{padding:10px 11px 13px}
.nm{font-size:14.5px;line-height:1.4;font-weight:600;display:-webkit-box;-webkit-line-clamp:2;
  -webkit-box-orient:vertical;overflow:hidden}
.tg{margin-top:6px;color:var(--dim);font-size:11.5px;display:flex;gap:6px;align-items:center;
  white-space:nowrap;overflow:hidden}
.tg span{flex:0 0 auto}
.tg .bd{margin-left:auto;color:rgba(232,201,138,.62);letter-spacing:.02em}
.ds{margin-top:5px;color:#9b9285;font-size:11.5px;line-height:1.55;
  display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;min-height:4.3em}
.go{margin-top:8px;color:var(--gold);font-size:11.5px;opacity:.85}
#empty{display:none;padding:48px 0;text-align:center;color:var(--dim)}
#empty span{color:var(--gold)}
footer{margin-top:48px;padding-top:20px;border-top:1px solid rgba(255,255,255,.08);
  color:var(--dim);font-size:12px;line-height:1.9}
.shelf{margin:0 0 14px;padding:14px 16px;border-radius:16px;
  background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.09)}
.shelf .sh-h{display:flex;align-items:baseline;gap:10px;margin-bottom:11px}
.shelf .sh-t{font-size:12px;letter-spacing:.22em;color:var(--gold)}
.shelf .sh-s{margin-left:auto;font-size:11.5px;color:var(--dim)}
.shelf .row{display:flex;flex-direction:column;gap:9px}
.shelf .it{display:flex;align-items:center;gap:11px;text-decoration:none;color:inherit}
.shelf .it .ic{flex:0 0 auto;width:22px;height:22px;border-radius:6px;font-size:11px;
  display:flex;align-items:center;justify-content:center;color:var(--gold);
  border:1px solid rgba(232,201,138,.35);background:rgba(232,201,138,.08)}
.shelf .it .tx{flex:1 1 auto;min-width:0}
.shelf .it .nm2{font-size:13.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.shelf .it .pb{margin-top:4px;height:4px;border-radius:3px;background:rgba(255,255,255,.1);overflow:hidden}
.shelf .it .pb i{display:block;height:100%;background:linear-gradient(90deg,#e8c98a,#a9d3a0)}
.shelf .it .pc{flex:0 0 auto;font-size:11.5px;color:var(--dim);letter-spacing:.02em}
.shelf .it.done .pc{color:#a9d3a0}
.shelf .it .cta{flex:0 0 auto;font-size:11.5px;color:var(--gold);border:1px solid rgba(232,201,138,.4);
  border-radius:999px;padding:4px 10px}
.achrow{display:flex;gap:6px;flex-wrap:wrap;margin-top:11px;padding-top:10px;
  border-top:1px dashed rgba(255,255,255,.1)}
.achrow .ab{font-size:11px;color:var(--dim);border:1px solid rgba(255,255,255,.12);
  border-radius:999px;padding:3px 9px}
.achrow .ab.on{color:var(--gold);border-color:rgba(232,201,138,.5);background:rgba(232,201,138,.1)}
.pick{margin:0 0 20px;padding:14px;border-radius:16px;background:rgba(232,201,138,.07);
  border:1px solid rgba(232,201,138,.26)}
.pick a{display:flex;gap:14px;align-items:center;text-decoration:none;color:inherit}
.pick img{width:82px;height:110px;object-fit:cover;border-radius:10px;flex:0 0 auto}
.pick .k2{font-size:10.5px;letter-spacing:.18em;color:var(--gold);opacity:.85}
.pick .t2{font-family:"Songti SC","Noto Serif CJK SC",Georgia,serif;font-size:19px;margin:4px 0 6px}
.pick .d2{color:var(--dim);font-size:12.5px;line-height:1.7;display:-webkit-box;
  -webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.pick .go2{margin-left:auto;flex:0 0 auto;color:var(--gold);font-size:12.5px;white-space:nowrap}
@media(max-width:640px){
  .grid{grid-template-columns:repeat(2,1fr);gap:12px}
  .chips{padding-bottom:12px}
}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div class="kicker">XIQI ZHISHU · LIBRARY</div>
  <h1>熙祺智书 · 书库</h1>
  <div class="sub"><b>__COUNT__</b> 本多媒体书，一本书 15 分钟。<br>
  图、文、声、影、互动一体；读完有徽章，章节有速测，金句可存成卡片。</div>
  <div class="search">
    <input id="q" placeholder="搜书名、作者、主题，例如「复利」「巴菲特」" autocomplete="off" enterkeyhint="search">
    <button id="qClear" aria-label="清空">✕</button>
  </div>
  <div class="chips" id="chips"></div>
  <div class="bar"><span>共 <b id="cnt">__COUNT__</b> 本</span><span id="hint">从搜索开始，或摇一本</span></div>
  <section class="pick" id="pick"></section>
  <section class="shelf" id="shelf" style="display:none"></section>
</header>
<main class="grid" id="grid">__CARDS__</main>
<div id="empty">没找到这本书 —— 换个词试试，或点 <span>「全部」</span> 看全库。</div>
<footer>
  熙祺智书 · 多媒体书库　|　随时打开，随时放下，下次接着读。<br>
  主站 the-power-of-now.pages.dev　备用站 lingxiaozi220-byte.github.io/the-power-of-now
</footer>
</div>
<script>
var DATA = __DATA__;
var grid = document.getElementById('grid'), q = document.getElementById('q'),
    chips = document.getElementById('chips'), cnt = document.getElementById('cnt'),
    empty = document.getElementById('empty'), hint = document.getElementById('hint'),
    qClear = document.getElementById('qClear');
var state = {tag: '全部', kw: '', cap: ''};

function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){
  return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); }

var CAPS = [
  {k: 'aud', t: '🔊 有朗读', ok: function(b){ return b.aud > 0; }},
  {k: 'vid', t: '🎬 有影像', ok: function(b){ return b.vid > 0; }},
  {k: 'long', t: '📖 正文 3000+ 字', ok: function(b){ return b.ch > 3000; }},
  {k: 'img', t: '🖼 图文 8+', ok: function(b){ return b.img >= 8; }}
];
function countOf(list, fn){ var n = 0; list.forEach(function(b){ if (fn(b)) n++; }); return n; }

function tally(){
  var t = {};
  DATA.forEach(function(b){ if (b.t) t[b.t] = (t[b.t] || 0) + 1; });
  var arr = Object.keys(t).map(function(k){ return [k, t[k]]; })
    .sort(function(a, b){ return b[1] - a[1]; }).slice(0, 14);
  var html = '<button class="chip on" data-t="全部">全部</button>';
  CAPS.forEach(function(c){
    html += '<button class="chip" data-cap="' + c.k + '">' + c.t +
      ' <span style="opacity:.6">' + countOf(DATA, c.ok) + '</span></button>';
  });
  arr.forEach(function(kv){ html += '<button class="chip" data-t="' + esc(kv[0]) + '">' +
    esc(kv[0]) + ' <span style="opacity:.6">' + kv[1] + '</span></button>'; });
  chips.innerHTML = html;
}

function lsJ(k){ try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch(e){ return null; } }

// 三本公网书同源，书库可直接读它们的本地进度 —— 跨书「我的书架」
var TRACK = [
  {slug: '.', name: '当下的力量', ic: '当', total: 10, href: 'index.html',
   stat: function(){
     var arr = lsJ('pon_read'); arr = Array.isArray(arr) ? arr : [];
     var last = lsJ('pon_last');
     return {done: arr.length, cur: (typeof last === 'number' ? last : 0)};
   }},
  {slug: 'biancheng', name: '边城', ic: '边', total: 8, href: 'biancheng/index.html',
   stat: function(){
     var s = lsJ('bc_state') || {}, ra = s.readActs || {};
     var n = Object.keys(ra).filter(function(k){ return /^act[1-8]$/.test(k); }).length;
     return {done: n, cur: 0};
   }},
  {slug: 'tang', name: '唐诗（三上·五上）', ic: '唐', total: 20, href: 'tang/index.html',
   stat: function(){
     var s = lsJ('tang') || {}, d = s.done;
     return {done: Array.isArray(d) ? d.length : 0, cur: 0};
   }}
];

function renderShelf(show){
  var box = document.getElementById('shelf');
  if (!box) return;
  if (!show){ box.style.display = 'none'; return; }
  var rows = [], chapters = 0, finished = 0;
  TRACK.forEach(function(t){
    var s = t.stat(); s.total = t.total; s.t = t;
    chapters += s.done;
    if (s.done >= t.total) finished++;
    if (s.done > 0) rows.push(s);
  });
  box.style.display = 'block';
  if (!rows.length){
    box.innerHTML = '<div class="sh-h"><span class="sh-t">我 的 书 架</span>' +
      '<span class="sh-s">读完会自动记在这里</span></div>' +
      '<div style="color:var(--dim);font-size:12.5px;line-height:1.8">' +
      '书架还空着 —— 挑一本开始，读到哪一页都会替你记住，下次打开直接接着读。</div>';
    return;
  }
  var body = rows.map(function(s){
    var pct = Math.min(100, Math.round(s.done / s.total * 100));
    var isDone = s.done >= s.total;
    var href = s.t.href;
    if (s.t.slug === 'biancheng' && !isDone) href += '#act' + Math.min(8, s.done + 1);
    var cta = isDone ? '已读完 ✓' : (s.cur ? '续读到第 ' + s.cur + ' 章' : '接着读');
    return '<a class="it' + (isDone ? ' done' : '') + '" href="' + href + '">' +
      '<span class="ic">' + s.t.ic + '</span>' +
      '<span class="tx"><span class="nm2">《' + s.t.name + '》</span>' +
      '<span class="pb"><i style="width:' + pct + '%"></i></span></span>' +
      '<span class="pc">' + s.done + '/' + s.total + '</span>' +
      '<span class="cta">' + cta + '</span></a>';
  }).join('');
  var ach = [
    {on: chapters >= 1, t: '开卷'},
    {on: chapters >= 5, t: '读进去了'},
    {on: chapters >= 15, t: '常客'},
    {on: finished >= 1, t: '读完一本'}
  ].map(function(a){ return '<span class="ab' + (a.on ? ' on' : '') + '">' +
    (a.on ? '✓ ' : '') + a.t + '</span>'; }).join('');
  box.innerHTML = '<div class="sh-h"><span class="sh-t">我 的 书 架</span>' +
    '<span class="sh-s">已读 ' + chapters + ' 章 · 读完 ' + finished + ' 本</span></div>' +
    '<div class="row">' + body + '</div>' +
    '<div class="achrow">' + ach + '</div>';
}

function renderPick(show){
  var box = document.getElementById('pick');
  if (!show){ box.style.display = 'none'; return; }
  box.style.display = 'block';
  var pool = DATA.filter(function(b){ return b.ch > 3000; });
  if (!pool.length) pool = DATA;
  var b = pool[Math.floor(Date.now() / 86400000) % pool.length];
  var d = new Date();
  var cover = b.c ? '<img src="' + esc(b.c) + '" alt="">' : '';
  box.innerHTML = '<a href="' + esc(b.s) + '/index.html">' + cover +
    '<div><div class="k2">今日一本 · ' + (d.getMonth() + 1) + ' 月 ' + d.getDate() + ' 日</div>' +
    '<div class="t2">《' + esc(b.n) + '》</div>' +
    '<div class="d2">' + esc(b.d || '') + '</div></div>' +
    '<div class="go2">开始读 →</div></a>';
}

function near(kw){
  var chars = kw.replace(/\s+/g, '').split('').filter(Boolean);
  if (!chars.length) return [];
  return DATA.map(function(b){
    var s = b.n + ' ' + (b.d || '') + ' ' + (b.t || '');
    var h = 0; chars.forEach(function(c){ if (s.indexOf(c) >= 0) h++; });
    return {b: b, h: h};
  }).filter(function(x){ return x.h > 1; })
    .sort(function(a, b){ return b.h - a.h; })
    .slice(0, 3).map(function(x){ return x.b; });
}

function render(){
  var kw = state.kw.trim().toLowerCase();
  var cap = CAPS.filter(function(c){ return c.k === state.cap; })[0];
  var idle = !kw && !cap && state.tag === '全部';
  renderPick(idle); renderShelf(idle);
  var terms = kw.split(/\s+/).filter(Boolean);
  var list = DATA.filter(function(b){
    var okTag = state.tag === '全部' || b.t === state.tag;
    if (!okTag) return false;
    if (cap && !cap.ok(b)) return false;
    if (!terms.length) return true;
    var hay = (b.n + ' ' + (b.d || '') + ' ' + (b.t || '') + ' ' + (b.s || '')).toLowerCase();
    return terms.every(function(t){ return hay.indexOf(t) >= 0; });
  });
  cnt.textContent = list.length;
  empty.style.display = list.length ? 'none' : 'block';
  if (!list.length && terms.length){
    var nb = near(kw);
    empty.innerHTML = '没找到「' + esc(state.kw.trim()) + '」 —— 换个词，或点 <span>「全部」</span> 看全库。' +
      (nb.length ? '<div style="margin-top:18px;font-size:12.5px;color:var(--dim)">你可能想找：' +
        nb.map(function(b){ return '<a style="color:var(--gold);text-decoration:none;margin:0 6px" href="' +
          esc(b.s) + '/index.html">《' + esc(b.n) + '》</a>'; }).join('') + '</div>' : '');
  } else {
    empty.innerHTML = '没找到这本书 —— 换个词试试，或点 <span>「全部」</span> 看全库。';
  }
  grid.innerHTML = list.map(function(b){
    var cover = b.c ? '<img loading="lazy" src="' + esc(b.c) + '" alt="">'
                    : '<div class="ph">' + esc(b.n) + '</div>';
    var bd = [];
    if (b.aud) bd.push('声 ' + b.aud);
    if (b.vid) bd.push('影 ' + b.vid);
    if (b.img >= 8) bd.push('图 ' + b.img);
    return '<a class="card" href="' + esc(b.s) + '/index.html">' +
      '<div class="cv">' + cover + '</div>' +
      '<div class="meta"><div class="nm">《' + esc(b.n) + '》</div>' +
      '<div class="ds">' + esc(b.d || '') + '</div>' +
      '<div class="tg"><span>' + esc(b.t || '多媒体书') + '</span>' +
      (bd.length ? '<span class="bd">' + bd.join(' · ') + '</span>' : '') +
      '</div>' +
      '<div class="go">打开 →</div></div></a>';
  }).join('');
  return list;
}

chips.addEventListener('click', function(e){
  var b = e.target.closest('.chip'); if (!b) return;
  var capk = b.getAttribute('data-cap');
  if (capk){ state.cap = (state.cap === capk) ? '' : capk; }
  else {
    state.tag = b.getAttribute('data-t');
    if (state.tag === '全部') state.cap = '';
  }
  [].forEach.call(chips.children, function(c){
    var on = c.getAttribute('data-cap')
      ? state.cap === c.getAttribute('data-cap')
      : (!state.cap && state.tag === c.getAttribute('data-t'));
    c.classList.toggle('on', on);
  });
  render();
  var cp = CAPS.filter(function(c){ return c.k === state.cap; })[0];
  hint.textContent = cp ? cp.t.replace(/^[^ ]+ /, '') : (state.tag === '全部' ? '全库' : '主题：' + state.tag);
});
q.addEventListener('input', function(){
  state.kw = q.value; qClear.style.display = q.value ? 'block' : 'none';
  render();
});
qClear.addEventListener('click', function(){ q.value = ''; state.kw = ''; qClear.style.display = 'none'; q.focus(); render(); });
document.addEventListener('click', function(e){
  if (e.target.id === 'hint' && !state.kw && !state.cap && state.tag === '全部'){
    var b = DATA[Math.floor(Math.random() * DATA.length)];
    hint.textContent = '摇到：《' + b.n + '》';
    location.href = b.s + '/index.html';
  }
});
document.addEventListener('keydown', function(e){
  if (e.key === 'Escape'){ q.value = ''; state.kw = ''; qClear.style.display = 'none'; render(); }
});
tally(); render();
</script>
</body>
</html>
'''


CATS = [
    ('文学与人文', ('边城', '唐诗', '诗', '文学', '小说', '苏格拉底', '沈从文')),
    ('英语学习', ('外研', '英语', 'English', 'Unit', '单词')),
    ('交易实战', ('交易', '技术分析', '趋势', '均线', '止损', '期货', 'K线', '盘口',
                  '投机', '操盘')),
    ('投资经典', ('投资', '价值', '巴菲特', '护城河', '安全边际', '指数', '基金', '周期',
                  '估值', '股东', '华尔街', '证券', '芒格', '成长股', '戴维斯', '林奇',
                  '邓普顿', '约翰·涅夫', '费雪', '穷查理')),
    ('心理与成长', ('心理', '正念', '焦虑', '自我', '成长', '习惯', '潜意识', '幸福', '情绪',
                    '了不起', '蛤蟆', '意义', '成熟', '内耗')),
    ('财商启蒙', ('理财', '储蓄', '复利', '财务自由', '养老', '钱', '富爸爸', '小狗钱钱',
                  '财富自由', '巴比伦', '百万富翁')),
    ('思维与通识', ('思维', '认知', '系统', '文明', '经济', '博弈', '反脆弱', '黑天鹅',
                    '随机', '决策', '快与慢')),
]


def category(name, tags):
    blob = name + ' ' + ' '.join(tags or [])
    for cat, kws in CATS:
        for kw in kws:
            if kw.lower() in blob.lower():
                return cat
    return '其他'


def resolve_cover(slug, og):
    """封面必须真实存在：og:image 常指向不存在的文件（如 art_cover 缺后缀），逐级回退。"""
    cands = []
    if og:
        cands.append(og.split('/the-power-of-now/')[-1])
        if not re.search(r'\.(jpg|jpeg|png|webp)$', og, re.I):
            cands.append(og.split('/the-power-of-now/')[-1] + '.jpg')
    cands.append(slug + '/art_cover.jpg')
    cands.append(slug + '/art_cover.png')
    # 兜底：目录内第一张图（唐诗 img_01.jpg、英语 media/*.jpg 这类）
    for pat in ('%s/*.jpg' % slug, '%s/media/*.jpg' % slug, '%s/*.png' % slug):
        for f in sorted(glob.glob(os.path.join(ROOT, pat)))[:1]:
            cands.append(os.path.relpath(f, ROOT))
    for c in cands:
        if c and os.path.exists(os.path.join(ROOT, c)):
            return c
    return ''


IMG_EXT = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.svg'}
AUD_EXT = {'.mp3', '.wav', '.m4a', '.ogg', '.aac'}
VID_EXT = {'.mp4', '.webm', '.mov', '.m3u8'}

# 精选书的「一句话看点」：书面化、具体、不吹牛（其余书按规则从 meta description 清洗）
OVERRIDE = {
    '.': '埃克哈特·托利 · 活在当下的力量 · 图文声影一体精读',
    'biancheng': '沈从文 · 一条溪、一座白塔、一个女孩 · 图景与朗读的慢读本',
    'tang': '人教必背古诗 · 逐首朗读 + 注释 + 图景，三年级到五年级',
    'tradingzone': '我看了三年盘才发现：打败交易者的不是行情，是自己',
}

BAD_HEAD = ('解锁你将获得', '解锁后', '购买后', '付费后')


def scan_meta(slug):
    """实际扫描目录：几张图、几段音频、几段视频、正文多少汉字。"""
    p = ROOT if slug == '.' else os.path.join(ROOT, slug)
    img = aud = vid = 0
    for dp, _, fs in os.walk(p):
        for f in fs:
            e = os.path.splitext(f)[1].lower()
            if e in IMG_EXT:
                img += 1
            elif e in AUD_EXT:
                aud += 1
            elif e in VID_EXT:
                vid += 1
    idx = os.path.join(p, 'index.html')
    ch = 0
    if os.path.exists(idx):
        h = open(idx, encoding='utf-8', errors='ignore').read()
        h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', h)
        h = re.sub(r'(?s)<[^>]+>', ' ', h)
        ch = len(re.findall(r'[\u4e00-\u9fff]', h))
    return {'img': img, 'aud': aud, 'vid': vid, 'ch': ch}


def clean_desc(d, name, cat, slug):
    """把 meta description 清洗成一句看点：去营销腔、去半句、限制在 52 字内。"""
    if slug in OVERRIDE:
        return OVERRIDE[slug]
    d = (d or '').strip()
    d = re.sub(r'^《[^》]*》多媒体(精读|书|课)[：:]\s*', '', d)
    if not d or d.startswith(BAD_HEAD):
        return cat + ' · 图·声·影·互动，15 分钟读完'
    d = re.split(r'解锁|购买|第\s*\d+\s*[-–]\s*\d+\s*课', d)[0]
    d = re.sub(r'\s+', ' ', d).strip('，。、； ')
    if len(d) > 52:
        cut = max(d.rfind('。', 0, 52), d.rfind('！', 0, 52), d.rfind('，', 0, 52),
                  d.rfind('；', 0, 52), d.rfind('、', 0, 52))
        d = d[:cut] if cut >= 18 else d[:52]
        d = d.strip('，。、； ')
    if d and d[-1] not in '。！？…':
        d += '。'
    return d


def build_library(dry=False):
    books = {}
    for f in sorted(glob.glob(os.path.join(ROOT, '*/index.html'))):
        m = book_meta(f)
        if not m['name']:
            continue
        slug = os.path.basename(os.path.dirname(f))
        cover = resolve_cover(slug, m['cover'])
        cats = category(m['name'], m['tags'])
        # 同名目录去重：有真封面 > 页面体积
        score = (1 if cover else 0, m['bytes'])
        prev = books.get(m['name'])
        if prev and prev['score'] >= score:
            continue
        books[m['name']] = {'n': m['name'], 's': slug, 'c': cover, 't': cats,
                            'd': m['desc'][:60], 'score': score}
    root_meta = book_meta(os.path.join(ROOT, 'index.html'))
    nm = root_meta['name'] or '当下的力量'
    if nm not in books:
        c = 'media/ch2.jpg' if os.path.exists(os.path.join(ROOT, 'media/ch2.jpg')) else ''
        books[nm] = {'n': nm, 's': '.', 'c': c, 't': '心理与成长',
                     'd': root_meta['desc'][:60], 'score': (0, 0)}
    items = [{k: v for k, v in b.items() if k != 'score'} for b in books.values()]
    for it in items:
        it.update(scan_meta(it['s']))
        # 封面缩略图：thumbs/<slug>.webp 存在则用作卡片图，原图留在 cf
        base = 'root' if it['s'] == '.' else it['s']
        for ext in ('jpg', 'webp'):
            tp = os.path.join(ROOT, 'thumbs', base + '.' + ext)
            if os.path.exists(tp):
                it['cf'] = it['c']
                it['c'] = 'thumbs/' + base + '.' + ext
                break
        it['d'] = clean_desc(it.get('d', ''), it['n'], it['t'], it['s'])
    items.sort(key=lambda b: b['n'])
    import json
    data = json.dumps(items, ensure_ascii=False).replace('</', '<\\/')
    page = (LIB_TPL.replace('__COUNT__', str(len(items)))
                    .replace('__CARDS__', '')
                    .replace('__DATA__', data))
    out = os.path.join(ROOT, 'books.html')
    if not dry:
        open(out, 'w', encoding='utf-8').write(page)
    no_cover = sum(1 for b in items if not b['c'])
    print('books.html: %d 本（去重后）%.1fKB | 无封面 %d 本' % (
        len(items), len(page.encode('utf-8')) / 1024, no_cover))
    return len(items)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-pill', action='store_true')
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--only-library', action='store_true', help='只重建书库页，不动 186 个书页')
    a = ap.parse_args()
    if not a.no_pill and not a.only_library:
        fix_pages(a.dry)
    build_library(a.dry)
    return 0


if __name__ == '__main__':
    sys.exit(main())
