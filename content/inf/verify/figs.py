"""Рисунки к заданиям ЕГЭ по информатике: SVG строится из тех же данных, что и проверка ответа.

graph_svg(labels, edges)      — схема дорог (№1): вершины-кружки с буквами, рёбра-отрезки;
scatter_svg(points)           — точки на плоскости с осями (№27);
parse_graph(svg) / parse_points(svg) — обратный разбор готового SVG для проверки:
  рёбра на рисунке == рёбра задания, точки на рисунке == точки задания.

Стиль: только currentColor (рисунок наследует цвет текста — работает в светлой и тёмной теме),
viewBox без фиксированной ширины, <title> и <desc> для экранных читалок.
"""
import functools
import itertools
import math
import re

FONT = "DejaVu Sans,Arial,sans-serif"


def _f(x):
    """Короткая запись координаты: 12.0 → 12, 12.345 → 12.3"""
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


def _esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


# ---------------------------------------------------------------- геометрия
def _cross(p, q, r):
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def seg_cross(a, b, c, d):
    """Отрезки ab и cd пересекаются во внутренних точках (общий конец не считается)."""
    if len({a, b, c, d}) < 4:
        return False
    d1, d2, d3, d4 = _cross(c, d, a), _cross(c, d, b), _cross(a, b, c), _cross(a, b, d)
    return d1 * d2 < 0 and d3 * d4 < 0


def seg_dist(p, a, b):
    """Расстояние от точки p до отрезка ab."""
    ax, ay = b[0] - a[0], b[1] - a[1]
    L = ax * ax + ay * ay
    t = 0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / L))
    return math.hypot(a[0] + t * ax - p[0], a[1] + t * ay - p[1])


# ---------------------------------------------------------------- граф (№1)
W, H, RV = 320, 240, 15          # размер рисунка и радиус кружка вершины
CX, CY, RX, RY = 160, 120, 136, 100


def _slots(n_out, inner):
    """Позиции: n_out точек на эллипсе (первая — сверху) и inner точек внутри."""
    out = [(CX + RX * math.sin(2 * math.pi * k / n_out), CY - RY * math.cos(2 * math.pi * k / n_out)) for k in range(n_out)]
    ins = {0: [], 1: [(CX, CY)], 2: [(CX - 52, CY), (CX + 52, CY)], 3: [(CX, CY - 42), (CX - 50, CY + 30), (CX + 50, CY + 30)]}[inner]
    return [(round(x, 1), round(y, 1)) for x, y in out + ins]


def _score(pos, edges, labels, bound=None):
    """Оценка раскладки (меньше — лучше). bound — уже найденный лучший результат: если (near, cr) хуже, считать дальше незачем."""
    near = 0
    for a, b in edges:
        for v in labels:
            if v not in (a, b) and seg_dist(pos[v], pos[a], pos[b]) < RV + 12:
                near += 1
    if bound is not None and near > bound[0]:
        return (near, 10**6)
    cr = sum(1 for e, f in itertools.combinations(edges, 2) if seg_cross(pos[e[0]], pos[e[1]], pos[f[0]], pos[f[1]]))
    if bound is not None and (near, cr) > bound[:2]:
        return (near, cr)
    # минимальный угол между рёбрами у вершины — чтобы рёбра не сливались
    tight = straight = 0
    for v in labels:
        ang = sorted(math.atan2(pos[u][1] - pos[v][1], pos[u][0] - pos[v][0]) for e in edges if v in e for u in e if u != v)
        if len(ang) > 1:
            gaps = [b - a for a, b in zip(ang, ang[1:])] + [ang[0] + 2 * math.pi - ang[-1]]
            if min(gaps) < 0.35:
                tight += 1
            # два ребра по одной прямой через вершину читаются как одна дорога «насквозь»
            straight += sum(1 for a, b in itertools.combinations(ang, 2) if abs(abs(b - a) - math.pi) < 0.14)
    close = sum(1 for a, b in itertools.combinations(labels, 2) if math.dist(pos[a], pos[b]) < 62)
    length = sum(math.dist(pos[a], pos[b]) for a, b in edges)
    return (near, cr, close, tight, straight, round(length))


@functools.lru_cache(maxsize=None)
def _layout_cached(labels, edges):
    return _layout(list(labels), list(edges))


def layout(labels, edges):
    return _layout_cached(tuple(labels), tuple(tuple(e) for e in edges))


def _layout(labels, edges):
    """Детерминированная раскладка: перебор порядка вершин на эллипсе (и 0–2 вершин внутри),
    минимизируем (рёбра через чужую вершину, пересечения рёбер, слишком острые углы, суммарную длину)."""
    n = len(labels)
    best = None
    for inner in (0, 1, 2, 3):
        sl = _slots(n - inner, inner)
        # сначала выбираем, какие вершины внутри (по убыванию степени — так пересечений меньше)
        for ins in itertools.permutations(labels, inner):
            if inner == 2 and ins[0] > ins[1]:
                continue      # симметрично
            rest = [v for v in labels if v not in ins]
            first, others = rest[0], rest[1:]
            for perm in itertools.permutations(others):
                if len(perm) > 1 and perm[0] > perm[-1]:
                    continue      # зеркальная раскладка — та же
                order = [first, *perm, *ins]
                pos = dict(zip(order, sl))
                sc = _score(pos, edges, labels, best and best[0])
                if best is None or sc < best[0]:
                    best = (sc, pos)
        if best and best[0][:2] == (0, 0):
            break           # без пересечений на эллипсе/с одной вершиной внутри — дальше не ищем
    if best[0][:2] != (0, 0):
        best = min(best, _anneal(labels, edges))
    pos = best[1]
    # по центру рисунка
    xs, ys = [p[0] for p in pos.values()], [p[1] for p in pos.values()]
    dx, dy = CX - (min(xs) + max(xs)) / 2, CY - (min(ys) + max(ys)) / 2
    return {v: (round(x + dx, 1), round(y + dy, 1)) for v, (x, y) in pos.items()}, best[0]


def _anneal(labels, edges):
    """Запасной вариант для «неудобных» графов: отжиг по узлам сетки 5×4 с фиксированным зерном (детерминированно)."""
    import random
    grid = [(round(CX - RX + i * 2 * RX / 4, 1), round(CY - RY + j * 2 * RY / 3, 1)) for j in range(4) for i in range(5)]
    cost = lambda s: s[0] * 1000 + s[1] * 300 + s[2] * 100 + s[3] * 40 + s[4] * 25 + s[5] * 0.02   # noqa: E731
    best = None
    for seed in range(4):
        r = random.Random(seed)
        cur = dict(zip(labels, r.sample(grid, len(labels))))
        sc = _score(cur, edges, labels)
        T = 300.0
        for _ in range(2500):
            nxt = dict(cur)
            v = r.choice(labels)
            free = [g for g in grid if g not in nxt.values()]
            if free and r.random() < 0.6:
                nxt[v] = r.choice(free)
            else:
                u = r.choice(labels)
                nxt[v], nxt[u] = nxt[u], nxt[v]
            s2 = _score(nxt, edges, labels)
            if cost(s2) <= cost(sc) or r.random() < math.exp((cost(sc) - cost(s2)) / T):
                cur, sc = nxt, s2
                if best is None or sc < best[0]:
                    best = (sc, dict(cur))
            T *= 0.998
    return best


def graph_svg(labels, edges, title, pos=None):
    """labels — строка букв, edges — список пар букв. Возвращает (svg, оценка раскладки).
    v138: pos — готовая раскладка {буква: (x, y)} (её выбирает генератор аналогов вместе с графом), тогда без перебора."""
    if pos:
        pos, sc = spread(labels, edges, pos), None
    else:
        pos, sc = layout(list(labels), [tuple(e) for e in edges])
        pos = spread(labels, edges, pos, True)       # v139: и ручные раскладки — равномернее, без острых углов
    x0, y0, w, h = 0, 0, W, H      # один масштаб у всех рисунков
    desc = "Рёбра: " + ", ".join(f"{a}–{b}" for a, b in edges) + "."
    lines = []
    for a, b in edges:
        (xa, ya), (xb, yb) = pos[a], pos[b]
        d = math.dist((xa, ya), (xb, yb))
        ux, uy = (xb - xa) / d, (yb - ya) / d
        lines.append(f'<line x1="{_f(xa + ux * RV)}" y1="{_f(ya + uy * RV)}" x2="{_f(xb - ux * RV)}" y2="{_f(yb - uy * RV)}"/>')
    verts = []
    for v in labels:
        x, y = pos[v]
        verts.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{RV}"/><text x="{_f(x)}" y="{_f(y)}">{_esc(v)}</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" role="img" class="inf-graph">'
           f'<title>{_esc(title)}</title><desc>{_esc(desc)}</desc>'
           f'<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">{"".join(lines)}</g>'
           f'<g stroke="currentColor" stroke-width="2" fill="none">{"".join(c.split("<text")[0] for c in verts)}</g>'
           f'<g fill="currentColor" font-family="{FONT}" font-size="15" font-weight="700" text-anchor="middle" dominant-baseline="central">'
           f'{"".join("<text" + c.split("<text")[1] for c in verts)}</g></svg>')
    return svg, sc


_NUM = r"(-?\d+(?:\.\d+)?)"


