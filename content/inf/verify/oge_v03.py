"""ОГЭ №3 — значение логического выражения."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 3
PREF = "oge"
TY = {1: "Наибольшее X", 2: "Наименьшее X", 3: "Количество целых X"}
TASKS = [
    dict(ty=1, e="НЕ (X < 7) И (X < 12)", v="истинно"),
    dict(ty=1, e="(X < 40) И НЕ (X нечётное)", v="истинно"),
    dict(ty=1, e="НЕ (X > 25) И (X кратно 4)", v="истинно"),
    dict(ty=2, e="(X > 13) И (X нечётное)", v="истинно"),
    dict(ty=2, e="НЕ (X <= 9) И НЕ (X кратно 2)", v="истинно"),
    dict(ty=2, e="(X < 30) ИЛИ (X < 50)", v="ложно"),
    dict(ty=1, e="(X > 5) ИЛИ (X > 18)", v="ложно"),
    dict(ty=3, e="(X >= 4) И НЕ (X > 15)", v="истинно"),
    dict(ty=3, e="НЕ (X < 10) И (X < 31) И (X кратно 3)", v="истинно"),
    dict(ty=3, e="(X > 2) И (X < 20) И НЕ (X чётное)", v="истинно"),
]
WORD = {1: "наибольшее", 2: "наименьшее"}


def to_py(e):
    s = e
    s = re.sub(r"X нечётное", "X % 2 == 1", s)
    s = re.sub(r"X чётное", "X % 2 == 0", s)
    s = re.sub(r"X кратно (\d+)", r"X % \1 == 0", s)
    s = s.replace("НЕ", "not").replace("ИЛИ", "or").replace("И", "and").replace("X", "x")
    return s


def render(t):
    v = t["v"]
    if t["ty"] in (1, 2):
        ask = f"Напишите {WORD[t['ty']]} целое число X, для которого {v} высказывание:"
    else:
        ask = f"Сколько существует целых чисел X, для которых {v} высказывание:"
    text = f"{ask}\n\n**{t['e']}**"
    expl = ("1. Сначала разбираем каждое простое высказывание, потом применяем НЕ (оно меняет знак сравнения: "
            "НЕ (X < 7) — это X ≥ 7), затем И (обе части верны) / ИЛИ (верна хотя бы одна).\n")
    if v == "ложно":
        expl += "2. Нам нужно, чтобы всё выражение было **ложно** — значит, ищем X, для которых оно не выполняется.\n"
    else:
        expl += "2. Находим промежуток значений X, при которых выражение истинно.\n"
    expl += "3. Проверяем перебором в программе — так не ошибёшься на границе."
    py = to_py(t["e"])
    cond = f"{py}" if v == "истинно" else f"not ({py})"
    if t["ty"] == 3:
        code = f"""cnt = 0
for x in range(-1000, 1001):
    if {cond}:
        cnt += 1
print(cnt)
"""
    else:
        f = "max" if t["ty"] == 1 else "min"
        code = f"""good = [x for x in range(-1000, 1001) if {cond}]
print({f}(good))
"""
    return text, expl, code


# ---------- независимая проверка: свой разбор выражения, без eval ----------
TOK = re.compile(r"\s*(НЕ|ИЛИ|И|\(|\)|X\s*(?:<=|>=|<|>|=)\s*-?\d+|X нечётное|X чётное|X кратно \d+)")


def tokens(e):
    return list(_tokens(e))


@__import__("functools").lru_cache(maxsize=None)
def _tokens(e):   # v138: разбор кэшируется — выражение одно, а X перебирается тысячами
    pos, out = 0, []
    while pos < len(e.rstrip()):
        m = TOK.match(e, pos)
        assert m, e[pos:]
        out.append(m.group(1))
        pos = m.end()
    return tuple(out)


def evaluate(e, x):
    ts = tokens(e)
    i = 0

    def atom():
        nonlocal i
        t = ts[i]
        i += 1
        if t == "НЕ":
            return not atom()
        if t == "(":
            v = disj()
            assert ts[i] == ")"
            i += 1
            return v
        if t == "X нечётное":
            return x % 2 != 0
        if t == "X чётное":
            return x % 2 == 0
        if t.startswith("X кратно"):
            return x % int(t.split()[-1]) == 0
        m = re.match(r"X\s*(<=|>=|<|>|=)\s*(-?\d+)", t)
        op, c = m.group(1), int(m.group(2))
        return {"<": x < c, ">": x > c, "<=": x <= c, ">=": x >= c, "=": x == c}[op]

    def conj():
        nonlocal i
        v = atom()
        while i < len(ts) and ts[i] == "И":
            i += 1
            w = atom()
            v = v and w
        return v

    def disj():
        nonlocal i
        v = conj()
        while i < len(ts) and ts[i] == "ИЛИ":
            i += 1
            w = conj()
            v = v or w
        return v

    r = disj()
    assert i == len(ts)
    return r


def solve(t):
    want = t["v"] == "истинно"
    xs = [x for x in range(-2000, 2001) if evaluate(t["e"], x) == want]   # v138: ±2000 (код из разбора перебирает ±1000)
    assert xs, "нет подходящих X"
    if t["ty"] == 1:
        assert max(xs) < 1000, "нет наибольшего (или оно вне перебора кода)"
        return max(xs)
    if t["ty"] == 2:
        assert min(xs) > -1000, "нет наименьшего (или оно вне перебора кода)"
        return min(xs)
    assert -1000 < min(xs) and max(xs) < 1000, "бесконечно много X (или они вне перебора кода)"
    return len(xs)


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу заданий ОГЭ, №3 (наибольшее X)", 2: "по образцу демоверсии ОГЭ ФИПИ 2026, №3 (наименьшее X, при котором высказывание ложно или истинно)",
       3: "по образцу заданий ОГЭ, №3 (количество целых X)"}


def _atom(r):
    k = r.choice(["cmp", "cmp", "cmp", "par", "mul"])
    if k == "cmp":
        return f"(X {r.choice(['<', '>', '<=', '>='])} {r.randint(-5, 60)})"
    if k == "par":
        return f"(X {r.choice(['чётное', 'нечётное'])})"
    return f"(X кратно {r.choice([3, 4, 5, 6, 7, 9])})"


def _mk(r):
    ty = r.choice([1, 2, 3])
    n = r.choice([2, 2, 3])
    atoms = [_atom(r) for _ in range(n)]
    if len(set(atoms)) < n or sum("X <" in a or "X >" in a for a in atoms) == 0:
        return None
    if sum("X <" in a for a in atoms) > 1 or sum("X >" in a for a in atoms) > 1 or sum("чётное" in a for a in atoms) > 1:
        return None
    atoms = [("НЕ " + a if r.random() < 0.35 else a) for a in atoms]
    op = r.choice([" И ", " И ", " ИЛИ "])
    e = op.join(atoms)
    if e.startswith("(") and e.endswith(")") and n == 1:
        e = e[1:-1]
    v = r.choice(["истинно", "истинно", "ложно"])
    return dict(ty=ty, e=e, v=v)


def _accept(t, a):
    v = int(a)
    if t["ty"] == 3:
        return 1 < v < 60
    return -10 < v < 80


gen.extend(sys.modules[__name__], [_mk], 250, accept=_accept, max_tries=20000)

if __name__ == "__main__":
    main(sys.modules[__name__])
