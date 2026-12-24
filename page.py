import os
from tab import R,B
NM={'en':'标准英文','zh':'标准中文','kou':'口语中文','ja':'标准日语','jk':'口语日语','rough':'随手写的英文（语法不全）','sw':'斯瓦希里语','en+zh':'英文题 + 中文结尾','zh+en':'中文题 + 英文结尾'}
GR=[('二','A. 默认思考档位（medium）',('en','kou','zh','ja','jk')),('高','B. 高思考档位（high）',('en','zh')),('一','C. medium，另带一个思考上限参数 ①',('rough','en','sw','en+zh','zh+en','zh'))]
rows=''; md=['| 题目怎么写 | 答对 | 正确率（95% 区间） | 比同组英文 | 先思考的次数 | 直接答时答对 |','|---|---|---|---|---|---|']
for b,t,ks in GR:
    rows+=f'<tr class="g"><td colspan="6">{t}</td></tr>'; md.append(f'| **{t}** | | | | | |')
    for k in ks:
        r=R[b,k]; lo,hi=(round(100*c) for c in r['ci'])
        if k=='en': d,c='基准','b'
        else:
            x=round(100*r['diff']); sg='低' if x<0 else '高'; s=r['adj']<.05
            d=f"{sg} {abs(x)} 点，{'差别可信' if s else '可能是波动'}"; c='bad' if s and x<0 else 'q'
        ds=f"{r['nok']}/{r['n']}" if r['n'] else '全部先思考'
        rows+=f'<tr><td>{NM[k]}</td><td class="n"><b>{r["ok"]}</b>/42</td><td class="n">{r["ok"]/42:.0%} <i>{lo}–{hi}%</i></td><td class="{c}">{d}</td><td class="n">{r["t"]}</td><td class="n">{ds}</td></tr>'
        md.append(f"| {NM[k]} | {r['ok']}/42 | {r['ok']/42:.0%}（{lo}–{hi}%） | {d} | {r['t']} | {ds} |")
rows+='<tr class="g"><td colspan="6">D. 另一套 12 道难题，正常作答（medium）</td></tr>'; md.append('| **D. 另一套 12 道难题，正常作答（medium）** | | | | | |')
assert set(B.values())=={12}
rows+='<tr><td>英文、中文、随手写的英文、斯瓦希里语</td><td class="n"><b>各 12</b>/12</td><td class="n">100% <i>76–100%</i></td><td class="q">没测出差别</td><td class="n">—</td><td class="n">—</td></tr>'
md.append('| 英文、中文、随手写的英文、斯瓦希里语 | 各 12/12 | 100%（76–100%） | 没测出差别 | — | — |')
T=sum(r['tok'] for r in R.values()); assert T==sum(r['t'] for r in R.values()); N=sum(r['nok'] for r in R.values()); M=sum(r['n'] for r in R.values())
html=f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>换一种语言提问，大模型会变笨吗？</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#fff;color:#222;font:16px/1.6 -apple-system,"PingFang SC","Microsoft YaHei",sans-serif}}main{{max-width:1080px;margin:auto;padding:36px 40px}}
h1{{font-size:30px;line-height:1.3;margin:0 0 4px;color:#003166}}.sub{{color:#555770;margin:0 0 18px}}.k{{background:#f3f9ff;border-left:4px solid #007bff;padding:12px 20px;margin:0 0 22px}}.k p{{margin:4px 0}}
.w{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;font-size:15.5px}}th{{text-align:left;color:#555770;font-weight:600;padding:8px 10px;border-bottom:2px solid #003166;white-space:nowrap}}td{{padding:8px 10px;border-bottom:1px solid #e7e7e7}}
th.n,td.n{{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}}i{{font-style:normal;color:#555770;font-size:14px;margin-left:6px}}tr.g td{{background:#e6f0fa;color:#003166;font-weight:600}}.bad{{color:#c02020;font-weight:600}}.q,.b{{color:#555770}}td.bad,td.q,td.b{{white-space:nowrap}}
h2{{font-size:18px;color:#003166;margin:26px 0 6px}}ul{{margin:0;padding-left:20px}}li{{margin:4px 0}}.ex{{background:#fafafa;padding:12px 18px;font-size:14.5px;white-space:pre-line}}
@media(max-width:640px){{main{{padding:22px 16px}}h1{{font-size:24px}}}}</style></head><body><main>
<h1>换一种语言提问，大模型会变笨吗？</h1><p class="sub">Claude Opus 5.6 小型实测，2026 年 12 月</p>
<div class="k"><p><b>短计算题、要求直接报答案时：标准中文和日语比英文低约 25 个百分点。</b>斯瓦希里语没测出差别。</p>
<p><b>关键在模型有没有先思考：</b>先思考的 {T} 次全对，直接报答案的 {M} 次只对了 {N} 次。标准中文题最少触发思考。</p>
<p><b>开高思考档位后，</b>标准中文从 40% 左右升到 88%，英文 42 题全对。</p></div>
<div class="w"><table><thead><tr><th>题目怎么写</th><th class="n">答对</th><th class="n">正确率（95% 区间）</th><th>比同组英文</th><th class="n">先思考的次数</th><th class="n">直接答时答对</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>怎么测的</h2><ul><li>A、B、C 用同样 42 道题，只换语言或写法。每题 3–5 步，答案由程序算出并判分。每题每种写法问 1 遍。</li>
<li>模型可以自己决定要不要先在内部思考，题目只要求它最后回一行答案。是否思考按输出长度判断。</li>
<li>“差别可信”指按同一道题配对检验、并做多重比较校正后 p &lt; 0.05；没达到的写“可能是波动”。</li>
<li>① C 组多带了“思考上限设为 0”的参数，它没能真的关掉思考。A 组去掉后重测，中文仍然偏低。A 组的日语比英文、中文晚一批测。</li></ul>
<h2>题目示例</h2><div class="ex">五个堆场的初始柜子数是：A=53, B=33, C=41, D=79, E=74。按顺序执行下面的事件。
1. 把堆场 C 柜子数的一半（向下取整）移到堆场 E。
2. 如果堆场 B 的柜子数能被 3 整除，就把它翻倍；否则给堆场 B 加 13 个。
3. 如果堆场 D 的柜子数能被 3 整除，就把它翻倍；否则给堆场 D 加 34 个。
最后计算：7 × A + 5 × B + 3 × C + 2 × D + E。</div>
<h2>不能说明什么</h2><ul><li>不能说明中文或日语会让模型“智商变低”。短题只有加减移动这一种，每种语言只有一两种写法。</li>
<li>难题四种语言全对，说明题目对它偏容易，不能证明没有差别；难题没有测日语。</li><li>只测了 Claude Opus 5.6，换别的模型结果可能不同。</li></ul></main></body></html>'''
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'table.html'),'w').write(html); print('\n'.join(md)); print(T,N,M)