def planar_graph(r, labels, m, min_deg_kinds=3, max_deg=5):
    """v138: случайный плоский граф для генератора аналогов №1 / ОГЭ №4: вершины — узлы сетки 5×4 со сдвигом,
    рёбра — непересекающиеся отрезки, не проходящие рядом с чужими вершинами, без острых углов и «прямых насквозь».
    Возвращает (pos, edges) или None."""
    n = len(labels)
    gx, gy = RX - 8, RY - 8          # поля, чтобы кружки вершин целиком помещались в рисунок
    grid = [(CX - gx + i * 2 * gx / 4, CY - gy + j * 2 * gy / 3) for j in range(4) for i in range(5)]
    pts = r.sample(grid, n)
    pos = {v: (round(x + r.uniform(-7, 7), 1), round(y + r.uniform(-7, 7), 1)) for v, (x, y) in zip(labels, pts)}
    cand = []
    for a, b in itertools.combinations(labels, 2):
        if math.dist(pos[a], pos[b]) > 175:
            continue
        if any(v not in (a, b) and seg_dist(pos[v], pos[a], pos[b]) < RV + 14 for v in labels):
            continue
        cand.append((a, b))
    r.shuffle(cand)

    def ok(e, E):
        a, b = e
        for f in E:
            if not set(e) & set(f) and seg_cross(pos[a], pos[b], pos[f[0]], pos[f[1]]):
                return False
        for v in e:
            u = b if v == a else a
            t = math.atan2(pos[u][1] - pos[v][1], pos[u][0] - pos[v][0])
            for f in E:
                if v in f:
                    w = f[0] if f[1] == v else f[1]
                    s = math.atan2(pos[w][1] - pos[v][1], pos[w][0] - pos[v][0])
                    d = abs(t - s) % (2 * math.pi)
                    d = min(d, 2 * math.pi - d)
                    if d < 0.5 or abs(d - math.pi) < 0.22:
                        return False
        return True
    comp = {v: v for v in labels}

    def root(v):
        while comp[v] != v:
            v = comp[v]
        return v
    E = []
    for e in cand:   # остов (Краскал по случайному порядку)
        if root(e[0]) != root(e[1]) and ok(e, E):
            comp[root(e[0])] = root(e[1])
            E.append(e)
    if len(E) != n - 1:
        return None
    for e in cand:
        if len(E) >= m:
            break
        if e not in E and ok(e, E):
            E.append(e)
    if len(E) < m:
        return None
    deg = {v: sum(v in e for e in E) for v in labels}
    if max(deg.values()) > max_deg or len(set(deg.values())) < min_deg_kinds:
        return None
    E = sorted(tuple(sorted(e, key=labels.index)) for e in E)
    E.sort(key=lambda e: (labels.index(e[0]), labels.index(e[1])))
    xs, ys = [p[0] for p in pos.values()], [p[1] for p in pos.values()]
    dx, dy = CX - (min(xs) + max(xs)) / 2, CY - (min(ys) + max(ys)) / 2
    pos = {v: [round(x + dx, 1), round(y + dy, 1)] for v, (x, y) in pos.items()}
    return pos, E


# ---------------------------------------------------------------- v139: кэш раскладок на диске
# Поиск хорошей раскладки (отжиг, перебор стартов) занимает до нескольких секунд на граф, поэтому найденные координаты
# хранятся в layouts.json рядом с модулями (в git): проверка и пересборка берут их оттуда и не зависят от скорости машины.
# Ключ — вид раскладки и сами данные графа; при изменении графа раскладка ищется заново и дописывается в файл.
_LAYOUTS_PATH = __import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "layouts.json")
_LAYOUTS = None
_LAYOUTS_DIRTY = False


def _layout_store():
    global _LAYOUTS
    if _LAYOUTS is None:
        import json
        import os
        _LAYOUTS = json.load(open(_LAYOUTS_PATH, encoding="utf8")) if os.path.exists(_LAYOUTS_PATH) else {}
    return _LAYOUTS


def _layout_save():
    if _LAYOUTS_DIRTY and _LAYOUTS is not None:
        import json
        with open(_LAYOUTS_PATH, "w", encoding="utf8") as f:
            json.dump(dict(sorted(_LAYOUTS.items())), f, ensure_ascii=False, indent=0)
            f.write("\n")


__import__("atexit").register(_layout_save)


def disk_layout(kind, key, compute):
    """Координаты из layouts.json по ключу (kind, key) или compute() с записью в файл."""
    global _LAYOUTS_DIRTY
    st = _layout_store()
    k = kind + "|" + repr(key)
    if k not in st:
        st[k] = [list(p) for p in compute()]
        _LAYOUTS_DIRTY = True
    return tuple(tuple(p) for p in st[k])


# ---------------------------------------------------------------- v139: «разглаживание» раскладки графа
# Отжиг по непрерывным координатам с фиксированным зерном: жёсткие ограничения (рёбра не пересекаются, ребро не проходит
# рядом с чужой вершиной, вершины не слипаются) держатся штрафами в 10⁴–10⁵, мягкие — ровные длины рёбер, углы между
# рёбрами у вершины, рисунок заполняет поле. Ход принимается, только если не добавляет нарушений жёстких ограничений.
STRICT = False       # common.verify / build включают строгую проверку качества рисунка (при генерации — только соответствие данным)


class _Lay:
    def __init__(self, labels, edges, box, R, directed=False, dmin=None, clear=None, L0=None):
        self.V = list(labels)
        self.E = [tuple(e) for e in edges]
        self.box = box                       # (x0, y0, x1, y1) — область центров вершин
        self.R = R
        self.dir = directed
        self.dmin = dmin or 2 * R + 30       # жёсткий минимум расстояния между центрами
        self.dsoft = self.dmin + 26
        self.clear = clear or R + 12         # жёсткий зазор ребро — чужая вершина
        self.L0 = L0 or 86
        self.hw = 1.0                        # вес жёстких штрафов (при отжиге с нарушениями растёт от 0,02 до 1)
        self.inc = {v: [e for e in self.E if v in e] for v in self.V}
        self.nb = {v: [u for e in self.inc[v] for u in e if u != v] for v in self.V}

    def _angpen(self, P, v):
        if len(self.nb[v]) < 2:
            return 0.0
        ang = sorted(math.atan2(P[u][1] - P[v][1], P[u][0] - P[v][0]) for u in self.nb[v])
        gaps = [b - a for a, b in zip(ang, ang[1:])] + [ang[0] + 2 * math.pi - ang[-1]]
        s = sum(4000 * (0.6 - g) for g in gaps if g < 0.6)
        if not self.dir:   # две дороги по одной прямой читаются как одна «насквозь»
            s += sum(600 for a, b in itertools.combinations(ang, 2) if abs(abs(b - a) - math.pi) < 0.12)
        return s

    def local(self, P, v):
        """Слагаемые энергии, зависящие от положения v (+ углы у соседей)."""
        e = 0.0
        hard = 0
        pv = P[v]
        for a, b in self.inc[v]:
            for c, d in self.E:
                if c in (a, b) or d in (a, b):
                    continue
                if seg_cross(P[a], P[b], P[c], P[d]):
                    e += 1e5 * self.hw
                    hard += 1
            for w in self.V:
                if w != a and w != b:
                    dd = seg_dist(P[w], P[a], P[b])
                    if dd < self.clear:
                        e += (2e4 + 800 * (self.clear - dd)) * self.hw
                        hard += 1
                    elif dd < self.clear + 14:
                        e += 60 * (self.clear + 14 - dd)
            ln = math.dist(P[a], P[b])
            e += 0.04 * (ln - self.L0) ** 2
            if self.dir:
                dx = (P[b][0] - P[a][0])
                if dx < 18:
                    e += 25 * (18 - dx)
        for c, d in self.E:
            if v in (c, d):
                continue
            dd = seg_dist(pv, P[c], P[d])
            if dd < self.clear:
                e += (2e4 + 800 * (self.clear - dd)) * self.hw
                hard += 1
            elif dd < self.clear + 14:
                e += 60 * (self.clear + 14 - dd)
        for w in self.V:
            if w != v:
                dd = math.dist(pv, P[w])
                if dd < self.dmin:
                    e += (2e4 + 500 * (self.dmin - dd)) * self.hw
                elif dd < self.dsoft:
                    e += 40 * (self.dsoft - dd)
        e += self._angpen(P, v) + sum(self._angpen(P, u) for u in self.nb[v])
        return e, hard

    def hard(self, P):
        h = 0
        for i, (a, b) in enumerate(self.E):
            for c, d in self.E[i + 1:]:
                if not ({a, b} & {c, d}) and seg_cross(P[a], P[b], P[c], P[d]):
                    h += 1
            for w in self.V:
                if w not in (a, b) and seg_dist(P[w], P[a], P[b]) < self.clear:
                    h += 1
        return h

    def close(self, P):
        return min(math.dist(P[a], P[b]) for a, b in itertools.combinations(self.V, 2))

    def total(self, P):
        return sum(self.local(P, v)[0] for v in self.V)

    def clamp(self, p):
        x0, y0, x1, y1 = self.box
        return (min(x1, max(x0, p[0])), min(y1, max(y0, p[1])))

    def anneal(self, P, seed=0, iters=2600, keep_hard=False):
        """keep_hard: не принимать ходы, увеличивающие число нарушений жёстких ограничений (раскладка уже правильная).
        Без keep_hard вес жёстких штрафов сначала мал и растёт до 1 к 70 % прохода — вершины могут «перешагнуть»
        через чужие рёбра и выйти из тупиковой начальной раскладки."""
        import random
        r = random.Random(seed)
        P = {v: tuple(P[v]) for v in self.V}
        self.hw = 1.0
        best, bestE = dict(P), self.total(P)
        T0, T1 = 400.0, 2.0
        for it in range(iters):
            k = it / iters
            self.hw = 1.0 if keep_hard else min(1.0, 0.02 + k * 1.4)
            T = T0 * (T1 / T0) ** k
            sig = 34 * (1 - k) + 2
            v = self.V[it % len(self.V)]
            old = P[v]
            if not keep_hard and k < 0.75 and r.random() < 0.12:     # обмен местами двух вершин — выход из «узлов»
                u = r.choice(self.V)
                if u == v:
                    continue
                e0 = self.local(P, v)[0] + self.local(P, u)[0]
                P[v], P[u] = P[u], P[v]
                d = self.local(P, v)[0] + self.local(P, u)[0] - e0
                if not (d <= 0 or r.random() < math.exp(-d / T)):
                    P[v], P[u] = P[u], P[v]
                continue
            e0, h0 = self.local(P, v)
            P[v] = self.clamp((old[0] + r.gauss(0, sig), old[1] + r.gauss(0, sig)))
            e1, h1 = self.local(P, v)
            d = e1 - e0
            if (keep_hard and h1 > h0) or not (d <= 0 or r.random() < math.exp(-d / T)):
                P[v] = old
                continue
            if self.hw == 1.0 and (d < 0 or it % 50 == 0):
                tot = self.total(P)
                if tot < bestE:
                    best, bestE = dict(P), tot
        self.hw = 1.0
        tot = self.total(P)
        if tot < bestE:
            best, bestE = dict(P), tot
        return best, bestE


def _fill(P, box):
    """Аффинно растянуть раскладку на всю область (сохраняет непересечение рёбер)."""
    xs, ys = [p[0] for p in P.values()], [p[1] for p in P.values()]
    x0, y0, x1, y1 = box
    sx = (x1 - x0) / max(1e-6, max(xs) - min(xs))
    sy = (y1 - y0) / max(1e-6, max(ys) - min(ys))
    return {v: (x0 + (x - min(xs)) * sx, y0 + (y - min(ys)) * sy) for v, (x, y) in P.items()}


