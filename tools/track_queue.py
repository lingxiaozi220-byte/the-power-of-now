#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""熙祺智书 · 埋点 v3：本地队列兜底
接口目前 404/403（拿不到平台 token），事件先落 localStorage('xz_q')，
最多 200 条，下次打开/恢复在线时按序补传；接口修好后历史事件不丢。
幂等：页面已含 XZ_TRACK_V3 则跳过（--force 可覆盖）。
用法：python3 tools/track_queue.py [--force]
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = 'https://4kyy5784jsu53.aiforce.cloud/openapi/reading-tracker/track'
MARK_OLD = '/* 熙祺智书 · 阅读埋点 v2'
MARK_NEW = '/* 熙祺智书 · 阅读埋点 v3'

TEMPLATE = '''<script>
/* 熙祺智书 · 阅读埋点 v3（本地队列兜底：接口不可用时先存，恢复后自动补传） */
(function(){try{
var BK='__BK__',SEL='__SEL__',FIN='__FIN__',API='__API__';
var QK='xz_q',MAXQ=200;
var vid=(function(){try{var v=localStorage.getItem('xiqi_vid');if(!v){
v='xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g,function(c){var r=Math.random()*16|0;
return (c==='x'?r:(r&0x3|0x8)).toString(16);});localStorage.setItem('xiqi_vid',v);}return v;}catch(e){return 'anon';}})();
function rq(){try{return JSON.parse(localStorage.getItem(QK)||'[]');}catch(e){return [];}}
function sq(a){try{localStorage.setItem(QK,JSON.stringify(a.slice(-MAXQ)));}catch(e){}}
function post(p){return fetch(API,{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify(p),keepalive:true}).then(function(r){return r.ok;}).catch(function(){return false;});}
var flushing=false;
function flush(){
  if(flushing)return;
  var q=rq(); if(!q.length)return;
  flushing=true; var sent=0;
  (function step(){
    if(!q.length||sent>=8){flushing=false;return;}
    post(q[0]).then(function(ok){
      if(!ok){sq(q);flushing=false;return;}
      q.shift(); sq(q); sent++; step();
    });
  })();
}
var last=0;
function track(ev,ch){
  var n=Date.now(); if(ev==='view'&&n-last<5000)return; last=n;
  sq(rq().concat([{bookKey:BK,eventType:ev,chapterId:ch||'',visitorId:vid,ts:n}]));
  flush();
}
track('view');
setInterval(function(){track('view');},30000);
window.addEventListener('online',flush);
document.addEventListener('visibilitychange',function(){if(!document.hidden)flush();});
function hook(){
  if(!('IntersectionObserver' in window))return;
  var els=[].slice.call(document.querySelectorAll(SEL));
  if(!els.length)return;
  var done={},firedFin=false;
  var io=new IntersectionObserver(function(es){
    es.forEach(function(en){
      if(!en.isIntersecting)return;
      var el=en.target,id=el.id||'';
      if(id&&!done[id]&&!id.match(/^(wall|finalQuiz|finalQuiz2|fin|cover)$/)){done[id]=1;track('chapter_read','__P__'+id);}
      var isFin=(FIN==='last')?(el===els[els.length-1]):el.matches(FIN);
      if(isFin&&!firedFin){firedFin=true;track('finish');}
    });
  },{threshold:0.25});
  els.forEach(function(el){io.observe(el);});
}
var tries=0;
(function boot(){
  if(document.readyState!=='loading')hook();
  else document.addEventListener('DOMContentLoaded',hook);
  setTimeout(function(){if(++tries<5){hook();setTimeout(boot,tries*1200);}},1200);
})();
}catch(e){}})();
</script>'''

PAGES = [
    {'file': 'index.html', 'bk': '.', 'sel': 'section.sec', 'fin': 'last',
     'p': 'ch'},
    {'file': 'biancheng/index.html', 'bk': 'biancheng',
     'sel': 'section[id^="act"],section#finish', 'fin': 'section#finish', 'p': 'act'},
    {'file': 'tang/index.html', 'bk': 'tang', 'sel': '.poem-card', 'fin': 'last',
     'p': 'poem'},
]


def render(page):
    s = (TEMPLATE.replace('__BK__', page['bk']).replace('__SEL__', page['sel'])
         .replace('__FIN__', page['fin']).replace('__API__', API)
         .replace('__P__', page['p']))
    return s


def main():
    force = '--force' in sys.argv
    for page in PAGES:
        path = os.path.join(ROOT, page['file'])
        html = open(path, encoding='utf-8').read()
        if MARK_NEW in html and not force:
            print('skip(already) %s' % page['file'])
            continue
        blk = render(page)
        if MARK_OLD in html:
            pos = html.index(MARK_OLD)
            st = html.rindex('<script>', 0, pos)
            en = html.index('</script>', pos) + len('</script>')
            html = html[:st] + blk + html[en:]
        else:
            en = html.rindex('</body>')
            html = html[:en] + blk + '\n\n' + html[en:]
        open(path, 'w', encoding='utf-8').write(html)
        print('ok %s  script_len=%d' % (page['file'], len(blk)))


if __name__ == '__main__':
    sys.exit(main())
