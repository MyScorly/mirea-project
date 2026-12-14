"""№27 — анализ данных: кластеры и их центры (мини-версия без файла: точки прямо в условии)."""
import math
import os
import random
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402
from figs import check_points, scatter_svg  # noqa: E402

N = 27
TY = {1: "Кластеры: центры одного набора точек (мини-версия без файла)", 2: "Кластеры: наборы А и Б (мини-версия без файла)"}
R = 1.5


def make(seed, k, per):
    r = random.Random(seed)
    while True:
        centers = [(r.uniform(3, 20), r.uniform(3, 20)) for _ in range(k)]
        if all(math.dist(a, b) > 7 for i, a in enumerate(centers) for b in centers[i + 1:]):
            break
    while True:  # генерируем, пока кластеры не получатся связными и хорошо разделёнными
        pts, lab = [], []
        for ci, (cx, cy) in enumerate(centers):
            for _ in range(per + r.randint(0, 2)):
                pts.append((round(cx + r.gauss(0, 0.5), 2), round(cy + r.gauss(0, 0.5), 2)))
                lab.append(ci)
        order = list(range(len(pts)))
        r.shuffle(order)
        pts, lab = [pts[i] for i in order], [lab[i] for i in order]
        try:
            check_separation(pts, lab)
            return pts, lab
        except AssertionError:
            continue


TASKS = [
    dict(ty=1, sets=[(11, 2, 6)], q="avg"),
    dict(ty=1, sets=[(12, 3, 5)], q="avg"),
    dict(ty=1, sets=[(19, 3, 5)], q="maxsum"),
    dict(ty=2, sets=[(14, 2, 5), (15, 3, 5)], q="avg"),
    dict(ty=1, sets=[(16, 2, 7)], q="far"),
    dict(ty=2, sets=[(17, 3, 4), (18, 2, 6)], q="avg"),
    dict(ty=1, sets=[(21, 3, 5)], q="avg"),
    dict(ty=1, sets=[(22, 2, 6)], q="anti"),
    dict(ty=1, sets=[(223, 3, 5)], q="minsize"),
    dict(ty=1, sets=[(24, 3, 4)], q="far"),
    dict(ty=2, sets=[(25, 2, 6), (26, 3, 5)], q="avg"),
    dict(ty=2, sets=[(27, 2, 5), (28, 3, 4)], q="anti"),
    dict(ty=2, sets=[(429, 3, 5), (130, 2, 7)], q="maxsum"),
    dict(ty=1, sets=[(31, 4, 4)], q="avg"),
]


def clusters_bfs(pts):
    """Компоненты связности при соединении точек на расстоянии ≤ R."""
    n = len(pts)
    comp = [-1] * n
    c = 0
    for s in range(n):
        if comp[s] >= 0:
            continue
        comp[s] = c
        st = [s]
        while st:
            v = st.pop()
            for u in range(n):
                if comp[u] < 0 and math.dist(pts[v], pts[u]) <= R:
                    comp[u] = c
                    st.append(u)
        c += 1
    return [[pts[i] for i in range(n) if comp[i] == j] for j in range(c)]


def check_separation(pts, lab):
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            if lab[i] != lab[j]:
                assert math.dist(pts[i], pts[j]) > R + 0.3, "кластеры недостаточно разделены"
    cl = clusters_bfs(pts)
    assert len(cl) == len(set(lab)), "кластер распался или слился"


def medoid(cl):
    best = None
    for p in cl:
        s = sum(math.dist(p, q) for q in cl)
        if best is None or s < best[0] - 1e-12:
            best = (s, p)
    sums = sorted(sum(math.dist(p, q) for q in cl) for p in cl)
    assert len(sums) < 2 or sums[1] - sums[0] > 1e-6, "центр определяется неоднозначно"
    return best[1]


def antimedoid(cl):
    """Антицентр: точка с наибольшей суммой расстояний до остальных точек кластера (должна быть единственной)."""
    sums = sorted(((sum(math.dist(p, q) for q in cl), p) for p in cl), reverse=True)
    assert len(sums) < 2 or sums[0][0] - sums[1][0] > 1e-6, "антицентр определяется неоднозначно"
    return sums[0][1]


