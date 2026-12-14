"""№2 — фрагмент таблицы истинности, сопоставление столбцов и переменных."""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main, md_table  # noqa: E402

N = 2
TY = {1: "Таблица истинности: функция от четырёх переменных", 2: "Таблица истинности: функция от трёх переменных"}
_ = None
REF = "по образцу демоверсии КЕГЭ ФИПИ 2026, №2 (фрагмент таблицы истинности)"
# expr — независимая запись для проверки, py — запись в стиле решения на КЕГЭ (<= — импликация)
TASKS = [
    dict(ty=1, vars="wxyz", disp="((x → y) ∧ ¬z) ∨ w", expr="((not x) or y) and (not z) or w", py="((x <= y) and not z) or w",
         rows=[[0, 0, 0, _], [1, _, _, 0], [0, 0, _, 0]], f=[0, 0, 0],
         hint="F = 0 только при w = 0 и ((x → y) ∧ ¬z) = 0, то есть при w = 0 и (z = 1 или x = 1, y = 0)."),
    dict(ty=1, vars="wxyz", disp="(x ∧ ¬y) ∨ (y ≡ z) ∨ ¬w", expr="(x and not y) or (y == z) or (not w)", py="(x and not y) or (y == z) or (not w)",
         rows=[[1, 0, 1, _], [1, _, _, 0], [0, _, _, 0]], f=[0, 0, 0],
         hint="F = 0, когда все три слагаемых ложны: w = 1, y ≠ z и не (x = 1, y = 0)."),
    dict(ty=1, vars="wxyz", disp="(x ∨ ¬y) ∧ (z → w) ∧ ¬(y ≡ w)", expr="(x or not y) and ((not z) or w) and (y != w)", py="(x or not y) and (z <= w) and (y != w)",
         rows=[[1, 1, 0, _], [0, 0, 1, _], [0, _, 0, 1], [0, _, _, 1]], f=[1, 1, 1, 1],
         hint="F = 1, когда одновременно x ∨ ¬y = 1, z → w = 1 и y ≠ w."),
    dict(ty=1, vars="wxyz", disp="(x ∨ y) ∧ (w → z) ∧ ¬(x ∧ z)", expr="(x or y) and ((not w) or z) and not (x and z)", py="(x or y) and (w <= z) and not (x and z)",
         rows=[[1, 0, _, _], [1, 0, _, _], [0, 0, 1, 1], [_, 0, 0, 1]], f=[1, 1, 1, 1],
         hint="F = 1, когда x ∨ y = 1, w → z = 1 и x, z не равны 1 одновременно."),
    dict(ty=1, vars="wxyz", disp="¬((x ∨ w) ∧ (y ∨ ¬z)) ∨ (w ∧ z)", expr="not ((x or w) and (y or not z)) or (w and z)", py="not ((x or w) and (y or not z)) or (w and z)",
         rows=[[0, 1, 0, _], [1, 1, _, _], [1, 1, 1, _], [0, 1, 0, _]], f=[0, 0, 0, 0],
         hint="F = 0, когда x ∨ w = 1, y ∨ ¬z = 1 и не (w = 1 и z = 1)."),
    dict(ty=1, vars="wxyz", disp="(w ∧ ¬x) ∨ (y → z)", expr="(w and not x) or ((not y) or z)", py="(w and not x) or (y <= z)",
         rows=[[_, 0, 1, _], [1, 1, 1, 0], [_, 0, 1, 0]], f=[0, 0, 0],
         hint="F = 0 только при y = 1, z = 0 и (w ∧ ¬x) = 0. Значит, в каждой строке есть 1 (это y) и 0 (это z)."),
    dict(ty=2, vars="xyz", disp="(x → y) ∧ (z → x)", expr="((not x) or y) and ((not z) or x)", py="(x <= y) and (z <= x)",
         rows=[[_, 0, 1], [0, 1, 1], [_, _, 0]], f=[1, 1, 1],
         hint="F = 1 ⇔ z ≤ x ≤ y (как числа 0/1): истинных наборов всего четыре — 000, 011, 111 и 001 в порядке (z, x, y)."),
    dict(ty=1, vars="wxyz", disp="((w → y) ∧ ¬(x ≡ z)) ∨ (w ∧ x)", expr="((not w) or y) and (x != z) or (w and x)", py="((w <= y) and (x != z)) or (w and x)",
         rows=[[_, 1, 1, _], [1, 1, _, 0], [1, 0, 0, _], [0, 1, 1, 0]], f=[0, 0, 0, 0],
         hint="F = 0, когда (w ∧ x) = 0 и ((w → y) ∧ (x ≠ z)) = 0."),
    dict(ty=1, vars="wxyz", disp="(x ∨ ¬y) → (z → w)", expr="(not (x or not y)) or ((not z) or w)", py="(x or not y) <= (z <= w)",
         rows=[[1, _, 0, _], [0, _, _, 1], [_, _, 0, 0]], f=[0, 0, 0],
         hint="F = 0 только при x ∨ ¬y = 1 и z → w = 0, то есть при z = 1, w = 0 и не (x = 0, y = 1)."),
    dict(ty=1, vars="wxyz", disp="¬(y → w) ∨ (x ∧ z) ∨ (¬x ∧ ¬w)", expr="(y and not w) or (x and z) or ((not x) and (not w))", py="not (y <= w) or (x and z) or (not x and not w)",
         rows=[[_, 0, _, 1], [1, _, 1, _], [_, 0, 0, 0], [0, 1, 0, 1]], f=[0, 0, 0, 0],
         hint="F = 0, когда все три слагаемых ложны: y → w = 1, x ∧ z = 0 и ¬x ∧ ¬w = 0."),
    dict(ty=2, vars="xyz", disp="(x ∨ ¬y) → z", expr="(not (x or not y)) or z", py="(x or not y) <= z",
         rows=[[_, 1, 0], [_, 0, 0], [1, 1, _]], f=[0, 0, 0],
         hint="F = 0 только при z = 0 и x ∨ ¬y = 1. Таких наборов (x, y, z) три: 000, 100, 110."),
    dict(ty=2, vars="xyz", disp="(x → y) ∧ (y ≡ ¬z)", expr="((not x) or y) and (y != z)", py="(x <= y) and (y != z)",
         rows=[[_, 0, 1], [_, 0, 0], [_, 1, 1]], f=[1, 1, 1],
         hint="F = 1 только при y ≠ z и x ≤ y. Таких наборов (x, y, z) три: 001, 010, 110."),
    dict(ty=1, vars="wxyz", disp="(w ∨ ¬x) ∧ (x → y) ∧ (y → z)", expr="(w or not x) and ((not x) or y) and ((not y) or z)", py="(w or not x) and (x <= y) and (y <= z)",
         rows=[[0, 0, 1, _], [0, 0, 1, _], [_, 1, 0, 0]], f=[1, 1, 1],
         hint="F = 1, когда x ≤ y ≤ z (как числа 0/1) и при x = 1 обязательно w = 1."),
    dict(ty=1, vars="wxyz", disp="¬(w → z) ∨ (x ≡ y) ∨ (x ∧ z)", expr="(w and not z) or (x == y) or (x and z)", py="not (w <= z) or (x == y) or (x and z)",
         rows=[[0, 1, _, _], [_, 0, 0, _], [1, _, _, 0], [1, 1, 1, _]], f=[0, 0, 0, 0],
         hint="F = 0, когда все три слагаемых ложны: w → z = 1, x ≠ y и x ∧ z = 0."),
]


