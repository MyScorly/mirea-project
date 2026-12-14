"""ОГЭ №6 — анализ программы с условием (запуски с парами чисел)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 6
PREF = "oge"
TY = {1: "Сколько раз программа напечатает YES/NO", 2: "Подбор параметра A"}
# cond — условие в программе (как его видит ученик), f — то же условие, записанное отдельно для проверки
TASKS = [
    dict(ty=1, cond="s > 10 or t > 10", f=lambda s, t, A=None: s > 10 or t > 10, pairs=[(1, 2), (11, 2), (1, 12), (11, 12), (-11, -12), (-11, 12), (-12, 11), (10, 10), (10, 5)], word="YES"),
    dict(ty=1, cond="s > 5 and t < 7", f=lambda s, t, A=None: s > 5 and t < 7, pairs=[(6, 6), (5, 2), (8, 7), (9, 1), (3, 3), (10, -4), (7, 8), (6, 0), (12, 6)], word="YES"),
    dict(ty=1, cond="s % 2 == 0 or t > s", f=lambda s, t, A=None: s % 2 == 0 or t > s, pairs=[(4, 1), (5, 7), (7, 3), (9, 9), (10, 2), (1, 0), (3, 8), (13, 12), (6, 6)], word="NO"),
    dict(ty=1, cond="not (s < 4) and t != 5", f=lambda s, t, A=None: s >= 4 and t != 5, pairs=[(4, 5), (3, 6), (8, 1), (4, 4), (0, 5), (10, 10), (2, 2), (6, 5), (5, 6)], word="YES"),
    dict(ty=1, cond="s + t > 12 and s > t", f=lambda s, t, A=None: s + t > 12 and s > t, pairs=[(10, 3), (6, 6), (12, 1), (5, 9), (8, 5), (7, 6), (20, -9), (13, 0), (2, 11)], word="NO"),
    dict(ty=2, cond="s > A or t > 12", f=lambda s, t, A: s > A or t > 12, pairs=[(13, 2), (11, 12), (-12, 12), (2, -2), (-10, -10), (6, -5), (2, 8), (9, 10), (1, 13)], word="YES", k=4, mode="min"),
    dict(ty=2, cond="s < A and t < A", f=lambda s, t, A: s < A and t < A, pairs=[(1, 2), (3, 8), (10, 4), (5, 5), (7, 12), (2, 9), (11, 1), (6, 3), (4, 14)], word="YES", k=3, mode="min"),
    dict(ty=2, cond="s > 7 and t > A", f=lambda s, t, A: s > 7 and t > A, pairs=[(8, 3), (9, 10), (12, 6), (5, 20), (10, 1), (15, 15), (7, 9), (11, 4), (20, 8)], word="YES", k=4, mode="max"),
    dict(ty=2, cond="s + t > A", f=lambda s, t, A: s + t > A, pairs=[(1, 2), (5, 7), (3, 3), (10, 4), (8, 8), (2, 9), (6, 1), (4, 12), (9, 9)], word="NO", k=3, mode="max"),
]
NUM = {3: "три", 4: "четыре", 5: "пять", 6: "шесть"}


def program(t):
    return f"""```python
s = int(input())
t = int(input())
if {t['cond']}:
    print("YES")
else:
    print("NO")
```"""


def render(t):
    pairs = "; ".join(f"({a}, {b})" for a, b in t["pairs"])
    head = (f"Ниже приведена программа на языке Python{' (A — целочисленный параметр)' if t['ty'] == 2 else ''}:\n\n{program(t)}\n\n"
            f"Программу запустили {len(t['pairs'])} раз, каждый раз вводя пару чисел (s, t). Первым вводится s, вторым — t:\n\n{pairs}.")
    if t["ty"] == 1:
        text = head + f"\n\nСколько было запусков, при которых программа напечатала «{t['word']}»?"
        expl = ("1. Для каждой пары подставляем s и t в условие. Помним: `and` — нужны обе части, `or` — хватит одной, "
                "`not` меняет результат на противоположный.\n"
                f"2. «{t['word']}» печатается, когда условие {'истинно' if t['word'] == 'YES' else 'ложно'}. Считаем такие пары.")
        cond = "" if t["word"] == "YES" else "not "
        code = f"""pairs = {t['pairs']!r}
cnt = 0
for s, t in pairs:
    if {cond}({t['cond']}):
        cnt += 1