def _min_angle(P, E):
    m = math.pi
    for v in P:
        ang = sorted(math.atan2(P[u][1] - P[v][1], P[u][0] - P[v][0]) for e in E if v in e for u in e if u != v)
        if len(ang) > 1:
            m = min(m, min([q - p for p, q in zip(ang, ang[1:])] + [ang[0] + 2 * math.pi - ang[-1]]))
    return m


def _good(lay, P):
    return lay.hard(P) == 0 and lay.close(P) >= lay.dmin and _min_angle(P, lay.E) >= math.radians(25)


@functools.lru_cache(maxsize=None)
def _spread_cached(labels, edges, pos, keep_good):
    lay = _Lay(labels, edges, (CX - RX + 6, CY - RY + 4, CX + RX - 6, CY + RY - 4), RV)
    P0 = dict(zip(labels, pos))
    if lay.hard(P0) or (keep_good and _good(lay, P0)):
        return pos                     # ручная раскладка и так хороша (или с нарушениями — тогда не трогаем)
    F = _fill(P0, lay.box)
    S = F if not lay.hard(F) else P0
    best, _ = lay.anneal(S, seed=0, iters=700, keep_hard=True)
    if lay.hard(best):
        return pos
    F = _fill(best, lay.box)           # растяжение с коэффициентами ≥ 1 только увеличивает все расстояния
    if _min_angle(F, lay.E) >= min(math.radians(25), _min_angle(best, lay.E)):
        best = F
    return tuple((round(best[v][0], 1), round(best[v][1], 1)) for v in labels)


def spread(labels, edges, pos, keep_good=False):
    """v139: раскладка генератора (узлы сетки со сдвигом) → равномерная на всё поле: рёбра не короче ~55, вершины не ближе 60,
    углы у вершин не острые; пересечений и рёбер у чужих вершин по-прежнему нет."""
    key = (tuple(labels), tuple(tuple(e) for e in edges), tuple(tuple(pos[v]) for v in labels), keep_good)
    out = disk_layout("spread", key, lambda: _spread_cached(*key))
    return dict(zip(labels, out))


def parse_graph(svg):
    """Разбор SVG графа: {буква: центр}, множество рёбер (frozenset букв), список отрезков, радиус."""
    circles = [(float(x), float(y), float(r)) for x, y, r in re.findall(rf'<circle cx="{_NUM}" cy="{_NUM}" r="{_NUM}"', svg)]
    texts = [(float(x), float(y), s) for x, y, s in re.findall(rf'<text x="{_NUM}" y="{_NUM}">([^<]+)</text>', svg)]
    segs = [tuple(map(float, m)) for m in re.findall(rf'<line x1="{_NUM}" y1="{_NUM}" x2="{_NUM}" y2="{_NUM}"', svg)]
    assert circles and len(circles) == len(texts), "число кружков и подписей не совпадает"
    cen = {}
    for x, y, s in texts:
        c = min(circles, key=lambda c: math.hypot(c[0] - x, c[1] - y))
        assert math.hypot(c[0] - x, c[1] - y) < 1, f"подпись {s} не в кружке"
        assert s not in cen, f"буква {s} дважды"
        cen[s] = (c[0], c[1])
    r = circles[0][2]

    def end(x, y):
        v = min(cen, key=lambda k: math.hypot(cen[k][0] - x, cen[k][1] - y))
        assert abs(math.hypot(cen[v][0] - x, cen[v][1] - y) - r) < 1.5, "конец ребра не на кружке вершины"
        return v
    E = []
    for x1, y1, x2, y2 in segs:
        a, b = end(x1, y1), end(x2, y2)
        assert a != b, "петля"
        E.append(frozenset((a, b)))
    assert len(E) == len(set(E)), "кратное ребро на рисунке"
    return cen, set(E), r


def check_graph(svg, labels, edges):
    """Рисунок изображает ровно этот граф и читается однозначно."""
    assert svg.startswith("<svg") and "<title>" in svg and "width=" not in svg.split(">")[0], "нужен <svg viewBox> без width и с <title>"
    assert "<script" not in svg and not re.search(r"\son\w+=", svg), "в SVG нет места скриптам"
    cen, E, r = parse_graph(svg)
    assert set(cen) == set(labels), f"вершины на рисунке {sorted(cen)} ≠ {sorted(labels)}"
    want = {frozenset(e) for e in edges}
    assert E == want, f"рёбра на рисунке не совпадают с графом: лишние {E - want}, нет {want - E}"
    for e in E:
        a, b = tuple(e)
        for v in cen:
            assert v in e or seg_dist(cen[v], cen[a], cen[b]) > r + 4, f"ребро {a}{b} проходит через вершину {v}"
        for f in E:
            if e != f and not (e & f):
                c, d = tuple(f)
                assert not seg_cross(cen[a], cen[b], cen[c], cen[d]), f"рёбра {a}{b} и {c}{d} пересекаются"
    xs = [math.hypot(cen[a][0] - cen[b][0], cen[a][1] - cen[b][1]) for a, b in itertools.combinations(cen, 2)]
    assert min(xs) > 2 * r + 12, "вершины слишком близко"
    if STRICT:
        _strict_graph(svg, cen, E, r)


def _viewbox(svg):
    m = re.search(rf'viewBox="{_NUM} {_NUM} {_NUM} {_NUM}"', svg)
    return tuple(float(v) for v in m.groups())


def _strict_graph(svg, cen, E, r):
    """v139: качество рисунка графа — вершины целиком в рисунке, не ближе 2r+24, ребро не ближе r+8 к чужой вершине,
    видимая часть ребра не короче 20, рёбра у вершины расходятся под углом не меньше 20°."""
    x0, y0, w, h = _viewbox(svg)
    for v, (x, y) in cen.items():
        assert x0 + r + 1 <= x <= x0 + w - r - 1 and y0 + r + 1 <= y <= y0 + h - r - 1, f"вершина {v} выходит за рисунок"
    for a, b in itertools.combinations(cen, 2):
        assert math.dist(cen[a], cen[b]) >= 2 * r + 24, f"вершины {a} и {b} слишком близко"
    for e in E:
        a, b = tuple(e)
        assert math.dist(cen[a], cen[b]) - 2 * r >= 20, f"ребро {a}{b} слишком короткое"
        for v in cen:
            assert v in e or seg_dist(cen[v], cen[a], cen[b]) >= r + 8, f"ребро {a}{b} почти касается вершины {v}"
    for v in cen:
        ang = sorted(math.atan2(cen[u][1] - cen[v][1], cen[u][0] - cen[v][0]) for e in E if v in e for u in e if u != v)
        if len(ang) > 1:
            gaps = [q - p for p, q in zip(ang, ang[1:])] + [ang[0] + 2 * math.pi - ang[-1]]
            assert min(gaps) >= math.radians(20), f"рёбра у вершины {v} почти сливаются"


# ---------------------------------------------------------------- точки (№27)
SW, SH = 320, 250                 # наибольший размер области рисунка
ML, MR, MT, MB = 30, 18, 24, 22


def _step(span):
    for s in (1, 2, 5, 10, 20):
        if span / s <= 8:
            return s
    return 50


