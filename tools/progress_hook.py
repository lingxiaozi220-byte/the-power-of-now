#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给《当下的力量》根页加「读到哪里」记录 + 续读胶囊。

根页此前只存 pon-fs（字号），不记录阅读位置 —— 书库的「我的书架」因此拿不到这本书的进度。
本脚本注入 pon_last / pon_read（localStorage），并在回访时于右下角出现「继续第 N 章」。

幂等：以 <!-- pon-progress --> 标记判断，已注入则跳过；--force 可重写。
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = '<!-- pon-progress -->'

BLOCK = MARK + r'''
<style>
#ponResume{position:fixed;right:16px;bottom:18px;z-index:130;display:none;
  align-items:center;gap:8px;padding:10px 16px;border-radius:999px;
  background:rgba(24,21,17,.92);color:#e8c98a;border:1px solid rgba(232,201,138,.45);
  font-size:13px;letter-spacing:.04em;cursor:pointer;backdrop-filter:blur(8px);
  box-shadow:0 8px 26px rgba(0,0,0,.35);transition:opacity .25s,transform .25s}
#ponResume:hover{transform:translateY(-2px)}
#ponResume span{opacity:.72;font-size:11.5px}
body.night #ponResume{background:rgba(30,28,24,.94)}
</style>
<div id="ponResume" role="button" tabindex="0"></div>
<script>
(function(){
  var PK_LAST='pon_last', PK_READ='pon_read';
  var CHAPS=[];
  ['chap1','ch2','ch3','ch4','ch5','ch6','ch7','ch8','ch9','ch10'].forEach(function(id,i){
    var el=document.getElementById(id); if(el) CHAPS.push({n:i+1,el:el,id:id});
  });
  if(!CHAPS.length) return;
  function get(k,def){try{var v=localStorage.getItem(k);return v?JSON.parse(v):def;}catch(e){return def;}}
  function set(k,v){try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}
  var last=get(PK_LAST,0), read=get(PK_READ,[]);
  if(typeof last!=='number') last=0;
  if(!Array.isArray(read)) read=[];

  var pill=document.getElementById('ponResume');
  function lbl(n){return '继续第 '+n+' 章';}
  function go(n){
    var t=CHAPS.filter(function(c){return c.n===n;})[0];
    if(!t) return;
    var y=t.el.getBoundingClientRect().top+window.pageYOffset-8;
    window.scrollTo({top:y,behavior:'smooth'});
  }
  if(last>=2 && !location.hash){
    pill.innerHTML=lbl(last)+' <span>→</span>';
    pill.style.display='flex';
  }
  function hide(){pill.style.display='none';}
  pill.addEventListener('click',function(){go(last);hide();});
  pill.addEventListener('keydown',function(e){if(e.key==='Enter'){go(last);hide();}});
  // 用户自己滚动超过一屏就收起胶囊，避免挡住正文
  var hidden=false;
  window.addEventListener('scroll',function(){
    if(!hidden && window.pageYOffset>200){hidden=true;hide();}
  },{passive:true});

  var cur=0, t=null;
  function measure(){
    var probe=window.pageYOffset+window.innerHeight*0.35;
    var found=0;
    for(var i=0;i<CHAPS.length;i++){
      var top=CHAPS[i].el.getBoundingClientRect().top+window.pageYOffset;
      if(top<=probe+2) found=CHAPS[i].n;
    }
    cur=found||cur;
    if(cur){
      if(cur!==last){last=cur;set(PK_LAST,last);}
      if(read.indexOf(cur)<0){read.push(cur);set(PK_READ,read.slice(-10));}
    }
  }
  function onScroll(){
    if(t) return;
    t=setTimeout(function(){t=null;measure();},420);
  }
  window.addEventListener('scroll',onScroll,{passive:true});
  measure();
  window.__ponMeasure = measure;   // 便于巡检脚本/自动化校验
})();
</script>
'''

def main():
    force = '--force' in sys.argv
    path = os.path.join(ROOT, 'index.html')
    h = open(path, encoding='utf-8').read()
    if MARK in h and not force:
        print('already hooked -> skip')
        return
    if MARK in h:
        h = re.sub(re.escape(MARK) + r'.*?</script>', '', h, count=1, flags=re.S)
    h = h.replace('</body>', BLOCK + '\n</body>', 1)
    open(path, 'w', encoding='utf-8').write(h)
    print('hook injected: index.html %.1fKB' % (len(h.encode('utf-8')) / 1024))

if __name__ == '__main__':
    main()
