"""№24 — обработка символьной строки (мини-версия без файла: строка прямо в условии)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 24
TY = {1: "Самая длинная подцепочка (мини-версия без файла)", 2: "Самая короткая подцепочка (мини-версия без файла)"}


def make(seed, alpha, n, weights=None):
    r = random.Random(seed)
    return "".join(r.choices(alpha, weights=weights, k=n))


TASKS = [
    dict(ty=1, seed=1, alpha="XYZ", n=90, w=[3, 3, 2], kind="noadj",
         ask="Определите максимальное количество идущих подряд символов, среди которых никакие два соседних символа не совпадают."),
    dict(ty=1, seed=2, alpha="ABC", n=100, w=[4, 4, 1], kind="alt",
         ask="Определите максимальную длину цепочки идущих подряд символов, состоящей только из чередующихся букв A и B (то есть "
             "фрагмента вида ABAB… или BABA…; цепочка из одной буквы A или B тоже подходит)."),
    dict(ty=1, seed=3, alpha="ABCD", n=100, w=[3, 3, 3, 1], kind="atmost", ch="D", k=2,
         ask="Определите максимальное количество идущих подряд символов, среди которых буква D встречается не более двух раз."),
    dict(ty=1, seed=4, alpha="KLMN", n=110, w=[1, 3, 3, 3], kind="exactly", ch="K", k=3,
         ask="Определите максимальное количество идущих подряд символов, среди которых ровно три буквы K."),
    dict(ty=1, seed=5, alpha="0123456789", n=100, w=None, kind="nondec",
         ask="Строка состоит из цифр. Определите максимальную длину фрагмента из идущих подряд цифр, в котором каждая следующая цифра "
             "не меньше предыдущей."),
    dict(ty=2, seed=6, alpha="ABCDE", n=90, w=[3, 3, 3, 1, 3], kind="allABCD",
         ask="Определите минимальную длину фрагмента из идущих подряд символов, который содержит каждую из букв A, B, C и D хотя бы один раз."),
    dict(ty=1, seed=7, alpha="PQR", n=100, w=[2, 2, 2], kind="ends_same",
         ask="Определите максимальную длину фрагмента из идущих подряд символов, который начинается и заканчивается буквой P и не содержит "
             "внутри себя других букв P, кроме первой и последней (фрагмент вида P…P без P в середине; длина не меньше 2)."),
    dict(ty=1, seed=8, alpha="XYZ", n=100, w=[3, 2, 3], kind="no_zx",
         ask="Определите максимальное количество идущих подряд символов, среди которых нет сочетания ZX (буква Z, сразу за которой идёт X)."),
    dict(ty=1, seed=9, alpha="0123456789", n=110, w=[2, 1, 2, 1, 2, 1, 2, 1, 2, 1], kind="even",
         ask="Строка состоит из цифр. Определите максимальную длину фрагмента из идущих подряд цифр, каждая из которых чётна."),
    dict(ty=1, seed=10, alpha="EFGH", n=100, w=[2, 3, 3, 3], kind="atmost", ch="E", k=3,
         ask="Определите максимальное количество идущих подряд символов, среди которых буква E встречается не более трёх раз."),
    dict(ty=1, seed=11, alpha="QRST", n=110, w=[1, 3, 3, 3], kind="exactly", ch="Q", k=2,
         ask="Определите максимальное количество идущих подряд символов, среди которых ровно две буквы Q."),
    dict(ty=2, seed=12, alpha="KLMN", n=100, w=[1, 3, 3, 3], kind="atleast", ch="K", k=3,
         ask="Определите минимальную длину фрагмента из идущих подряд символов, который содержит не менее трёх букв K."),
    dict(ty=2, seed=13, alpha="ABCDF", n=100, w=[3, 3, 3, 1, 3], kind="allABCD",
         ask="Определите минимальную длину фрагмента из идущих подряд символов, который содержит каждую из букв A, B, C и D хотя бы один раз."),
    dict(ty=2, seed=14, alpha="ABCDE", n=100, w=[1, 1, 4, 4, 4], kind="a_to_b",
         ask="Определите минимальную длину фрагмента из идущих подряд символов, который начинается с буквы A и заканчивается буквой B."),
]


def ok(t, s):
    k = t["kind"]
    if k == "noadj":
        return all(a != b for a, b in zip(s, s[1:]))
    if k == "alt":
        return set(s) <= {"A", "B"} and all(a != b for a, b in zip(s, s[1:]))
    if k == "atmost":
        return s.count(t["ch"]) <= t["k"]
    if k == "exactly":
        return s.count(t["ch"]) == t["k"]
    if k == "nondec":
        return all(a <= b for a, b in zip(s, s[1:]))
    if k == "allABCD":
        return all(c in s for c in "ABCD")
    if k == "no_zx":
        return "ZX" not in s
    if k == "even":
        return all(int(c) % 2 == 0 for c in s)
    if k == "atleast":
        return s.count(t["ch"]) >= t["k"]
    if k == "a_to_b":
        return len(s) >= 2 and s[0] == "A" and s[-1] == "B"
    return len(s) >= 2 and s[0] == s[-1] == "P" and "P" not in s[1:-1]


CODE = {
    "noadj": """best = cur = 1
