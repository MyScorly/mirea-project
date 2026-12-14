"""ОГЭ №10 — системы счисления."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 10
PREF = "oge"
TY = {1: "Наибольшее из трёх чисел", 2: "Наименьшее из трёх чисел", 3: "Количество единиц в двоичной записи",
      4: "Значение выражения с числами в разных системах"}
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
TASKS = [
    dict(ty=1, nums=[("2F", 16), ("56", 8), ("101100", 2)]),
    dict(ty=1, nums=[("3A", 16), ("71", 8), ("110111", 2)]),
    dict(ty=2, nums=[("1C", 16), ("33", 8), ("11110", 2)]),
    dict(ty=2, nums=[("41", 16), ("102", 8), ("1000011", 2)]),
    dict(ty=1, nums=[("5D", 16), ("134", 8), ("1011111", 2)]),
    dict(ty=2, nums=[("27", 16), ("50", 8), ("100101", 2)]),
    dict(ty=3, x=183),
    dict(ty=3, x=200),
    dict(ty=3, x=1019),
    dict(ty=1, nums=[("A4", 16), ("245", 8), ("10100011", 2)]),
]


def to_dec(s, b):
    d = "0123456789ABCDEF"
    v = 0
    for ch in s:
        k = d.index(ch)
        assert k < b
        v = v * b + k
    return v


def render(t):
    if t["ty"] in (1, 2):
        w = "максимальное" if t["ty"] == 1 else "минимальное"
        nums = ", ".join(f"{s}{str(b).translate(SUB)}" for s, b in t["nums"])
        text = (f"Среди приведённых ниже трёх чисел, записанных в различных системах счисления, найдите {w} и запишите его "
                f"в ответе в десятичной системе счисления. В ответе запишите только число, основание системы счисления указывать не нужно.\n\n**{nums}**")
        parts = []
        for s, b in t["nums"]:
            terms = " + ".join(f"{'0123456789ABCDEF'.index(c)}·{b}^{len(s) - 1 - i}" for i, c in enumerate(s) if c != "0")
            parts.append(f"- {s}{str(b).translate(SUB)} = {terms} = {to_dec(s, b)}")
        expl = "Переводим каждое число в десятичную систему (разряд × основание в степени номера разряда):\n\n" + "\n".join(parts)
        f = "max" if t["ty"] == 1 else "min"
        code = f"""nums = [int('{t['nums'][0][0]}', {t['nums'][0][1]}), int('{t['nums'][1][0]}', {t['nums'][1][1]}), int('{t['nums'][2][0]}', {t['nums'][2][1]})]
print({f}(nums))
"""
    elif t["ty"] == 4:   # v138: выражение с числами в разных системах счисления (как в демоверсии 2026)
        expr = " ".join((f"{op} " if k else "") + f"{v}{str(b).translate(SUB)}" for k, (v, b, op) in enumerate(t["terms"])).replace("-", "−")
        text = (f"Вычислите значение арифметического выражения\n\n**{expr}**\n\nОтвет запишите в десятичной системе счисления. "
                "Основание системы счисления указывать не нужно.")
        parts = [f"- {v}{str(b).translate(SUB)} = {to_dec(v, b)}" for v, b, _ in t["terms"]]
        expl = ("1. Переводим каждое число в десятичную систему:\n\n" + "\n".join(parts)
                + "\n\n2. Выполняем действия по порядку (сложение и вычитание — слева направо).")
        py = " ".join((f"{op} " if k else "") + f"int('{v}', {b})" for k, (v, b, op) in enumerate(t["terms"]))
        code = f"""print({py})
"""
    else:
        text = f"Переведите число {t['x']} из десятичной системы счисления в двоичную. Сколько единиц содержит полученное число? В ответе укажите одно число — количество единиц."
        x, rows = t["x"], []
        while x:
            rows.append(f"{x} : 2 = {x // 2}, остаток {x % 2}")
            x //= 2
        expl = ("Делим на 2 с остатком, остатки читаем снизу вверх:\n\n" + "\n".join("- " + r for r in rows)
                + f"\n\nПолучаем {bin(t['x'])[2:]}₂.")
        code = f"""print(bin({t['x']}).count('1'))
"""
    return text, expl, code


def solve(t):
    if t["ty"] == 4:
        v = 0
        for k, (x, b, op) in enumerate(t["terms"]):
            d = to_dec(x, b)
            v = d if k == 0 else (v + d if op == "+" else v - d)
        return v
    if t["ty"] == 3:
        x, c = t["x"], 0
        while x:
            c += x % 2
            x //= 2
        return c
    vals = [to_dec(s, b) for s, b in t["nums"]]
    assert len(set(vals)) == 3
    return max(vals) if t["ty"] == 1 else min(vals)


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу заданий ОГЭ, №10 (наибольшее из трёх чисел)", 2: "по образцу заданий ОГЭ, №10 (наименьшее из трёх чисел)",
       3: "по образцу заданий ОГЭ, №10 (перевод в двоичную систему)",
       4: "по образцу демоверсии ОГЭ ФИПИ 2026, №10 (выражение с числами в разных системах счисления)"}
_D = "0123456789ABCDEF"


def _rep(v, b):
    s = ""
    while v:
        s = _D[v % b] + s
        v //= b
    return s or "0"


def _ty12(r):
    ty = r.choice([1, 2])
    base = r.randint(20, 250)
    vals = r.sample(range(base, base + 12), 3)
    bases = [16, 8, 2]
    r.shuffle(bases)
    nums = [(_rep(v, b), b) for v, b in zip(vals, bases)]
    return dict(ty=ty, nums=nums)


def _ty3(r):
    return dict(ty=3, x=r.randint(70, 2050))


def _ty4(r):
    k = r.choice([2, 2, 3])
    terms = []
    for i in range(k):
        b = r.choice([2, 2, 8, 8, 16])
        v = r.randint(5, 120 if b != 2 else 60)
        terms.append((_rep(v, b), b, "+" if i == 0 else r.choice(["+", "-"])))
    if len({b for _, b, _ in terms}) < 2:
        return None
    t = dict(ty=4, terms=terms)
    return t


gen.extend(sys.modules[__name__], [_ty12, _ty4, _ty12, _ty3, _ty4], 250, accept=lambda t, a: int(a) > 0)

if __name__ == "__main__":
    main(sys.modules[__name__])
