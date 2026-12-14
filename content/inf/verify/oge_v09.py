"""ОГЭ №9 — количество путей в ориентированном графе."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402
from figs import check_digraph, digraph_svg  # noqa: E402

N = 9
PREF = "oge"
TY = {1: "Количество путей", 2: "Пути через город", 3: "Пути в обход города"}
TASKS = [
    dict(ty=1, e="АБ АГ БВ БГ ВГ ВЕ ГД ГЖ ДЕ ЕЖ ЕЗ ЖЗ", s="А", f="З"),
    dict(ty=1, e="АБ АВ БВ ВГ ВД ГЕ ДЕ ДЖ ЕЖ ЕЗ ЖИ ЗИ", s="А", f="И"),
    dict(ty=2, e="АБ АВ БВ БД ВГ ГД ГЖ ДЕ ДЗ ЕЖ ЕЗ ЖИ ЖК ЗИ ИК", s="А", f="К", via="Ж"),
    dict(ty=3, e="АБ АГ БВ БД ВД ГД ДЕ ДЗ ЕЗ ЕИ ЖЗ ЗИ", s="А", f="И", avoid="Е"),
    dict(ty=1, e="АВ БВ БГ ВГ ВД ГД ГЕ ДЕ ДЗ ЕЗ ЖЗ ЖК ЗИ ЗК ИК", s="Б", f="К"),
    dict(ty=2, e="АБ АГ БВ БД ВГ ГД ГЕ ДЖ ЕЖ ЕИ ЖЗ ЖИ ЗИ", s="А", f="И", via="Г"),
    dict(ty=3, e="АБ БВ БГ ВГ ВД ГЕ ДЕ ЕЖ ЖЗ ЖИ ЗИ ЗК ИК", s="А", f="К", avoid="З"),
    dict(ty=1, e="АБ АГ БГ БД ВГ ВЕ ГД ГЕ ДЖ ЕЖ ЕИ ЖЗ ЖИ ЗИ", s="А", f="И"),
    dict(ty=2, e="АБ АГ БВ БД ВГ ВД ГД ДЖ ДЗ ЕЖ ЖЗ ЗК ИК", s="А", f="К", via="Д"),
    dict(ty=3, e="АБ АГ БВ БГ ВГ ВЕ ГД ГЖ ДЕ ЕЖ ЕЗ ЖЗ", s="А", f="З", avoid="Г"),
]


def roads(t):
    return [(x[0], x[1]) for x in t["e"].split()]


def render(t):
    R = roads(t)
    V = sorted({c for e in R for c in e}, key="АБВГДЕЖЗИК".index)
    lst = ", ".join(f"{a}→{b}" for a, b in R)
    if t["ty"] == 1:
        ask = f"Сколько существует различных путей из города {t['s']} в город {t['f']}?"
    elif t["ty"] == 2:
        ask = f"Сколько существует различных путей из города {t['s']} в город {t['f']}, проходящих через город {t['via']}?"
    else:
        ask = f"Сколько существует различных путей из города {t['s']} в город {t['f']}, не проходящих через город {t['avoid']}?"
    text = (f"На рисунке — схема дорог, связывающих города {', '.join(V)}. По каждой дороге можно двигаться только "
            f"в одном направлении, указанном стрелкой. Список дорог (как на рисунке): {lst}.\n\n{ask}")
    expl = ("1. Для каждого города считаем число путей, ведущих в него из начального: оно равно **сумме** чисел для городов, "
            "из которых в него ведут дороги. Начальному городу пишем 1.\n"
            "2. Идём по городам в алфавитном порядке (все дороги здесь ведут «вперёд»).\n")
    if t["ty"] == 2:
        expl += (f"3. Через {t['via']}: (пути {t['s']}→{t['via']}) × (пути {t['via']}→{t['f']}) — правило умножения.")
    elif t["ty"] == 3:
        expl += f"3. Город {t['avoid']} просто вычёркиваем: ему ставим 0."
    else:
        expl += "3. Число у конечного города — ответ."
    mid = ""
    if t["ty"] == 2:
        body = f"print(count('{t['s']}', '{t['via']}') * count('{t['via']}', '{t['f']}'))"
    elif t["ty"] == 3:
        body = f"print(count('{t['s']}', '{t['f']}', banned='{t['avoid']}'))"
    else:
        body = f"print(count('{t['s']}', '{t['f']}'))"
    code = f"""roads = {t['e']!r}.split()