Q_TEXT = {
    "avg": "Найдите два числа: Px — среднее арифметическое абсцисс центров кластеров и Py — среднее арифметическое ординат центров кластеров. "
           "В ответе запишите целые части произведений Px × 10 000 и Py × 10 000 (через пробел).",
    "maxsum": "Для каждого кластера найдите его центр. Определите кластер с наибольшим количеством точек и запишите в ответе целые части "
              "произведений абсциссы и ординаты его центра на 10 000 (через пробел).",
    "far": "Найдите центры кластеров. Затем найдите в каждом кластере точку, наиболее удалённую от центра этого кластера, и выберите кластер, "
           "в котором это расстояние максимально. В ответе запишите два числа через пробел: целые части произведений абсциссы и ординаты "
           "найденной самой удалённой точки на 10 000.",
    "anti": "Антицентр кластера — звезда этого кластера, сумма расстояний от которой до всех остальных звёзд кластера максимальна. "
            "Найдите антицентры всех кластеров и два числа: Qx — среднее арифметическое абсцисс антицентров и Qy — среднее арифметическое "
            "ординат антицентров. В ответе запишите целые части произведений Qx × 10 000 и Qy × 10 000 (через пробел).",
    "minsize": "Для каждого кластера найдите его центр. Определите кластер с наименьшим количеством точек и запишите в ответе целые части "
               "произведений абсциссы и ординаты его центра на 10 000 (через пробел).",
}


def render(t):
    blocks = []
    for k, (seed, kk, per) in enumerate(t["sets"]):
        pts, _ = make(seed, kk, per)
        nm = ["А", "Б"][k] if t["ty"] == 2 else ""
        lst = "\n".join(f"{x} {y}" for x, y in pts)
        blocks.append((f"Набор {nm} ({len(pts)} точек):\n\n" if nm else f"Точки ({len(pts)} шт.):\n\n") + lst)
    text = ("Учёный решил провести кластеризацию звёзд на карте звёздного неба (в экзамене — файлы А и Б с тысячами строк; здесь — мини-версия "
            "без файла). Каждая звезда задана парой координат (x; y) в условных единицах, расстояние — евклидово. Кластер — группа звёзд; "
            f"звёзды одного кластера можно соединить цепочкой, в которой соседние звёзды находятся на расстоянии не более {R}, а расстояние "
            f"между звёздами разных кластеров больше {R}. Центр кластера — звезда этого кластера, сумма расстояний от которой до всех остальных "
            "звёзд кластера минимальна. На рисунке звёзды показаны точками на плоскости — так же, как на точечной диаграмме "
            "в электронной таблице.\n\n" + "\n\n".join(blocks) + "\n\n" + Q_TEXT[t["q"]])
    if t["ty"] == 2:
        text += " Сначала запишите два числа для набора А, затем два числа для набора Б."
    data = ",\n    ".join(str(make(s, k, p)[0]) for s, k, p in t["sets"])
    fin = {
        "avg": "    print(int(avg([c[0] for c in centers]) * 10000), int(avg([c[1] for c in centers]) * 10000))",
        "maxsum": "    big = max(cls, key=len)\n    c = center(big)\n    print(int(Decimal(str(c[0])) * 10000), int(Decimal(str(c[1])) * 10000))",
        "anti": ("    anti = [max(cl, key=lambda p: sum(dist(p, q) for q in cl)) for cl in cls]\n"
                 "    print(int(avg([c[0] for c in anti]) * 10000), int(avg([c[1] for c in anti]) * 10000))"),
        "minsize": "    small = min(cls, key=len)\n    c = center(small)\n    print(int(Decimal(str(c[0])) * 10000), int(Decimal(str(c[1])) * 10000))",
        "far": ("    best = max((dist(p, center(cl)), p) for cl in cls for p in cl)\n"
                "    print(int(Decimal(str(best[1][0])) * 10000), int(Decimal(str(best[1][1])) * 10000))"),
    }[t["q"]]
    code = f"""from math import dist
from decimal import Decimal

R = {R}
sets = [
    {data}
]

def clusters(pts):                      # поиск в ширину по «близким» точкам
    left, res = set(range(len(pts))), []
    while left:
        queue = [left.pop()]
        cl = []
        while queue:
            v = queue.pop()
            cl.append(pts[v])
            near = [u for u in left if dist(pts[v], pts[u]) <= R]
            for u in near:
                left.remove(u)
            queue += near
        res.append(cl)
    return res

def center(cl):
    return min(cl, key=lambda p: sum(dist(p, q) for q in cl))

def avg(vals):                          # точное среднее (без ошибок округления float)
    return sum(Decimal(str(v)) for v in vals) / len(vals)

for pts in sets:
    cls = clusters(pts)
    centers = [center(cl) for cl in cls]
{fin}
"""
    expl = ("1. Разбиваем точки на кластеры: две точки попадают в один кластер, если их можно соединить цепочкой «близких» точек "
            f"(расстояние ≤ {R}). Это поиск компонент связности (обход в ширину/глубину). На экзамене кластеры обычно видны на диаграмме "
            "рассеяния в электронной таблице, и их можно отделить и по прямоугольным границам.\n"
            "2. Центр кластера — точка с минимальной суммой расстояний до остальных точек кластера: перебираем каждую точку кластера (O(n²) на кластер).\n"
            "3. Считаем требуемые величины. Чтобы не ошибиться при умножении на 10 000 из-за погрешности float, среднее считаем через Decimal; "
            "в ответ идёт целая часть.")
    return text, expl, code