def render(t):
    vs = t["vars"]
    k = len(vs)
    names = ", ".join(vs[:-1]) + " и " + vs[-1]
    rows = [[*r, fv] for r, fv in zip(t["rows"], t["f"])]
    table = md_table([f"Перем. {i}" for i in range(1, k + 1)] + ["Функция"], rows)
    text = (f"Миша заполнял таблицу истинности логической функции F = {t['disp']}, но успел заполнить лишь фрагмент из "
            f"{len(rows)} различных её строк, даже не указав, какому столбцу таблицы соответствует каждая из переменных "
            f"{names}.\n\n{table}\n\n"
            f"Определите, какому столбцу таблицы соответствует каждая из переменных {names}. В ответе напишите буквы "
            f"{names} в том порядке, в котором идут соответствующие им столбцы (сначала буква, соответствующая первому "
            "столбцу, затем второму и т. д.). Буквы в ответе пишите подряд, никаких разделителей ставить не нужно.\n\n"
            "Примечание. Строки фрагмента различны (после заполнения пустых клеток не может получиться двух одинаковых строк).")
    args = ", ".join(vs)
    rows_py = ", ".join("(" + ", ".join("None" if c is None else str(c) for c in r) + ")" for r in t["rows"])
    nb = sum(c is None for r in t["rows"] for c in r)
    expl = (
        f"1. Разберём, когда функция принимает значение из таблицы. {t['hint']}\n"
        "2. Ручной способ: ищем столбец, значения в котором однозначно следуют из условия (например, переменная, "
        "которая во всех строках обязана быть равна 1 или 0), затем подставляем оставшиеся переменные и проверяем строки, "
        "не забывая, что строки не должны совпадать.\n"
        f"3. Надёжный способ на КЕГЭ — перебор: пробуем все {len(list(itertools.permutations(vs)))} перестановок переменных по столбцам "
        f"и все 2^{nb} = {2 ** nb} способов заполнить пустые клетки; подходит перестановка, для которой найдётся заполнение с "
        "различными строками и правильными значениями функции."
    )
    code = f"""from itertools import product, permutations

def F({args}):
    return {t['py']}

rows = [{rows_py}]   # None — пустая клетка
fs = {t['f']}
k = sum(c is None for r in rows for c in r)
for p in permutations('{vs}'):
    for fill in product((0, 1), repeat=k):
        it = iter(fill)
        tab = [tuple(next(it) if c is None else c for c in r) for r in rows]
        if len(set(tab)) == len(tab) and all(F(**dict(zip(p, r))) == f for r, f in zip(tab, fs)):
            print(''.join(p))
            break
"""
    return text, expl, code


