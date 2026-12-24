# 样本：16 次 Opus 5.6（不思考、直接答，英文定难度）
import run; run.DIRECT=True
J=[('ledger',l,f'a{i}','en',0) for l in(4,9) for i in range(3)]+[('bug',l,f'a{i}','en',0) for l in(8,20) for i in range(3)]+[('plan',l,f'a{i}','en',0) for l in(4,6) for i in range(2)]
run.runall(J,'a0.jsonl',4); run.table('a0.jsonl',('kind','level'))
