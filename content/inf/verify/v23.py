"""№23 — количество программ исполнителя."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 23
TY = {1: "Количество программ: обязательные числа траектории", 2: "Количество программ: запрещённые числа траектории",
      3: "Количество программ: уменьшающий исполнитель"}

OPS = {"+1": ("Прибавить 1", lambda x: x + 1), "+2": ("Прибавить 2", lambda x: x + 2), "+3": ("Прибавить 3", lambda x: x + 3),
       "+4": ("Прибавить 4", lambda x: x + 4), "*2": ("Умножить на 2", lambda x: x * 2), "*3": ("Умножить на 3", lambda x: x * 3),
       "-1": ("Вычесть 1", lambda x: x - 1), "-3": ("Вычесть 3", lambda x: x - 3),
       "/2": ("Разделить на 2 (выполняется только для чётных чисел)", lambda x: x // 2 if x % 2 == 0 else None),
       "sq": ("Возвести в квадрат", lambda x: x * x)}
PY = {"+1": "x + 1", "+2": "x + 2", "+3": "x + 3", "+4": "x + 4", "*2": "x * 2", "*3": "x * 3", "-1": "x - 1", "-3": "x - 3", "sq": "x * x"}

TASKS = [
    dict(ty=2, a=3, b=20, ops=["+1", "+2", "*2"], must=[10], avoid=[15]),
    dict(ty=1, a=2, b=30, ops=["+1", "*2", "*3"], must=[8], avoid=[]),
    dict(ty=2, a=1, b=25, ops=["+2", "+3"], must=[], avoid=[12, 18]),
    dict(ty=3, a=40, b=5, ops=["-1", "-3", "/2"], must=[20], avoid=[]),
    dict(ty=2, a=1, b=31, ops=["+1", "+3", "*2"], must=[20], avoid=[10]),
    dict(ty=1, a=1, b=40, ops=["+1", "*2"], must=[12, 15], avoid=[], mode="or"),
    dict(ty=1, a=2, b=40, ops=["+1", "+2", "sq"], must=[9], avoid=[]),
    dict(ty=2, a=5, b=37, ops=["+1", "*2", "+4"], must=[19], avoid=[13, 26]),
    dict(ty=3, a=60, b=10, ops=["-1", "-3", "/2"], must=[30], avoid=[25]),
    dict(ty=1, a=3, b=27, ops=["+1", "+3", "*2"], must=[9, 18], avoid=[], mode="and"),
    dict(ty=2, a=2, b=24, ops=["+1", "+2", "*3"], must=[], avoid=[11]),
    dict(ty=3, a=50, b=3, ops=["-1", "-3", "/2"], must=[12], avoid=[]),
    dict(ty=2, a=4, b=33, ops=["+2", "+3", "*2"], must=[], avoid=[16, 21]),
    dict(ty=1, a=1, b=36, ops=["+1", "+2", "*3"], must=[9, 12], avoid=[], mode="or"),
]


def render(t):
    a, b, ops = t["a"], t["b"], t["ops"]
    letters = "АБВГ"
    cmds = "\n".join(f"{i + 1}. {OPS[o][0]}" for i, o in enumerate(ops))
    dec = t["ty"] == 3
    name = "Исполнитель"
    text = (f"{name} преобразует число на экране. У исполнителя есть {len(ops)} команды, которым присвоены номера:\n{cmds}\n\n"
            f"Программа для исполнителя — это последовательность команд. Траектория вычислений программы — это последовательность "
            f"результатов выполнения всех команд программы. Например, для программы 12… при исходном числе {a} траектория начинается с "
            f"{OPS[ops[0]][1](a)}, {OPS[ops[1]][1](OPS[ops[0]][1](a))}.\n\n")
    conds = []
    if t["must"]:
        if t.get("mode") == "or":
            conds.append(f"траектория вычислений содержит хотя бы одно из чисел {t['must'][0]} и {t['must'][1]}")
        elif t.get("mode") == "and":
            conds.append(f"траектория вычислений содержит число {t['must'][0]} и число {t['must'][1]}")
        else:
            conds.append(f"траектория вычислений содержит число {t['must'][0]}")
    if t["avoid"]:
        conds.append(("и не содержит " if conds else "траектория вычислений не содержит ") +
                     (f"числа {t['avoid'][0]}" if len(t["avoid"]) == 1 else f"ни числа {t['avoid'][0]}, ни числа {t['avoid'][1]}"))
    text += (f"Сколько существует программ, для которых при исходном числе {a} результатом является число {b}"
             + (", и при этом " + " ".join(conds) if conds else "") + "?")
    # код
    calls = []
    for o in ops:
        if o == "/2":
            calls.append("(f(x // 2, y) if x % 2 == 0 else 0)")
        else:
            calls.append(f"f({PY[o]}, y)")
    stop = "x < y" if dec else "x > y"
    avoid = f"x in {t['avoid']}" if t["avoid"] else ""
    body = f"    if {stop}{' or ' + avoid if avoid else ''}:\n        return 0\n" if True else ""
    code = f"from functools import lru_cache\n\n@lru_cache(None)\ndef f(x, y):\n    if x == y:\n        return 1\n{body}    return {' + '.join(calls)}\n\n"
    m = t["must"]
    if not m:
        code += f"print(f({a}, {b}))\n"
    elif t.get("mode") == "or":
        p, q = m
        code += f"print(f({a}, {p}) * f({p}, {b}) + f({a}, {q}) * f({q}, {b}) - f({a}, {p}) * f({p}, {q}) * f({q}, {b}))\n"
    elif t.get("mode") == "and":
        p, q = m
        code += f"print(f({a}, {p}) * f({p}, {q}) * f({q}, {b}))\n"
    else:
        code += f"print(f({a}, {m[0]}) * f({m[0]}, {b}))\n"
    expl = ("1. Пусть f(x, y) — количество программ, переводящих x в y. Если x = y — одна (пустая) программа; если x «перескочил» y "
            "или попал в запрещённое число — 0; иначе f(x, y) — сумма f по результатам всех команд.\n")
    if t["must"] and t.get("mode") == "or":
        expl += (f"2. «Содержит хотя бы одно из чисел {m[0]}, {m[1]}» считаем по формуле включений-исключений: программы через {m[0]} плюс "
                 f"программы через {m[1]} минус программы, проходящие через оба числа (сначала {m[0]}, потом {m[1]}, так как числа только растут).\n")
    elif t["must"] and t.get("mode") == "and":
        expl += (f"2. Обязательные числа {m[0]} и {m[1]} (числа только растут, поэтому сначала {m[0]}, потом {m[1]}) разбивают путь на три "
                 f"независимых участка: ответ = f({a}, {m[0]}) · f({m[0]}, {m[1]}) · f({m[1]}, {b}).\n")
    elif t["must"]:
        expl += f"2. Обязательное число {m[0]} разбивает путь на два независимых участка: ответ = f({a}, {m[0]}) · f({m[0]}, {b}).\n"
    else:
        expl += "2. Обязательных чисел нет, ответ — f(" + f"{a}, {b})." + "\n"
    if t["avoid"]:
        expl += f"3. Запрещённые числа {', '.join(map(str, t['avoid']))} учитываем в самой функции: попав в такое число, ветка даёт 0.\n"
    expl += "Вместо рекурсии можно заполнить таблицу количества программ для каждого числа от начального до конечного (динамика)."
    return text, expl, code


def solve(t):
    """Независимо: динамика по числам с флагами посещения обязательных точек."""
    a, b, ops, dec = t["a"], t["b"], t["ops"], t["ty"] == 3
    must = t["must"]
    nm = len(must)
    order = range(a, b - 1, -1) if dec else range(a, b + 1)
    from collections import defaultdict
    cnt = defaultdict(int)
    cnt[(a, 0)] = 1
    for x in order:
        if x in t["avoid"]:
            continue
        for mask in range(1 << nm):
            c = cnt.get((x, mask), 0)
            if not c:
                continue
            for o in ops:
                y = OPS[o][1](x)
                if y is None or (y > b if not dec else y < b) or y == x:
                    continue
                if y in t["avoid"]:
                    continue
                m2 = mask | sum(1 << i for i, v in enumerate(must) if v == y)
                cnt[(y, m2)] += c
    if not must:
        return cnt[(b, 0)]
    if t.get("mode") == "or":
        return sum(v for (x, mask), v in cnt.items() if x == b and mask)
    return cnt[(b, (1 << nm) - 1)]


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу заданий КЕГЭ, №23 (обязательные числа траектории)",
       2: "по образцу заданий КЕГЭ, №23 (запрещённые числа траектории)",
       3: "по образцу демоверсии КЕГЭ ФИПИ 2026, №23 (уменьшающий исполнитель, обязательное и запрещённое числа)"}
_INC = [["+1", "*2"], ["+1", "+2"], ["+1", "*3"], ["+2", "*2"], ["+1", "+2", "*2"], ["+1", "+3", "*2"], ["+1", "*2", "*3"],
        ["+1", "+2", "*3"], ["+2", "+3", "*2"], ["+1", "+4", "*2"], ["+1", "+2", "sq"], ["+2", "+3"], ["+1", "+3"]]
_DEC = [["-1", "-3", "/2"], ["-1", "/2"], ["-1", "-3"]]


def _mk(r):
    ty = r.choice([1, 1, 2, 2, 3])
    if ty == 3:
        ops = r.choice(_DEC)
        a = r.randint(25, 70)
        b = r.randint(1, a // 4)
        lo, hi = b + 1, a - 1
    else:
        ops = r.choice(_INC)
        a = r.randint(1, 8)
        b = r.randint(a + 15, a + 40)
        lo, hi = a + 1, b - 1
    must, avoid, mode = [], [], None
    if ty == 1:
        k = r.choice([1, 1, 2])
        must = sorted(r.sample(range(lo, hi + 1), k))
        if k == 2:
            mode = r.choice(["and", "or"])
    elif ty == 2:
        avoid = sorted(r.sample(range(lo, hi + 1), r.choice([1, 2])))
        if r.random() < 0.5:
            m = r.randint(lo, hi)
            if m not in avoid:
                must = [m]
    else:
        m = r.randint(lo, hi)
        must = [m]
        if r.random() < 0.6:
            av = r.randint(lo, hi)
            if av != m:
                avoid = [av]
    if ty == 3:
        must = sorted(must, reverse=True)
    t = dict(ty=ty, a=a, b=b, ops=ops, must=must, avoid=avoid)
    if mode:
        t["mode"] = mode
    return t


def _accept(t, a):
    v = int(a)
    if v < 2 or v > 10 ** 9:
        return False
    if "sq" in t["ops"] and t["a"] <= 1:   # v148.2: 1² = 1 — рекурсия из разбора зациклится
        return False
    if t["must"]:   # условие действительно отсекает часть программ
        full = solve.raw(dict(t, must=[], mode=None)) if hasattr(solve, "raw") else solve(dict(t, must=[], mode=None))
        return v < full
    return True


gen.extend(sys.modules[__name__], [_mk], 300, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
