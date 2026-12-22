# -*- coding: utf-8 -*-
import io,re,json
def zh(s): return re.sub(r'"([^"]*)"','“\\1”',s)
src=io.open('_src_deep.txt',encoding='utf-8').read()
chs,games,cur=[],[],None
for line in src.split('\n'):
    s=line.strip()
    if not s: continue
    if s.startswith('## '):
        p=[x.strip() for x in s[3:].split('|')]
        cur={'n':int(p[0]),'t':zh(p[1]),'h':zh(p[2]),'ico':p[3],'img':p[4],'mini':zh(p[2]),'paras':[]}
        chs.append(cur); games.append({'ico':p[3],'t':zh(p[1]),'d':zh(p[2]),'qs':[]}); continue
    if cur is None: continue
    if s.startswith('!'): cur['paras'].append([{'t':zh(s[1:].strip()),'q':True}])
    elif s.startswith('? '):
        p=[x.strip() for x in s[2:].split('|')]
        games[-1]['qs'].append({'q':zh(p[0]),'opts':[zh(x) for x in p[1:-1]],'a':int(p[-1])})
    else: cur['paras'].append([{'t':zh(s),'q':False}])
adds={}
for line in io.open('_add.txt',encoding='utf-8').read().splitlines():
    if not line.strip(): continue
    n,t=line.split('|',1); adds.setdefault(int(n),[]).append(zh(t.strip()))
for c in chs:
    for t in adds.get(c['n'],[]):
        idx=next((i for i,p in enumerate(c['paras']) if p[0].get('q')),len(c['paras']))
        c['paras'].insert(idx,[{'t':t,'q':False}])
if len(games)!=10: raise SystemExit('chapter count '+str(len(games)))
final=[
 {'q':'悉达多出身于','opts':['商人家庭','婆罗门家庭','武士家庭','船夫家庭'],'a':1},
 {'q':'他认为苦行的问题在于','opts':['太累','只是暂时的麻醉，出来还是同一个“我”','不虔诚','太危险'],'a':1},
 {'q':'他离开佛陀的原因是','opts':['不信佛法','尊敬佛陀，但不能把别人的答案当成自己的答案','怕吃苦','想当老师'],'a':1},
 {'q':'迦摩罗说他“爱得不像爱人”，是因为','opts':['他太穷','他像在看自己演戏，没有真正沉进去','他不会表达','他爱别人'],'a':1},
 {'q':'让他从河边退回岸上的，是','opts':['戈文达','心底自己升起的“Om”','婆薮天','佛陀'],'a':1},
 {'q':'他最后说世界上最重要的是','opts':['智慧','财富','爱','知识'],'a':2},
]
games.append({'ico':'🏆','t':'全书通关','d':'十道关卡之后，回到这条河','qs':final})
badges=['🕉️','🌿','🪷','🌅','🌺','💰','🎲','🌊','👂','🪞','🏆']
badgeNames=['婆罗门之子','苦行林','遇见佛陀','觉醒','迦摩罗','迦摩湿瓦弥','轮回','河边','婆薮天','儿子与伤口','全书通关']
book={'slug':'siddhartha','title':'悉达多','author':'赫尔曼·黑塞（Hermann Hesse）',
 'tags':['文学经典','成长','东方哲学','自我'],
 'intro':'一个什么都有了的婆罗门少年，用一辈子去问同一个问题：我是谁。他做过苦行僧，听过佛陀说法，爱过，赚过，赌过，想过自尽，最后在一条河边学会听。黑塞最薄也最重的一本书。',
 'cover':'art_brahmin.jpg','bgm':'bgm.wav','chapters':chs,'games':games,'badges':badges,'badgeNames':badgeNames,
 'platform':'https://4kyy5784jsu53.doubao.link/app/app_17dxnfyt8s2'}
chars=sum(len(x['t']) for c in chs for p in c['paras'] for x in p)
book['chars']=chars; book['quizCount']=sum(len(g['qs']) for g in games); book['badgeCount']=len(badges); book['_src']='json'
json.dump(book,open('book2.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('chars',chars,'quiz',book['quizCount'],'ch',len(chs))
for c in chs:
    n=sum(len(x['t']) for p in c['paras'] for x in p); print(' ',c['n'],c['t'],n,'段',len(c['paras']))
