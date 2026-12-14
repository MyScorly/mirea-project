"""ОГЭ №5 — простой линейный алгоритм для исполнителя."""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 5
PREF = "oge"
TY = {1: "Найти неизвестный параметр команды", 2: "Программа из не более чем пяти команд"}
# команда: (подпись, код операции, число); b — неизвестное
TASKS = [
    dict(ty=1, name="Альфа", c1=("прибавь b", "+", "b"), c2=("умножь на 2", "*", 2), prog="11211", a=6, r=54),
    dict(ty=1, name="Бета", c1=("умножь на b", "*", "b"), c2=("вычти 2", "-", 2), prog="12121", a=4, r=84),
    dict(ty=1, name="Гамма", c1=("прибавь 3", "+", 3), c2=("умножь на b", "*", "b"), prog="21121", a=2, r=83),
    dict(ty=1, name="Дельта", c1=("вычти b", "-", "b"), c2=("умножь на 3", "*", 3), prog="12212", a=10, r=150),
    dict(ty=1, name="Сигма", c1=("прибавь b", "+", "b"), c2=("умножь на 4", "*", 4), prog="21221", a=1, r=166),
    dict(ty=2, name="Вычислитель", c1=("прибавь 3", "+", 3), c2=("умножь на 2", "*", 2), a=4, r=59),
    dict(ty=2, name="Квадратор", c1=("возведи в квадрат", "^", 2), c2=("прибавь 1", "+", 1), a=1, r=82),
    dict(ty=2, name="Удвоитель", c1=("умножь на 2", "*", 2), c2=("вычти 3", "-", 3), a=5, r=31),
    dict(ty=1, name="Тройка", c1=("умножь на 3", "*", 3), c2=("прибавь b", "+", "b"), prog="12112", a=1, r=77),
]


def op(x, cmd, b=None):
    _, o, v = cmd
    v = b if v == "b" else v
    return {"+": x + v, "-": x - v, "*": x * v, "^": x ** v}[o]


def descr(t):
    def one(k, c):
        lab, o, v = c
        if v == "b":
            verb = {"+": "увеличивает число на b", "-": "уменьшает число на b", "*": "умножает число на b"}[o]
        else:
            verb = {"+": f"прибавляет к числу {v}", "-": f"вычитает из числа {v}", "*": f"умножает число на {v}", "^": "возводит число во вторую степень"}[o]
        return f"{k}. **{lab}**", verb
    (l1, v1), (l2, v2) = one(1, t["c1"]), one(2, t["c2"])
    unk = " (b — неизвестное натуральное число)" if "b" in (t["c1"][2], t["c2"][2]) else ""
    return (f"У исполнителя {t['name']} две команды, которым присвоены номера:\n\n{l1}\n{l2}{unk}\n\n"
            f"Выполняя первую из них, {t['name']} {v1}, а выполняя вторую — {v2}. "
            "Программа для исполнителя — это последовательность номеров команд.")


def pyop(cmd, var="x"):
    _, o, v = cmd
    v = "b" if v == "b" else v
    return {"+": f"{var} + {v}", "-": f"{var} - {v}", "*": f"{var} * {v}", "^": f"{var} ** {v}"}[o]


def render(t):
    if t["ty"] == 1:
        text = descr(t) + f"\n\nИзвестно, что программа **{t['prog']}** переводит число {t['a']} в число {t['r']}. Определите значение b."
        expl = ("1. Записываем действия программы по порядку и получаем выражение с неизвестным b.\n"
                "2. Приравниваем результат к нужному числу и решаем уравнение — или перебираем b программой.")
        code = f"""for b in range(1, 1000):
    x = {t['a']}
    for c in '{t['prog']}':
        x = {pyop(t['c1'])} if c == '1' else {pyop(t['c2'])}
    if x == {t['r']}:
        print(b)
"""
    else:
        text = descr(t) + (f"\n\nЗапишите порядок команд в программе, которая преобразует число {t['a']} в число {t['r']} "
                           "и содержит не более пяти команд. Указывайте лишь номера команд "
                           "(такая программа единственная).")
        expl = ("1. Удобно идти **от конца**: смотрим, какой командой могло получиться число "
                f"{t['r']}, и «откатываем» её (вычитание вместо сложения, деление вместо умножения), пока не придём к {t['a']}.\n"
                "2. Программа перебирает все последовательности из 1–5 команд и печатает подходящие.")
        code = f"""from itertools import product
for k in range(1, 6):
    for prog in product('12', repeat=k):
        x = {t['a']}
        for c in prog:
            x = {pyop(t['c1'])} if c == '1' else {pyop(t['c2'])}
        if x == {t['r']}:
            print(''.join(prog))
"""
    return text, expl, code