for i in range(1, len(s)):
    cur = cur + 1 if s[i] != s[i - 1] else 1
    best = max(best, cur)
print(best)""",
    "alt": """best = cur = 0
for i in range(len(s)):
    if s[i] not in 'AB':
        cur = 0
    elif cur > 0 and s[i] != s[i - 1]:
        cur += 1
    else:
        cur = 1
    best = max(best, cur)
print(best)""",
    "atmost": """best = left = cnt = 0
for right in range(len(s)):            # «гусеница»: окно [left, right]
    cnt += s[right] == '{ch}'
    while cnt > {k}:
        cnt -= s[left] == '{ch}'
        left += 1
    best = max(best, right - left + 1)
print(best)""",
    "exactly": """pos = [-1] + [i for i, c in enumerate(s) if c == '{ch}'] + [len(s)]
best = 0
for j in range(1, len(pos) - {k}):
    # окно между ({k}+1)-й соседней буквой слева и справа содержит ровно {k} букв
    best = max(best, pos[j + {k}] - pos[j - 1] - 1)
print(best)""",
    "nondec": """best = cur = 1
for i in range(1, len(s)):
    cur = cur + 1 if s[i] >= s[i - 1] else 1
    best = max(best, cur)
print(best)""",
    "allABCD": """last = {}
best = len(s) + 1
for i, c in enumerate(s):
    if c in 'ABCD':
        last[c] = i
    if len(last) == 4:
        best = min(best, i - min(last.values()) + 1)
print(best)""",
    "no_zx": """best = cur = 1
for i in range(1, len(s)):
    cur = 1 if s[i - 1] + s[i] == 'ZX' else cur + 1   # ZX разрываем между Z и X
    best = max(best, cur)
print(best)""",
    "even": """best = cur = 0
for c in s:
    cur = cur + 1 if int(c) % 2 == 0 else 0
    best = max(best, cur)
print(best)""",
    "atleast": """pos = [i for i, c in enumerate(s) if c == '{ch}']
print(min(pos[j + {k} - 1] - pos[j] + 1 for j in range(len(pos) - {k} + 1)))""",
    "a_to_b": """last_a = -1
best = len(s) + 1
for i, c in enumerate(s):
    if c == 'A':
        last_a = i
    elif c == 'B' and last_a >= 0:
        best = min(best, i - last_a + 1)
print(best)""",
    "ends_same": """pos = [i for i, c in enumerate(s) if c == 'P']
