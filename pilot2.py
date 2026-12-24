# 样本：16 次 Opus 5.6（英文，加大难度定档）；累计 59 次
from run import *; import collections
# 先拿第一轮 Opus 全对的题核对新写的 DP
old=[json.loads(l) for l in open('pilot.jsonl')]; print('DP 与穷举答案一致:',all(gen.make('plan',d['level'],d['seed'])[1]==d['ans'] for d in old if d['kind']=='plan'))
J=[('ledger',200,f'q{i}','en',0) for i in range(3)]+[('ledger',400,f'q{i}','en',0) for i in range(2)]+[('bug',120,f'q{i}','en',0) for i in range(2)]+[('bug',250,f'q{i}','en',0) for i in range(3)]+[('plan',11,f'q{i}','en',0) for i in range(3)]+[('plan',13,f'q{i}','en',0) for i in range(3)]
t0=time.time()
for j in J: gen.make(*j[:3])
print('出题秒',round(time.time()-t0)); runall(J,'pilot2.jsonl',16)
D=collections.defaultdict(list)
for l in open('pilot2.jsonl'):
    d=json.loads(l); D[d['kind'],d['level']].append(d)
for k in sorted(D): v=D[k]; print(k,f"{sum(x['ok'] for x in v)}/{len(v)}",'out',[x.get('out') for x in v],'秒',[round(x['sec']) for x in v],'err',[x['err'] for x in v if x['err']],[(x['ans'],x['got']) for x in v if not x['ok']])
