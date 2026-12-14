"""ОГЭ №16 — программа на языке программирования (проверяем результат на заданных входных данных)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 16
PREF = "oge"
TY = {1: "Количество чисел с условием", 2: "Сумма чисел с условием", 3: "Наибольшее / наименьшее с условием", 4: "Последовательность до нуля"}
# cond — условие на Python (для показа), chk — то же условие словами для независимой проверки: (делитель, остаток, последняя цифра)
TASKS = [
    dict(ty=1, desc="количество чисел, кратных 4 и оканчивающихся на 6", cond="x % 4 == 0 and x % 10 == 6", m=4, last=6,
         a=[16, 26, 36, 46, 56, 106, 216, 9, 76, 4]),
    dict(ty=1, desc="количество чисел, кратных 7, но не кратных 5", cond="x % 7 == 0 and x % 5 != 0", m=7, notm=5,
         a=[14, 35, 70, 49, 21, 13, 140, 77, 84, 105, 28]),
    dict(ty=2, desc="сумму чисел, кратных 3 и оканчивающихся на 4", cond="x % 3 == 0 and x % 10 == 4", m=3, last=4,
         a=[24, 14, 54, 34, 84, 3, 114, 44, 144]),
    dict(ty=2, desc="сумму всех двузначных чётных чисел", cond="10 <= x <= 99 and x % 2 == 0", two=True, m=2,
         a=[8, 12, 101, 46, 33, 98, 100, 64, 7, 10]),
    dict(ty=3, desc="наибольшее число, кратное 5", cond="x % 5 == 0", m=5, f="max",
         a=[17, 25, 140, 85, 999, 300, 41, 295]),
    dict(ty=3, desc="наименьшее нечётное число", cond="x % 2 == 1", m=2, odd=True, f="min",
         a=[48, 33, 102, 77, 15, 64, 19, 200, 31]),
    dict(ty=3, desc="наибольшее число, оканчивающееся на 3", cond="x % 10 == 3", last=3, f="max",
         a=[13, 123, 30, 303, 233, 1003, 43, 330, 113]),
    dict(ty=4, desc="количество чисел, кратных 6", cond="x % 6 == 0", m=6, a=[12, 7, 36, 18, 5, 60, 0]),
    dict(ty=4, desc="сумму чисел, оканчивающихся на 7", cond="x % 10 == 7", last=7, agg="sum", a=[17, 27, 70, 107, 8, 77, 0]),
]


def render(t):
    a = t["a"]
    if t["ty"] == 4:
        inp = ("Программа получает на вход натуральные числа, количество введённых чисел неизвестно, последовательность "
               "чисел заканчивается числом 0 (0 — признак окончания ввода, не входит в последовательность).")
        data_txt = ", ".join(map(str, a))
    else:
        inp = ("Программа получает на вход количество чисел в последовательности, а затем сами числа. "
               "В последовательности всегда имеется хотя бы одно подходящее число.")
        data_txt = f"{len(a)} (количество), затем " + ", ".join(map(str, a))
    text = (f"Напишите программу, которая в последовательности натуральных чисел определяет {t['desc']}. {inp} "
            "Программа должна вывести одно число.\n\n"
            f"**Проверка.** Что выведет правильная программа для входных данных: {data_txt}?")
    agg = "sum" if t["ty"] == 2 or t.get("agg") == "sum" else ("cnt" if t["ty"] in (1, 4) else t["f"])
    if t["ty"] == 4:
        head = "x = int(input())\nwhile x != 0:\n"
        tail = "    x = int(input())\n"
        ind = "    "
    else:
        head = "n = int(input())\nfor i in range(n):\n    x = int(input())\n"
        tail = ""
        ind = "    "
    if agg == "cnt":
        init, upd, out = "cnt = 0", "cnt += 1", "cnt"
    elif agg == "sum":
        init, upd, out = "s = 0", "s += x", "s"
    elif agg == "max":
        init, upd, out = "best = 0", "best = max(best, x)", "best"
    else:
        init, upd, out = "best = 10**9", "best = min(best, x)", "best"
    exam = f"{init}\n{head}{ind}if {t['cond']}:\n{ind}    {upd}\n{tail}print({out})"
    expl = ("Решение на экзамене (Python):\n\n```py\n" + exam + "\n```\n\n"
            + ("Для наибольшего начальное значение 0 подходит, так как числа натуральные. " if agg == "max" else "")
            + ("Для наименьшего начинаем с заведомо большого числа. " if agg == "min" else "")
            + "Проверим программу на данных из условия — вместо ввода подставим список:")
    if t["ty"] == 4:
        loop = f"a = {a!r}\n{init}\nfor x in a:\n    if x == 0:\n        break\n    if {t['cond']}:\n        {upd}\nprint({out})\n"
    else:
        loop = f"a = {a!r}\n{init}\nfor x in a:\n    if {t['cond']}:\n        {upd}\nprint({out})\n"
    return text, expl, loop


def good(t, x):
    ok = True
    if "m" in t:
        if t.get("odd"):
            ok = ok and x % t["m"] != 0
        else:
            ok = ok and x % t["m"] == 0
    if "notm" in t:
        ok = ok and x % t["notm"] != 0
    if "last" in t:
        ok = ok and str(x)[-1] == str(t["last"])
    if t.get("two"):
        ok = ok and len(str(x)) == 2
    if "base" in t:   # v138: запись в системе с основанием base оканчивается цифрой r (как в демоверсии 2026)
        digits = []
        y = x
        while y:
            digits.append(y % t["base"][0])
            y //= t["base"][0]
        ok = ok and digits[:1] == [t["base"][1]]
    return ok


def solve(t):
    a = t["a"]
    if t["ty"] == 4:
        assert a[-1] == 0 and 0 not in a[:-1]
        a = a[:-1]
    sel = [x for x in a if good(t, x)]
    assert sel
    if t["ty"] == 1 or (t["ty"] == 4 and t.get("agg") != "sum"):
        return len(sel)
    if t["ty"] == 2 or t.get("agg") == "sum":
        return sum(sel)
    return max(sel) if t["f"] == "max" else min(sel)


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу заданий ОГЭ, №16 (количество чисел с условием)",
       2: "по образцу демоверсии ОГЭ ФИПИ 2026, №16 (сумма чисел с условием)",
       3: "по образцу заданий ОГЭ, №16 (наибольшее / наименьшее с условием)",
       4: "по образцу заданий ОГЭ, №16 (последовательность, оканчивающаяся нулём)"}
_BN = {3: "троичной", 4: "четверичной", 5: "пятеричной", 6: "шестеричной", 7: "семеричной", 8: "восьмеричной", 9: "девятеричной"}


def _cond(r):
    k = r.choice(["m", "mnot", "mlast", "last", "two", "base", "base", "odd"])
    m = r.randint(3, 9)
    if k == "m":
        return f"кратных {m}", f"x % {m} == 0", dict(m=m)
    if k == "mnot":
        n = r.choice([x for x in range(2, 10) if x != m and x % m and m % x])
        return f"кратных {m}, но не кратных {n}", f"x % {m} == 0 and x % {n} != 0", dict(m=m, notm=n)
    if k == "mlast":
        d = r.randint(0, 9)
        return f"кратных {m} и оканчивающихся на {d}", f"x % {m} == 0 and x % 10 == {d}", dict(m=m, last=d)
    if k == "last":
        d = r.randint(1, 9)
        return f"оканчивающихся на {d}", f"x % 10 == {d}", dict(last=d)
    if k == "two":
        m = r.randint(2, 7)
        return f"двузначных, кратных {m}", f"10 <= x <= 99 and x % {m} == 0", dict(two=True, m=m)
    if k == "base":
        b = r.randint(3, 9)
        d = r.randint(1, b - 1)
        return (f"чисел, запись которых в {_BN[b]} системе счисления оканчивается на {d}", f"x % {b} == {d}", dict(base=[b, d]))
    return "нечётных", "x % 2 == 1", dict(m=2, odd=True)


def _mk(r):
    ty = r.choice([1, 2, 2, 3, 4])
    ph, cond, extra = _cond(r)
    a = [r.randint(1, 300) if r.random() < 0.7 else r.randint(10, 99) for _ in range(r.randint(7, 12))]
    obj = ph if ph.startswith("чисел") else f"чисел, {ph}"
    if ph == "нечётных":
        obj = "нечётных чисел"
    elif ph.startswith("двузначных, "):
        obj = "двузначных чисел, " + ph[len("двузначных, "):]
    if ty == 1:
        desc = f"количество {obj}"
    elif ty == 2:
        desc = f"сумму {obj}"
    elif ty == 3:
        f = r.choice(["max", "min"])
        what = ph.replace("кратных", "кратное").replace("оканчивающихся", "оканчивающееся").replace("двузначных", "двузначное").replace("нечётных", "нечётное")
        what = what.replace("чисел, запись которых", "число, запись которого")
        desc = f"{'наибольшее' if f == 'max' else 'наименьшее'} {what if what.startswith('число') else 'число, ' + what}"
        if ph == "нечётных":
            desc = f"{'наибольшее' if f == 'max' else 'наименьшее'} нечётное число"
        return dict(ty=3, desc=desc, cond=cond, f=f, a=a, **extra)
    else:
        agg = r.choice(["cnt", "sum"])
        desc = f"{'количество' if agg == 'cnt' else 'сумму'} {obj}"
        t = dict(ty=4, desc=desc, cond=cond, a=a + [0], **extra)
        if agg == "sum":
            t["agg"] = "sum"
        return t
    return dict(ty=ty, desc=desc, cond=cond, a=a, **extra)


def _accept(t, a):
    xs = t["a"][:-1] if t["ty"] == 4 else t["a"]
    if 0 in xs:
        return False
    n = sum(1 for x in xs if good(t, x))
    return 2 <= n <= len(xs) - 2


gen.extend(sys.modules[__name__], [_mk], 250, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