def solve(t):
    if t["ty"] == 1:
        ok = []
        for b in range(1, 2000):
            x = t["a"]
            for c in t["prog"]:
                x = op(x, t["c1"] if c == "1" else t["c2"], b)
            if x == t["r"]:
                ok.append(b)
        assert len(ok) == 1, ok
        return ok[0]
    # обратный ход: от результата к началу (поиск в ширину по «отменённым» командам)
    def undo(y, cmd):
        _, o, v = cmd
        if o == "+":
            return [y - v]
        if o == "-":
            return [y + v]
        if o == "*":
            return [y // v] if y % v == 0 else []
        r = round(abs(y) ** 0.5)
        return [r] if r * r == y else []
    found = []
    level = [(t["r"], "")]
    for _ in range(5):
        nxt = []
        for y, tail in level:
            for k, cmd in (("1", t["c1"]), ("2", t["c2"])):
                for p in undo(y, cmd):
                    nxt.append((p, k + tail))
        found += [tail for y, tail in nxt if y == t["a"]]
        level = nxt
    assert len(found) == 1, found
    # прямая проверка
    x = t["a"]
    for c in found[0]:
        x = op(x, t["c1"] if c == "1" else t["c2"])
    assert x == t["r"]
    return found[0]


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу заданий ОГЭ, №5 (неизвестный параметр команды)",
       2: "по образцу демоверсии ОГЭ ФИПИ 2026, №5 (программа из не более чем пяти команд)"}
_NAMES = ["Альфа", "Бета", "Гамма", "Дельта", "Сигма", "Омега", "Кappa", "Лямбда", "Тета", "Каппа", "Эпсилон", "Вектор", "Счётчик",
          "Множитель", "Прибавитель", "Делец", "Квадратор", "Удвоитель", "Утроитель", "Кузнечик"]
_NAMES = [n for n in _NAMES if n.isalpha() and all("А" <= c <= "я" or c in "Ёё" for c in n)]


def _cmd(r, kind, v):
    if kind == "+":
        return (f"прибавь {v}", "+", v)
    if kind == "-":
        return (f"вычти {v}", "-", v)
    if kind == "*":
        return (f"умножь на {v}", "*", v)
    return ("возведи в квадрат", "^", 2)


def _ty1(r):
    which = r.choice([1, 2])
    kb = r.choice(["+", "*", "-"])
    ko = r.choice(["+", "*", "-"]) if kb != "*" else r.choice(["+", "-"])
    vb = "b"
    vo = r.randint(2, 5)
    cb = (f"прибавь b" if kb == "+" else "вычти b" if kb == "-" else "умножь на b", kb, "b")
    co = _cmd(r, ko, vo)
    c1, c2 = (cb, co) if which == 1 else (co, cb)
    L = r.randint(4, 6)
    prog = "".join(r.choice("12") for _ in range(L))
    if "1" not in prog or "2" not in prog:
        return None
    a = r.randint(1, 15)
    b = r.randint(2, 9)
    x = a
    for c in prog:
        x = op(x, c1 if c == "1" else c2, b)
    if not 0 < x < 2000:
        return None
    return dict(ty=1, name=r.choice(_NAMES), c1=c1, c2=c2, prog=prog, a=a, r=x)


def _ty2(r):
    pairs = [("+", "*"), ("-", "*"), ("^", "+"), ("^", "-"), ("+", "^"), ("*", "-"), ("*", "+")]
    k1, k2 = r.choice(pairs)
    c1 = _cmd(r, k1, r.randint(1, 5) if k1 in "+-" else r.randint(2, 4))
    c2 = _cmd(r, k2, r.randint(1, 5) if k2 in "+-" else r.randint(2, 4))
    if c1 == c2:
        return None
    L = r.randint(3, 5)
    prog = "".join(r.choice("12") for _ in range(L))
    a = r.randint(1, 12)
    x = a
    for c in prog:
        x = op(x, c1 if c == "1" else c2)
    if not 10 < x < 1000:
        return None
    return dict(ty=2, name=r.choice(_NAMES), c1=c1, c2=c2, a=a, r=x)


gen.extend(sys.modules[__name__], [_ty1, _ty2, _ty2], 219, max_tries=50000)

if __name__ == "__main__":
    main(sys.modules[__name__])