def scatter_svg(points, title, caption=""):
    """Точечная диаграмма в одном масштабе по обеим осям (расстояния на рисунке — как в задаче)."""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    step = _step(max(max(xs) - min(xs), max(ys) - min(ys)) + 1)
    x0, x1 = math.floor((min(xs) - 0.5) / step) * step, math.ceil((max(xs) + 0.5) / step) * step
    y0, y1 = math.floor((min(ys) - 0.5) / step) * step, math.ceil((max(ys) + 0.5) / step) * step
    PW, PH = SW - ML - MR, SH - MT - MB
    k = min(PW / (x1 - x0), PH / (y1 - y0))     # пикселей на единицу — одинаково по x и y
    # узкую ось дополняем пустыми клетками, чтобы рисунок был примерно одного размера у всех задач
    ex = max(0, int((PW / k - (x1 - x0) + 1e-9) // step))     # v139: −1e−15 из-за округления давало ex = −1 и сдвиг оси
    ey = max(0, int((PH / k - (y1 - y0) + 1e-9) // step))
    # v139: сдвиг только влево/вниз (lx, ly ≥ 0) и не ниже нуля, если координаты неотрицательны — раньше при x0 < 0
    # сдвиг шёл в другую сторону и крайние точки оказывались левее оси
    lx = ex // 2 if x0 < 0 else min(ex // 2, x0 // step)
    ly = ey // 2 if y0 < 0 else min(ey // 2, y0 // step)
    x0, x1 = x0 - lx * step, x1 + (ex - lx) * step
    y0, y1 = y0 - ly * step, y1 + (ey - ly) * step
    pw, ph = (x1 - x0) * k, (y1 - y0) * k
    w, h = math.ceil(ML + pw + MR), math.ceil(MT + ph + MB)
    X = lambda v: ML + (v - x0) * k          # noqa: E731
    Y = lambda v: MT + ph - (v - y0) * k     # noqa: E731
    g = [f'<line x1="{_f(X(v))}" y1="{MT}" x2="{_f(X(v))}" y2="{_f(MT + ph)}"/>' for v in range(x0, x1 + 1, step)]
    g += [f'<line x1="{ML}" y1="{_f(Y(v))}" x2="{_f(ML + pw)}" y2="{_f(Y(v))}"/>' for v in range(y0, y1 + 1, step)]
    lab = [f'<text x="{_f(X(v))}" y="{_f(MT + ph + 15)}" data-x="{v}">{v}</text>' for v in range(x0, x1 + 1, step)]
    lab += [f'<text x="{ML - 5}" y="{_f(Y(v))}" data-y="{v}" text-anchor="end" dominant-baseline="central">{v}</text>'
            for v in range(y0, y1 + 1, step)]
    pts = "".join(f'<circle cx="{X(x):.2f}" cy="{Y(y):.2f}" r="3"/>' for x, y in points)
    cap = (f'<text x="{w - 4}" y="15" text-anchor="end" font-size="13" font-weight="700">{_esc(caption)}</text>' if caption else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" class="inf-scatter">'
            f'<title>{_esc(title)}</title><desc>Точек на рисунке: {len(points)}. Масштаб по осям одинаковый; координаты — в условии.</desc>'
            f'<g stroke="currentColor" stroke-width="1" opacity=".18">{"".join(g)}</g>'
            f'<path d="M{ML} {MT - 6}V{_f(MT + ph)}H{_f(ML + pw + 8)}" fill="none" stroke="currentColor" stroke-width="1.5"/>'
            f'<path d="M{ML} {MT - 11}l-3.5 7h7zM{_f(ML + pw + 13)} {_f(MT + ph)}l-7 -3.5v7z" fill="currentColor"/>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="11.5" text-anchor="middle" opacity=".8">{"".join(lab)}</g>'
            f'<g fill="currentColor">{pts}</g>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="12.5">'
            f'<text x="{_f(ML + pw + 11)}" y="{_f(MT + ph - 6)}" text-anchor="middle" font-style="italic">x</text>'
            f'<text x="{ML + 8}" y="{MT - 3}" font-style="italic">y</text>{cap}</g></svg>')


def parse_points(svg):
    """Точки из SVG, переведённые обратно в координаты задания по подписям осей."""
    tx = [(float(x), float(v)) for x, _, v in re.findall(rf'<text x="{_NUM}" y="{_NUM}" data-x="{_NUM}"', svg)]
    ty = [(float(y), float(v)) for _, y, v in re.findall(rf'<text x="{_NUM}" y="{_NUM}" data-y="{_NUM}"', svg)]
    assert len(tx) >= 2 and len(ty) >= 2, "нет подписей осей"
    (px0, vx0), (px1, vx1) = tx[0], tx[-1]
    (py0, vy0), (py1, vy1) = ty[0], ty[-1]
    out = []
    for cx, cy in re.findall(rf'<circle cx="{_NUM}" cy="{_NUM}" r="3"', svg):
        x = vx0 + (float(cx) - px0) * (vx1 - vx0) / (px1 - px0)
        y = vy0 + (float(cy) - py0) * (vy1 - vy0) / (py1 - py0)
        out.append((x, y))
    return out


def check_points(svg, points, tol=0.03):
    assert svg.startswith("<svg") and "<title>" in svg and "width=" not in svg.split(">")[0], "нужен <svg viewBox> без width и с <title>"
    assert "<script" not in svg and not re.search(r"\son\w+=", svg), "в SVG нет места скриптам"
    got = parse_points(svg)
    assert len(got) == len(points), f"на рисунке {len(got)} точек, в условии {len(points)}"
    left = list(got)
    for c, d in points:
        k = min(range(len(left)), key=lambda i: math.hypot(left[i][0] - c, left[i][1] - d))
        a, b = left.pop(k)
        assert abs(a - c) < tol and abs(b - d) < tol, f"точка ({c}; {d}) нарисована как ({a:.3f}; {b:.3f})"


# ---------------------------------------------------------------- общее для новых рисунков
def _svg_ok(svg):
    assert svg.startswith("<svg") and "<title>" in svg and "width=" not in svg.split(">")[0], "нужен <svg viewBox> без width и с <title>"
    assert "<script" not in svg and not re.search(r"\son\w+=", svg), "в SVG нет места скриптам"


# ---------------------------------------------------------------- схема базы данных (№3)
SBW, SHD, SRW = 168, 24, 19      # ширина таблицы, высота заголовка, высота строки поля


def schema_svg(tables, links, title):
    """tables — [(имя, [поля])] (первые две — слева друг под другом, третья — справа), links — [((таблица, поле), (таблица, поле))].
    Связь рисуется ломаной от правого края поля левой таблицы к левому краю поля правой таблицы; «1» и «∞» у концов."""
    pos = {}
    (n1, f1), (n2, f2), (n3, f3) = tables
    pos[n1] = (8, 8)
    pos[n2] = (8, 8 + SHD + SRW * len(f1) + 26)
    h3 = SHD + SRW * len(f3)
    left_bottom = pos[n2][1] + SHD + SRW * len(f2)
    pos[n3] = (8 + SBW + 72, max(8, (8 + left_bottom - h3) // 2))
    W_ = pos[n3][0] + SBW + 8
    H_ = max(left_bottom, pos[n3][1] + h3) + 8
    fields = dict(tables)

    def row_y(tn, fn):
        return pos[tn][1] + SHD + SRW * fields[tn].index(fn) + SRW / 2
    boxes, texts, seps = [], [], []
    for tn, fs in tables:
        x, y = pos[tn]
        h = SHD + SRW * len(fs)
        boxes.append(f'<rect x="{x}" y="{y}" width="{SBW}" height="{h}" rx="6"/>')
        seps.append(f'<line x1="{x}" y1="{y + SHD}" x2="{x + SBW}" y2="{y + SHD}"/>')
        texts.append(f'<text x="{x + 8}" y="{_f(y + SHD / 2)}" font-weight="700" data-h="1">{_esc(tn)}</text>')
        for i, fn in enumerate(fs):
            texts.append(f'<text x="{x + 8}" y="{_f(y + SHD + SRW * i + SRW / 2)}">{_esc(fn)}</text>')
    paths, marks = [], []
    for k, ((ta, fa), (tb, fb)) in enumerate(links):
        xa, ya = pos[ta][0] + SBW, row_y(ta, fa)
        xb, yb = pos[tb][0], row_y(tb, fb)
        mx = (xa + xb) / 2 + (k - (len(links) - 1) / 2) * 14
        paths.append(f'<path d="M{_f(xa)} {_f(ya)}H{_f(mx)}V{_f(yb)}H{_f(xb)}"/>')
        marks.append(f'<text x="{_f(xa + 4)}" y="{_f(ya - 5)}">1</text><text x="{_f(xb - 4)}" y="{_f(yb - 5)}" text-anchor="end">∞</text>')
    desc = "Связи: " + "; ".join(f"«{ta}».«{fa}» (1) — «{tb}».«{fb}» (много)" for (ta, fa), (tb, fb) in links) + "."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {_f(H_)}" role="img" class="inf-schema">'
            f'<title>{_esc(title)}</title><desc>{_esc(desc)}</desc>'
            f'<g fill="none" stroke="currentColor" stroke-width="1.5">{"".join(boxes)}</g>'
            f'<g stroke="currentColor" stroke-width="1" opacity=".45">{"".join(seps)}</g>'
            f'<g fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round">{"".join(paths)}</g>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="12" dominant-baseline="central">{"".join(texts)}</g>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="12.5" font-weight="700">{"".join(marks)}</g></svg>')


def check_schema(svg, tables, links):
    """Разбор SVG схемы: таблицы (прямоугольник, заголовок, поля сверху вниз) и связи (концы ломаных у нужных полей)."""
    _svg_ok(svg)
    rects = [tuple(map(float, m)) for m in re.findall(rf'<rect x="{_NUM}" y="{_NUM}" width="{_NUM}" height="{_NUM}"', svg)]
    texts = [(float(x), float(y), h, s) for x, y, h, s in
             re.findall(rf'<text x="{_NUM}" y="{_NUM}"(?: font-weight="700")?( data-h="1")?>([^<]+)</text>', svg)]
    got = {}
    for (x, y, w, h) in rects:
        inside = sorted((ty, s, bool(hd)) for tx, ty, hd, s in texts if x < tx < x + w and y < ty < y + h)
        assert inside and inside[0][2], "у таблицы нет заголовка сверху"
        got[inside[0][1]] = ((x, y, w, h), [(s, ty) for ty, s, hd in inside[1:]])
    want = {_esc(tn): fs for tn, fs in tables}
    assert set(got) == set(want), f"таблицы на рисунке {sorted(got)} ≠ {sorted(want)}"
    for tn, fs in want.items():
        assert [s for s, _ in got[tn][1]] == [_esc(f) for f in fs], f"поля таблицы «{tn}» не совпадают"
    for a, b in itertools.combinations(rects, 2):
        (x, y, w, h), (x2, y2, w2, h2) = a, b
        assert x + w < x2 or x2 + w2 < x or y + h < y2 or y2 + h2 < y, "таблицы налезают друг на друга"

    def field_at(px, py):
        for tn, ((x, y, w, h), fs) in got.items():
            if (abs(px - x) < 0.6 or abs(px - x - w) < 0.6) and y < py < y + h:
                return tn, min(fs, key=lambda f: abs(f[1] - py))[0]
        raise AssertionError(f"конец связи ({px}; {py}) не у края таблицы")
    E = set()
    for d in re.findall(r'<path d="([^"]+)"', svg):
        xa, ya, _, yb, xb = [float(v) for v in re.findall(_NUM, d)]      # M xa ya H mx V yb H xb
        E.add((field_at(xa, ya), field_at(xb, yb)))
    want_l = {((_esc(a[0]), _esc(a[1])), (_esc(b[0]), _esc(b[1]))) for a, b in links}
    assert E == want_l, f"связи на рисунке {E} ≠ {want_l}"


# ---------------------------------------------------------------- дерево кодов (№4)
TW, TDY, TR = 360, 48, 9


def _tidy(nodes):
    """v139: аккуратная раскладка двоичного дерева (Рейнгольд — Тилфорд): соседние узлы одного уровня не ближе 1,
    у узла с двумя детьми — посередине, единственный ребёнок 0 — на шаг 0,6 левее родителя, 1 — правее.
    Возвращает {префикс: x в условных единицах}."""
    def place(p):
        ch = [(b, p + b) for b in "01" if p + b in nodes]
        if not ch:
            return {p: 0.0}, [(0.0, 0.0)]
        subs = [(b, *place(c)) for b, c in ch]
        if len(subs) == 1:
            b, X, C = subs[0]
            off = -0.6 if b == "0" else 0.6
            X = {k: v + off for k, v in X.items()}
            return {p: 0.0, **X}, [(0.0, 0.0)] + [(lo + off, hi + off) for lo, hi in C]
        (_, XL, CL), (_, XR, CR) = subs
        d = max([1.2] + [CL[k][1] - CR[k][0] + 1.0 for k in range(min(len(CL), len(CR)))])
        XL = {k: v - d / 2 for k, v in XL.items()}
        XR = {k: v + d / 2 for k, v in XR.items()}
        C = [(0.0, 0.0)]
        for k in range(max(len(CL), len(CR))):
            lo = [c[k][0] + sh for c, sh in ((CL, -d / 2), (CR, d / 2)) if k < len(c)]
            hi = [c[k][1] + sh for c, sh in ((CL, -d / 2), (CR, d / 2)) if k < len(c)]
            C.append((min(lo), max(hi)))
        return {p: 0.0, **XL, **XR}, C
    return place("")[0]


def tree_svg(codes, title):
    """codes — {буква: двоичное слово}. Рисуются все префиксы слов: узлы-кружки, рёбра с подписями 0/1, у листьев — буквы.
    v139: раскладка «по контурам» (_tidy) — дерево занимает ширину рисунка равномерно, глубокие уровни не слипаются;
    подписи 0/1 стоят снаружи от ребра (0 — слева сверху, 1 — справа сверху)."""
    nodes = {""}
    for w in codes.values():
        nodes |= {w[:i] for i in range(1, len(w) + 1)}
    D = max(map(len, codes.values()))
    X = _tidy(nodes)
    lo, hi = min(X.values()), max(X.values())
    unit = min(64.0, (TW - 44) / max(1e-6, hi - lo))
    mid = (lo + hi) / 2

    def xy(p):
        return TW / 2 + (X[p] - mid) * unit, 20 + len(p) * TDY
    H_ = 20 + D * TDY + 34
    lines, labels, circ, lets = [], [], [], []
    for p in sorted(nodes, key=lambda s: (len(s), s)):
        x, y = xy(p)
        cls = ' fill="currentColor"' if p in codes.values() else ""
        circ.append(f'<circle cx="{_f(x)}" cy="{_f(y)}" r="{TR if p else TR - 2}"{cls}/>')
        if p:
            px, py = xy(p[:-1])
            r0 = TR if p[:-1] else TR - 2
            dd = math.dist((px, py), (x, y))
            ux, uy = (x - px) / dd, (y - py) / dd
            lines.append(f'<line x1="{_f(px + ux * r0)}" y1="{_f(py + uy * r0)}" x2="{_f(x - ux * TR)}" y2="{_f(y - uy * TR)}"/>')
            mx, my = (px + x) / 2, (py + y) / 2
            nx, ny = (-uy, ux) if p[-1] == "0" else (uy, -ux)       # нормаль наружу: для 0 — влево-вверх, для 1 — вправо-вверх
            labels.append(f'<text x="{_f(mx + nx * 10)}" y="{_f(my + ny * 10)}" data-bit="{p[-1]}">{p[-1]}</text>')
    for c, w in codes.items():
        x, y = xy(w)
        lets.append(f'<text x="{_f(x)}" y="{_f(y + TR + 15)}" data-leaf="1">{_esc(c)}</text>')
    desc = "Кодовые слова: " + ", ".join(f"{c} — {w}" for c, w in codes.items()) + ". Ветвь 0 — влево, ветвь 1 — вправо."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TW} {H_}" role="img" class="inf-tree">'
            f'<title>{_esc(title)}</title><desc>{_esc(desc)}</desc>'
            f'<g stroke="currentColor" stroke-width="1.6" stroke-linecap="round">{"".join(lines)}</g>'
            f'<g stroke="currentColor" stroke-width="1.6" fill="none">{"".join(circ)}</g>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="12.5" text-anchor="middle" dominant-baseline="central" opacity=".8">{"".join(labels)}</g>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="15" font-weight="700" text-anchor="middle">{"".join(lets)}</g></svg>')


def check_tree(svg, codes):
    """Разбор SVG дерева: от корня (верхний кружок) по рёбрам; бит ребра — ближайшая к середине подпись 0/1;
    буква листа — подпись под закрашенным кружком. Восстановленные коды == codes."""
    _svg_ok(svg)
    circles = [(float(x), float(y), float(r), "fill=" in rest) for x, y, r, rest in
               re.findall(rf'<circle cx="{_NUM}" cy="{_NUM}" r="{_NUM}"([^>]*)/>', svg)]
    segs = [tuple(map(float, m)) for m in re.findall(rf'<line x1="{_NUM}" y1="{_NUM}" x2="{_NUM}" y2="{_NUM}"', svg)]
    bits = [(float(x), float(y), b) for x, y, b in re.findall(rf'<text x="{_NUM}" y="{_NUM}" data-bit="([01])"', svg)]
    leaves = [(float(x), float(y), s) for x, y, s in re.findall(rf'<text x="{_NUM}" y="{_NUM}" data-leaf="1">([^<]+)</text>', svg)]

    def at(x, y):
        c = min(circles, key=lambda c: math.hypot(c[0] - x, c[1] - y))
        assert abs(math.hypot(c[0] - x, c[1] - y) - c[2]) < 1.2, "конец ребра не на кружке"
        return c
    root = min(circles, key=lambda c: c[1])
    child = {}
    for x1, y1, x2, y2 in segs:
        a, b = at(x1, y1), at(x2, y2)
        assert b[1] > a[1], "ребро должно идти вниз"
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        bx = min(bits, key=lambda t: math.hypot(t[0] - mx, t[1] - my))
        assert math.hypot(bx[0] - mx, bx[1] - my) < 16, "у ребра нет подписи"
        assert (bx[2] == "0") == (b[0] < a[0]), "ветвь 0 должна идти влево, 1 — вправо"
        child.setdefault(a, []).append((bx[2], b))
    code = {root: ""}
    st = [root]
    while st:
        v = st.pop()
        ch = child.get(v, [])
        assert len({b for b, _ in ch}) == len(ch), "два ребра с одинаковой подписью"
        for b, u in ch:
            assert u not in code, "узел достижим дважды"
            code[u] = code[v] + b
            st.append(u)
    assert len(code) == len(circles), "есть узлы, не связанные с корнем"
    got = {}
    for x, y, s in leaves:
        c = min(circles, key=lambda c: math.hypot(c[0] - x, c[1] - y))
        assert c[3] and abs(c[0] - x) < 0.5 and 0 < y - c[1] < 30, f"буква {s} не под закрашенным листом"
        got[s] = code[c]
    want = {_esc(c): w for c, w in codes.items()}
    assert got == want, f"на рисунке коды {got}, в условии {want}"
    assert sum(1 for c in circles if c[3]) == len(codes), "лишние закрашенные узлы"
    for a, b in itertools.combinations(circles, 2):
        assert math.hypot(a[0] - b[0], a[1] - b[1]) > a[2] + b[2] + 2, "узлы дерева слишком близко"


# ---------------------------------------------------------------- IP-адрес и маска побитно (№13)
BX0, BCW, BGAP, BKG = 6, 10.5, 8, 5   # начало первой цифры, ширина клетки бита, промежуток между байтами, зазор у границы сети


def _bx(i, k=None):
    """Центр i-го бита (0 — старший); после границы сети (бит k) — дополнительный зазор BKG."""
    return BX0 + i * BCW + (i // 8) * BGAP + (BKG if k is not None and 0 < k <= i else 0) + BCW / 2


def plural(n, one, few, many):
    n = abs(n)
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def bits_svg(rows, k, title):
    """rows — [(подпись, 32-битное число)], k — число единиц маски: вертикальная черта между битами k−1 и k
    (слева — номер сети, справа — номер узла). v139: подпись строки — над строкой (рисунок уже, читается на телефоне),
    над каждым байтом — его десятичное значение, у границы сети — зазор, внизу — скобки «сеть» и «узел»."""
    W_ = math.ceil(_bx(31, k) + BCW / 2 + 6)
    rh = 56
    top = 14
    yb = top + rh * len(rows) - 14             # линия скобок под последней строкой
    H_ = yb + 22
    out_t, out_b, line = [], [], []
    for r, (lab, val) in enumerate(rows):
        y0 = top + r * rh                        # строка подписи
        out_t.append(f'<text x="{BX0}" y="{y0}" font-weight="700" data-row="{r}">{_esc(lab)}</text>')
        for byte in range(4):
            v = (val >> (24 - 8 * byte)) & 255
            cx = (_bx(8 * byte, k) + _bx(8 * byte + 7, k)) / 2
            out_t.append(f'<text x="{_f(cx)}" y="{y0 + 17}" text-anchor="middle" font-size="12.5" opacity=".75" data-byte="{r}">{v}</text>')
        yb_ = y0 + 34
        for i in range(32):
            b = (val >> (31 - i)) & 1
            out_b.append(f'<text x="{_f(_bx(i, k))}" y="{yb_}" data-bit="{r}">{b}</text>')
    if 0 < k < 32:
        xk = (_bx(k - 1, k) + _bx(k, k)) / 2
    else:
        xk = BX0 - 2 if k == 0 else _bx(31, k) + BCW / 2 + 2
    for r in range(len(rows)):         # черта — только на уровне битов каждой строки (не задевает десятичные значения)
        line.append(f'<line x1="{_f(xk)}" y1="{top + r * rh + 21}" x2="{_f(xk)}" y2="{top + r * rh + 40}" data-k="{k}"/>')
    cap = []
    if 0 < k < 32:
        xl, xr = BX0, _bx(31, k) + BCW / 2
        brk = (f'<path d="M{_f(xl)} {yb - 5}V{yb}H{_f(xk - 3)}V{yb - 5}"/>'
               f'<path d="M{_f(xk + 3)} {yb - 5}V{yb}H{_f(xr)}V{yb - 5}"/>')
        for (a_, b_), txt in (((xl, xk - 3), f"сеть — {k} {plural(k, 'бит', 'бита', 'бит')}"),
                              ((xk + 3, xr), f"узел — {32 - k} {plural(32 - k, 'бит', 'бита', 'бит')}")):
            w = len(txt) * 7.0
            cx = min(max((a_ + b_) / 2, xl + w / 2), xr - w / 2)
            cap.append(f'<text x="{_f(cx)}" y="{yb + 15}" text-anchor="middle">{txt}</text>')
    else:
        brk = ""
    desc = "; ".join(f"{lab}: " + ".".join(str((v >> s) & 255) for s in (24, 16, 8, 0)) for lab, v in rows) + f". Граница сети и узла — после {k}-го бита."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" role="img" class="inf-bits">'
            f'<title>{_esc(title)}</title><desc>{_esc(desc)}</desc>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="13">{"".join(out_t)}</g>'
            f'<g fill="currentColor" font-family="DejaVu Sans Mono,Consolas,monospace" font-size="14" text-anchor="middle">{"".join(out_b)}</g>'
            f'<g stroke="currentColor" stroke-width="2" stroke-dasharray="4 3">{"".join(line)}</g>'
            f'<g fill="none" stroke="currentColor" stroke-width="1.2" opacity=".6">{brk}</g>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="12.5" opacity=".8">{"".join(cap)}</g></svg>')


def check_bits(svg, rows, k):
    """Биты каждой строки (по возрастанию x) == двоичная запись числа; десятичные байты совпадают с битами;
    черта стоит между k−1-м и k-м битом."""
    _svg_ok(svg)
    for r, (lab, val) in enumerate(rows):
        bs = sorted((float(x), b) for x, _y, b in re.findall(rf'<text x="{_NUM}" y="{_NUM}" data-bit="{r}">([01])</text>', svg))
        assert len(bs) == 32, f"в строке «{lab}» {len(bs)} бит"
        got = int("".join(b for _, b in bs), 2)
        assert got == val, f"строка «{lab}»: на рисунке {got}, в условии {val}"
        by = sorted((float(x), int(v)) for x, _y, v in re.findall(rf'<text x="{_NUM}" y="{_NUM}"[^>]*data-byte="{r}">(\d+)</text>', svg))
        assert [v for _, v in by] == [(val >> s) & 255 for s in (24, 16, 8, 0)], f"десятичные байты строки «{lab}»"
    xs = sorted(float(x) for x, _y, _b in re.findall(rf'<text x="{_NUM}" y="{_NUM}" data-bit="0">([01])</text>', svg))
    m = re.search(rf'<line x1="{_NUM}" y1="{_NUM}" x2="{_NUM}" y2="{_NUM}" data-k="(\d+)"', svg)
    assert m and int(m.group(5)) == k, "нет черты границы сети"
    x = float(m.group(1))
    assert (k == 0 or xs[k - 1] < x) and (k == 32 or x < xs[k]), "черта не между нужными битами"


# ---------------------------------------------------------------- отрезки на числовой прямой (№15)
def segs_svg(segs, title):
    """segs — [(имя, (a, b))]. Каждый отрезок — толстая полоса на своём уровне над осью, концы — закрашенные точки
    (отрезок замкнутый), от концов — пунктир к оси и подпись значения.
    v139: близкие подписи на оси (например, 21 и 22) разводятся в два ряда; имя отрезка не стоит на пунктире."""
    vals = sorted({v for _, s in segs for v in s})
    lo, hi = vals[0] - (vals[-1] - vals[0]) * 0.08 - 1, vals[-1] + (vals[-1] - vals[0]) * 0.08 + 1
    W_, L_, R_ = 360, 16, 24
    ax_y = 32 + 28 * len(segs)
    X = lambda v: L_ + (v - lo) * (W_ - L_ - R_) / (hi - lo)       # noqa: E731
    bars, dots, guides, labs = [], [], [], []
    gx = []                                                          # пунктиры: (x, верхний y)
    for i, (name, (a, b)) in enumerate(segs):
        y = 26 + 28 * i
        for v in (a, b):
            gx.append((X(v), y + 5))
    for i, (name, (a, b)) in enumerate(segs):
        y = 26 + 28 * i
        bars.append(f'<line x1="{_f(X(a))}" y1="{y}" x2="{_f(X(b))}" y2="{y}" data-seg="{_esc(name)}"/>')
        dots.append(f'<circle cx="{_f(X(a))}" cy="{y}" r="4"/><circle cx="{_f(X(b))}" cy="{y}" r="4"/>')
        mid = (X(a) + X(b)) / 2
        cands = [mid + d for k in range(0, 40) for d in ((k * 3, -k * 3) if k else (0,))]
        cands = [c for c in cands if X(a) - 14 <= c <= X(b) + 14]
        lx = next((c for c in cands if all(abs(c - x) > 9 or gy > y - 2 for x, gy in gx)), mid)
        labs.append(f'<text x="{_f(lx)}" y="{y - 9}" text-anchor="middle" font-weight="700" font-style="italic" data-name="{_esc(name)}">{_esc(name)}</text>')
        for v in (a, b):
            guides.append(f'<line x1="{_f(X(v))}" y1="{y + 5}" x2="{_f(X(v))}" y2="{ax_y}"/>')
    ticks = [f'<line x1="{_f(X(v))}" y1="{ax_y - 4}" x2="{_f(X(v))}" y2="{ax_y + 4}"/>' for v in vals]
    tlab, last, rows = [], {}, 1
    for v in vals:
        w = len(str(v)) * 7.8 + 6
        row = 0
        while row in last and X(v) - w / 2 < last[row]:
            row += 1
        last[row] = X(v) + w / 2
        rows = max(rows, row + 1)
        tlab.append(f'<text x="{_f(X(v))}" y="{ax_y + 18 + 15 * row}" text-anchor="middle" data-v="{v}">{v}</text>')
    H_ = ax_y + 26 + 15 * (rows - 1)
    desc = "; ".join(f"{n} = [{a}, {b}]" for n, (a, b) in segs) + "."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" role="img" class="inf-segs">'
            f'<title>{_esc(title)}</title><desc>{_esc(desc)}</desc>'
            f'<g stroke="currentColor" stroke-width="1" stroke-dasharray="3 3" opacity=".45">{"".join(guides)}</g>'
            f'<path d="M{L_ - 6} {ax_y}H{W_ - 8}" stroke="currentColor" stroke-width="1.5" fill="none"/>'
            f'<path d="M{W_ - 8} {ax_y}l-7 -4v8z" fill="currentColor"/>'
            f'<g stroke="currentColor" stroke-width="1.5">{"".join(ticks)}</g>'
            f'<g stroke="currentColor" stroke-width="5" stroke-linecap="butt">{"".join(bars)}</g>'
            f'<g fill="currentColor">{"".join(dots)}</g>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="13">{"".join(labs)}{"".join(tlab)}'
            f'<text x="{W_ - 10}" y="{ax_y - 9}" text-anchor="end" font-style="italic">x</text></g></svg>')


def check_segs(svg, segs):
    """Концы полос, пересчитанные обратно по подписям оси, == отрезки условия; подписи-буквы над своими полосами."""
    _svg_ok(svg)
    tk = sorted((float(x), float(v)) for x, _y, v in re.findall(rf'<text x="{_NUM}" y="{_NUM}" text-anchor="middle" data-v="{_NUM}"', svg))
    assert len(tk) >= 2, "нет подписей на оси"
    (x0, v0), (x1, v1) = tk[0], tk[-1]
    V = lambda x: v0 + (x - x0) * (v1 - v0) / (x1 - x0)     # noqa: E731
    for x, v in tk:
        assert abs(V(x) - v) < 0.02, "подписи оси не в масштабе"
    got = {}
    for xa, ya, xb, yb, name in re.findall(rf'<line x1="{_NUM}" y1="{_NUM}" x2="{_NUM}" y2="{_NUM}" data-seg="([^"]+)"', svg):
        got[name] = (V(float(xa)), V(float(xb)), float(ya), float(xa), float(xb))
    want = {_esc(n): s for n, s in segs}
    assert set(got) == set(want), f"отрезки на рисунке {sorted(got)} ≠ {sorted(want)}"
    for n, (a, b) in want.items():
        ga, gb, y, pa, pb = got[n]
        assert abs(ga - a) < 0.02 and abs(gb - b) < 0.02, f"отрезок {n} нарисован как [{ga:.2f}, {gb:.2f}], в условии [{a}, {b}]"
        lab = re.findall(rf'<text x="{_NUM}" y="{_NUM}" text-anchor="middle" font-weight="700" font-style="italic" data-name="{re.escape(n)}">{re.escape(n)}</text>', svg)
        assert len(lab) == 1 and 6 < y - float(lab[0][1]) < 12 and pa - 15 < float(lab[0][0]) < pb + 15, f"подпись {n} не над отрезком"


# ---------------------------------------------------------------- поле Робота со стенами (№18)
FC, FM = 36, 22          # размер клетки, поле под подписи строк/столбцов


def field_svg(g, segs, title):
    """g — числа поля (None — закрытая клетка), segs — стены ("v", c, row, L) / ("h", r, col, L) по линиям сетки."""
    n = len(g)
    W_ = FM + n * FC + 6
    H_ = FM + n * FC + 6
    X = lambda j: FM + j * FC     # noqa: E731
    Y = lambda i: FM + i * FC     # noqa: E731
    grid_l = [f'<line x1="{X(0)}" y1="{Y(k)}" x2="{X(n)}" y2="{Y(k)}"/>' for k in range(n + 1)]
    grid_l += [f'<line x1="{X(k)}" y1="{Y(0)}" x2="{X(k)}" y2="{Y(n)}"/>' for k in range(n + 1)]
    nums = []
    for i in range(n):
        for j in range(n):
            v = g[i][j]
            nums.append(f'<text x="{_f(X(j) + FC / 2)}" y="{_f(Y(i) + FC / 2)}" data-c="{i},{j}">{"■" if v is None else v}</text>')
    labs = [f'<text x="{_f(X(j) + FC / 2)}" y="{FM - 7}">{chr(65 + j)}</text>' for j in range(n)]
    labs += [f'<text x="{FM - 8}" y="{_f(Y(i) + FC / 2)}">{i + 1}</text>' for i in range(n)]
    ws = []
    for kind, a, b, L in segs:
        if kind == "v":
            ws.append(f'<line x1="{X(a)}" y1="{Y(b)}" x2="{X(a)}" y2="{Y(b + L)}" data-wall="1"/>')
        else:
            ws.append(f'<line x1="{X(b)}" y1="{Y(a)}" x2="{X(b + L)}" y2="{Y(a)}" data-wall="1"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" role="img" class="inf-field">'
            f'<title>{_esc(title)}</title><desc>Числа в клетках — монеты; жирные линии — стены (их список есть в условии).</desc>'
            f'<g stroke="currentColor" stroke-width="1" opacity=".35">{"".join(grid_l)}</g>'
            f'<rect x="{X(0)}" y="{Y(0)}" width="{n * FC}" height="{n * FC}" fill="none" stroke="currentColor" stroke-width="3"/>'
            f'<g stroke="currentColor" stroke-width="4.5" stroke-linecap="round">{"".join(ws)}</g>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="13" text-anchor="middle" dominant-baseline="central">{"".join(nums)}</g>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="11" font-weight="700" text-anchor="middle" dominant-baseline="central" opacity=".7">'
            f'{"".join(labs)}</g></svg>')


def check_field(svg, g, bw):
    """Числа по положению на рисунке == поле; стены, восстановленные по координатам отрезков, == запрещённые переходы."""
    _svg_ok(svg)
    n = len(g)
    for x, y, _c, v in re.findall(rf'<text x="{_NUM}" y="{_NUM}" data-c="(\d+,\d+)">([^<]+)</text>', svg):
        j, i = int((float(x) - FM) // FC), int((float(y) - FM) // FC)
        want = "■" if g[i][j] is None else str(g[i][j])
        assert v == want, f"в клетке ({i}, {j}) на рисунке {v}, в условии {want}"
    assert len(re.findall(r'data-c="', svg)) == n * n, "не все клетки подписаны"
    got = set()
    for x1, y1, x2, y2 in re.findall(rf'<line x1="{_NUM}" y1="{_NUM}" x2="{_NUM}" y2="{_NUM}" data-wall="1"', svg):
        x1, y1, x2, y2 = map(float, (x1, y1, x2, y2))
        if x1 == x2:                                    # вертикальная: между столбцами c-1 и c
            c = round((x1 - FM) / FC)
            for i in range(round((y1 - FM) / FC), round((y2 - FM) / FC)):
                got.add(((i, c - 1), (i, c)))
        else:
            r = round((y1 - FM) / FC)
            for j in range(round((x1 - FM) / FC), round((x2 - FM) / FC)):
                got.add(((r - 1, j), (r, j)))
    assert got == set(bw), f"стены на рисунке не совпадают с условием: лишние {got - set(bw)}, нет {set(bw) - got}"


# ---------------------------------------------------------------- v139: ориентированный граф — схема дорог ОГЭ №9
DW, DH, DR, DAL = 360, 250, 14, 10      # размер рисунка, радиус кружка, длина наконечника стрелки


def _dlayout_init(labels, edges, seed=0):
    """Начальная раскладка по слоям: слой — длина кратчайшего пути от «истоков» (городов без входящих дорог)."""
    indeg = {v: 0 for v in labels}
    for a, b in edges:
        indeg[b] += 1
    lay = {v: 0 for v in labels if indeg[v] == 0}
    fr = list(lay)
    while fr:
        nx = []
        for a, b in edges:
            if a in fr and b not in lay:
                lay[b] = lay[a] + 1
                nx.append(b)
        fr = nx
    for v in labels:
        lay.setdefault(v, 0)
    L = max(lay.values()) or 1
    cols = {}
    for v in labels:
        cols.setdefault(lay[v], []).append(v)
    x0, x1, y0, y1 = DR + 8, DW - DR - 8, DR + 8, DH - DR - 8
    P = {}
    for c, vs in cols.items():
        for i, v in enumerate(vs):
            P[v] = (x0 + (x1 - x0) * c / L, y0 + (y1 - y0) * (i + 1) / (len(vs) + 1))
    import random
    r = random.Random(seed)       # сдвиг, чтобы не было вырожденных (точно на одной прямой) начальных положений
    P = {v: (min(x1, max(x0, x + r.uniform(-16, 16))), min(y1, max(y0, y + r.uniform(-16, 16)))) for v, (x, y) in P.items()}
    return P


def _dlayout_beam(labels, edges, levels=5, beam=160):
    """Начальная раскладка «по порядку»: x — по номеру города в топологическом (алфавитном) порядке, y — один из levels
    уровней; уровни подбираются лучевым поиском: без пересечений рёбер, рёбер у чужих городов и слипшихся кружков."""
    n = len(labels)
    x0, x1, y0, y1 = DR + 10, DW - DR - 10, DR + 10, DH - DR - 10
    xs = [x0 + (x1 - x0) * i / max(1, n - 1) for i in range(n)]
    ys = [y0 + (y1 - y0) * k / (levels - 1) for k in range(levels)]
    idx = {v: i for i, v in enumerate(labels)}
    ein = {i: [(idx[a], idx[b]) for a, b in edges if max(idx[a], idx[b]) == i] for i in range(n)}
    states = [(0.0, ())]
    for i in range(n):
        nxt = []
        for pen, ass in states:
            for k in range(levels):
                A = ass + (k,)
                P = [(xs[j], ys[A[j]]) for j in range(i + 1)]
                p = pen
                for j in range(i):
                    d = math.dist(P[j], P[i])
                    if d < 2 * DR + 30:
                        p += 50 + (2 * DR + 30 - d)
                done = [e for m in range(i + 1) for e in ein[m]]
                new = ein[i]
                for a, b in new:
                    for c, d_ in done:
                        if {a, b} & {c, d_} or (c, d_) in new and (c, d_) <= (a, b):
                            continue
                        if seg_cross(P[a], P[b], P[c], P[d_]):
                            p += 100
                    for j in range(i + 1):
                        if j not in (a, b) and seg_dist(P[j], P[a], P[b]) < DR + 14:
                            p += 100
                    p += 0.002 * math.dist(P[a], P[b])
                for a, b in done:
                    if a != i and b != i and seg_dist(P[i], P[a], P[b]) < DR + 14:
                        p += 100
                nxt.append((p, A))
        nxt.sort()
        states = nxt[:beam]
    best = states[0][1]
    return {v: (xs[i], ys[best[i]]) for i, v in enumerate(labels)}


def _strict_ok(P, E, r):
    """То же, что _strict_graph, но по координатам: True, если рисунок пройдёт строгую проверку (с запасом)."""
    E = [tuple(e) for e in E]
    for a, b in itertools.combinations(P, 2):
        if math.dist(P[a], P[b]) < 2 * r + 26:
            return False
    for a, b in E:
        if math.dist(P[a], P[b]) - 2 * r < 24:
            return False
        for v in P:
            if v not in (a, b) and seg_dist(P[v], P[a], P[b]) < r + 9:
                return False
    return _min_angle(P, E) >= math.radians(22)


def _dlayout_search(labels, edges):
    box = (DR + 8, DR + 8, DW - DR - 8, DH - DR - 8)
    lay = _Lay(labels, edges, box, DR, directed=True, dmin=2 * DR + 34, clear=DR + 12, L0=92)
    starts = []
    B = _dlayout_beam(labels, edges)
    if lay.hard(B) == 0:
        starts.append((B, True))
    try:                                   # плоская укладка networkx (если есть) — хороший старт без пересечений
        import networkx as nx
        pl = nx.planar_layout(nx.Graph([tuple(e) for e in edges]))
        for flip in (1, -1):
            Q = {v: (flip * float(pl[v][0]), float(pl[v][1])) for v in labels}
            if Q[labels[0]][0] > Q[labels[-1]][0]:
                Q = {v: (-x, y) for v, (x, y) in Q.items()}
            Q = _fill(Q, box)
            starts.append((Q, lay.hard(Q) == 0))
    except ImportError:
        pass
    starts += [(_dlayout_init(labels, edges, k), False) for k in range(4)]
    best = None
    seed = -1
    while seed + 1 < len(starts):
        seed += 1
        P0, keep = starts[seed]
        if seed == len(starts) - 1 and (best is None or best[0][0]) and seed < 16:
            starts.append((_dlayout_init(labels, edges, seed + 1), False))       # ещё попытка, пока нет раскладки строгого качества
        P, _ = lay.anneal(P0, seed=seed, iters=1200 if keep else 2400, keep_hard=keep)
        if lay.hard(P):
            P, _ = lay.anneal(P, seed=seed + 50, iters=1200, keep_hard=True)
        if lay.hard(P):
            continue
        F = _fill(P, box)
        if _min_angle(F, lay.E) >= min(math.radians(25), _min_angle(P, lay.E)):
            P = F
        key = (not _strict_ok(P, lay.E, DR), not _good(lay, P), lay.total(P))
        if best is None or key < best[0]:
            best = (key, P)
    if best is None:
        raise ValueError("не удалось разложить граф без пересечений")
    P = best[1]
    return [(round(P[v][0], 1), round(P[v][1], 1)) for v in labels]


def _dlayout_cached(labels, edges):
    return disk_layout("digraph", (tuple(labels), tuple(tuple(e) for e in edges)), lambda: _dlayout_search(list(labels), list(edges)))


def digraph_svg(labels, edges, title):
    """v139: схема дорог с односторонним движением (ОГЭ №9): кружки с буквами, рёбра-стрелки.
    Раскладка — отжиг с ограничениями (_Lay, directed): рёбра не пересекаются, не проходят у чужих городов, стрелки идут
    в основном слева направо. edges — список пар (откуда, куда)."""
    labels = list(labels)
    pos = dict(zip(labels, _dlayout_cached(tuple(labels), tuple(tuple(e) for e in edges))))
    lines, heads = [], []
    for a, b in edges:
        (xa, ya), (xb, yb) = pos[a], pos[b]
        d = math.dist((xa, ya), (xb, yb))
        ux, uy = (xb - xa) / d, (yb - ya) / d
        tx, ty = xb - ux * DR, yb - uy * DR                         # остриё — на кружке «куда»
        lines.append(f'<line x1="{_f(xa + ux * DR)}" y1="{_f(ya + uy * DR)}" x2="{_f(tx - ux * (DAL - 2))}" y2="{_f(ty - uy * (DAL - 2))}"/>')
        bx, by = tx - ux * DAL, ty - uy * DAL
        heads.append(f'<path d="M{_f(tx)} {_f(ty)}L{_f(bx - uy * 4.2)} {_f(by + ux * 4.2)}L{_f(bx + uy * 4.2)} {_f(by - ux * 4.2)}Z"/>')
    verts = "".join(f'<circle cx="{_f(pos[v][0])}" cy="{_f(pos[v][1])}" r="{DR}"/>' for v in labels)
    texts = "".join(f'<text x="{_f(pos[v][0])}" y="{_f(pos[v][1])}">{_esc(v)}</text>' for v in labels)
    desc = "Дороги (по стрелке): " + ", ".join(f"{a}→{b}" for a, b in edges) + "."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {DW} {DH}" role="img" class="inf-graph inf-digraph">'
            f'<title>{_esc(title)}</title><desc>{_esc(desc)}</desc>'
            f'<g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">{"".join(lines)}</g>'
            f'<g fill="currentColor" stroke="currentColor" stroke-width="1" stroke-linejoin="round">{"".join(heads)}</g>'
            f'<g stroke="currentColor" stroke-width="2" fill="none">{verts}</g>'
            f'<g fill="currentColor" font-family="{FONT}" font-size="14" font-weight="700" text-anchor="middle" dominant-baseline="central">'
            f'{texts}</g></svg>')


def check_digraph(svg, labels, edges):
    """Разбор SVG: каждое ребро — отрезок от кружка «откуда» и наконечник, остриё которого лежит на кружке «куда»
    и продолжает отрезок. Ориентированные рёбра на рисунке == рёбра задания (ни лишних, ни пропущенных)."""
    _svg_ok(svg)
    circles = [(float(x), float(y), float(r)) for x, y, r in re.findall(rf'<circle cx="{_NUM}" cy="{_NUM}" r="{_NUM}"', svg)]
    texts = [(float(x), float(y), s) for x, y, s in re.findall(rf'<text x="{_NUM}" y="{_NUM}">([^<]+)</text>', svg)]
    assert circles and len(circles) == len(texts), "число кружков и подписей не совпадает"
    cen = {}
    for x, y, s in texts:
        c = min(circles, key=lambda c: math.hypot(c[0] - x, c[1] - y))
        assert math.hypot(c[0] - x, c[1] - y) < 1, f"подпись {s} не в кружке"
        assert s not in cen, f"буква {s} дважды"
        cen[s] = (c[0], c[1])
    assert set(cen) == set(labels), f"вершины на рисунке {sorted(cen)} ≠ {sorted(labels)}"
    r = circles[0][2]
    segs = [tuple(map(float, m)) for m in re.findall(rf'<line x1="{_NUM}" y1="{_NUM}" x2="{_NUM}" y2="{_NUM}"', svg)]
    heads = [tuple(map(float, m)) for m in re.findall(rf'<path d="M{_NUM} {_NUM}L{_NUM} {_NUM}L{_NUM} {_NUM}Z"', svg)]
    assert len(segs) == len(heads), f"отрезков {len(segs)}, стрелок {len(heads)}"

    def on(x, y):
        v = min(cen, key=lambda k: math.dist(cen[k], (x, y)))
        assert abs(math.dist(cen[v], (x, y)) - r) < 1.5, "конец ребра не на кружке вершины"
        return v
    used, got = set(), []
    for x1, y1, x2, y2 in segs:
        a = on(x1, y1)
        i = min(range(len(heads)), key=lambda k: math.dist(heads[k][:2], (x2, y2)))
        h = heads[i]
        assert i not in used and math.dist(h[:2], (x2, y2)) < DAL + 2, "у ребра нет стрелки"
        used.add(i)
        b = on(h[0], h[1])
        L = math.dist((x1, y1), (x2, y2))
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        bx, by = (h[2] + h[4]) / 2, (h[3] + h[5]) / 2              # середина основания наконечника
        hl = math.dist((bx, by), h[:2])
        assert abs((h[0] - bx) / hl - ux) < 0.02 and abs((h[1] - by) / hl - uy) < 0.02, "стрелка не продолжает отрезок"
        assert a != b, "петля"
        got.append((a, b))
    want = [tuple(e) for e in edges]
    assert len(got) == len(set(got)), "кратное ребро на рисунке"
    assert set(got) == set(want), f"дороги на рисунке не совпадают с условием: лишние {set(got) - set(want)}, нет {set(want) - set(got)}"
    E = {frozenset(e) for e in got}
    assert len(E) == len(got), "встречные рёбра рисуются одной линией"
    for e in E:
        a, b = tuple(e)
        for v in cen:
            assert v in e or seg_dist(cen[v], cen[a], cen[b]) > r + 4, f"ребро {a}{b} проходит через вершину {v}"
        for f in E:
            if e != f and not (e & f):
                c, d = tuple(f)
                assert not seg_cross(cen[a], cen[b], cen[c], cen[d]), f"рёбра {a}{b} и {c}{d} пересекаются"
    if STRICT:
        _strict_graph(svg, cen, E, r)


# ---------------------------------------------------------------- v139: поле Робота ОГЭ №15 (пример поля и что закрасить)
RC = 28        # размер клетки


def robot_svg(walls, robot, win, title, need=None, caption=""):
    """walls — множество стен frozenset({клетка, соседняя клетка}), клетка (x, y), y растёт вниз; robot — клетка Робота;
    win = (x0, y0, x1, y1) — показываемые клетки; need — закрашенные клетки (для второго рисунка). Стены — толстые линии
    по границам клеток, Робот — «Р» в кружке, закрашенные клетки — серые."""
    x0, y0, x1, y1 = win
    top = 24 if caption else 6
    X = lambda x: 6 + (x - x0) * RC      # noqa: E731
    Y = lambda y: top + (y - y0) * RC    # noqa: E731
    W_, H_ = X(x1 + 1) + 6, Y(y1 + 1) + 6
    grid = [f'<line x1="{X(x0)}" y1="{Y(y)}" x2="{X(x1 + 1)}" y2="{Y(y)}"/>' for y in range(y0, y1 + 2)]
    grid += [f'<line x1="{X(x)}" y1="{Y(y0)}" x2="{X(x)}" y2="{Y(y1 + 1)}"/>' for x in range(x0, x1 + 2)]
    fill = "".join(f'<rect x="{X(x) + 1.5}" y="{Y(y) + 1.5}" width="{RC - 3}" height="{RC - 3}" data-cell="{x},{y}"/>'
                   for x, y in sorted(need or ()))
    ws = []
    for w in sorted(tuple(sorted(w)) for w in walls):
        (ax, ay), (bx, by) = w
        if ay == by:                          # вертикальная стена между (ax, ay) и (ax + 1, ay)
            if x0 <= bx <= x1 + 1 and y0 <= ay <= y1:
                ws.append(f'<line x1="{X(bx)}" y1="{Y(ay)}" x2="{X(bx)}" y2="{Y(ay + 1)}" data-wall="1"/>')
        else:                                 # горизонтальная между (ax, ay) и (ax, ay + 1)
            if y0 <= by <= y1 + 1 and x0 <= ax <= x1:
                ws.append(f'<line x1="{X(ax)}" y1="{Y(by)}" x2="{X(ax + 1)}" y2="{Y(by)}" data-wall="1"/>')
    rx, ry = robot
    rob = (f'<circle cx="{X(rx) + RC / 2}" cy="{Y(ry) + RC / 2}" r="{RC / 2 - 4}" fill="none" stroke="currentColor" stroke-width="1.6"/>'
           f'<text x="{X(rx) + RC / 2}" y="{Y(ry) + RC / 2}" data-robot="{rx},{ry}">Р</text>') if robot else ""
    cap = (f'<text x="6" y="16" font-family="{FONT}" font-size="13" font-weight="700" fill="currentColor">{_esc(caption)}</text>'
           if caption else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" role="img" class="inf-robot">'
            f'<title>{_esc(title)}</title><desc>Клеток в ширину: {x1 - x0 + 1}, в высоту: {y1 - y0 + 1}. '
            f'Жирные линии — стены{", серые клетки — закрашенные" if need else ""}.</desc>{cap}'
            f'<g fill="currentColor" opacity=".28">{fill}</g>'
            f'<g stroke="currentColor" stroke-width="1" opacity=".35">{"".join(grid)}</g>'
            f'<g stroke="currentColor" stroke-width="5" stroke-linecap="round">{"".join(ws)}</g>'
            f'{rob.split("<text")[0]}<g fill="currentColor" font-family="{FONT}" font-size="14" font-weight="700" text-anchor="middle" '
            f'dominant-baseline="central">{"<text" + rob.split("<text")[1] if rob else ""}</g></svg>')


def check_robot(svg, walls, robot, win, need=None):
    """Стены, восстановленные по координатам отрезков, == стены поля в окне рисунка; «Р» — в клетке Робота;
    закрашенные клетки == need."""
    _svg_ok(svg)
    x0, y0, x1, y1 = win
    m = re.search(rf'viewBox="0 0 {_NUM} {_NUM}"', svg)
    top = 24 if "<text x=\"6\" y=\"16\"" in svg else 6
    cx = lambda px: x0 + round((px - 6) / RC)      # noqa: E731  граница клетки → номер столбца
    cy = lambda py: y0 + round((py - top) / RC)    # noqa: E731
    got = set()
    for a, b, c, d in re.findall(rf'<line x1="{_NUM}" y1="{_NUM}" x2="{_NUM}" y2="{_NUM}" data-wall="1"', svg):
        a, b, c, d = map(float, (a, b, c, d))
        if a == c:
            x, y = cx(a), cy(b)
            assert cy(d) == y + 1, "стена длиннее клетки"
            got.add(frozenset(((x - 1, y), (x, y))))
        else:
            x, y = cx(a), cy(b)
            assert cx(c) == x + 1, "стена длиннее клетки"
            got.add(frozenset(((x, y - 1), (x, y))))
    inwin = set()
    for w in walls:
        (ax, ay), (bx, by) = sorted(w)
        if (ay == by and x0 <= bx <= x1 + 1 and y0 <= ay <= y1) or (ax == bx and y0 <= by <= y1 + 1 and x0 <= ax <= x1):
            inwin.add(frozenset(w))
    assert got == inwin, f"стены на рисунке не совпадают с полем: лишние {got - inwin}, нет {inwin - got}"
    assert inwin == {frozenset(w) for w in walls}, "часть стен не помещается в рисунок"
    rb = re.findall(r'data-robot="(-?\d+),(-?\d+)">Р<', svg)
    assert len(rb) == 1 and (int(rb[0][0]), int(rb[0][1])) == tuple(robot), "Робот не в своей клетке"
    rr = re.findall(rf'<text x="{_NUM}" y="{_NUM}" data-robot', svg)
    assert cx(float(rr[0][0]) - RC / 2) == robot[0] and cy(float(rr[0][1]) - RC / 2) == robot[1], "«Р» нарисована не в клетке Робота"
    cells = set()
    for px, py, _w, _h, lab in re.findall(rf'<rect x="{_NUM}" y="{_NUM}" width="{_NUM}" height="{_NUM}" data-cell="(-?\d+,-?\d+)"', svg):
        c = (cx(float(px) - 1.5), cy(float(py) - 1.5))
        assert lab == f"{c[0]},{c[1]}", "закрашенная клетка не на своём месте"
        cells.add(c)
    assert cells == set(need or ()), f"закрашены не те клетки: лишние {cells - set(need or ())}, нет {set(need or ()) - cells}"
    vb = float(m.group(1)), float(m.group(2))
    assert vb[0] >= 6 + (x1 - x0 + 1) * RC and vb[1] >= top + (y1 - y0 + 1) * RC, "поле не помещается в рисунок"