def point_sets(t):
    return [make(s, k, p)[0] for s, k, p in t["sets"]]


def figure(t):
    """Точечная диаграмма звёзд — по тем же координатам, что в условии и в проверке. Два набора — два рисунка."""
    sets = point_sets(t)
    if t["ty"] == 2:
        return [scatter_svg(p, f"Набор {nm}: звёзды на плоскости", f"Набор {nm}") for p, nm in zip(sets, "АБ")]
    return scatter_svg(sets[0], "Звёзды на плоскости")


def check_figure(t, fig):
    figs = fig if isinstance(fig, list) else [fig]
    sets = point_sets(t)
    assert len(figs) == len(sets), "по рисунку на каждый набор"
    for f, p in zip(figs, sets):
        check_points(f, p)


def solve(t):
    out = []
    for seed, k, per in t["sets"]:
        pts, lab = make(seed, k, per)
        check_separation(pts, lab)
        cls = [[p for p, l in zip(pts, lab) if l == c] for c in sorted(set(lab))]
        cents = [medoid(cl) for cl in cls]
        if t["q"] == "avg":
            fx = sum(Fraction(str(c[0])) for c in cents) / len(cents)
            fy = sum(Fraction(str(c[1])) for c in cents) / len(cents)
        elif t["q"] == "maxsum":
            sizes = sorted(len(c) for c in cls)
            assert len(sizes) < 2 or sizes[-1] != sizes[-2], "несколько кластеров наибольшего размера"
            c = medoid(max(cls, key=len))
            fx, fy = Fraction(str(c[0])), Fraction(str(c[1]))
        elif t["q"] == "minsize":
            sizes = sorted(len(c) for c in cls)
            assert sizes[0] != sizes[1], "несколько кластеров наименьшего размера"
            c = medoid(min(cls, key=len))
            fx, fy = Fraction(str(c[0])), Fraction(str(c[1]))
        elif t["q"] == "anti":
            an = [antimedoid(cl) for cl in cls]
            fx = sum(Fraction(str(c[0])) for c in an) / len(an)
            fy = sum(Fraction(str(c[1])) for c in an) / len(an)
        else:
            cand = sorted(((math.dist(p, medoid(cl)), p) for cl in cls for p in cl), reverse=True)
            assert cand[0][0] - cand[1][0] > 1e-6
            fx, fy = Fraction(str(cand[0][1][0])), Fraction(str(cand[0][1][1]))
        out += [math.trunc(fx * 10000), math.trunc(fy * 10000)]
    return out


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу демоверсии КЕГЭ ФИПИ 2026, №27 (кластеризация звёзд, центры кластеров)",
       2: "по образцу демоверсии КЕГЭ ФИПИ 2026, №27 (наборы А и Б)"}


def _set(r):
    return (r.randint(1000, 10 ** 6), r.choice([2, 2, 3, 3, 4]), r.randint(4, 7))


def _mk(r):
    ty = r.choice([1, 1, 2])
    q = r.choice(["avg", "avg", "maxsum", "far", "anti", "minsize"])
    sets = [_set(r)] if ty == 1 else [_set(r), _set(r)]
    if ty == 2 and sum(k * (p + 1) for _, k, p in sets) > 48:
        return None
    return dict(ty=ty, sets=sets, q=q)


gen.extend(sys.modules[__name__], [_mk], 84)

if __name__ == "__main__":
    main(sys.modules[__name__])
