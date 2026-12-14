"""№1 — соотнесение графа и весовой таблицы."""
import heapq
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main, md_table, wrap_items  # noqa: E402
from figs import check_graph, graph_svg, planar_graph  # noqa: E402

N = 1
TY = {1: "Длина дороги по графу и таблице", 2: "Сумма длин двух дорог", 3: "Кратчайший путь по графу и таблице", 4: "Суммарная длина дорог из пункта"}
L = "АБВГДЕЖЗ"
REF = "по образцу демоверсии КЕГЭ ФИПИ 2026, №1 (граф и весовая таблица)"
TASKS = [
    dict(ty=1, n=7, num={'1-6': 29, '1-7': 15, '2-3': 9, '2-4': 13, '2-6': 33, '3-6': 13, '4-5': 13, '5-6': 5, '6-7': 5}, let='АД АЕ БЕ БЖ ВГ ВЕ ГД ДЕ ЕЖ', q=['БЖ']),
    dict(ty=1, n=7, num={'1-5': 28, '1-6': 31, '2-3': 21, '3-4': 33, '3-5': 11, '3-6': 17, '3-7': 23, '4-6': 11, '4-7': 7, '6-7': 17}, let='АБ АВ АГ АЕ АЖ БГ БЖ ГЖ ДЕ ДЖ', q=['БГ']),
    dict(ty=2, n=7, num={'1-2': 22, '1-7': 38, '2-6': 31, '2-7': 35, '3-6': 29, '3-7': 12, '4-6': 21, '4-7': 11, '5-7': 9, '6-7': 29}, let='АГ АД АЖ БГ БЖ ВЖ ГЕ ГЖ ДЖ ЕЖ', q=['АД', 'ГЖ']),
    dict(ty=1, n=8, num={'1-3': 8, '1-4': 37, '1-7': 19, '1-8': 10, '2-3': 32, '2-6': 33, '3-8': 12, '4-6': 32, '4-7': 13, '5-7': 39, '5-8': 25}, let='АВ АД АЖ БВ БГ БЖ ВГ ВД ГЕ ДЗ ЕЗ', q=['ЕЗ']),
    dict(ty=2, n=7, num={'1-2': 37, '1-3': 17, '2-5': 36, '2-6': 18, '3-4': 24, '3-6': 21, '4-5': 5, '5-7': 26, '6-7': 30}, let='АБ АВ АД БГ ВЕ ГЕ ГЖ ДЕ ДЖ', q=['АВ', 'ГЖ']),
    dict(ty=3, n=8, num={'1-4': 20, '2-3': 7, '2-5': 17, '2-7': 11, '2-8': 10, '3-5': 17, '3-7': 21, '3-8': 23, '4-5': 24, '4-6': 21, '5-6': 15, '7-8': 12}, let='АБ АГ АЗ БГ БЕ БЗ ВД ГЗ ДЕ ДЖ ЕЖ ЕЗ', q=['БВ']),
    dict(ty=3, n=7, num={'1-2': 32, '1-3': 31, '1-4': 33, '1-5': 7, '1-6': 26, '2-7': 39, '3-4': 36, '4-6': 12, '4-7': 28, '5-6': 6, '6-7': 14}, let='АБ АВ АД АЖ БД БЕ ВЖ ГД ГЖ ДЖ ЕЖ', q=['БЖ']),
    dict(ty=2, n=8, num={'1-8': 26, '2-6': 21, '2-8': 16, '3-4': 30, '3-6': 24, '3-8': 37, '4-8': 14, '5-7': 22, '5-8': 22, '6-7': 16, '7-8': 32}, let='АБ АВ БВ БГ БЕ БЖ БЗ ВД ДЕ ДЗ ЕЖ', q=['АБ', 'ВД']),
    dict(ty=1, n=7, num={'1-3': 27, '1-6': 8, '2-3': 18, '2-4': 7, '2-7': 28, '3-7': 16, '4-5': 18, '4-6': 28, '4-7': 28, '5-6': 23}, let='АЕ АЖ БВ БД БЕ ВГ ВД ГЖ ДЕ ЕЖ', q=['БД']),
    dict(ty=2, n=8, num={'1-3': 39, '1-5': 28, '2-4': 7, '2-6': 18, '3-6': 25, '3-7': 26, '3-8': 9, '4-6': 24, '4-7': 11, '4-8': 20, '6-7': 14, '6-8': 36}, let='АВ АД АЕ АЖ БГ БЗ ВГ ВД ВЕ ВЖ ГЕ ГЖ', q=['АД', 'ВГ']),
    dict(ty=1, n=7, num={'1-2': 18, '1-4': 21, '1-6': 27, '1-7': 36, '2-4': 25, '2-6': 30, '3-5': 33, '4-5': 11, '5-6': 5, '6-7': 27}, let='АД БГ БЕ ВД ВЕ ВЖ ГД ГЕ ГЖ ЕЖ', q=['ГД']),
    dict(ty=3, n=7, num={'1-2': 32, '1-3': 12, '1-5': 30, '2-5': 32, '2-6': 36, '3-4': 10, '3-5': 37, '4-5': 30, '5-6': 36, '6-7': 40}, let='АГ БЕ БЖ ВГ ВД ВЖ ГЖ ДЕ ДЖ ЕЖ', q=['ВЕ']),
    dict(ty=4, n=8, num={'1-3': 30, '1-7': 40, '2-3': 37, '2-4': 35, '2-8': 24, '3-4': 32, '3-5': 39, '3-6': 40, '4-6': 30, '5-6': 35, '6-7': 21, '7-8': 17}, let='АБ АВ АД АЕ БВ ВГ ВЕ ВЖ ГД ДЗ ЕЖ ЖЗ', q=['Д']),
    dict(ty=4, n=8, num={'1-6': 21, '2-3': 34, '2-4': 33, '2-6': 11, '2-7': 25, '3-4': 33, '3-5': 23, '4-8': 16, '6-8': 37}, let='АВ АЕ АЗ БЖ ВД ВЕ ВЖ ГЕ ГЖ', q=['Ж']),
    dict(ty=2, n=7, num={'1-4': 5, '1-5': 6, '2-4': 37, '2-5': 27, '2-6': 29, '2-7': 11, '3-4': 6, '4-5': 8, '4-6': 9, '4-7': 27, '5-6': 29}, let='АГ АЕ БЕ БЖ ВЕ ГД ГЕ ГЖ ДЕ ДЖ ЕЖ', q=['ГЖ', 'ГД']),
    dict(ty=3, n=7, num={'1-2': 31, '1-7': 31, '2-3': 21, '2-4': 5, '2-7': 20, '3-4': 5, '3-7': 6, '4-5': 11, '4-7': 24, '5-6': 8, '6-7': 12}, let='АВ АД АЕ АЖ БД БЕ ВГ ГЕ ДЕ ДЖ ЕЖ', q=['АГ']),
]


