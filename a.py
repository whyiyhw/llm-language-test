# 样本：42 道短题 × 4 种语言 × 1 遍 = 168 次 Opus 5.6；累计 298 次
import run,json,collections,random
from math import comb
run.DIRECT=True
J=[('ledger',l,f'm{i}',g,0) for i in range(14) for l in(3,4,5) for g in('en','zh','rough','sw')]
run.runall(J,'a.jsonl',14); run.table('a.jsonl',('lang',)); run.table('a.jsonl',('level','lang'))
D={(d['level'],d['seed'],d['lang']):d for d in map(json.loads,open('a.jsonl')) if not d['err']}
I=sorted({k[:2] for k in D}); random.seed(1)
print('\n思考过的比例 / 直接答时的正确率 / 思考后的正确率')
for g in('en','zh','rough','sw'):
    v=[D[i+(g,)] for i in I if i+(g,) in D]; t=[x for x in v if x['out']>30]; n=[x for x in v if x['out']<=30]
    print(g,f"思考 {len(t)}/{len(v)} | 直接答对 {sum(x['ok'] for x in n)}/{len(n)} | 思考后答对 {sum(x['ok'] for x in t)}/{len(t)}",'输入token中位',sorted(x['inp'] for x in v)[len(v)//2])
print('\n和英文逐题配对')
for g in('zh','rough','sw'):
    P=[(D[i+('en',)]['ok'],D[i+(g,)]['ok']) for i in I if i+('en',) in D and i+(g,) in D]
    a=sum(e and not o for e,o in P); b=sum(o and not e for e,o in P); n=a+b
    p=min(1,2*sum(comb(n,k) for k in range(min(a,b)+1))/2**n) if n else 1
    bs=sorted(sum(o-e for e,o in random.choices(P,k=len(P)))/len(P) for _ in range(5000))
    print(g,f"只有英文对 {a}，只有它对 {b}，差 {(b-a)/len(P):+.0%}，95% 区间 {bs[125]:+.0%} 到 {bs[4874]:+.0%}，p={p:.2f}")
