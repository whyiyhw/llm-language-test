# 样本：42 道短题 × 2 组（标准日语 / 口语日语）= 84 次 Opus 5.6 medium；累计 676 次
# 条件同 d.py（不设 MAX_THINKING_TOKENS）；英文、中文用 d.jsonl 那一批。两版日语的最后一句相同。
# 判定（开跑前写定）：主指标 = 正确率，标准日语对英文、标准日语对标准中文、口语日语对标准日语，精确 McNemar + Holm，α=0.05；次要 = 先思考比例。
import run,gen,json,random,time,os,re,concurrent.futures as cf
from math import comb
assert 'MAX_THINKING_TOKENS' not in os.environ
gen.LANGS=('en','zh','ja','jk')
JA={"move":"ヤード {x} からヤード {y} へコンテナを {n} 個移します。ヤード {x} に {n} 個ない場合は、あるだけすべて移します。",
"cmp":"ヤード {x} のコンテナ数がヤード {y} より多い場合（同数は含みません）、ヤード {z} に {n} 個追加します。そうでない場合は、ヤード {x} から {m} 個減らします（0 未満にはしません）。",
"half":"ヤード {x} のコンテナ数の半分（端数切り捨て）をヤード {y} へ移します。",
"swap":"ヤード {x} とヤード {y} のコンテナをすべて入れ替えます。",
"mod":"ヤード {x} のコンテナ数が 3 で割り切れる場合は 2 倍にします。そうでない場合は、ヤード {x} に {n} 個追加します。",
"undo":"ヤード {x} のコンテナ数を、手順 {k} を実行する直前のヤード {y} のコンテナ数に変更します。"}
JK={"move":"{x} から {y} に {n} 個移して、{x} に {n} 個なかったらあるだけ全部移して","cmp":"{x} が {y} より多かったら（同じ数はなし） {z} に {n} 個足して、違ったら {x} から {m} 個引いて、下は 0 まで",
"half":"{x} の半分を {y} に移して、割り切れなかったら切り捨てで","swap":"{x} と {y} のコンテナ全部入れ替えて","mod":"{x} の数が 3 で割り切れたら 2 倍にして、ダメなら {x} に {n} 個足して","undo":"{x} を手順 {k} やる直前の {y} の数にして"}
for k in JA: gen.EV[k]['ja']=JA[k]; gen.EV[k]['jk']=JK[k]
gen.LEDGER['ja']=("5 つのコンテナヤードの最初のコンテナ数は次のとおりです：{s}。\n以下の手順を順番に実行してください。\n","\n最後の手順を実行した後、7 × A + 5 × B + 3 × C + 2 × D + E を計算してください（文字は各ヤードの最終的なコンテナ数を表します）。")
gen.LEDGER['jk']=("コンテナヤードが 5 つあって、最初の数は {s}\nこれを上から順番にやって\n","\n全部終わったら 7 × A + 5 × B + 3 × C + 2 × D + E がいくつになるか計算して、文字は各ヤードの最後の数ね")
for g in('ja','jk'): gen.TAIL[g]=gen.TAIL['en']; gen.DIRECT[g]="\n\n途中の過程は一切書かないでください。次の形式の 1 行だけで回答してください：ANSWER: <数字>"
def one(j):
    l,s,g=j; t,a=gen.make('ledger',l,s); q=t[g][:-len(gen.TAIL[g])]+gen.DIRECT[g]; r=run.ask(q,think=True)
    m=re.findall(r'ANSWER[:：]\s*\**\s*(-?[\d,]+)',r.get('text','')); x=int(m[-1].replace(',','')) if m else None
    return dict(level=l,seed=s,lang=g,ans=a,got=x,ok=x==a,**r)
D={(d['level'],d['seed'],d['lang']):d for d in map(json.loads,open('d.jsonl'))}
assert all(gen.make('ledger',k[0],k[1])[1]==d['ans'] for k,d in D.items())
for g in('ja','jk'): print(gen.make('ledger',5,'m1')[0][g][:-len(gen.TAIL[g])]+gen.DIRECT[g],'\n')
if not os.path.exists('j.jsonl'):
    J=[(l,f'm{i}',g) for i in range(14) for l in(3,4,5) for g in('ja','jk')]; random.Random(11).shuffle(J); t0=time.time()
    with open('j.jsonl','w') as f, cf.ThreadPoolExecutor(14) as ex:
        for x in cf.as_completed([ex.submit(one,j) for j in J]): f.write(json.dumps(x.result(),ensure_ascii=False)+'\n'); f.flush()
    print('用时',round(time.time()-t0))
N=[json.loads(l) for l in open('j.jsonl')]; D.update({(d['level'],d['seed'],d['lang']):d for d in N}); I=sorted({k[:2] for k in D})
print('记录',len(N),'出错',sum(bool(d['err']) for d in N),'没给数字',sum(d['got'] is None for d in N),'都含 opus',all('claude-opus-5-6' in d['models'] for d in N),'输出 12-65 之间',sum(12<d['out']<66 for d in N))
for g in('en','zh','kou','ja','jk'):
    v=[D[i+(g,)] for i in I]; s=[d for d in v if d['out']<=30]
    print(g,f"对 {sum(d['ok'] for d in v)}/42 | 先思考 {42-len(s)} 其中对 {sum(d['ok'] for d in v if d['out']>30)} | 直接答对 {sum(d['ok'] for d in s)}/{len(s)} | 输入 token 中位 {sorted(d['inp'] for d in v)[21]}")
def mc(f,x,y):
    a=sum(f(D[i+(x,)]) and not f(D[i+(y,)]) for i in I); b=sum(f(D[i+(y,)]) and not f(D[i+(x,)]) for i in I); n=a+b
    return x,y,a,b,(min(1,2*sum(comb(n,k) for k in range(min(a,b)+1))/2**n) if n else 1)
for nm,f in(('正确率',lambda d:d['ok']),('先思考',lambda d:d['out']>30)):
    R=sorted([mc(f,'en','ja'),mc(f,'ja','zh'),mc(f,'jk','ja')],key=lambda r:r[4]); adj=0
    for r,(x,y,a,b,p) in enumerate(R): adj=max(adj,min(1,p*(3-r))); print(f'{nm} {x} 对 {y}: 只{x} {a} 只{y} {b} 差 {(a-b)/42:+.0%} p={p:.4f} 校正后 {adj:.4f}')