def edges(t):
    return {tuple(map(int, k.split("-"))): w for k, w in t["num"].items()}


def degs_letters(t):
    d = {c: 0 for c in L[:t["n"]]}
    for e in t["let"].split():
        d[e[0]] += 1
        d[e[1]] += 1
    return d


def degs_nums(t):
    d = {i: 0 for i in range(1, t["n"] + 1)}
    for a, b in edges(t):
        d[a] += 1
        d[b] += 1
    return d


def render(t):
    n = t["n"]
    E = edges(t)
    rows = []
    for i in range(1, n + 1):
        row = [f"П{i}"]
        for j in range(1, n + 1):
            w = E.get((min(i, j), max(i, j)))
            row.append(w if w and i != j else "")
        rows.append(row)
    table = md_table([""] + [f"П{j}" for j in range(1, n + 1)], rows)
    q = t["q"]
    if t["ty"] == 1:
        ask = f"Определите длину дороги из пункта {q[0][0]} в пункт {q[0][1]}. В ответе запишите целое число — длину дороги в километрах."
    elif t["ty"] == 2:
        ask = (f"Определите сумму длин дорог {q[0][0]}{q[0][1]} и {q[1][0]}{q[1][1]}. "
               "В ответе запишите целое число — сумму в километрах.")
    elif t["ty"] == 4:
        ask = (f"Определите суммарную протяжённость всех дорог, которые выходят из пункта {q[0]}. "
               "В ответе запишите целое число — сумму в километрах.")
    else:
        ask = (f"Определите длину кратчайшего пути из пункта {q[0][0]} в пункт {q[0][1]}, если двигаться можно только по "
               "изображённым дорогам. В ответе запишите целое число.")
    text = ("На рисунке схема дорог изображена в виде графа, в таблице содержатся сведения о протяжённости каждой "
            "из этих дорог (в километрах). "
            "Так как таблицу и схему рисовали независимо друг от друга, нумерация населённых пунктов в таблице "
            "никак не связана с буквенными обозначениями на графе.\n\n"
            f"{table}\n\n{ask}")
    dl, dn = degs_letters(t), degs_nums(t)
    expl = (
        "1. Считаем степени вершин графа (сколько дорог выходит из пункта): "
        + ", ".join(f"{c} — {v}" for c, v in dl.items()) + ".\n"
        "2. Считаем степени по таблице (число заполненных клеток в строке): "
        + ", ".join(f"П{i} — {v}" for i, v in dn.items()) + ".\n"
        "3. Сопоставляем вершины с уникальной степенью, затем их соседей. Если несколько вершин имеют одинаковую "
        "степень, различаем их по степеням соседей; важно, что при любом допустимом соответствии ответ получается один и тот же.\n"
        "4. Надёжнее всего перебрать все соответствия букв и номеров программой и оставить те, при которых каждое "
        "ребро графа есть в таблице, — так ответ проверяется автоматически."
    )
    E2 = {frozenset(e) for e in edges(t)}
    LE = [(L.index(e[0]), L.index(e[1])) for e in t["let"].split()]
    P = [p for p in itertools.permutations(range(1, n + 1)) if all(frozenset((p[a], p[b])) in E2 for a, b in LE)]
    qs = sorted({c for e in t["q"] for c in e})
    parts = []
    for c in qs:
        opts = sorted({p[L.index(c)] for p in P})
        parts.append(f"{c} — " + " или ".join(f"П{o}" for o in opts))
    expl += ("\n5. Подходящих соответствий: " + str(len(P)) + ". Для нужных вершин: " + "; ".join(parts) + ". "
             "Если вариантов несколько, они симметричны, и искомая величина во всех вариантах одинакова.")
    letters = L[:n]
    tab = wrap_items(f"({a}, {b}): {w}" for (a, b), w in sorted(E.items()))
    if t["ty"] == 3:
        tail = f"""
    # кратчайший путь (алгоритм Дейкстры) по таблице
    s, f = m['{q[0][0]}'], m['{q[0][1]}']
    dist = {{s: 0}}
    heap = [(0, s)]
    while heap:
        d, v = heapq.heappop(heap)
        if d > dist[v]:
            continue
        for (a, b), w in table.items():
            for x, y in ((a, b), (b, a)):
                if x == v and d + w < dist.get(y, 10**9):
                    dist[y] = d + w
                    heapq.heappush(heap, (d + w, y))
    answers.add(dist[f])"""
        imp = "import heapq\n"
    elif t["ty"] == 4:
        tail = f"""
    v = m['{q[0]}']
    answers.add(sum(w for e, w in table.items() if v in e))"""
        imp = ""
    else:
        terms = " + ".join(f"length('{e[0]}', '{e[1]}')" for e in q)
        tail = f"""
    def length(x, y):
        return table[tuple(sorted((m[x], m[y])))]
    answers.add({terms})"""
        imp = ""
    code = f"""{imp}from itertools import permutations

graph = '{t['let']}'.split()   # рёбра схемы
table = {{{tab}}}   # дороги из таблицы
letters = '{letters}'
answers = set()
for p in permutations(range(1, {n + 1})):
    m = dict(zip(letters, p))   # буква -> номер пункта
    if not all(tuple(sorted((m[e[0]], m[e[1]]))) in table for e in graph):
        continue{tail}
print(*answers)   # должно получиться одно число
"""
    return text, expl, code


