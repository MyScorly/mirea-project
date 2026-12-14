"""№17 — обработка числовой последовательности (мини-версия без файла: последовательность прямо в условии)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 17
TY = {1: "Пары соседних элементов (мини-версия без файла)", 2: "Тройки соседних элементов (мини-версия без файла)"}


def seq(seed, n, lo, hi):
    r = random.Random(seed)
    out = []
    for _ in range(n):
        k = r.choice([1, 2, 3, 3])
        v = r.randint(10 ** (k - 1), 10 ** k - 1)
        if lo < 0 and r.random() < 0.3:
            v = -v
        out.append(v)
    return out


def ends3(v):
    return abs(v) % 10 == 3


def ndig(v):
    return len(str(abs(v)))


TASKS = [
    dict(ty=1, seed=1, n=30, lo=1, kind="ends3",
         cond="ровно одно из чисел пары оканчивается на 3, а сумма квадратов элементов пары не меньше квадрата наибольшего элемента "
              "последовательности, оканчивающегося на 3",
         out="количество найденных пар, затем максимальную из сумм элементов таких пар",
         agg="max"),
    dict(ty=1, seed=2, n=30, lo=-1, kind="above_mean",
         cond="оба числа пары больше среднего арифметического всех чисел последовательности",
         out="количество найденных пар, затем минимальную из сумм элементов таких пар", agg="min"),
    dict(ty=2, seed=3, n=30, lo=1, kind="two3digit",
         cond="ровно два числа тройки трёхзначные, а сумма элементов тройки больше наибольшего элемента последовательности, кратного 13",
         out="количество найденных троек, затем максимальную из сумм элементов таких троек", agg="max"),
    dict(ty=1, seed=4, n=30, lo=1, kind="div_min",
         cond="хотя бы одно число пары делится на наименьший из элементов последовательности, которые больше 9",
         out="количество найденных пар, затем минимальную из сумм элементов таких пар", agg="min"),
    dict(ty=1, seed=5, n=30, lo=-1, kind="neg_prod",
         cond="произведение элементов пары отрицательно, а их сумма кратна 5",
         out="количество найденных пар, затем максимальную из сумм элементов таких пар", agg="max"),
    dict(ty=2, seed=6, n=30, lo=-1, kind="increasing",
         cond="элементы тройки строго возрастают (первый меньше второго, второй меньше третьего), а средний элемент тройки чётен",
         out="количество найденных троек, затем минимальную из сумм элементов таких троек", agg="min"),
    dict(ty=1, seed=7, n=30, lo=1, kind="sq_less_max7",
         cond="хотя бы одно число пары оканчивается на 7, а сумма квадратов элементов пары меньше квадрата наибольшего элемента "
              "последовательности, оканчивающегося на 7",
         out="количество найденных пар, затем максимальную из сумм элементов таких пар", agg="max"),
    dict(ty=1, seed=107, n=30, lo=1, kind="one2dig_div7",
         cond="ровно одно число пары двузначное, а сумма элементов пары кратна наименьшему элементу последовательности, который кратен 7",
         out="количество найденных пар, затем минимальную из сумм элементов таких пар", agg="min"),
    dict(ty=1, seed=9, n=30, lo=1, kind="diff_gt_mean",
         cond="модуль разности элементов пары больше среднего арифметического всех чисел последовательности",
         out="количество найденных пар, затем минимальную из сумм элементов таких пар", agg="min"),
    dict(ty=1, seed=10, n=30, lo=-1, kind="same_last",
         cond="десятичные записи обоих чисел пары оканчиваются на одну и ту же цифру",
         out="количество найденных пар, затем максимальную из сумм элементов таких пар", agg="max"),
    dict(ty=1, seed=11, n=30, lo=1, kind="sum3_prod_not3",
         cond="сумма элементов пары кратна 3, а их произведение не кратно 3",
         out="количество найденных пар, затем максимальную из сумм элементов таких пар", agg="max"),
    dict(ty=2, seed=12, n=30, lo=1, kind="peak_even",
         cond="средний элемент тройки больше каждого из двух крайних, а сумма элементов тройки чётна",
         out="количество найденных троек, затем максимальную из сумм элементов таких троек", agg="max"),
    dict(ty=2, seed=13, n=30, lo=-1, kind="one_neg_pos",
         cond="ровно один элемент тройки отрицателен, а сумма элементов тройки положительна",
         out="количество найденных троек, затем минимальную из сумм элементов таких троек", agg="min"),
    dict(ty=2, seed=14, n=30, lo=1, kind="one3dig_even",
         cond="ровно одно число тройки трёхзначное, а произведение элементов тройки чётно",
         out="количество найденных троек, затем максимальную из сумм элементов таких троек", agg="max"),
]

PY_COND = {
    "ends3": ("m3 = max(x for x in a if abs(x) % 10 == 3)\n",
              "k = (abs(x) % 10 == 3) + (abs(y) % 10 == 3)\n    if k == 1 and x * x + y * y >= m3 * m3:"),
    "above_mean": ("avg = sum(a) / len(a)\n", "if x > avg and y > avg:"),
    "two3digit": ("m13 = max(x for x in a if x % 13 == 0)\n",
                  "if sum(100 <= abs(v) <= 999 for v in (x, y, z)) == 2 and x + y + z > m13:"),
    "div_min": ("d = min(x for x in a if x > 9)\n", "if x % d == 0 or y % d == 0:"),
    "neg_prod": ("", "if x * y < 0 and (x + y) % 5 == 0:"),
    "increasing": ("", "if x < y < z and y % 2 == 0:"),
    "sq_less_max7": ("m7 = max(x for x in a if abs(x) % 10 == 7)\n",
                     "if (abs(x) % 10 == 7 or abs(y) % 10 == 7) and x * x + y * y < m7 * m7:"),
    "one2dig_div7": ("d = min(x for x in a if x % 7 == 0)\n",
                     "if (10 <= abs(x) <= 99) + (10 <= abs(y) <= 99) == 1 and (x + y) % d == 0:"),
    "diff_gt_mean": ("avg = sum(a) / len(a)\n", "if abs(x - y) > avg:"),
    "same_last": ("", "if abs(x) % 10 == abs(y) % 10:"),
    "sum3_prod_not3": ("", "if (x + y) % 3 == 0 and (x * y) % 3 != 0:"),
    "peak_even": ("", "if y > x and y > z and (x + y + z) % 2 == 0:"),
    "one_neg_pos": ("", "if (x < 0) + (y < 0) + (z < 0) == 1 and x + y + z > 0:"),
    "one3dig_even": ("", "if sum(100 <= abs(v) <= 999 for v in (x, y, z)) == 1 and (x * y * z) % 2 == 0:"),
}


def render(t):
    a = seq(t["seed"], t["n"], t["lo"], 999)
    trip = t["ty"] == 2
    what = "тройкой" if trip else "парой"
    text = (f"В условии дана последовательность из {len(a)} целых чисел (в экзамене — файл с несколькими тысячами чисел; здесь — мини-версия "
            f"без файла):\n\n{' '.join(map(str, a))}\n\n"
            f"Определите количество {'троек' if trip else 'пар'} элементов последовательности, в которых {t['cond']}. "
            f"В данной задаче под {what} подразумевается {'три идущих подряд элемента' if trip else 'два идущих подряд элемента'} последовательности. "
            f"В ответе запишите два числа через пробел: {t['out']}.")
    pre, cond = PY_COND[t["kind"]]
    init = "best = -10**9" if t["agg"] == "max" else "best = 10**9"
    if trip:
        loop = (f"for i in range(len(a) - 2):\n    x, y, z = a[i], a[i + 1], a[i + 2]\n    {cond}\n        cnt += 1\n"
                f"        best = {t['agg']}(best, x + y + z)\n")
    else:
        loop = (f"for i in range(len(a) - 1):\n    x, y = a[i], a[i + 1]\n    {cond}\n        cnt += 1\n"
                f"        best = {t['agg']}(best, x + y)\n")
    code = f"a = {a}\n{pre}cnt = 0\n{init}\n{loop}print(cnt, best)\n"
    expl = ("1. Сначала (если нужно) одним проходом находим характеристику всей последовательности (наибольший/наименьший подходящий элемент "
            "или среднее), потом вторым проходом перебираем все " + ("тройки" if trip else "пары") + " соседних элементов.\n"
            "2. Для каждой проверяем условие, считаем подходящие и обновляем экстремум суммы.\n"
            "3. Осторожно с отрицательными числами: последняя цифра — abs(x) % 10, а количество цифр — по abs(x). На экзамене "
            "последовательность читается из файла: a = [int(s) for s in open('17.txt')].")
    return text, expl, code


def solve(t):
    a = seq(t["seed"], t["n"], t["lo"], 999)
    k = t["kind"]
    groups = [a[i:i + 3] for i in range(len(a) - 2)] if t["ty"] == 2 else [a[i:i + 2] for i in range(len(a) - 1)]
    if k == "ends3":
        m = max(v for v in a if ends3(v))
        good = [g for g in groups if sum(map(ends3, g)) == 1 and sum(v * v for v in g) >= m * m]
    elif k == "above_mean":
        good = [g for g in groups if all(v * len(a) > sum(a) for v in g)]
    elif k == "two3digit":
        m = max(v for v in a if v % 13 == 0)
        good = [g for g in groups if sum(ndig(v) == 3 for v in g) == 2 and sum(g) > m]
    elif k == "div_min":
        d = min(v for v in a if v >= 10)
        good = [g for g in groups if any(v % d == 0 for v in g)]
    elif k == "neg_prod":
        good = [g for g in groups if (g[0] < 0) != (g[1] < 0) and 0 not in g and sum(g) % 5 == 0]
    elif k == "increasing":
        good = [g for g in groups if g[0] < g[1] < g[2] and g[1] % 2 == 0]
    elif k == "sq_less_max7":
        m = max(v for v in a if abs(v) % 10 == 7)
        good = [g for g in groups if any(str(v).endswith("7") for v in g) and g[0] ** 2 + g[1] ** 2 < m ** 2]
    elif k == "one2dig_div7":
        d = min(v for v in a if v % 7 == 0)
        good = [g for g in groups if sum(ndig(v) == 2 for v in g) == 1 and sum(g) % d == 0]
    elif k == "diff_gt_mean":
        good = [g for g in groups if abs(g[0] - g[1]) * len(a) > sum(a)]
    elif k == "same_last":
        good = [g for g in groups if str(g[0])[-1] == str(g[1])[-1]]
    elif k == "sum3_prod_not3":
        good = [g for g in groups if g[0] % 3 and g[1] % 3 and (g[0] + g[1]) % 3 == 0]
    elif k == "peak_even":
        good = [g for g in groups if g[1] > max(g[0], g[2]) and sum(g) % 2 == 0]
    elif k == "one_neg_pos":
        good = [g for g in groups if sum(v < 0 for v in g) == 1 and sum(g) > 0]
    elif k == "demo26":   # v138
        d = min(v for v in a if ndig(v) == 2 and v > 0)
        good = [g for g in groups if sum(ndig(v) == 2 for v in g) == 1 and sum(g) % d == 0]
    elif k == "one_even_gt":   # v138
        m = max(v for v in a if v % 2 == 0)
        good = [g for g in groups if sum(v % 2 == 0 for v in g) == 1 and sum(g) > m]
    else:
        good = [g for g in groups if sum(ndig(v) == 3 for v in g) == 1 and any(v % 2 == 0 for v in g)]
    assert good, "нет подходящих групп"
    sums = [sum(g) for g in good]
    return len(good), (max(sums) if t["agg"] == "max" else min(sums))


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу демоверсии КЕГЭ ФИПИ 2026, №17 (пары соседних элементов)",
       2: "по образцу заданий КЕГЭ, №17 (тройки соседних элементов)"}
PY_COND.update({
    "demo26": ("d = min(x for x in a if 10 <= x <= 99)\n",
               "if (10 <= abs(x) <= 99) + (10 <= abs(y) <= 99) == 1 and (x + y) % d == 0:"),
    "one_even_gt": ("m = max(x for x in a if x % 2 == 0)\n", "if (x % 2 == 0) + (y % 2 == 0) == 1 and x + y > m:"),
})
_COND = {}
for _t in TASKS:
    _COND.setdefault(_t["kind"], (_t["ty"], _t["cond"], _t["lo"]))
_COND.update({
    "demo26": (1, "ровно одно из чисел пары двузначное, а сумма элементов пары кратна наименьшему положительному двузначному элементу последовательности", 1),
    "one_even_gt": (1, "ровно одно из чисел пары чётное, а сумма элементов пары больше наибольшего чётного элемента последовательности", -1),
})


def _mk(r):
    kind = r.choice(sorted(_COND))
    ty, cond, lo = _COND[kind]
    agg = r.choice(["max", "min"])
    w = "троек" if ty == 2 else "пар"
    out = f"количество найденных {w}, затем {'максимальную' if agg == 'max' else 'минимальную'} из сумм элементов таких {w}"
    return dict(ty=ty, seed=r.randint(100, 10 ** 6), n=r.choice([25, 30, 30, 35, 40]), lo=lo, kind=kind, cond=cond, out=out, agg=agg)


def _accept(t, a):
    return int(a.split()[0]) >= 2


gen.extend(sys.modules[__name__], [_mk], 84, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
