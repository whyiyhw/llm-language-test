# 样本：40 次 Opus 5.6（英文试跑定难度）
from run import *; import collections
J=[('ledger',l,f'p{i}','en',0) for l in(15,30,50,80) for i in range(3)]+[('bug',l,f'p{i}','en',0) for l in(12,20,30,45) for i in range(3)]+[('plan',l,f'p{i}','en',0) for l in(6,7,8,9) for i in range(4)]
runall(J,'pilot.jsonl',12)
D=collections.defaultdict(list)
for l in open('pilot.jsonl'):
    d=json.loads(l); D[d['kind'],d['level']].append(d)
for k in sorted(D): v=D[k]; print(k,f"{sum(x['ok'] for x in v)}/{len(v)}",'out',[x.get('out') for x in v],'秒',[round(x['sec']) for x in v],'err',[x['err'] for x in v if x['err']],[(x['ans'],x['got']) for x in v if not x['ok']])
