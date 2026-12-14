"""№18 — Робот на клетчатом поле, максимальная и минимальная сумма (мини-версия без файла)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main, md_table  # noqa: E402
from figs import check_field, field_svg  # noqa: E402
import files  # noqa: E402  — v141: files.sheet18 выполняет формулы таблицы из разбора

N = 18
TY = {1: "Робот: вправо/вниз (мини-версия без файла)", 2: "Робот: поле с закрытыми клетками (мини-версия без файла)",
      3: "Робот: другие наборы ходов (мини-версия без файла)", 4: "Робот: поле со стенами (мини-версия без файла)"}

TASKS = [
    dict(ty=1, seed=1, n=6, blocked=0, moves="RD"),
    dict(ty=1, seed=2, n=7, blocked=0, moves="RD"),
    dict(ty=2, seed=3, n=6, blocked=4, moves="RD"),
    dict(ty=2, seed=4, n=7, blocked=6, moves="RD"),
    dict(ty=3, seed=5, n=6, blocked=0, moves="RDX"),
    dict(ty=3, seed=6, n=7, blocked=0, moves="LD"),
    dict(ty=1, seed=7, n=7, blocked=0, moves="RD"),
    dict(ty=2, seed=8, n=7, blocked=5, moves="RD"),
    dict(ty=2, seed=9, n=8, blocked=8, moves="RD"),
    dict(ty=3, seed=10, n=7, blocked=0, moves="RU"),
    dict(ty=3, seed=11, n=7, blocked=0, moves="RDX"),
    dict(ty=3, seed=12, n=6, blocked=3, moves="LD"),
    dict(ty=4, seed=13, n=7, blocked=0, moves="RD", walls=4),
    dict(ty=4, seed=14, n=8, blocked=0, moves="RD", walls=5),
]


def grid(t):
    r = random.Random(100 + t["seed"])
    n = t["n"]
    g = [[r.randint(1, 99) for _ in range(n)] for _ in range(n)]
    start, finish = ends(t)
    cells = [(i, j) for i in range(n) for j in range(n) if (i, j) not in (start, finish)]
    while True:
        bl = set(r.sample(cells, t["blocked"]))
        if count_paths(n, bl, t["moves"], start, finish) > 0:
            break
    for i, j in bl:
        g[i][j] = None
    return g, start, finish


def ends(t):
    n = t["n"]
    return {"LD": ((0, n - 1), (n - 1, 0)), "RU": ((n - 1, 0), (0, n - 1))}.get(t["moves"], ((0, 0), (n - 1, n - 1)))


def walls(t):
    """Стены (ty 4): отрезки длиной 2–3 клетки по линиям сетки. Каждая стена — набор запрещённых переходов
    ((i, j), (i2, j2)) между соседними клетками. Генерация детерминирована и не трогает поле."""
    if not t.get("walls"):
        return []
    r = random.Random(500 + t["seed"])
    n = t["n"]
    start, finish = ends(t)
    while True:
        segs = []
        for _ in range(t["walls"]):
            L = r.randint(2, 3)
            if r.random() < 0.5:     # вертикальная стена между столбцами c-1 и c, строки row..row+L-1
                c, row = r.randint(1, n - 1), r.randint(0, n - L)
                segs.append(("v", c, row, L))
            else:                    # горизонтальная стена между строками rr-1 и rr, столбцы col..col+L-1
                rr, col = r.randint(1, n - 1), r.randint(0, n - L)
                segs.append(("h", rr, col, L))
        bw = blocked_moves(segs)
        if len(bw) == sum(x[3] for x in segs) and count_paths(n, set(), t["moves"], start, finish, bw) > 1:
            return segs


def blocked_moves(segs):
    out = set()
    for kind, a, b, L in segs:
        for k in range(L):
            out.add(((b + k, a - 1), (b + k, a)) if kind == "v" else ((a - 1, b + k), (a, b + k)))
    return out


def crosses(bw, p, q):
    return (min(p, q), max(p, q)) in bw


def steps(moves):
    return {"RD": [(0, 1), (1, 0)], "RDX": [(0, 1), (1, 0), (1, 1)], "LD": [(0, -1), (1, 0)], "RU": [(0, 1), (-1, 0)]}[moves]


def count_paths(n, bl, moves, start, finish, bw=frozenset()):
    res = 0

    def dfs(i, j):
        nonlocal res
        if (i, j) == finish:
            res += 1
            return
        for di, dj in steps(moves):
            a, b = i + di, j + dj
            if 0 <= a < n and 0 <= b < n and (a, b) not in bl and not crosses(bw, (i, j), (a, b)):
                dfs(a, b)
    dfs(*start)
    return res


def render(t):
    g, start, finish = grid(t)
    n = t["n"]
    cols = [chr(ord("A") + j) for j in range(n)]
    tab = md_table([""] + cols, [[i + 1] + ["■" if v is None else v for v in row] for i, row in enumerate(g)])
    mv = {"RD": "вправо или вниз", "RDX": "вправо, вниз или по диагонали вправо-вниз (на клетку, соседнюю по углу)",
          "LD": "влево или вниз", "RU": "вправо или вверх"}[t["moves"]]
    corner = {"RD": "левой верхней клетки (A1) в правую нижнюю", "RDX": "левой верхней клетки (A1) в правую нижнюю",
              "LD": f"правой верхней клетки ({cols[-1]}1) в левую нижнюю (A{n})",
              "RU": f"левой нижней клетки (A{n}) в правую верхнюю ({cols[-1]}1)"}[t["moves"]]
    text = (f"Квадрат разлинован на {n}×{n} клеток (в экзамене — файл электронной таблицы с полем 15×15 или больше; здесь — мини-версия без файла). "
            f"Исполнитель Робот за один ход может переместиться на одну клетку {mv}. В каждой клетке лежит монета достоинством от 1 до 99. "
            "Посетив клетку, Робот забирает монету; это относится и к начальной, и к конечной клетке маршрута."
            + (" Клетки, отмеченные знаком ■, закрыты: Робот не может в них заходить и не может через них проходить." if t["blocked"] else "")
            + (" На рисунке поля жирными линиями показаны стены между клетками: Робот не может пройти сквозь стену. Список стен: "
               + wall_text(t) + "." if t.get("walls") else "")
            + f"\n\n{tab}\n\nОпределите максимальную и минимальную денежную сумму, которую может собрать Робот, пройдя из {corner}. "
            "В ответе укажите два числа через пробел — сначала максимальную сумму, затем минимальную.")
    rows = ",\n    ".join(str(row) for row in g)
    if t["moves"] == "LD":
        order = f"for i in range(n):\n    for j in range(n - 1, -1, -1):"
        prev = "[(i - 1, j), (i, j + 1)]"
        si, sj, fi, fj = 0, n - 1, n - 1, 0
    elif t["moves"] == "RU":
        order = f"for i in range(n - 1, -1, -1):\n    for j in range(n):"
        prev = "[(i + 1, j), (i, j - 1)]"
        si, sj, fi, fj = n - 1, 0, 0, n - 1
    else:
        order = "for i in range(n):\n    for j in range(n):"
        prev = "[(i - 1, j), (i, j - 1)" + (", (i - 1, j - 1)]" if t["moves"] == "RDX" else "]")
        si, sj, fi, fj = 0, 0, n - 1, n - 1
    bw = sorted(blocked_moves(walls(t)))
    wall_def = (f"walls = {{{', '.join(f'({p}, {q})' for p, q in bw)}}}   # пары соседних клеток (строка, столбец), между которыми стена\n"
                if bw else "")
    wall_chk = " and ((a, b), (i, j)) not in walls" if bw else ""
    code = f"""{wall_def}g = [
    {rows}
]   # None — закрытая клетка
n = {n}
INF = float('inf')
mx = [[-INF] * n for _ in range(n)]
mn = [[INF] * n for _ in range(n)]
{order}
        if g[i][j] is None:
            continue
        if (i, j) == ({si}, {sj}):
            mx[i][j] = mn[i][j] = g[i][j]
            continue
        for a, b in {prev}:          # откуда можно прийти в (i, j)
            if 0 <= a < n and 0 <= b < n and g[a][b] is not None{wall_chk}:
                mx[i][j] = max(mx[i][j], mx[a][b] + g[i][j])
                mn[i][j] = min(mn[i][j], mn[a][b] + g[i][j])
