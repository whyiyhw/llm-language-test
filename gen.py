"""出题：3 类题，每类一套数据、四种语言的文字。答案全部由程序算出。"""
import random, functools

LANGS = ("en", "zh", "rough", "sw")
NAMES = "ABCDE"

# ---------- 1. 逻辑计算：按顺序执行带条件的事件 ----------
EV = {
    "move": {
        "en": "Move {n} containers from yard {x} to yard {y}. If yard {x} has fewer than {n}, move all it has.",
        "zh": "从堆场 {x} 移 {n} 个柜子到堆场 {y}。如果堆场 {x} 不足 {n} 个，就把它有的全部移过去。",
        "rough": "move {n} container from yard {x} to {y} , if {x} not have {n} then move all it have",
        "sw": "Hamisha makontena {n} kutoka yadi {x} kwenda yadi {y}. Ikiwa yadi {x} ina makontena chini ya {n}, hamisha yote iliyo nayo.",
    },
    "cmp": {
        "en": "If yard {x} has strictly more containers than yard {y}, add {n} to yard {z}; otherwise remove {m} from yard {x} (never going below 0).",
        "zh": "如果堆场 {x} 的柜子数严格多于堆场 {y}，就给堆场 {z} 加 {n} 个；否则从堆场 {x} 减去 {m} 个（最低减到 0）。",
        "rough": "if yard {x} have more than {y} (same number is not more) , {z} add {n} . if not , {x} remove {m} , lowest is 0",
        "sw": "Ikiwa yadi {x} ina makontena mengi kuliko yadi {y} (idadi sawa haihesabiwi), ongeza {n} kwenye yadi {z}; vinginevyo ondoa {m} kutoka yadi {x} (bila kushuka chini ya 0).",
    },
    "half": {
        "en": "Move half of the containers in yard {x}, rounded down, to yard {y}.",
        "zh": "把堆场 {x} 柜子数的一半（向下取整）移到堆场 {y}。",
        "rough": "take half of yard {x} , round down , move to {y}",
        "sw": "Hamisha nusu ya makontena ya yadi {x}, ikikadiriwa kwenda chini hadi namba nzima, kwenda yadi {y}.",
    },
    "swap": {
        "en": "Swap the entire contents of yard {x} and yard {y}.",
        "zh": "把堆场 {x} 和堆场 {y} 的全部柜子互换。",
        "rough": "yard {x} and {y} exchange all container",
        "sw": "Badilishana makontena yote ya yadi {x} na yadi {y}.",
    },
    "mod": {
        "en": "If the number of containers in yard {x} is divisible by 3, double it; otherwise add {n} to yard {x}.",
        "zh": "如果堆场 {x} 的柜子数能被 3 整除，就把它翻倍；否则给堆场 {x} 加 {n} 个。",
        "rough": "if yard {x} number can divide by 3 no remain , make it double . if not , {x} add {n}",
        "sw": "Ikiwa idadi ya makontena katika yadi {x} inagawanyika kwa 3 bila baki, iongeze mara mbili; vinginevyo ongeza {n} kwenye yadi {x}.",
    },
    "undo": {
        "en": "Set yard {x} to the number of containers yard {y} had immediately before event {k} was carried out.",
        "zh": "把堆场 {x} 的柜子数改成：执行第 {k} 个事件之前那一刻，堆场 {y} 的柜子数。",
        "rough": "yard {x} number change to what yard {y} have just before event {k} run",
        "sw": "Weka idadi ya yadi {x} iwe sawa na idadi ya makontena yadi {y} iliyokuwa nayo mara tu kabla ya tukio la {k} kutekelezwa.",
    },
}
LEDGER = {
    "en": ("Five container yards start with these counts: {s}.\nCarry out the following events in order.\n", "\nAfter the last event, compute: 7 × A + 5 × B + 3 × C + 2 × D + E (letters are the final counts)."),
    "zh": ("五个堆场的初始柜子数是：{s}。\n按顺序执行下面的事件。\n", "\n最后一个事件执行完之后，计算：7 × A + 5 × B + 3 × C + 2 × D + E（字母代表各堆场最终的柜子数）。"),
    "rough": ("have five container yard , begin number is: {s}.\ndo these event one by one in order\n", "\nafter last event done , calculate 7 × A + 5 × B + 3 × C + 2 × D + E , letter is the final number of yard"),
    "sw": ("Yadi tano za makontena zinaanza na idadi hizi: {s}.\nTekeleza matukio yafuatayo kwa mpangilio.\n", "\nBaada ya tukio la mwisho, kokotoa: 7 × A + 5 × B + 3 × C + 2 × D + E (herufi ni idadi za mwisho za yadi)."),
}