print(max(b - a + 1 for a, b in zip(pos, pos[1:])))""",
}

EXPL = {
    "noadj": "Идём по строке, храним длину текущей подходящей цепочки: если символ отличается от предыдущего — увеличиваем длину, иначе начинаем заново с 1.",
    "alt": "Текущая цепочка продолжается, если символ — A или B и он отличается от предыдущего; если символ не A/B — длина сбрасывается в 0, если повтор A/B — в 1.",
    "atmost": "Метод двух указателей («гусеница»): расширяем окно вправо, а если букв D стало больше двух — сдвигаем левую границу. Максимальная длина окна — ответ.",
    "exactly": "Запоминаем позиции всех букв K (добавив фиктивные позиции −1 и len(s)). Самое длинное окно с ровно тремя K начинается сразу после "
               "некоторой K и заканчивается прямо перед K, стоящей через три буквы K от неё.",
    "nondec": "Как и в поиске самой длинной цепочки: продолжаем текущий фрагмент, пока цифра не меньше предыдущей (сравнение символов-цифр работает как сравнение чисел).",
    "allABCD": "Для каждой позиции i храним последние позиции букв A, B, C, D. Если все четыре уже встречались, кратчайший фрагмент, заканчивающийся в i, "
               "начинается в минимальной из этих позиций.",
    "no_zx": "Сочетание ZX можно «разрезать» между Z и X: фрагмент без ZX — это отрезок строки, не содержащий такого разреза. "
             "Идём по строке и сбрасываем длину текущего фрагмента в 1, когда пара (предыдущий, текущий) равна ZX.",
    "even": "Идём по строке: чётная цифра продлевает текущий фрагмент, нечётная обнуляет его длину; запоминаем максимум.",
    "atleast": "Кратчайший фрагмент с не менее чем тремя буквами K начинается и заканчивается буквой K и содержит ровно три K. "
               "Записываем позиции всех K и для каждой тройки соседних позиций считаем длину pos[j + 2] − pos[j] + 1.",
    "a_to_b": "Кратчайший фрагмент A…B заканчивается в какой-то букве B и начинается в ближайшей к ней слева букве A. "
              "Идём по строке, помним позицию последней A и для каждой B обновляем минимум.",
    "ends_same": "Фрагмент P…P без P внутри — это участок между двумя соседними буквами P. Находим все позиции P и берём наибольшую разность соседних позиций + 1.",
}


def render(t):
    s = make(t["seed"], t["alpha"], t["n"], t["w"])
    text = (f"Текстовый файл в экзамене содержит строку из сотен тысяч символов; здесь — мини-версия без файла. Дана строка из {len(s)} символов"
            f" ({', '.join(sorted(set(t['alpha'])))}):\n\n{s}\n\n{t['ask']}")
    code = f"s = '{s}'   # на экзамене: s = open('24.txt').readline().strip()\n" + CODE[t["kind"]].replace("{ch}", t.get("ch", "")).replace("{k}", str(t.get("k", ""))) + "\n"
    expl = ("1. " + (t.get("expl") or EXPL[t["kind"]]) + "\n2. Решение работает за один проход по строке, поэтому годится и для файла из миллиона символов "
            "(перебор всех подстрок там слишком медленный).\n3. Для мини-версии ответ легко проверить и перебором всех подстрок.")
    return text, expl, code


def solve(t):
    s = make(t["seed"], t["alpha"], t["n"], t["w"])
    lens = [j - i for i in range(len(s)) for j in range(i + 1, len(s) + 1) if ok(t, s[i:j])]
    return max(lens) if t["ty"] == 1 else min(lens)


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу демоверсии КЕГЭ ФИПИ 2026, №24 (самая длинная подцепочка)",
       2: "по образцу заданий КЕГЭ, №24 (самая короткая подцепочка)"}
_GEN = {2: "двух", 3: "трёх", 4: "четырёх", 5: "пяти"}
_EX = {2: "две", 3: "три", 4: "четыре", 5: "пять"}
_LAT = "ABCDEFGHKLMNPQRSTUVWXYZ"


def _w(r, alpha, rare=None):
    w = [r.randint(2, 4) for _ in alpha]
    if rare is not None:
        w[alpha.index(rare)] = 1
    return w


def _mk(r):
    kind = r.choice(["noadj", "alt", "atmost", "exactly", "nondec", "allABCD", "no_zx", "even", "atleast", "a_to_b", "ends_same",
                     "atmost", "exactly", "atleast"])
    n = r.randint(80, 120)
    seed = r.randint(1000, 10 ** 6)
    if kind == "noadj":
        alpha = "".join(sorted(r.sample(_LAT, 3)))
        return dict(ty=1, seed=seed, alpha=alpha, n=n, w=_w(r, alpha), kind=kind,
                    ask="Определите максимальное количество идущих подряд символов, среди которых никакие два соседних символа не совпадают.")
    if kind == "alt":
        alpha = "AB" + "".join(sorted(r.sample("CDEF", r.choice([1, 2]))))
        return dict(ty=1, seed=seed, alpha=alpha, n=n, w=[4, 4] + [1] * (len(alpha) - 2), kind=kind,
                    ask="Определите максимальную длину цепочки идущих подряд символов, состоящей только из чередующихся букв A и B (то есть "
                        "фрагмента вида ABAB… или BABA…; цепочка из одной буквы A или B тоже подходит).")
    if kind in ("atmost", "exactly", "atleast"):
        alpha = "".join(sorted(r.sample(_LAT, r.choice([3, 4]))))
        ch = r.choice(alpha)
        k = r.randint(2, 5)
        w = _w(r, alpha, ch)
        if kind == "atmost":
            ask = f"Определите максимальное количество идущих подряд символов, среди которых буква {ch} встречается не более {_GEN[k]} раз."
            expl = (f"Метод двух указателей («гусеница»): расширяем окно вправо, а если букв {ch} в окне стало больше {k}, сдвигаем левую границу. "
                    "Максимум длины окна — ответ.")
            return dict(ty=1, seed=seed, alpha=alpha, n=n, w=w, kind=kind, ch=ch, k=k, ask=ask, expl=expl)
        if kind == "exactly":
            ask = f"Определите максимальное количество идущих подряд символов, среди которых ровно {_EX[k]} {'буквы' if k < 5 else 'букв'} {ch}."
            expl = (f"Запоминаем позиции всех букв {ch} (добавив фиктивные позиции −1 и len(s)). Самое длинное окно с ровно {k} буквами {ch} "
                    f"начинается сразу после некоторой буквы {ch} и заканчивается прямо перед буквой {ch}, стоящей через {k} букв {ch} от неё.")
            return dict(ty=1, seed=seed, alpha=alpha, n=n, w=w, kind=kind, ch=ch, k=k, ask=ask, expl=expl)
        ask = f"Определите минимальную длину фрагмента из идущих подряд символов, который содержит не менее {_GEN[k]} букв {ch}."
        expl = (f"Кратчайший фрагмент с не менее чем {k} буквами {ch} начинается и заканчивается буквой {ch} и содержит ровно {k} таких букв. "
                f"Записываем позиции всех {ch} и для каждых {k} соседних позиций считаем длину pos[j + {k - 1}] − pos[j] + 1.")
        return dict(ty=2, seed=seed, alpha=alpha, n=n, w=w, kind=kind, ch=ch, k=k, ask=ask, expl=expl)
    if kind in ("nondec", "even"):
        w = None if kind == "nondec" else [r.choice([2, 3]) if d % 2 == 0 else 1 for d in range(10)]
        ask = ("Строка состоит из цифр. Определите максимальную длину фрагмента из идущих подряд цифр, в котором каждая следующая цифра "
               "не меньше предыдущей." if kind == "nondec" else
               "Строка состоит из цифр. Определите максимальную длину фрагмента из идущих подряд цифр, каждая из которых чётна.")
        return dict(ty=1, seed=seed, alpha="0123456789", n=n, w=w, kind=kind, ask=ask)
    if kind == "allABCD":
        extra = r.choice("EFGHK")
        alpha = "ABCD" + extra
        w = [3, 3, 3, 3, 3]
        w[r.randrange(4)] = 1
        return dict(ty=2, seed=seed, alpha=alpha, n=n, w=w, kind=kind,
                    ask="Определите минимальную длину фрагмента из идущих подряд символов, который содержит каждую из букв A, B, C и D хотя бы один раз.")
    if kind == "no_zx":
        return dict(ty=1, seed=seed, alpha="XYZ", n=n, w=[3, r.randint(1, 3), 3], kind=kind,
                    ask="Определите максимальное количество идущих подряд символов, среди которых нет сочетания ZX (буква Z, сразу за которой идёт X).")
    if kind == "a_to_b":
        alpha = "AB" + "".join(sorted(r.sample("CDEFG", 3)))
        return dict(ty=2, seed=seed, alpha=alpha, n=n, w=[1, 1, 4, 4, 4], kind=kind,
                    ask="Определите минимальную длину фрагмента из идущих подряд символов, который начинается с буквы A и заканчивается буквой B.")
    return dict(ty=1, seed=seed, alpha="PQR", n=n, w=[r.randint(1, 2), 2, 2], kind="ends_same",
                ask="Определите максимальную длину фрагмента из идущих подряд символов, который начинается и заканчивается буквой P и не содержит "
                    "внутри себя других букв P, кроме первой и последней (фрагмент вида P…P без P в середине; длина не меньше 2).")


gen.extend(sys.modules[__name__], [_mk], 84, accept=lambda t, a: int(a) > 1)

if __name__ == "__main__":
    main(sys.modules[__name__])
