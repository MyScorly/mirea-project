"""№14 — позиционные системы счисления."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 14
TY = {1: "Количество цифр в записи значения выражения", 2: "Неизвестная цифра в записи чисел", 3: "Поиск основания системы счисления"}

DIG = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def digits(n, b):
    out = []
    while n:
        n, r = divmod(n, b)
        out.append(r)
    return out[::-1]


def val(s, b):
    return int(s, b)


TASKS = [
    dict(ty=1, expr="6 * 343**1200 + 5 * 49**700 - 4 * 7**150 - 300", disp="6·343^1200 + 5·49^700 − 4·7^150 − 300", base=7, d=6,
         ask="Значение арифметического выражения {e} записали в системе счисления с основанием 7. Сколько цифр 6 содержится в этой записи?"),
    dict(ty=1, expr="4**2030 + 2**1015 - 64", disp="4^2030 + 2^1015 − 64", base=8, d=0,
         ask="Значение выражения {e} записали в восьмеричной системе счисления. Сколько значащих нулей содержится в этой записи?"),
    dict(ty=1, expr="8**910 - 4**300 + 2**1200 - 16", disp="8^910 − 4^300 + 2^1200 − 16", base=2, d=1,
         ask="Значение выражения {e} записали в двоичной системе счисления. Сколько единиц содержится в этой записи?"),
    dict(ty=1, expr="25**60 - 5**40 + 125", disp="25^60 − 5^40 + 125", base=5, d=4,
         ask="Значение выражения {e} записали в системе счисления с основанием 5. Сколько цифр 4 содержится в этой записи?"),
    dict(ty=2, a="82x19", b="6x253", base=15, div=14, q="quot_min",
         ask="Операнды арифметического выражения записаны в системе счисления с основанием 15:\n\n82x19₁₅ + 6x253₁₅\n\n"
             "В записи чисел переменной x обозначена неизвестная цифра из алфавита пятнадцатеричной системы счисления. Определите наименьшее "
             "значение x, при котором значение данного арифметического выражения кратно 14. Для найденного значения x вычислите частное "
             "от деления значения арифметического выражения на 14 и укажите его в ответе в десятичной системе счисления."),
    dict(ty=2, a="9x6y", b="y8x", base=17, div=15, q="max_xy",
         ask="Операнды арифметического выражения записаны в системе счисления с основанием 17:\n\n9x6y₁₇ + y8x₁₇\n\n"
             "В записи чисел x и y — неизвестные цифры из алфавита семнадцатеричной системы счисления (могут совпадать). Найдите все пары (x, y), "
             "при которых значение выражения кратно 15, и среди них выберите пару с наибольшим значением выражения. В ответе запишите это "
             "значение, делённое на 15, в десятичной системе счисления."),
    dict(ty=3, eq=("254", "31", "315"), q="base_sum",
         ask="В некоторой системе счисления с основанием p (p ≤ 36) верно равенство 254ₚ + 31ₚ = 315ₚ. Найдите p. Ответ запишите в десятичной системе."),
    dict(ty=3, eq=("145", "4", "624"), q="base_mul",
         ask="Укажите основание системы счисления p (p ≤ 36), в которой верно равенство 145ₚ · 4ₚ = 624ₚ."),
    dict(ty=1, expr="9**420 + 3**600 - 3**100 - 4", disp="9^420 + 3^600 − 3^100 − 4", base=3, d=2,
         ask="Значение арифметического выражения {e} записали в системе счисления с основанием 3. Сколько цифр 2 содержится в этой записи?"),
    dict(ty=1, expr="16**300 + 2**500 - 2**150 - 1", disp="16^300 + 2^500 − 2^150 − 1", base=16, d=15,
         ask="Значение выражения {e} записали в шестнадцатеричной системе счисления. Сколько цифр F (цифра со значением 15) содержится в этой записи?"),
    dict(ty=2, a="3x8A1", b="x7B2", base=12, div=11, q="quot_min",
         ask="Операнды арифметического выражения записаны в системе счисления с основанием 12:\n\n3x8A1₁₂ + x7B2₁₂\n\n"
             "В записи чисел переменной x обозначена неизвестная цифра из алфавита двенадцатеричной системы счисления (A = 10, B = 11). "
             "Определите наименьшее значение x, при котором значение данного арифметического выражения кратно 11. Для найденного значения x "
             "вычислите частное от деления значения арифметического выражения на 11 и укажите его в ответе в десятичной системе счисления."),
    dict(ty=2, a="4x7y", b="yx2", base=13, div=11, q="max_xy",
         ask="Операнды арифметического выражения записаны в системе счисления с основанием 13:\n\n4x7y₁₃ + yx2₁₃\n\n"
             "В записи чисел x и y — неизвестные цифры из алфавита тринадцатеричной системы счисления (могут совпадать). Найдите все пары (x, y), "
             "при которых значение выражения кратно 11, и среди них выберите пару с наибольшим значением выражения. В ответе запишите это "
             "значение, делённое на 11, в десятичной системе счисления."),
    dict(ty=3, eq=("153", "66", "241"), q="base_sum",
         ask="В некоторой системе счисления с основанием p (p ≤ 36) верно равенство 153ₚ + 66ₚ = 241ₚ. Найдите p. Ответ запишите в десятичной системе."),
    dict(ty=3, eq=("47", "6", "316"), q="base_mul",
         ask="Укажите основание системы счисления p (p ≤ 36), в которой верно равенство 47ₚ · 6ₚ = 316ₚ."),
]


def render(t):
    q = t.get("q", "count")
    if t["ty"] == 1:
        text = t["ask"].format(e=t["disp"])
        code = f"""x = {t['expr']}
