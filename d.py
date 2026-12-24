# 样本：42 道短题 × 3 组（标准英文 / 标准中文 / 口语中文）= 126 次 Opus 5.6 medium；累计 592 次（用户已同意）
# 与 a.py 的差别：不设 MAX_THINKING_TOKENS。口语组只换正文，最后一句与标准中文相同。
# 判定（开跑前写定）：主指标 = 正确率，三个两两比较用精确 McNemar + Holm，α=0.05；次要 = 先思考比例，同样检验。
#   标准中文不落后英文 → 之前的差距与那个参数有关；标准中文落后而口语不落后 → 文风；两种都落后 → 更可能是中文本身；其余 → 证据不足。
import run,gen,json,random,time,os,re,concurrent.futures as cf
from math import comb
assert 'MAX_THINKING_TOKENS' not in os.environ
gen.LANGS=('en','zh','rough','sw','kou')
K={"move":"从 {x} 移 {n} 个柜子到 {y} ，{x} 不够 {n} 个就有多少移多少","cmp":"看下 {x} 是不是比 {y} 多（一样多不算），多的话 {z} 加 {n} 个，不是的话 {x} 减 {m} 个，最少减到 0","half":"{x} 拿一半柜子去 {y} ，除不尽就往下取整","swap":"{x} 和 {y} 的柜子全部对调下","mod":"{x} 的柜子数能整除 3 就直接翻倍，不能的话 {x} 加 {n} 个","undo":"{x} 改成第 {k} 步开始之前 {y} 的数量"}
for k,v in K.items(): gen.EV[k]['kou']=v
gen.LEDGER['kou']=("有五个堆场，一开始柜子数是 {s}\n然后按顺序一步步做下面这些\n","\n全部做完之后帮我算下 7 × A + 5 × B + 3 × C + 2 × D + E 是多少，字母就是每个堆场最后的柜子数")
gen.TAIL['kou']=gen.TAIL['zh']; gen.DIRECT['kou']=gen.DIRECT['zh']
G=('en','zh','kou')
def one(j):
    l,s,g=j; t,a=gen.make('ledger',l,s); q=t[g][:-len(gen.TAIL[g])]+gen.DIRECT[g]; r=run.ask(q,think=True)
    m=re.findall(r'ANSWER:\s*\**\s*(-?[\d,]+)',r.get('text','')); x=int(m[-1].replace(',','')) if m else None
    return dict(level=l,seed=s,lang=g,ans=a,got=x,ok=x==a,**r)
old={(d['level'],d['seed'],d['lang']):d for d in map(json.loads,open('a.jsonl'))}
assert all(gen.make('ledger',k[0],k[1])[1]==d['ans'] for k,d in old.items())
print(gen.make('ledger',5,'m1')[0]['kou'][:-len(gen.TAIL['kou'])]+gen.DIRECT['kou'],'\n')
if not os.path.exists('d.jsonl'):
    J=[(l,f'm{i}',g) for i in range(14) for l in(3,4,5) for g in G]; random.Random(9).shuffle(J); t0=time.time()
    with open('d.jsonl','w') as f, cf.ThreadPoolExecutor(14) as ex:
        for x in cf.as_completed([ex.submit(one,j) for j in J]): f.write(json.dumps(x.result(),ensure_ascii=False)+'\n'); f.flush()
    print('用时',round(time.time()-t0))
D={(d['level'],d['seed'],d['lang']):d for d in map(json.loads,open('d.jsonl'))}; I=sorted({k[:2] for k in D})
print('记录',len(D),'出错',sum(bool(d['err']) for d in D.values()),'没给数字',sum(d['got'] is None for d in D.values()),'都含 opus',all('claude-opus-5-6' in d['models'] for d in D.values()),'输出 token 12-65 之间',sum(12<d['out']<66 for d in D.values()))
def show(n,D,G):
    for g in G:
        v=[D[i+(g,)] for i in I]; s=[d for d in v if d['out']<=30]
        print(n,g,f"对 {sum(d['ok'] for d in v)}/42 | 先思考 {42-len(s)} 其中对 {sum(d['ok'] for d in v if d['out']>30)} | 直接答对 {sum(d['ok'] for d in s)}/{len(s)}")
show('新',D,G); show('旧（带参数）',old,('en','zh'))
def mc(f,A,B): 
    a=sum(f(A(i)) and not f(B(i)) for i in I); b=sum(f(B(i)) and not f(A(i)) for i in I); n=a+b
    return a,b,(min(1,2*sum(comb(n,k) for k in range(min(a,b)+1))/2**n) if n else 1)
for nm,f in(('正确率',lambda d:d['ok']),('先思考',lambda d:d['out']>30)):
    R=[(x,y,*mc(f,lambda i:D[i+(x,)],lambda i:D[i+(y,)])) for x,y in(('en','zh'),('en','kou'),('kou','zh'))]; R.sort(key=lambda r:r[4]); adj=0
    for r,(x,y,a,b,p) in enumerate(R): adj=max(adj,min(1,p*(3-r))); print(f'{nm} {x} 对 {y}: 只{x} {a} 只{y} {b} 差 {(a-b)/42:+.0%} p={p:.4f} 校正后 {adj:.4f}')
for g in('en','zh'): print('新旧两批',g,'正确率',mc(lambda d:d['ok'],lambda i:D[i+(g,)],lambda i:old[i+(g,)]),'先思考',mc(lambda d:d['out']>30,lambda i:D[i+(g,)],lambda i:old[i+(g,)]))