order = 'АБВГДЕЖЗИК'

def count(start, finish, banned=''):
    ways = {{c: 0 for c in order}}
    ways[start] = 1
    for c in order:                      # города по порядку
        if c == banned:
            ways[c] = 0
            continue
        for r in roads:
            if r[1] == c and r[0] != banned:
                ways[c] += ways[r[0]]
        if c == start:
            ways[c] = 1
    return ways[finish]
{mid}
{body}
"""
    return text, expl, code


def _verts(t):
    return sorted({c for e in roads(t) for c in e}, key="АБВГДЕЖЗИК".index)


def figure(t):
    """v139: схема дорог со стрелками (как на рисунке в ОГЭ) — из того же списка дорог, по которому считается ответ."""
    V = _verts(t)
    return digraph_svg(V, roads(t), f"Схема дорог между городами {V[0]}–{V[-1]}")


def check_figure(t, fig):
    check_digraph(fig, _verts(t), roads(t))


def solve(t):
    R = roads(t)
    paths = []

    def dfs(p):
        if p[-1] == t["f"]:
            paths.append(p)
            return
        for a, b in R:
            if a == p[-1]:
                dfs(p + b)
    dfs(t["s"])
    if t["ty"] == 2:
        paths = [p for p in paths if t["via"] in p]
    if t["ty"] == 3:
        paths = [p for p in paths if t["avoid"] not in p]
    return len(paths)


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу демоверсии ОГЭ ФИПИ 2026, №9 (количество путей в графе)", 2: "по образцу заданий ОГЭ, №9 (пути через город)",
       3: "по образцу заданий ОГЭ, №9 (пути в обход города)"}
_V = "АБВГДЕЖЗИК"


def _mk(r):
    n = r.randint(8, 10)
    V = _V[:n]
    es = set()
    for i in range(1, n):   # в каждый город, кроме первого, ведёт хотя бы одна дорога «назад по алфавиту»
        j = r.randint(max(0, i - 3), i - 1)
        es.add((V[j], V[i]))
    for _ in range(r.randint(3, 7)):
        i = r.randint(0, n - 2)
        j = r.randint(i + 1, min(n - 1, i + 3))
        es.add((V[i], V[j]))
    es = sorted(es, key=lambda e: (_V.index(e[0]), _V.index(e[1])))
    e = " ".join(a + b for a, b in es)
    ty = r.choice([1, 1, 2, 3])
    t = dict(ty=ty, e=e, s=V[0], f=V[-1])
    mids = list(V[1:-1])
    if ty == 2:
        t["via"] = r.choice(mids)
    elif ty == 3:
        t["avoid"] = r.choice(mids)
    return t


def _accept(t, a):
    v = int(a)
    if not 4 <= v <= 300:
        return False
    import figs as _figs   # v148.2: при отборе сразу строгая проверка рисунка (иначе verify отвергнет задание)
    _st = _figs.STRICT
    try:
        _figs.STRICT = True
        check_figure(t, figure(t))
    except AssertionError:
        return False
    finally:
        _figs.STRICT = _st
    if t["ty"] != 1:
        full = solve.raw(dict(t, ty=1)) if hasattr(solve, "raw") else solve(dict(t, ty=1))
        return 0 < v < full
    return True


gen.extend(sys.modules[__name__], [_mk], 250, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
