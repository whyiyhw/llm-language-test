import json,re,collections,statistics as st,gen
P=[('move',r'Move (\d+) containers from yard (\w) to yard (\w)'),('cmp',r'If yard (\w) has strictly more containers than yard (\w), add (\d+) to yard (\w); otherwise remove (\d+)'),('half',r'Move half of the containers in yard (\w), rounded down, to yard (\w)'),('swap',r'Swap the entire contents of yard (\w) and yard (\w)'),('mod',r'If the number of containers in yard (\w) is divisible by 3, double it; otherwise add (\d+)'),('undo',r'Set yard (\w) to the number of containers yard (\w) had immediately before event (\d+)')]
def parse(t):
    s={k:int(v) for k,v in re.findall(r'([A-E])=(\d+)',t)}; E=[]
    for l in re.findall(r'^\d+\. (.*)$',t,re.M): E.append(next((k,m.groups()) for k,p in P if (m:=re.match(p,l))))
    return s,E
def sim(s,E,v=''):
    s=dict(s); h=[]
    for k,g in E:
        h.append(dict(s))
        if k=='move':
            n,x,y=int(g[0]),g[1],g[2]
            if v=='move反向': x,y=y,x
            q=n if v=='move不设下限' else min(n,s[x]); s[x]-=q; s[y]+=0 if v=='移出不加入' else q
        elif k=='cmp':
            x,y,n,z,m=g[0],g[1],int(g[2]),g[3],int(g[4]); c=s[x]>s[y]
            if v=='比较判反': c=not c
            if c: s[z]+=n
            else: s[y if v=='减错堆场' else x]=max(0,s[y if v=='减错堆场' else x]-m)
            if v=='两支都做' and c: s[x]=max(0,s[x]-m)
        elif k=='half':
            x,y=g; q=(s[x]+1)//2 if v=='向上取整' else s[x]//2; s[x]-=q; s[y]+=0 if v=='移出不加入' else q
            if v=='half只加不减': s[x]+=q
        elif k=='swap':
            if v!='忽略互换': s[g[0]],s[g[1]]=s[g[1]],s[g[0]]
        elif k=='mod':
            x,n=g[0],int(g[1]); c=s[x]%3==0
            if v=='整除判反': c=not c
            s[x]=(s[x]*3 if v=='翻倍当三倍' else s[x]*2) if c else s[x]+n
            if v=='两支都做' and c: s[x]+=n
        else: s[g[0]]=h[min(len(h)-1,int(g[2])-(0 if v=='undo取事件后' else 1))][g[1]]
    return sum(w*s[c] for w,c in zip((7,5,3,2,1),'ABCDE'))
V=['move反向','move不设下限','移出不加入','比较判反','减错堆场','两支都做','向上取整','half只加不减','忽略互换','整除判反','翻倍当三倍','undo取事件后']
R=[dict(json.loads(l),src='a') for l in open('a.jsonl')]+[dict(json.loads(l),src='c') for l in open('c.jsonl')]+[dict(json.loads(l),src='h') for l in open('h.jsonl')]
X={}
for d in R:
    i=(d['level'],d['seed']); d['body']=d.get('body') or d['lang']
    if i not in X:
        t,a=gen.make('ledger',*i); s,E=parse(t['en']); assert sim(s,E)==a and len(E)==i[0]; X[i]=(s,E,a)
print('解析与答案一致',len(X))
for g in('en','zh','rough','sw'):
    w=[d for d in R if d['body']==g and not d['ok']]; hit=collections.Counter(); any_=0
    for d in w:
        s,E,a=X[d['level'],d['seed']]; m=[v for v in V if sim(s,E,v)==d['got']!=a]; any_+=bool(m); hit.update(m)
    e=[abs(d['got']-d['ans']) for d in w]
    print(g,'做错',len(w),'符合某种误读',any_,dict(hit),'| 误差中位',st.median(e),'≤10 的',sum(x<=10 for x in e),'相对误差中位 %.1f%%'%(100*st.median(x/d['ans'] for x,d in zip(e,w))))
print('\n含某类事件时：先思考比例 en / zh（medium，a+c）；直接答的正确率')
for k,_ in P:
    o=[]
    for g in('en','zh'):
        v=[d for d in R if d['body']==g and d['src']!='h' and any(e[0]==k for e in X[d['level'],d['seed']][1])]; n=[d for d in v if d['out']<=30]
        o.append(f"{g} 想 {len(v)-len(n)}/{len(v)} 直接对 {sum(d['ok'] for d in n)}/{len(n)}")
    print(k,' | '.join(o))
print('\n同语言同题：medium 直接答错 → high')
A={(d['level'],d['seed'],d['lang']):d for d in R if d['src']=='a'}; H={(d['level'],d['seed'],d['lang']):d for d in R if d['src']=='h'}
for g in('en','zh'):
    w=[k for k in H if k[2]==g and not A[k]['ok']]; print(g,len(w),'其中 high 思考且对',sum(H[k]['ok'] and H[k]['out']>30 for k in w),'high 仍直接答且对',sum(H[k]['ok'] and H[k]['out']<=30 for k in w),'仍错',sum(not H[k]['ok'] for k in w))
print('\n输入 token 中位 / 字符数中位');
for g in('en','zh','rough','sw'):
    v=[d for d in R if d['src']=='a' and d['lang']==g]; print(g,st.median(d['inp'] for d in v),st.median(len(gen.make('ledger',d['level'],d['seed'])[0][g]) for d in v),'各步数思考次数',{l:sum(d['out']>30 for d in v if d['level']==l) for l in(3,4,5)})
