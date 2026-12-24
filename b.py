# 样本：12 道难题 × 4 种语言 × 1 遍 = 48 次 Opus 5.6（medium 思考）
import run
J=[(k,l,f'b{i}',g,0) for i in range(4) for k,l in(('ledger',200),('bug',250),('plan',13)) for g in('en','zh','rough','sw')]
run.runall(J,'b.jsonl',14); run.table('b.jsonl',('lang',)); run.table('b.jsonl',('kind','lang'))
