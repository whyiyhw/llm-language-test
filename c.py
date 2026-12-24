# 样本：42 道短题 × 2 组（英文题+中文结尾、中文题+英文结尾）= 84 次 Opus 5.6；累计 382 次（用户已同意）
# 判定规则（开跑前写定）：主指标 = 正确率；按题配对做符号翻转检验，两个主效应用 Holm 校正，α=0.05。
#   题目语言显著 → 语言有影响；只有结尾显著 → 提示语的问题；都不显著 → 证据不足，停。次要指标：长输出（>30 token）比例。
import run,gen,json,random,time,os,concurrent.futures as cf
def one(j):
    l,s,b,t=j; tx,a=gen.make('ledger',l,s); q=tx[b][:-len(gen.TAIL[b])]+gen.DIRECT[t]
    r=run.ask(q); import re; m=re.findall(r'ANSWER:\s*\**\s*(-?[\d,]+)',r.get('text','')); g=int(m[-1].replace(',','')) if m else None
    return dict(level=l,seed=s,body=b,tail=t,ans=a,got=g,ok=g==a,**r)
if not os.path.exists('c.jsonl'):
    J=[(l,f'm{i}',b,t) for i in range(14) for l in(3,4,5) for b,t in(('en','zh'),('zh','en'))]; random.Random(3).shuffle(J); t0=time.time()
    # MAX_THINKING_TOKENS 与上一批保持一致
    ask=run.ask; run.ask=lambda q:ask(q,think=False)
    with open('c.jsonl','w') as f, cf.ThreadPoolExecutor(14) as ex:
        for x in cf.as_completed([ex.submit(one,j) for j in J]): f.write(json.dumps(x.result(),ensure_ascii=False)+'\n'); f.flush()
    print('用时',round(time.time()-t0))
D={}
for l in open('a.jsonl'):
    d=json.loads(l)
    if d['lang'] in('en','zh'): D[d['level'],d['seed'],d['lang'],d['lang']]=d
for l in open('c.jsonl'):
    d=json.loads(l); D[d['level'],d['seed'],d['body'],d['tail']]=d
print('记录',len(D),'出错',sum(bool(d['err']) for d in D.values()),'没给数字',sum(d['got'] is None for d in D.values()))
I=sorted({k[:2] for k in D}); C=[(b,t) for b in('en','zh') for t in('en','zh')]
for b,t in C:
    v=[D[i+(b,t)] for i in I]; s=[d for d in v if d['out']<=30]
    print(f"题目{b} 结尾{t}: 对 {sum(d['ok'] for d in v)}/42 | 长输出 {42-len(s)} 其中对 {sum(d['ok'] for d in v if d['out']>30)} | 直接答对 {sum(d['ok'] for d in s)}/{len(s)}")
random.seed(1)
def test(name,f,w):
    x=[sum(w(b,t)*f(D[i+(b,t)]) for b,t in C)/2 for i in I]; o=sum(x)/42
    p=(1+sum(abs(sum(random.choice((-1,1))*z for z in x))/42>=abs(o)-1e-9 for _ in range(20000)))/20001
    bs=sorted(sum(random.choices(x,k=42))/42 for _ in range(5000)); print(f'{name}: {o:+.1%}，95% 区间 {bs[125]:+.0%} 到 {bs[4874]:+.0%}，p={p:.4f}'); return p
B=lambda b,t:1 if b=='zh' else -1; T=lambda b,t:1 if t=='zh' else -1
ok=lambda d:int(d['ok']); lg=lambda d:int(d['out']>30)
p=sorted([(test('正确率 题目换成中文',ok,B),'题目'),(test('正确率 结尾换成中文',ok,T),'结尾')]); a=p[0][0]*2; print('Holm 校正后',p[0][1],round(a,4),p[1][1],round(max(a,p[1][0]),4))
test('正确率 交互（×1/2）',ok,lambda b,t:B(b,t)*T(b,t)); test('长输出比例 题目换成中文',lg,B); test('长输出比例 结尾换成中文',lg,T)