def graph_edges(t):
    return [(e[0], e[1]) for e in t["let"].split()]


def figure(t):
    """Рисунок к условию: граф схемы дорог (буквенные вершины), строится из тех же рёбер, что и проверка."""
    return graph_svg(L[:t["n"]], graph_edges(t), f"Схема дорог: граф с вершинами {L[0]}–{L[t['n'] - 1]}", t.get("pos"))[0]


def check_figure(t, fig):
    check_graph(fig, L[:t["n"]], graph_edges(t))


def solve(t):
    n = t["n"]
    E = edges(t)
    A = [[0] * (n + 1) for _ in range(n + 1)]
    for (a, b), w in E.items():
        A[a][b] = A[b][a] = w
    LE = [(L.index(e[0]), L.index(e[1])) for e in t["let"].split()]
    res = set()
    for p in itertools.permutations(range(1, n + 1)):
        if sum(1 for a, b in LE if A[p[a]][p[b]]) != len(LE):
            continue
        if t["ty"] == 3:
            s, f = p[L.index(t["q"][0][0])], p[L.index(t["q"][0][1])]
            dist = [10**9] * (n + 1)
            dist[s] = 0
            h = [(0, s)]
            while h:
                d, v = heapq.heappop(h)
                if d > dist[v]:
                    continue
                for u in range(1, n + 1):
                    if A[v][u] and d + A[v][u] < dist[u]:
                        dist[u] = d + A[v][u]
                        heapq.heappush(h, (dist[u], u))
            res.add(dist[f])
        elif t["ty"] == 4:
            v = p[L.index(t["q"][0])]
            res.add(sum(A[v][u] for u in range(1, n + 1)))
        else:
            res.add(sum(A[p[L.index(e[0])]][p[L.index(e[1])]] for e in t["q"]))
    assert len(res) == 1, f"ответ неоднозначен: {res}"
    return res.pop()


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402


