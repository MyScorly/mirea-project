"""№9 — электронные таблицы (мини-версия без файла: строки чисел прямо в условии)."""
import os
import random
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main, md_table  # noqa: E402

N = 9
TY = {1: "Электронная таблица: количество строк (мини-версия без файла)", 2: "Электронная таблица: номер строки или сумма (мини-версия без файла)"}


def make_rows(seed, n_rows, k, lo, hi):
    r = random.Random(seed)
    rows = []
    for _ in range(n_rows):
        row = [r.randint(lo, hi) for _ in range(k)]
        if r.random() < 0.5:
            i, j = r.sample(range(k), 2)
            row[j] = row[i]
        if r.random() < 0.15:
            i, j = r.sample(range(k), 2)
            row[j] = row[i]
        rows.append(row)
    return rows


def c1(row):  # ровно одно число повторяется дважды, остальные различны; 2·(повтор) ≤ среднее остальных·…
    c = Counter(row)
    rep = [v for v, m in c.items() if m == 2]
    if len(rep) != 1 or any(m > 2 for m in c.values()):
        return False
    other = [v for v in row if v != rep[0]]
    return rep[0] * 2 <= sum(other) / len(other) * 2 and rep[0] > min(other)


def c2(row):  # все различны и максимум меньше суммы остальных трёх, а среди чисел ровно два чётных
    return len(set(row)) == 4 and max(row) < sum(row) - max(row) - min(row) and sum(v % 2 == 0 for v in row) == 2


def c3(row):  # все числа различны и среднее чётных больше среднего нечётных
    ev = [v for v in row if v % 2 == 0]
    od = [v for v in row if v % 2]
    return len(set(row)) == len(row) and ev and od and sum(ev) / len(ev) > sum(od) / len(od)


def c4(row):  # квадрат максимума больше суммы квадратов остальных
    m = max(row)
    rest = list(row)
    rest.remove(m)
    return m * m > sum(v * v for v in rest)


def c5(row):  # есть повторы, и сумма различных значений чётна
    return len(set(row)) < len(row) and sum(set(row)) % 2 == 0


def c6(row):  # треугольник с различными сторонами
    a, b, c = sorted(row)
    return len(set(row)) == 3 and c < a + b