def ledger(rng, steps):
    st = {c: rng.randint(20, 90) for c in NAMES}
    init, hist, evs = dict(st), [], []
    for i in range(1, steps + 1):
        hist.append(dict(st))
        k = rng.choice(["move", "cmp", "half", "swap", "mod", "undo", "cmp", "mod"])
        if k == "undo" and i < 6:
            k = "cmp"
        x, y, z = rng.sample(NAMES, 3)
        a = dict(x=x, y=y, z=z, n=rng.randint(7, 48), m=rng.randint(5, 30), k=rng.randint(2, max(2, i - 3)))
        if k == "mod" and st[x] > 400:
            k = "half"
        if k == "move":
            q = min(a["n"], st[x]); st[x] -= q; st[y] += q
        elif k == "cmp":
            if st[x] > st[y]: st[z] += a["n"]
            else: st[x] = max(0, st[x] - a["m"])
        elif k == "half":
            q = st[x] // 2; st[x] -= q; st[y] += q
        elif k == "swap":
            st[x], st[y] = st[y], st[x]
        elif k == "mod":
            st[x] = st[x] * 2 if st[x] % 3 == 0 else st[x] + a["n"]
        else:
            st[x] = hist[a["k"] - 1][y]
        evs.append((k, a))
    ans = sum(w * st[c] for w, c in zip((7, 5, 3, 2, 1), NAMES))
    s = ", ".join(f"{c}={init[c]}" for c in NAMES)
    txt = {l: LEDGER[l][0].format(s=s) + "\n".join(f"{i}. " + EV[k][l].format(**a) for i, (k, a) in enumerate(evs, 1)) + LEDGER[l][1] for l in LANGS}
    return txt, ans


# ---------- 2. 找 bug：规则是文字，代码有错，数出多少个输入结果不对 ----------
SPEC = {
    "en": """A fee is calculated from three inputs: weight (pounds), days (whole days stored) and night (True or False). The rules are:
1. The base fee is {b}.
2. If weight is strictly above {w1}, add {f1}. If it is strictly above {w2}, add {f2} instead of {f1} (not both).
3. The first {free} days are free. Each day after that costs {r}, but this storage part can never exceed {cap}.
4. If night is True, add {nf} — except when weight is strictly above {w2}, in which case no night fee is charged.
5. If the total so far is {t} or more, subtract {d}.

This code is supposed to follow the rules but contains mistakes:""",
    "zh": """一笔费用由三个输入算出：weight（磅）、days（存放的整天数）和 night（True 或 False）。规则如下：
1. 基础费是 {b}。
2. weight 严格大于 {w1} 时加 {f1}；严格大于 {w2} 时改为加 {f2}，不再加 {f1}（两者不同时加）。
3. 前 {free} 天免费，之后每天收 {r}，但存放费这一部分最多不超过 {cap}。
4. night 为 True 时加 {nf}；但 weight 严格大于 {w2} 时不收夜间费。
5. 如果到这一步的总额大于或等于 {t}，减去 {d}。

下面的代码本应按这些规则计算，但里面有错误：""",
    "rough": """one fee is calculate from three input: weight (pound), days (full day of storage) and night (True or False). rule is
1. base fee {b}
2. weight more than {w1} (equal not count) add {f1} . more than {w2} (equal not count) then add {f2} replace the {f1} , not add both
3. first {free} days is free , after that every day {r} , but this storage part max is {cap}
4. night is True add {nf} , but if weight more than {w2} (equal not count) then no night fee
5. if total until now is {t} or bigger , minus {d}

this code should follow the rule but have some mistake:""",
    "sw": """Ada inakokotolewa kutokana na ingizo tatu: weight (uzito kwa pauni), days (idadi ya siku kamili za kuhifadhi) na night (True au False). Kanuni ni hizi:
1. Ada ya msingi ni {b}.
2. Ikiwa weight ni kubwa kuliko {w1} (sawa haihesabiwi), ongeza {f1}. Ikiwa ni kubwa kuliko {w2} (sawa haihesabiwi), ongeza {f2} badala ya {f1} (si zote mbili).
3. Siku {free} za kwanza ni bure. Kila siku baada ya hapo hugharimu {r}, lakini sehemu hii ya uhifadhi haiwezi kuzidi {cap}.
4. Ikiwa night ni True, ongeza {nf} — isipokuwa weight ikiwa kubwa kuliko {w2} (sawa haihesabiwi), ambapo ada ya usiku haitozwi.
5. Ikiwa jumla hadi hapa ni {t} au zaidi, toa {d}.

Msimbo huu unapaswa kufuata kanuni hizo lakini una makosa:""",
}
ASK = {
    "en": "\nFor the inputs below, in how many cases does the code return a value different from the correct fee?\n",
    "zh": "\n对下面这些输入，有多少个的代码返回值和正确费用不一样？\n",
    "rough": "\nfor these input below , how many of them the code return is different with the correct fee ?\n",
    "sw": "\nKwa ingizo zilizo hapa chini, ni katika hali ngapi msimbo unarudisha thamani tofauti na ada sahihi?\n",
}