def solve(t):
    vs = t["vars"]
    tt = {b: int(bool(eval(t["expr"], {}, dict(zip(vs, b))))) for b in itertools.product((0, 1), repeat=len(vs))}
    found = []
    for p in itertools.permutations(vs):
        idx = [p.index(v) for v in vs]
        options = []
        for r, fv in zip(t["rows"], t["f"]):
            opts = []
            for full in itertools.product((0, 1), repeat=len(vs)):
                if all(c is None or c == b for c, b in zip(r, full)) and tt[tuple(full[i] for i in idx)] == fv:
                    opts.append(full)
            options.append(opts)
        if any(len(set(c)) == len(c) for c in itertools.product(*options)):
            found.append("".join(p))
    assert len(found) == 1, found
    return found[0]


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

_OPS = ["and", "or", "imp", "eq", "xor"]


def _formula(r, vs):
    """Случайная формула, в которую входит каждая переменная: (disp, expr, py)."""
    order = list(vs)
    r.shuffle(order)
    extra = [r.choice(vs) for _ in range(r.choice((0, 0, 0, 1)))]
    leaves = order + extra
    r.shuffle(leaves)

    def leaf(v):
        if r.random() < 0.3:
            return ("¬" + v, f"(not {v})", f"not {v}", True)
        return (v, v, v, True)
    nodes = [leaf(v) for v in leaves]
    while len(nodes) > 1:
        i = r.randrange(len(nodes) - 1)
        a, b = nodes[i], nodes[i + 1]
        if a[3] and b[3] and a[0][-1] == b[0][-1]:
            return None, None, None
        op = r.choice(_OPS)
        if op == "and":
            d, e, p = f"{a[0]} ∧ {b[0]}", f"({a[1]} and {b[1]})", f"{a[2]} and {b[2]}"
        elif op == "or":
            d, e, p = f"{a[0]} ∨ {b[0]}", f"({a[1]} or {b[1]})", f"{a[2]} or {b[2]}"
        elif op == "imp":
            d, e, p = f"{a[0]} → {b[0]}", f"((not {a[1]}) or {b[1]})", f"({a[2]}) <= ({b[2]})"
        elif op == "eq":
            d, e, p = f"{a[0]} ≡ {b[0]}", f"(bool({a[1]}) == bool({b[1]}))", f"({a[2]}) == ({b[2]})"
        else:
            d, e, p = f"¬({a[0]} ≡ {b[0]})", f"(bool({a[1]}) != bool({b[1]}))", f"({a[2]}) != ({b[2]})"
        nodes[i:i + 2] = [(d if op == "xor" else f"({d})", e, f"({p})", False)]
    d, e, p, _l = nodes[0]
    if d.count("((((") or d.count("(") > 4:
        return None, None, None
    if d.startswith("(") and d.endswith(")"):
        d = d[1:-1]
    return d, e, p


def _mk(ty):
    def mk(r):
        vs = "wxyz" if ty == 1 else "xyz"
        disp, expr, py = _formula(r, vs)
        if not disp:
            return None
        if disp.count("→") + disp.count("≡") + disp.count("∧") + disp.count("∨") < (3 if ty == 1 else 2):
            return None
        sets = {0: [], 1: []}
        for b in itertools.product((0, 1), repeat=len(vs)):
            sets[int(bool(eval(expr, {}, dict(zip(vs, b)))))].append(b)
        f = r.choice((0, 1))
        k = (3 if ty == 2 else r.choice((3, 4)))
        if not (k <= len(sets[f]) <= (len(vs) ** 2 + 2)):
            return None
        rows_full = r.sample(sets[f], k)
        secret = list(vs)
        r.shuffle(secret)
        rows = [[b[vs.index(v)] for v in secret] for b in rows_full]
        cells = [(i, j) for i in range(k) for j in range(len(vs))]
        nb = r.randint(len(cells) // 4, len(cells) // 3 + 1)
        for i, j in r.sample(cells, nb):
            rows[i][j] = None
        hint = (f"F = {f} ровно на {len(sets[f])} наборах из {2 ** len(vs)}; в каждой строке фрагмента F = {f}, "
                f"поэтому каждая строка — один из этих наборов (с переставленными столбцами).")
        t = dict(ty=ty, vars=vs, disp=disp, expr=expr, py=py, rows=rows, f=[f] * k, hint=hint)
        return t
    mk.__name__ = f"ty{ty}"
    return mk


gen.extend(sys.modules[__name__], [_mk(1), _mk(1), _mk(2)], 300, max_tries=30000)

if __name__ == "__main__":
    main(sys.modules[__name__])