def _make(ty):
    def mk(r):
        n = r.choice([7, 7, 7, 8])
        g = planar_graph(r, L[:n], r.randint(n + 2, min(n + 5, 13)))
        if not g:
            return None
        pos, led = g
        ed = [(L.index(a), L.index(b)) for a, b in led]
        p = list(range(1, n + 1))
        r.shuffle(p)
        num = {}
        for a, b in ed:
            x, y = sorted((p[a], p[b]))
            num[f"{x}-{y}"] = r.randint(4, 45)
        num = dict(sorted(num.items(), key=lambda kv: tuple(map(int, kv[0].split("-")))))
        let = " ".join(L[a] + L[b] for a, b in ed)
        if ty == 1:
            a, b = r.choice(ed)
            q = [L[a] + L[b]]
        elif ty == 2:
            e1, e2 = r.sample(ed, 2)
            q = [L[e1[0]] + L[e1[1]], L[e2[0]] + L[e2[1]]]
        elif ty == 3:
            es = set(ed)
            pairs = [(a, b) for a in range(n) for b in range(a + 1, n) if (a, b) not in es]
            if not pairs:
                return None
            a, b = r.choice(pairs)
            q = [L[a] + L[b]]
        else:
            q = [L[r.randrange(n)]]
        return dict(ty=ty, n=n, num=num, let=let, q=q, pos=pos)
    mk.__name__ = f"ty{ty}"
    return mk


gen.extend(sys.modules[__name__], [_make(1), _make(2), _make(3), _make(4)], 300)

if __name__ == "__main__":
    main(sys.modules[__name__])