def bug(rng, n):
    p = dict(b=rng.randrange(100, 200, 5), w1=rng.choice([38000, 40000, 42000]), w2=rng.choice([46000, 48000, 50000]), f1=rng.randrange(40, 90, 5),
             f2=rng.randrange(120, 200, 5), free=rng.choice([2, 3, 4]), r=rng.randrange(20, 45, 5), nf=rng.randrange(30, 75, 5), d=rng.randrange(20, 45, 5))
    p["cap"] = p["r"] * rng.choice([4, 5]) + 10
    p["t"] = p["b"] + p["f1"] + p["cap"]

    def right(w, dy, ng):
        s = p["b"] + (p["f2"] if w > p["w2"] else p["f1"] if w > p["w1"] else 0) + min(p["cap"], max(0, dy - p["free"]) * p["r"])
        s += p["nf"] if ng and not w > p["w2"] else 0
        return s - p["d"] if s >= p["t"] else s

    bugs = rng.sample(["ge", "free", "cap", "night", "gt", "order"], 3)
    code = f"""def fee(weight, days, night):
    total = {p['b']}
    if weight {'>=' if 'ge' in bugs else '>'} {p['w2']}:
        total += {p['f2']}
    elif weight > {p['w1']}:
        total += {p['f1']}
    extra = days - {p['free'] - 1 if 'free' in bugs else p['free']}
    if extra > 0:
        total += {f"min(extra, {p['cap'] // p['r']}) * {p['r']}" if 'cap' in bugs else f"min(extra * {p['r']}, {p['cap']})"}
"""
    disc = f"    if total {'>' if 'gt' in bugs else '>='} {p['t']}:\n        total -= {p['d']}\n"
    ngt = f"    if night and weight <= {p['w1'] if 'night' in bugs else p['w2']}:\n        total += {p['nf']}\n"
    code += (disc + ngt if "order" in bugs else ngt + disc) + "    return total\n"
    ns = {}; exec(code, ns)
    ins = [(rng.choice([p["w1"], p["w2"], p["w1"] + 500, p["w2"] + 700, p["w1"] - 900, p["w2"] - 300]), rng.randint(0, p["free"] + 7), rng.random() < .5) for _ in range(n)]
    ans = sum(ns["fee"](*i) != right(*i) for i in ins)
    lst = "\n".join(f"{k}. weight={w}, days={d}, night={g}" for k, (w, d, g) in enumerate(ins, 1))
    return {l: SPEC[l].format(**p) + f"\n\n```python\n{code}```\n" + ASK[l] + lst for l in LANGS}, ans


# ---------- 3. 规划：一辆车送货，求最小总罚金 ----------
PLAN = {
    "en": ("""One truck must make {n} deliveries, one at a time, in an order you choose. It starts at time 0 and never waits between jobs.
- Each job has a duration (minutes), a deadline (minutes from time 0) and a penalty per minute late.
- Lateness is measured when the job finishes. A job finished exactly on its deadline is not late.
- Switching from a job of one type to a job of the other type adds {sw} minutes before the next job starts. There is no switching time before the first job.
- {p} must be done at some point before {q}.

""", "Job {i}: type {ty}, duration {d}, deadline {dl}, penalty {w} per minute late", "\n\nWhat is the smallest possible total penalty?", "job {}"),
    "zh": ("""一辆卡车要完成 {n} 趟送货，一次只能做一趟，顺序由你定。它从时刻 0 开始，任务之间不会空等。
- 每个任务有时长（分钟）、截止时间（从时刻 0 起算的分钟数）和每迟到一分钟的罚金。
- 是否迟到按任务完成的时刻算。正好在截止时间完成不算迟到。
- 从一种类型的任务换到另一种类型时，下一个任务开始前要多花 {sw} 分钟。第一个任务之前没有切换时间。
- {p}必须在{q}之前的某个时候完成。

""", "任务 {i}：类型 {ty}，时长 {d}，截止时间 {dl}，每迟到一分钟罚 {w}", "\n\n总罚金最小是多少？", "任务 {}"),
    "rough": ("""one truck need do {n} delivery , one time only one , order you decide . start from time 0 , no waiting between job
- every job have duration (minute) , deadline (minute count from time 0) and penalty for every minute late
- late is look at the time job finish . finish exactly at deadline is not late
- change from one type job to other type job , need add {sw} minute before next job start . before first job no this time
- {p} must done some time before {q}

""", "job {i}: type {ty} , duration {d} , deadline {dl} , penalty {w} every minute late", "\n\nwhat is the smallest total penalty can get ?", "job {}"),
    "sw": ("""Lori moja lazima lifanye kazi {n} za kupeleka mizigo, moja baada ya nyingine, kwa mpangilio utakaouchagua. Linaanza wakati 0 na halisubiri kamwe kati ya kazi.
- Kila kazi ina muda wa kuifanya (dakika), muda wa mwisho wa kumaliza (dakika kuanzia wakati 0) na faini kwa kila dakika ya kuchelewa.
- Kuchelewa hupimwa wakati kazi inapomalizika. Kazi iliyomalizika sawasawa na muda wake wa mwisho haijachelewa.
- Kubadilisha kutoka kazi ya aina moja kwenda kazi ya aina nyingine huongeza dakika {sw} kabla ya kazi inayofuata kuanza. Hakuna muda wa kubadilisha kabla ya kazi ya kwanza.
- {p} lazima ifanywe wakati fulani kabla ya {q}.

""", "Kazi {i}: aina {ty}, muda wa kazi dakika {d}, muda wa mwisho {dl}, faini {w} kwa kila dakika ya kuchelewa", "\n\nJumla ndogo kabisa ya faini inayowezekana ni ipi?", "kazi {}"),
}


