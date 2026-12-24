# 样本：42 道短题 × 中/英 × 1 遍 = 84 次 Opus 5.6（effort high）；其余条件与 a.py 相同
# 判定（开跑前写定）：主指标 = high 下中英正确率差（精确 McNemar，α=0.05）；次要 = 差距相对 medium 的变化（按题 bootstrap 95% 区间）
import run,gen,json,random,time,os,re,inspect,concurrent.futures as cf
from math import comb
src=inspect.getsource(run.ask); assert src.count("'medium'")==1; exec(src.replace("'medium'","'high'"),run.__dict__); run.DIRECT=True
if not os.path.exists('h.jsonl'):
    J=[('ledger',l,f'm{i}',g,0) for i in range(14) for l in(3,4,5) for g in('en','zh')]; random.Random(5).shuffle(J); t0=time.time()
    with open('h.jsonl','w') as f, cf.ThreadPoolExecutor(14) as ex:
        for x in cf.as_completed([ex.submit(run.one,j) for j in J]): f.write(json.dumps(x.result(),ensure_ascii=False)+'\n'); f.flush()
    print('用时',round(time.time()-t0))
def load(p): return {(d['level'],d['seed'],d['lang']):d for d in map(json.loads,open(p))}
M,H=load('a.jsonl'),load('h.jsonl'); I=sorted({k[:2] for k in H})
print('high 出错',sum(bool(d['err']) for d in H.values()),'没给数字',sum(d['got'] is None for d in H.values()),'都含 opus',all('claude-opus-5-6' in d['models'] for d in H.values()))
for n,D in(('medium',M),('high',H)):
    for g in('en','zh'):
        v=[D[i+(g,)] for i in I]; s=[d for d in v if d['out']<=30]
        print(n,g,f"对 {sum(d['ok'] for d in v)}/42 | 先思考 {42-len(s)} 其中对 {sum(d['ok'] for d in v if d['out']>30)} | 直接答对 {sum(d['ok'] for d in s)}/{len(s)} | 平均输出 {sum(d['out'] for d in v)/42:.0f} | 秒中位 {sorted(d['sec'] for d in v)[21]}")
    a=sum(D[i+('en',)]['ok'] and not D[i+('zh',)]['ok'] for i in I); b=sum(D[i+('zh',)]['ok'] and not D[i+('en',)]['ok'] for i in I); k=a+b
    print('  只英文对',a,'只中文对',b,'p=%.3f'%(min(1,2*sum(comb(k,j) for j in range(min(a,b)+1))/2**k) if k else 1))
random.seed(1); g=lambda D,i:D[i+('zh',)]['ok']-D[i+('en',)]['ok']
for n,x in(('high 差距 中-英',[g(H,i) for i in I]),('差距变化 high-medium',[g(H,i)-g(M,i) for i in I])):
    bs=sorted(sum(random.choices(x,k=42))/42 for _ in range(5000)); print(n,f'{sum(x)/42:+.0%}，95% 区间 {bs[125]:+.0%} 到 {bs[4874]:+.0%}')