def c7(row):  # все различны и медиана больше среднего
    s = sorted(row)
    return len(set(row)) == len(row) and s[len(s) // 2] * len(row) > sum(row)


def c8(row):  # наибольшее чётно, наименьшее нечётно, разность больше суммы двух средних
    s = sorted(row)
    return s[3] % 2 == 0 and s[0] % 2 == 1 and s[3] - s[0] > s[1] + s[2]


def c9(row):  # ровно одно значение повторяется (ровно дважды), сумма повторов больше максимума неповторяющихся
    c = Counter(row)
    rep = [v for v, m in c.items() if m >= 2]
    if len(rep) != 1 or c[rep[0]] != 2:
        return False
    return 2 * rep[0] > max(v for v in row if v != rep[0])


def c10(row):  # все различны, сумма наибольшего и наименьшего больше суммы двух средних
    s = sorted(row)
    return len(set(row)) == 4 and s[0] + s[3] > s[1] + s[2]


TASKS = [
    dict(ty=1, seed=11, n=16, k=6, lo=1, hi=50, cond="c1", q="count"),
    dict(ty=1, seed=12, n=16, k=4, lo=5, hi=60, cond="c2", q="count"),
    dict(ty=2, seed=13, n=15, k=5, lo=1, hi=40, cond="c3", q="sum"),
    dict(ty=1, seed=14, n=16, k=5, lo=1, hi=30, cond="c4", q="count"),
    dict(ty=2, seed=15, n=15, k=6, lo=10, hi=40, cond="c5", q="lastrow"),
    dict(ty=2, seed=16, n=15, k=6, lo=1, hi=50, cond="c1", q="maxsum"),
    dict(ty=1, seed=17, n=16, k=6, lo=1, hi=99, cond="c3", q="count"),
    dict(ty=1, seed=21, n=16, k=3, lo=1, hi=40, cond="c6", q="count"),
    dict(ty=1, seed=25, n=16, k=5, lo=1, hi=60, cond="c7", q="count"),
    dict(ty=2, seed=282, n=15, k=4, lo=1, hi=70, cond="c8", q="firstrow"),
    dict(ty=1, seed=25, n=16, k=7, lo=1, hi=30, cond="c9", q="count"),
    dict(ty=2, seed=25, n=15, k=3, lo=2, hi=30, cond="c6", q="sum"),
    dict(ty=2, seed=29, n=15, k=4, lo=1, hi=50, cond="c10", q="maxsum"),
    dict(ty=1, seed=30, n=16, k=4, lo=3, hi=45, cond="c2", q="count"),
]

COND_TEXT = {
    "c1": "— в строке только одно число повторяется ровно два раза, остальные числа различны;\n"
          "— повторяющееся число не больше среднего арифметического неповторяющихся чисел строки, но больше наименьшего из неповторяющихся чисел.",
    "c2": "— все четыре числа строки различны;\n— наибольшее число строки меньше суммы двух средних по величине чисел (то есть суммы всех чисел без наибольшего и наименьшего);\n"
          "— ровно два числа строки чётные.",
    "c3": "— все числа строки различны;\n— среднее арифметическое чётных чисел строки больше среднего арифметического нечётных чисел (в строке есть и чётные, и нечётные числа).",
    "c4": "— квадрат наибольшего числа строки больше суммы квадратов остальных чисел строки (если наибольших несколько, одно из них считается наибольшим, остальные — «остальными»).",
    "c6": "— все три числа строки различны;\n— из отрезков с длинами, равными числам строки, можно построить невырожденный треугольник "
          "(наибольшее число меньше суммы двух других).",
    "c7": "— все числа строки различны;\n— медиана чисел строки (число, стоящее посередине, если упорядочить числа строки по возрастанию) "
          "больше среднего арифметического всех чисел строки.",
    "c8": "— наибольшее число строки чётное, а наименьшее — нечётное;\n— разность наибольшего и наименьшего чисел строки больше суммы двух оставшихся чисел.",
    "c9": "— в строке ровно одно число повторяется, причём ровно два раза, остальные числа различны;\n"
          "— сумма двух повторяющихся чисел больше наибольшего из неповторяющихся чисел строки.",
    "c10": "— все четыре числа строки различны;\n— сумма наибольшего и наименьшего чисел строки больше суммы двух оставшихся чисел.",
    "c5": "— в строке есть хотя бы два одинаковых числа;\n— сумма различных значений строки (каждое значение учитывается один раз) чётна.",
}
COND_PY = {
    "c1": """def ok(row):
    c = Counter(row)
    rep = [v for v in c if c[v] == 2]
    if len(rep) != 1 or max(c.values()) > 2:
        return False
    other = [v for v in row if v != rep[0]]
    return min(other) < rep[0] <= sum(other) / len(other)""",
    "c2": """def ok(row):
    s = sorted(row)
    return len(set(s)) == 4 and s[3] < s[1] + s[2] and sum(v % 2 == 0 for v in s) == 2""",
    "c3": """def ok(row):
    ev = [v for v in row if v % 2 == 0]
    od = [v for v in row if v % 2 == 1]
    return len(set(row)) == len(row) and ev and od and sum(ev) / len(ev) > sum(od) / len(od)""",
    "c4": """def ok(row):
    s = sorted(row)
    return s[-1] ** 2 > sum(v * v for v in s[:-1])""",
    "c5": """def ok(row):
    return len(set(row)) < len(row) and sum(set(row)) % 2 == 0""",
    "c6": """def ok(row):
    a, b, c = sorted(row)
    return len(set(row)) == 3 and c < a + b""",
    "c7": """def ok(row):
    s = sorted(row)
    return len(set(s)) == len(s) and s[len(s) // 2] > sum(s) / len(s)""",
    "c8": """def ok(row):
    s = sorted(row)
    return s[-1] % 2 == 0 and s[0] % 2 == 1 and s[-1] - s[0] > s[1] + s[2]""",
    "c9": """def ok(row):
    c = Counter(row)
    rep = [v for v in c if c[v] > 1]
    if len(rep) != 1 or c[rep[0]] != 2:
        return False
    other = [v for v in row if v != rep[0]]
    return rep[0] * 2 > max(other)""",
    "c10": """def ok(row):
    s = sorted(row)
    return len(set(s)) == 4 and s[0] + s[3] > s[1] + s[2]""",
}
ASK = {
    "count": "Определите количество строк таблицы, для чисел которых {cnt}.",
    "sum": "Найдите сумму всех чисел в строках таблицы, для которых выполнены условия. В ответе запишите только число.",
    "firstrow": "Определите номер первой (с наименьшим номером) строки таблицы, для которой выполнены условия.",
    "lastrow": "Определите номер последней (с наибольшим номером) строки таблицы, для которой выполнены условия.",
    "maxsum": "Среди строк, для которых выполнены условия, найдите наибольшую сумму чисел строки. В ответе запишите только число.",
}
FIN = {
    "count": "print(sum(1 for row in rows if ok(row)))",
    "sum": "print(sum(sum(row) for row in rows if ok(row)))",
    "lastrow": "print(max(i for i, row in enumerate(rows, 1) if ok(row)))",
    "firstrow": "print(min(i for i, row in enumerate(rows, 1) if ok(row)))",
    "maxsum": "print(max(sum(row) for row in rows if ok(row)))",
}
EXPL = {
    "c1": "В электронной таблице: в дополнительных столбцах для каждого числа считаем СЧЁТЕСЛИ по строке; условие «одно число повторяется дважды, "
          "остальные различны» означает, что в строке ровно два значения СЧЁТЕСЛИ равны 2, а остальные равны 1. Повторяющееся число находим "
          "через СУММЕСЛИ/2, среднее неповторяющихся — через СУММЕСЛИ по счётчикам, равным 1.",
    "c2": "В электронной таблице: сортируем числа строки функциями НАИМЕНЬШИЙ/НАИБОЛЬШИЙ, проверяем различие через СЧЁТЕСЛИ, количество "
          "чётных — через ОСТАТ.",
    "c3": "В электронной таблице: СУММЕСЛИ/СЧЁТЕСЛИ по признаку чётности (ОСТАТ(x;2)) во вспомогательных столбцах, различие чисел — через СЧЁТЕСЛИ.",
    "c4": "В электронной таблице: МАКС строки, затем СУММКВ всей строки минус квадрат максимума; сравниваем.",
    "c6": "В электронной таблице: НАИБОЛЬШИЙ(диапазон;1) сравниваем с суммой строки минус он сам; различие чисел — через СЧЁТЕСЛИ.",
    "c7": "В электронной таблице: МЕДИАНА(диапазон) сравниваем с СРЗНАЧ(диапазон); различие чисел проверяем через СЧЁТЕСЛИ по строке.",
    "c8": "В электронной таблице: МАКС и МИН строки, их чётность — через ОСТАТ; сумма двух оставшихся = СУММ − МАКС − МИН.",
    "c9": "В электронной таблице: СЧЁТЕСЛИ для каждого числа строки; подходят строки, где ровно два значения счётчика равны 2, а остальные равны 1. "
          "Повторяющееся число — через СУММЕСЛИ по счётчикам, равным 2, наибольшее неповторяющееся — через МАКСЕСЛИ по счётчикам, равным 1.",
    "c10": "В электронной таблице: МАКС + МИН сравниваем с СУММ − МАКС − МИН; различие чисел проверяем через СЧЁТЕСЛИ.",
    "c5": "В электронной таблице: число различных значений и сумма различных значений считаются через СЧЁТЕСЛИ (значение берётся, если до него в строке "
          "такого же не было).",
}


def render(t):
    rows = make_rows(t["seed"], t["n"], t["k"], t["lo"], t["hi"])
    tab = md_table(["№"] + [chr(ord("A") + i) for i in range(t["k"])], [[i + 1] + r for i, r in enumerate(rows)])
    nc = sum(1 for line in COND_TEXT[t["cond"]].split("\n") if line.startswith("— "))   # число условий
    cnt = {1: "выполнено это условие", 2: "выполнены оба условия"}.get(nc, "выполнены все условия")
    word = "числа" if t["k"] in (2, 3, 4) else "чисел"
    text = (f"В электронной таблице (в экзамене — файл; здесь — мини-версия без файла) в каждой строке записаны {t['k']} натуральных {word}.\n\n"
            f"{tab}\n\n{'Условие' if nc == 1 else 'Условия'} для строки:\n{COND_TEXT[t['cond']]}\n\n"
            + ASK[t["q"]].replace("{cnt}", cnt).replace("выполнены условия", "выполнено условие" if nc == 1 else "выполнены условия"))
    code = ("from collections import Counter\n\nrows = [\n" + "".join(f"    {r},\n" for r in rows) + "]\n\n"
            + COND_PY[t["cond"]] + "\n\n" + FIN[t["q"]] + "\n")
    expl = (f"1. {EXPL[t['cond']]}\n2. Логическую функцию И из проверок всех условий записываем в отдельный столбец, затем считаем "
            "нужную величину (СЧЁТЕСЛИ по столбцу признаков, СУММЕСЛИ или поиск номера строки).\n3. То же на Python:")
    return text, expl, code


def solve(t):
    rows = make_rows(t["seed"], t["n"], t["k"], t["lo"], t["hi"])
    f = globals()[t["cond"]]
    good = [(i, r) for i, r in enumerate(rows, 1) if f(r)]
    assert good, "нет подходящих строк"
    q = t["q"]
    if q == "count":
        assert 0 < len(good) < len(rows)
        return len(good)
    if q == "sum":
        return sum(sum(r) for _, r in good)
    if q == "lastrow":
        return good[-1][0]
    if q == "firstrow":
        return good[0][0]
    return max(sum(r) for _, r in good)


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = "по образцу демоверсии КЕГЭ ФИПИ 2026, №9 (обработка строк электронной таблицы)"


def c11(row):  # наибольшее число встречается ровно один раз, наименьшее — не менее двух раз
    c = Counter(row)
    return c[max(row)] == 1 and c[min(row)] >= 2


def c12(row):  # все числа различны и сумма кратна 3
    return len(set(row)) == len(row) and sum(row) % 3 == 0


def c13(row):  # чисел больше среднего больше, чем чисел меньше среднего
    n = len(row)
    return sum(1 for v in row if v * n > sum(row)) > sum(1 for v in row if v * n < sum(row))


COND_TEXT.update({
    "c11": "— наибольшее число строки встречается в ней ровно один раз;\n— наименьшее число строки встречается в ней не менее двух раз.",
    "c12": "— все числа строки различны;\n— сумма чисел строки делится на 3.",
    "c13": "— чисел строки, которые больше среднего арифметического всех чисел строки, больше, чем чисел строки, которые меньше этого среднего.",
})
COND_PY.update({
    "c11": """def ok(row):
    return row.count(max(row)) == 1 and row.count(min(row)) >= 2""",
    "c12": """def ok(row):
    return len(set(row)) == len(row) and sum(row) % 3 == 0""",
    "c13": """def ok(row):
    avg = sum(row) / len(row)
    return len([v for v in row if v > avg]) > len([v for v in row if v < avg])""",
})
EXPL.update({
    "c11": "В электронной таблице: СЧЁТЕСЛИ(строка; МАКС(строка)) = 1 и СЧЁТЕСЛИ(строка; МИН(строка)) >= 2, оба условия — через И.",
    "c12": "В электронной таблице: различие чисел — через СЧЁТЕСЛИ для каждого числа строки, кратность — ОСТАТ(СУММ(строка); 3) = 0.",
    "c13": "В электронной таблице: СРЗНАЧ строки во вспомогательном столбце, затем СЧЁТЕСЛИ(строка; \">\"&среднее) и СЧЁТЕСЛИ(строка; \"<\"&среднее).",
})
_K = {"c1": [6, 7], "c2": [4], "c3": [5, 6], "c4": [4, 5], "c5": [5, 6], "c6": [3], "c7": [5, 7], "c8": [4], "c9": [6, 7],
      "c10": [4], "c11": [5, 6], "c12": [4, 5, 6], "c13": [5, 6, 7]}


def _mk(r):
    cond = r.choice(sorted(_K, key=lambda c: int(c[1:])))
    k = r.choice(_K[cond])
    lo = r.choice([1, 1, 2, 5, 10])
    hi = lo + r.choice([20, 30, 40, 50, 60, 90])
    q = r.choice(["count", "count", "sum", "firstrow", "lastrow", "maxsum"])
    n = 16 if q == "count" else 15
    return dict(ty=1 if q == "count" else 2, seed=r.randint(1000, 999999), n=n, k=k, lo=lo, hi=hi, cond=cond, q=q)


def _accept(t, a):
    rows = make_rows(t["seed"], t["n"], t["k"], t["lo"], t["hi"])
    good = sum(1 for row in rows if globals()[t["cond"]](row))
    return 2 <= good <= t["n"] - 3 and not (t["q"] == "firstrow" and a == "1") and not (t["q"] == "lastrow" and int(a) == t["n"])


gen.extend(sys.modules[__name__], [_mk], 84, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
