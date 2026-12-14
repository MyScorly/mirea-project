"""ОГЭ №4 — кратчайший путь по таблице дорог."""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main, md_table, wrap_items  # noqa: E402

N = 4
PREF = "oge"
TY = {1: "Кратчайший путь", 2: "Кратчайший путь через пункт", 3: "Кратчайший путь в обход пункта"}
TASKS = [
    dict(ty=1, v="ABCDE", e="AB2 AC5 BC2 BD7 CD2 CE7 DE1", s="A", f="E"),
    dict(ty=1, v="ABCDEF", e="AB4 AC1 BC2 BD5 CE8 DE2 DF7 EF1 BF12", s="A", f="F"),
    dict(ty=2, v="ABCDEF", e="AB3 AC6 BC2 BD4 CD1 CE5 DE3 DF6 EF2", s="A", f="F", via="C"),
    dict(ty=1, v="ABCDEF", e="AB1 AD4 BC3 BD2 CE6 CF9 DE5 EF2", s="A", f="F"),
    dict(ty=3, v="ABCDEF", e="AB2 AC4 BC1 BE7 CD3 DE2 DF5 EF1", s="A", f="F", avoid="D"),
    dict(ty=2, v="ABCDE", e="AB5 AC2 AD7 BC1 BE4 CD3 DE1", s="A", f="E", via="B"),
    dict(ty=1, v="ABCDEF", e="AB6 AC2 AE9 BC3 BD1 CE5 DE2 DF4 EF6", s="A", f="F"),
    dict(ty=3, v="ABCDEF", e="AB3 AC2 BD4 CD1 CE6 DE2 DF8 EF3 BF11", s="A", f="F", avoid="E"),
    dict(ty=2, v="ABCDEF", e="AB2 AC3 BC1 BD6 CE4 DE1 DF2 EF5", s="B", f="F", via="E"),
    dict(ty=1, v="ABCDE", e="AB9 AC3 AD8 BC4 BE2 CD3 CE9 DE2", s="A", f="B"),
]
RU = dict(zip("ABCDEF", "АБВГДЕ"))


def edges(t):
    return {frozenset((x[0], x[1])): int(x[2:]) for x in t["e"].split()}


def render(t):
    V = t["v"]
    E = edges(t)
    rows = [[RU[a]] + ["" if a == b else E.get(frozenset((a, b)), "") for b in V] for a in V]
    tab = md_table([""] + [RU[b] for b in V], rows)
    s, f = RU[t["s"]], RU[t["f"]]
    if t["ty"] == 1:
        ask = f"Определите длину кратчайшего пути между пунктами {s} и {f}."
    elif t["ty"] == 2:
        ask = f"Определите длину кратчайшего пути между пунктами {s} и {f}, проходящего через пункт {RU[t['via']]}."
    else:
        ask = f"Определите длину кратчайшего пути между пунктами {s} и {f}, не проходящего через пункт {RU[t['avoid']]}."
    text = (f"Между населёнными пунктами {', '.join(RU[x] for x in V)} построены дороги, протяжённость которых "
            f"(в километрах) приведена в таблице. Пустая клетка — прямой дороги нет.\n\n{tab}\n\n{ask} "
            "Передвигаться можно только по дорогам, протяжённость которых указана в таблице. Каждый пункт можно посетить только один раз.")
    expl = ("1. Удобно нарисовать граф: вершины — пункты, рёбра — дороги с длинами.\n"
            f"2. Идём от пункта {s} и для каждого пункта записываем наименьшее известное расстояние, постепенно улучшая его "
            "(как в алгоритме Дейкстры). Не забываем про обходные пути: две короткие дороги бывают короче одной длинной.\n"
            "3. Программа перебирает все пути без повторов пунктов и выбирает самый короткий с нужным условием.")
    roads = wrap_items(f"('{RU[a]}', '{RU[b]}'): {w}" for a, b, w in ((sorted(k)[0], sorted(k)[1], w) for k, w in E.items()))
    upd = "best = min(best, dist)"
    if t["ty"] == 2:
        upd = f"if '{RU[t['via']]}' in path:\n            best = min(best, dist)"
    if t["ty"] == 3:
        upd = f"if '{RU[t['avoid']]}' not in path:\n            best = min(best, dist)"
    code = f"""roads = {{{roads}}}
def length(a, b):
    return roads.get((a, b)) or roads.get((b, a))

best = 10**9
def go(path, dist):
    global best
    v = path[-1]
    if v == '{f}':
        {upd}
        return
    for u in '{''.join(RU[x] for x in V)}':
        if u not in path and length(v, u):
            go(path + u, dist + length(v, u))

go('{s}', 0)
print(best)
"""
    return text, expl, code


def solve(t):
    V, E = t["v"], edges(t)
    best = None
    mids = [x for x in V if x not in (t["s"], t["f"])]
    for k in range(len(mids) + 1):
        for mid in itertools.permutations(mids, k):
            p = (t["s"],) + mid + (t["f"],)
            if t["ty"] == 2 and t["via"] not in p:
                continue
            if t["ty"] == 3 and t["avoid"] in p:
                continue
            ws = [E.get(frozenset((p[i], p[i + 1]))) for i in range(len(p) - 1)]
            if all(ws):
                d = sum(ws)
                best = d if best is None else min(best, d)
    # задача должна быть «с подвохом»: прямая дорога (если есть) не короче ответа
    return best


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу демоверсии ОГЭ ФИПИ 2026, №4 (кратчайший путь по таблице)", 2: "по образцу заданий ОГЭ, №4 (путь через пункт)",
       3: "по образцу заданий ОГЭ, №4 (путь в обход пункта)"}


def _mk(r):
    V = "ABCDEF"[:r.choice([5, 6, 6])]
    pairs = [(a, b) for i, a in enumerate(V) for b in V[i + 1:]]
    r.shuffle(pairs)
    m = r.randint(len(V) + 1, min(len(pairs), len(V) + 4))
    es = sorted(pairs[:m])
    e = " ".join(f"{a}{b}{r.randint(1, 12)}" for a, b in es)
    ty = r.choice([1, 1, 2, 3])
    s, f = r.sample(V, 2) if r.random() < 0.3 else (V[0], V[-1])
    t = dict(ty=ty, v=V, e=e, s=s, f=f)
    mids = [x for x in V if x not in (s, f)]
    if ty == 2:
        t["via"] = r.choice(mids)
    elif ty == 3:
        t["avoid"] = r.choice(mids)
    return t


def _accept(t, a):
    if a in ("None", ""):
        return False
    E = edges(t)
    direct = E.get(frozenset((t["s"], t["f"])))
    if direct is not None and direct <= int(a) and t["ty"] == 1:
        return False
    if t["ty"] in (2, 3):   # условие действительно меняет ответ
        free = solve.raw(dict(t, ty=1)) if hasattr(solve, "raw") else solve(dict(t, ty=1))
        return free != int(a)
    return True


gen.extend(sys.modules[__name__], [_mk], 250, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
