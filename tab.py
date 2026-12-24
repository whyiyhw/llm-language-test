import json
from math import comb,sqrt
L=lambda p:[json.loads(l) for l in open(p)]
S={}
def put(key,rows): S[key]={(d['level'],d['seed']):d for d in rows}
for g in('en','zh','rough','sw'): put(('一',g),[d for d in L('a.jsonl') if d['lang']==g]); 
for b,t in(('en','zh'),('zh','en')): put(('一',b+'+'+t),[d for d in L('c.jsonl') if d['body']==b and d['tail']==t])
for g in('en','zh'): put(('高',g),[d for d in L('h.jsonl') if d['lang']==g])
for g in('en','zh','kou'): put(('二',g),[d for d in L('d.jsonl') if d['lang']==g])
for g in('ja','jk'): put(('二',g),[d for d in L('j.jsonl') if d['lang']==g])
def wil(k,n,z=1.96): p=k/n; c=(p+z*z/2/n)/(1+z*z/n); h=z*sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n); return max(0,c-h),min(1,c+h)
R={}
for k,v in S.items():
    d=list(v.values()); assert len(d)==42 and not any(x['err'] for x in d); t=[x for x in d if x['out']>30]; n=[x for x in d if x['out']<=30]
    ok=sum(x['ok'] for x in d); e=S[k[0],'en']; a=sum(e[i]['ok'] and not v[i]['ok'] for i in v); b=sum(v[i]['ok'] and not e[i]['ok'] for i in v); m=a+b
    R[k]=dict(ok=ok,ci=wil(ok,42),t=len(t),tok=sum(x['ok'] for x in t),n=len(n),nok=sum(x['ok'] for x in n),diff=(ok-sum(x['ok'] for x in e.values()))/42,p=min(1,2*sum(comb(m,j) for j in range(min(a,b)+1))/2**m) if m else 1)
for b in '一高二':
    ks=sorted([k for k in R if k[0]==b and k[1]!='en'],key=lambda k:R[k]['p']); adj=0
    for i,k in enumerate(ks): adj=max(adj,min(1,R[k]['p']*(len(ks)-i))); R[k]['adj']=adj
B={g:sum(d['ok'] for d in L('b.jsonl') if d['lang']==g) for g in('en','zh','rough','sw')}
if __name__=='__main__':
    for k,r in R.items(): print(k,{x:(round(y,4) if isinstance(y,float) else y) for x,y in r.items() if x!='ci'},'CI %.0f–%.0f'%tuple(100*c for c in r['ci']))
    print('先思考',sum(r['tok'] for r in R.values()),'/',sum(r['t'] for r in R.values()),'直接',sum(r['nok'] for r in R.values()),'/',sum(r['n'] for r in R.values()),'短题总数',42*len(R),'难题',B)