cnt = 0
while x > 0:
    if x % {t['base']} == {t['d']}:
        cnt += 1
    x //= {t['base']}
print(cnt)
"""
        expl = ("1. Python работает с длинными числами, поэтому значение выражения можно вычислить точно.\n"
                f"2. Переводим число в систему с основанием {t['base']} последовательным делением: остаток — очередная цифра (справа налево).\n"
                f"3. Считаем цифры, равные {t['d']}.\n"
                "Ручная проверка: степени основания дают «1 и нули», а вычитание степени порождает длинную цепочку старших цифр (основание − 1).")
        return text, expl, code
    if q == "quot_min":
        code = f"""def num(s, x, base):
    r = 0
    for c in s:
        d = x if c == 'x' else int(c, base)
        r = r * base + d
    return r

for x in range({t['base']}):
    v = num('{t['a']}', x, {t['base']}) + num('{t['b']}', x, {t['base']})
    if v % {t['div']} == 0:
        print(v // {t['div']})
        break
"""
        expl = (f"1. Перебираем все цифры x от 0 до {t['base'] - 1} (по возрастанию).\n2. Для каждого x вычисляем значения чисел по схеме Горнера и их сумму.\n"
                f"3. Первое x, при котором сумма делится на {t['div']}, — наименьшее; выводим частное.")
        return t["ask"], expl, code
    if q == "max_xy":
        code = f"""def num(s, x, y, base):
    r = 0
    for c in s:
        d = x if c == 'x' else y if c == 'y' else int(c, base)
        r = r * base + d
    return r

best = 0
for x in range({t['base']}):
    for y in range(1, {t['base']}):      # y — старшая цифра второго числа, не 0
        v = num('{t['a']}', x, y, {t['base']}) + num('{t['b']}', x, y, {t['base']})
        if v % {t['div']} == 0:
            best = max(best, v)
print(best // {t['div']})
"""
        expl = (f"1. y стоит в старшем разряде второго числа, поэтому y ≠ 0; x может быть любой цифрой 0–{t['base'] - 1}.\n"
                f"2. Перебираем все пары (x, y), вычисляем значение суммы и оставляем кратные {t['div']}.\n3. Берём наибольшее значение и делим на {t['div']}.")
        return t["ask"], expl, code
    a, b, c = t["eq"]
    op = "+" if q == "base_sum" else "*"
    code = f"""for p in range(2, 37):
    try:
        if int('{a}', p) {op} int('{b}', p) == int('{c}', p):
            print(p)
    except ValueError:          # цифра не допустима в этой системе
        pass
"""
    mx = max(int(ch) for ch in a + b + c)
    expl = (f"1. Наибольшая цифра в записи — {mx}, значит, p ≥ {mx + 1}.\n2. Записываем числа в развёрнутой форме и решаем уравнение относительно p "
            "(или перебираем p от 2 до 36).\n3. Функция int(s, p) сама проверяет допустимость цифр.")
    return t["ask"], expl, code


def solve(t):
    q = t.get("q", "count")
    if t["ty"] == 1:
        x = eval(t["expr"])
        return sum(1 for d in digits(x, t["base"]) if d == t["d"])
    if q == "quot_min":
        for x in range(t["base"]):
            v = val(t["a"].replace("x", DIG[x]), t["base"]) + val(t["b"].replace("x", DIG[x]), t["base"])
            if v % t["div"] == 0:
                return v // t["div"]
    if q == "max_xy":
        vals = []
        for x in range(t["base"]):
            for y in range(1, t["base"]):
                v = (val(t["a"].replace("x", DIG[x]).replace("y", DIG[y]), t["base"])
                     + val(t["b"].replace("x", DIG[x]).replace("y", DIG[y]), t["base"]))
                if v % t["div"] == 0:
                    vals.append(v)
        return max(vals) // t["div"]
    a, b, c = t["eq"]
    res = []
    for p in range(2, 37):
        if max(int(ch) for ch in a + b + c) >= p:
            continue
        A, B, C = (sum(int(d) * p ** i for i, d in enumerate(reversed(s))) for s in (a, b, c))
        if (A + B if q == "base_sum" else A * B) == C:
            res.append(p)
    assert len(res) == 1, res
    return res[0]


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу демоверсии КЕГЭ ФИПИ 2026, №14 (цифры в записи значения выражения)",
       2: "по образцу демоверсии КЕГЭ ФИПИ 2026, №14 (неизвестная цифра в записи чисел)",
       3: "по образцу заданий КЕГЭ, №14 (поиск основания системы счисления)"}
_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
_BW = {2: "двоичной", 3: "троичной", 4: "четверичной", 5: "пятеричной", 6: "шестеричной", 7: "семеричной", 8: "восьмеричной",
       9: "девятеричной", 16: "шестнадцатеричной"}
_ORD = {11: "одиннадцатеричной", 12: "двенадцатеричной", 13: "тринадцатеричной", 14: "четырнадцатеричной", 15: "пятнадцатеричной",
        16: "шестнадцатеричной", 17: "семнадцатеричной", 18: "восемнадцатеричной", 19: "девятнадцатеричной", 20: "двадцатеричной"}


def _ty1(r):
    b = r.choice([2, 3, 4, 5, 6, 7, 8, 9, 16, 25, 27, 32])
    roots = [b ** k for k in (1, 2, 3) if b ** k <= 1000]
    nt = r.randint(3, 5)
    terms = []
    used = set()
    for i in range(nt):
        B = r.choice(roots)
        e = r.randint(5, 1500 // max(1, len(str(B)))) if i < 2 else r.randint(1, 300)
        if (B, e) in used:
            return None
        used.add((B, e))
        c = r.randint(1, b - 1) if r.random() < 0.5 and b > 2 else 1
        sign = "+" if i == 0 or r.random() < 0.45 else "-"
        terms.append((sign, c, B, e))
    import math as _m
    terms.sort(key=lambda x: -(x[3] * _m.log(x[2]) + _m.log(x[1])))
    terms[0] = ("+",) + terms[0][1:]
    tail = r.choice([0, r.randint(1, 500)])
    expr = ""
    disp = ""
    for k, (sg, c, B, e) in enumerate(terms):
        pe = f"{B}**{e}" if c == 1 else f"{c} * {B}**{e}"
        pd = f"{B}^{e}" if c == 1 else f"{c}·{B}^{e}"
        expr += (pe if k == 0 else f" {sg} {pe}")
        disp += (pd if k == 0 else f" {'+' if sg == '+' else '−'} {pd}")
    if tail:
        sg = r.choice("+-")
        expr += f" {sg} {tail}"
        disp += f" {'+' if sg == '+' else '−'} {tail}"
    if eval(expr) <= 0:
        return None
    d = r.randrange(b)
    if b > 10 and d < 10 and r.random() < 0.6:
        d = r.randint(10, b - 1)
    where = _BW.get(b) and r.random() < 0.5
    sysname = f"в {_BW[b]} системе счисления" if where else f"в системе счисления с основанием {b}"
    if d >= 10:
        dn = f"цифр {DIG[d]} (цифра со значением {d})"
    elif d == 0:
        dn = "значащих нулей"
    else:
        dn = f"цифр {d}"
    ask = f"Значение арифметического выражения {{e}} записали {sysname}. Сколько {dn} содержится в этой записи?"
    return dict(ty=1, expr=expr, disp=disp, base=b, d=d, ask=ask)


def _pat(r, base, n, letters):
    """Запись числа длины n с неизвестными цифрами letters (не в старшем разряде, если не сказано иное)."""
    s = [DIG[r.randrange(1, base)]] + [DIG[r.randrange(base)] for _ in range(n - 1)]
    for L in letters:
        pos = r.randrange(1, n)
        s[pos] = L
    return "".join(s)


def _ty2(r):
    base = r.randint(11, 20)
    div = r.randint(base - 6, base + 6)
    if div < 3:
        return None
    q = r.choice(["quot_min", "max_xy"])
    bw = _ORD[base]
    dl = ", ".join(f"{DIG[k]} = {k}" for k in range(10, base))
    if q == "quot_min":
        a = _pat(r, base, r.randint(4, 6), "x")
        b = _pat(r, base, r.randint(3, 5), "x")
        if a.count("x") != 1 or b.count("x") != 1:
            return None
        ask = (f"Операнды арифметического выражения записаны в системе счисления с основанием {base}:\n\n"
               f"{a}{str(base).translate(_SUB)} + {b}{str(base).translate(_SUB)}\n\n"
               f"В записи чисел переменной x обозначена неизвестная цифра из алфавита {bw} системы счисления ({dl}). Определите наименьшее "
               f"значение x, при котором значение данного арифметического выражения кратно {div}. Для найденного значения x вычислите частное "
               f"от деления значения арифметического выражения на {div} и укажите его в ответе в десятичной системе счисления.")
        return dict(ty=2, a=a, b=b, base=base, div=div, q=q, ask=ask)
    a = _pat(r, base, r.randint(4, 5), "xy")
    b = "y" + _pat(r, base, r.randint(2, 3), "x")[1:]
    if a.count("x") != 1 or a.count("y") != 1 or b.count("x") != 1:
        return None
    ask = (f"Операнды арифметического выражения записаны в системе счисления с основанием {base}:\n\n"
           f"{a}{str(base).translate(_SUB)} + {b}{str(base).translate(_SUB)}\n\n"
           f"В записи чисел x и y — неизвестные цифры из алфавита {bw} системы счисления ({dl}; x и y могут совпадать). Найдите все пары (x, y), "
           f"при которых значение выражения кратно {div}, и среди них выберите пару с наибольшим значением выражения. В ответе запишите это "
           f"значение, делённое на {div}, в десятичной системе счисления.")
    return dict(ty=2, a=a, b=b, base=base, div=div, q=q, ask=ask)


def _to(n, p):
    s = ""
    while n:
        s = DIG[n % p] + s
        n //= p
    return s or "0"


def _ty3(r):
    p = r.randint(5, 9) if r.random() < 0.7 else r.randint(11, 30)
    top = min(p, 10)
    q = r.choice(["base_sum", "base_mul"])
    a = int("".join(str(r.randrange(1 if i == 0 else 0, top)) for i in range(r.randint(2, 3))), p) if True else 0
    sa = _to(a, p)
    if q == "base_sum":
        b = r.randint(2, p ** 2)
    else:
        b = r.randint(2, min(p - 1, 9))
    sb, sc = _to(b, p), _to(a + b if q == "base_sum" else a * b, p)
    if not all(c.isdigit() for c in sa + sb + sc):
        return None
    sbs = lambda s: s + "ₚ"  # noqa: E731
    if q == "base_sum":
        ask = (f"В некоторой системе счисления с основанием p (p ≤ 36) верно равенство {sbs(sa)} + {sbs(sb)} = {sbs(sc)}. Найдите p. "
               "Ответ запишите в десятичной системе.")
    else:
        ask = f"Укажите основание системы счисления p (p ≤ 36), в которой верно равенство {sbs(sa)} · {sbs(sb)} = {sbs(sc)}."
    return dict(ty=3, eq=(sa, sb, sc), q=q, ask=ask)


gen.extend(sys.modules[__name__], [_ty1, _ty2, _ty1, _ty3, _ty2], 300, accept=lambda t, a: a != "0" and not (t["ty"] == 1 and int(a) < 3))

if __name__ == "__main__":
    main(sys.modules[__name__])