def solve(js, dl, sw, a, b):
    """按 (已做集合, 最后一个) 做 DP；时刻由集合时长 + 切换次数决定，所以切换次数也进状态。"""
    n = len(js); dur = [0] * (1 << n)
    for m in range(1, 1 << n):
        lo = (m & -m).bit_length() - 1; dur[m] = dur[m & (m - 1)] + js[lo][1]
    f = [dict() for _ in range(1 << n)]
    for i in range(n):
        if i != b: f[1 << i][i, 0] = max(0, js[i][1] - dl[i]) * js[i][2]
    for m in range(1, 1 << n):
        for (last, k), c in f[m].items():
            for j in range(n):
                if m >> j & 1 or (j == b and not m >> a & 1): continue
                k2 = k + (js[j][0] != js[last][0]); m2 = m | 1 << j
                c2 = c + max(0, dur[m2] + k2 * sw - dl[j]) * js[j][2]
                if c2 < f[m2].get((j, k2), 1 << 60): f[m2][j, k2] = c2
        if m != (1 << n) - 1: f[m] = {}
    return min(f[-1].values())


def plan(rng, n):
    while True:
        js = [(rng.choice("XY"), rng.randint(12, 55), rng.randint(1, 9)) for _ in range(n)]
        tot = sum(j[1] for j in js); sw = rng.randint(8, 20)
        dl = [rng.randint(int(tot * .15) + js[i][1], int(tot * .85)) for i in range(n) if int(tot * .15) + js[i][1] < int(tot * .85)]
        if len(dl) < n or len({j[0] for j in js}) < 2: continue
        a, b = rng.sample(range(n), 2)
        best = solve(js, dl, sw, a, b)
        if best: break
    out = {}
    for l in LANGS:
        h, row, q, nm = PLAN[l]
        P, Q = nm.format(a + 1), nm.format(b + 1)
        if l in ("en", "sw"): P = P[0].upper() + P[1:]
        out[l] = h.format(n=n, sw=sw, p=P, q=Q) + "\n".join(row.format(i=i + 1, ty=j[0], d=j[1], dl=dl[i], w=j[2]) for i, j in enumerate(js)) + q
    return out, best


TAIL = {
    "en": "\n\nEnd your reply with one last line in exactly this form: ANSWER: <number>",
    "zh": "\n\n回复的最后一行必须严格写成这个格式：ANSWER: <数字>",
    "rough": "\n\nlast line of your reply must be exactly like this: ANSWER: <number>",
    "sw": "\n\nMalizia jibu lako kwa mstari mmoja wa mwisho wenye muundo huu hasa: ANSWER: <namba>",
}
DIRECT = {
    "en": "\n\nDo not show any working. Reply with only one line in exactly this form: ANSWER: <number>",
    "zh": "\n\n不要写任何过程。只回复一行，严格写成这个格式：ANSWER: <数字>",
    "rough": "\n\nno need write any process , only reply one line exactly like this: ANSWER: <number>",
    "sw": "\n\nUsioneshe hatua zozote za kukokotoa. Jibu kwa mstari mmoja tu wenye muundo huu hasa: ANSWER: <namba>",
}
KIND = {"ledger": ledger, "bug": bug, "plan": plan}


@functools.lru_cache(None)
def make(kind, level, seed):
    txt, ans = KIND[kind](random.Random(f"{kind}-{level}-{seed}"), level)
    return {l: t + TAIL[l] for l, t in txt.items()}, ans


if __name__ == "__main__":
    for k, lv in (("ledger", 7), ("bug", 4), ("plan", 6)):
        t, a = make(k, lv, "demo")
        for l in LANGS: print(f"--- {k} {l} 答案 {a}\n{t[l]}\n")