print(mx[{fi}][{fj}], mn[{fi}][{fj}])
"""
    expl = ("1. Динамическое программирование: в каждой клетке храним лучшую сумму, с которой Робот может в неё прийти. Её значение — "
            "монета в клетке плюс максимум (минимум) из значений клеток, откуда можно сделать ход в данную.\n"
            "2. Клетки обходим в таком порядке, чтобы клетки-предшественники уже были вычислены (для ходов вправо/вниз — построчно слева направо).\n"
            "3. Ответ — значения в конечной клетке для максимума и минимума.\n\n"
            + sheet_expl(t) + "\n\n**Программой:**")
    return text, expl, code


def sheet_expl(t):
    """v141: решение в электронной таблице по шагам (как на экзамене) с адресами клеток этого поля. Поле — в A1:…; область
    формул того же размера — под ним через пустую строку; формулы копируются, у клеток за стеной ссылка через стену убирается,
    недостижимые и закрытые клетки остаются пустыми. Правильность проверяет files.sheet18 (формулы выполняются на поле)."""
    g, start, finish = grid(t)
    n, mv = t["n"], t["moves"]
    off = n + 1
    col = lambda j: chr(ord("A") + j)  # noqa: E731
    F = lambda i, j: f"{col(j)}{i + 1}"  # noqa: E731
    A = lambda i, j: f"{col(j)}{i + 1 + off}"  # noqa: E731
    rng = lambda i0, j0, i1, j1: A(i0, j0) if (i0, j0) == (i1, j1) else f"{A(min(i0, i1), min(j0, j1))}:{A(max(i0, i1), max(j0, j1))}"  # noqa: E731
    bw = blocked_moves(walls(t))
    back = [(-di, -dj) for di, dj in steps(mv)]   # откуда приходят в клетку

    def preds(i, j, wl=True):
        out = []
        for di, dj in back:
            a, b = i + di, j + dj
            if 0 <= a < n and 0 <= b < n and not (wl and crosses(bw, (a, b), (i, j))):
                out.append((a, b))
        return out
    order = sorted(((i, j) for i in range(n) for j in range(n)), key=lambda p: abs(p[0] - start[0]) + abs(p[1] - start[1]))
    R = set()
    for i, j in order:
        if g[i][j] is None:
            continue
        if (i, j) == start or any(p in R for p in preds(i, j)):
            R.add((i, j))
    word = {(0, -1): "слева", (0, 1): "справа", (-1, 0): "сверху", (1, 0): "снизу", (-1, -1): "по диагонали слева сверху"}
    fm = lambda i, j, P: (f"={A(*P[0])}+{F(i, j)}" if len(P) == 1 else f"=МАКС({';'.join(A(*p) for p in P)})+{F(i, j)}")  # noqa: E731
    si, sj = start
    hd = [d for d in back if d[0] == 0][0]                    # сосед по горизонтали (слева или справа)
    vd = [d for d in back if d[1] == 0][0]                    # по вертикали (сверху или снизу)
    r1, c1 = si - vd[0], sj - hd[1]                           # первая «обычная» клетка: строка и столбец рядом со стартом
    rEnd, cEnd = (n - 1 if si == 0 else 0), (n - 1 if sj == 0 else 0)
    L = [f"**В электронной таблице (как на экзамене).** Переносим поле в таблицу: A1:{col(n - 1)}{n}. Ниже, через пустую строку, "
         f"строим область формул того же размера — {rng(0, 0, n - 1, n - 1)}: каждая её клетка стоит на {off} строк ниже своей клетки поля "
         f"(A{1 + off} ↔ A1). В ней — наибольшая сумма, с которой Робот может прийти в эту клетку."]
    S = [f"Старт: в {A(si, sj)} — `={F(si, sj)}`.",
         f"Строка старта: прийти можно только {word[hd]} — в {A(si, c1)} — `{fm(si, c1, [(si, sj)])}`, копируем на {rng(si, c1, si, cEnd)}.",
         f"Столбец старта: только {word[vd]} — в {A(r1, sj)} — `{fm(r1, sj, [(si, sj)])}`, копируем на {rng(r1, sj, rEnd, sj)}.",
         f"Остальные клетки: в {A(r1, c1)} — `{fm(r1, c1, preds(r1, c1, False))}`, копируем на {rng(r1, c1, rEnd, cEnd)}. Ссылки относительные "
         f"(без $), поэтому после копирования каждая формула берёт своих соседей в области и свою монету на {off} строк выше."]
    W = []
    for i in range(n):
        for j in range(n):
            if (i, j) in R and (i, j) != start and preds(i, j) != preds(i, j, False):
                P = preds(i, j)
                W.append(f"в {A(i, j)} — `{fm(i, j, P)}`")
    if W:
        S.append("Стены: у клеток за стеной убираем ссылку на соседа по ту сторону стены — " + "; ".join(W) + ".")
    E = [(i, j) for i in range(n) for j in range(n) if (i, j) not in R]
    if E:
        S.append("Клетки, в которые Робот попасть не может" + (" (закрытые ■ и те, куда можно прийти только через них)" if t["blocked"] else "")
                 + ", оставляем пустыми: " + ", ".join(rng(*x) for x in _rects(n, set(E))) + ". Пустые клетки МАКС и МИН пропускают.")
    S.append(f"Максимальная сумма — в {A(*finish)}. Затем выделяем область {rng(0, 0, n - 1, n - 1)} и заменяем МАКС на МИН (Ctrl+H) — "
             f"в {A(*finish)} получится минимальная сумма.")
    L.append("\n".join(f"{k + 1}. {x}" for k, x in enumerate(S)))
    out = "\n\n".join(L)
    got = files.sheet18(out, g)
    assert got == "%s %s" % solve(t), f"№18: формулы таблицы дают {got}"
    return out


def _rects(n, on):
    used, out = set(), []
    for i in range(n):
        for j in range(n):
            if (i, j) not in on or (i, j) in used:
                continue
            e = j
            while e + 1 < n and (i, e + 1) in on and (i, e + 1) not in used:
                e += 1
            f = i
            while f + 1 < n and all((f + 1, c) in on and (f + 1, c) not in used for c in range(j, e + 1)):
                f += 1
            used |= {(a, b) for a in range(i, f + 1) for b in range(j, e + 1)}
            out.append((i, j, f, e))
    return out


def wall_text(t):
    cols = [chr(ord("A") + j) for j in range(t["n"])]
    out = []
    for kind, a, b, L in walls(t):
        if kind == "v":
            out.append(f"между столбцами {cols[a - 1]} и {cols[a]} в строках {b + 1}–{b + L}")
        else:
            out.append(f"между строками {a} и {a + 1} в столбцах {cols[b]}–{cols[b + L - 1]}")
    return "; ".join(out)


def figure(t):
    """Поле со стенами (только ty 4): числа в клетках и жирные отрезки стен."""
    if not t.get("walls"):
        return None
    g, _, _ = grid(t)
    return field_svg(g, walls(t), f"Поле {t['n']}×{t['n']} с монетами и стенами")


def check_figure(t, fig):
    g, _, _ = grid(t)
    check_field(fig, g, blocked_moves(walls(t)))


def solve(t):
    g, start, finish = grid(t)
    n = t["n"]
    bw = blocked_moves(walls(t))
    sums = []

    def dfs(i, j, s):
        s += g[i][j]
        if (i, j) == finish:
            sums.append(s)
            return
        for di, dj in steps(t["moves"]):
            a, b = i + di, j + dj
            if 0 <= a < n and 0 <= b < n and g[a][b] is not None and not crosses(bw, (i, j), (a, b)):
                dfs(a, b, s)
    dfs(*start, 0)
    return max(sums), min(sums)


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу демоверсии КЕГЭ ФИПИ 2026, №18 (Робот: ходы вправо/вниз, максимум и минимум)",
       2: "по образцу заданий КЕГЭ, №18 (поле с закрытыми клетками)",
       3: "по образцу заданий КЕГЭ, №18 (другие наборы ходов)",
       4: "по образцу демоверсии КЕГЭ ФИПИ 2026, №18 (поле со стенами)"}


def _mk(r):
    ty = r.choice([1, 2, 3, 4, 4, 2, 3])
    n = r.choice([5, 6, 6, 7, 7, 8]) if ty != 3 else r.choice([5, 6, 7])
    seed = r.randint(1000, 10 ** 6)
    if ty == 1:
        return dict(ty=1, seed=seed, n=n, blocked=0, moves="RD")
    if ty == 2:
        return dict(ty=2, seed=seed, n=n, blocked=r.randint(n // 2, n), moves="RD")
    if ty == 3:
        mv = r.choice(["RDX", "LD", "RU"])
        return dict(ty=3, seed=seed, n=n, blocked=r.choice([0, 0, r.randint(2, n // 2 + 1)]), moves=mv)
    return dict(ty=4, seed=seed, n=n, blocked=0, moves="RD", walls=r.randint(3, n - 2))


gen.extend(sys.modules[__name__], [_mk], 84)

if __name__ == "__main__":
    main(sys.modules[__name__])