print(cnt)
"""
    else:
        w = "наименьшее" if t["mode"] == "min" else "наибольшее"
        text = head + (f"\n\nУкажите {w} целое значение параметра A, при котором для указанных входных данных программа "
                       f"напечатает «{t['word']}» ровно {NUM[t['k']]} раз{'а' if t['k'] in (3, 4) else ''}.")
        expl = ("1. При изменении A число «YES» меняется монотонно, поэтому достаточно перебрать A по порядку.\n"
                f"2. Для каждого A считаем, сколько раз напечатано «{t['word']}», и берём {w} подходящее A.")
        cond = "" if t["word"] == "YES" else "not "
        f = "min" if t["mode"] == "min" else "max"
        code = f"""pairs = {t['pairs']!r}
good = []
for A in range(-100, 101):
    cnt = sum(1 for s, t in pairs if {cond}({t['cond']}))
    if cnt == {t['k']}:
        good.append(A)
print({f}(good))
"""
    return text, expl, code


def solve(t):
    want = t["word"] == "YES"
    if t["ty"] == 1:
        return sum(1 for s, u in t["pairs"] if bool(t["f"](s, u)) == want)
    ok = [A for A in range(-1000, 1001) if sum(1 for s, u in t["pairs"] if bool(t["f"](s, u, A)) == want) == t["k"]]
    assert ok and -1000 not in ok and 1000 not in ok, "A должно быть ограничено"
    return min(ok) if t["mode"] == "min" else max(ok)


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу заданий ОГЭ, №6 (сколько раз программа напечатает YES/NO)",
       2: "по образцу демоверсии ОГЭ ФИПИ 2026, №6 (подбор параметра A)"}


def _c1(r):
    a, b = r.randint(-5, 15), r.randint(-5, 15)
    k = r.choice(["or", "and", "mod", "not", "sum", "diff"])
    if k == "or":
        return f"s > {a} or t > {b}", (lambda s, t, A=None, a=a, b=b: s > a or t > b)
    if k == "and":
        return f"s > {a} and t < {b}", (lambda s, t, A=None, a=a, b=b: s > a and t < b)
    if k == "mod":
        m = r.choice([2, 3, 5])
        return f"s % {m} == 0 or t > s", (lambda s, t, A=None, m=m: s % m == 0 or t > s)
    if k == "not":
        return f"not (s < {a}) and t != {b}", (lambda s, t, A=None, a=a, b=b: s >= a and t != b)
    if k == "sum":
        c = r.randint(5, 20)
        return f"s + t > {c} and s > t", (lambda s, t, A=None, c=c: s + t > c and s > t)
    return f"s - t < {a} or t > {b}", (lambda s, t, A=None, a=a, b=b: s - t < a or t > b)


def _c2(r):
    c = r.randint(-5, 15)
    k = r.choice(["orA", "andAA", "andA", "sumA", "orA2"])
    if k == "orA":
        return f"s > A or t > {c}", (lambda s, t, A, c=c: s > A or t > c)
    if k == "andAA":
        return "s < A and t < A", (lambda s, t, A: s < A and t < A)
    if k == "andA":
        return f"s > {c} and t > A", (lambda s, t, A, c=c: s > c and t > A)
    if k == "sumA":
        return "s + t > A", (lambda s, t, A: s + t > A)
    return f"s < A or t < {c}", (lambda s, t, A, c=c: s < A or t < c)


def _pairs(r):
    return [(r.randint(-15, 20), r.randint(-15, 20)) for _ in range(9)]


def _ty1(r):
    cond, f = _c1(r)
    return dict(ty=1, cond=cond, f=f, pairs=_pairs(r), word=r.choice(["YES", "NO"]))


def _ty2(r):
    cond, f = _c2(r)
    return dict(ty=2, cond=cond, f=f, pairs=_pairs(r), word=r.choice(["YES", "YES", "NO"]), k=r.randint(3, 6), mode=r.choice(["min", "max"]))


def _accept(t, a):
    if t["ty"] == 1:
        return 1 <= int(a) <= 8
    want = t["word"] == "YES"
    ok = [A for A in range(-1000, 1001) if sum(1 for s, u in t["pairs"] if bool(t["f"](s, u, A)) == want) == t["k"]]
    return min(ok) > -100 and max(ok) < 100


gen.extend(sys.modules[__name__], [_ty1, _ty2], 250, accept=_accept, max_tries=20000)

if __name__ == "__main__":
    main(sys.modules[__name__])
