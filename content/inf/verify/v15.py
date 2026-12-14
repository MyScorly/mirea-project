"""№15 — тождественная истинность логических выражений (делимость, отрезки, поразрядная конъюнкция, неравенства)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402
from figs import check_segs, segs_svg  # noqa: E402

N = 15
TY = {1: "Делимость: предикат ДЕЛ", 2: "Поразрядная конъюнкция", 3: "Числовые отрезки", 4: "Неравенства с двумя переменными"}

DEL_INTRO = "Обозначим через ДЕЛ(n, m) утверждение «натуральное число n делится без остатка на натуральное число m». "
BIT_INTRO = ("Обозначим через m & n поразрядную конъюнкцию неотрицательных целых чисел m и n. Например, 14 & 5 = 1110₂ & 0101₂ = 0100₂ = 4. ")
SEG_INTRO = "На числовой прямой даны отрезки P = [{p0}, {p1}] и Q = [{q0}, {q1}]. "

TASKS = [
    dict(ty=1, f="(x % 18 == 0 or x % 30 == 0) <= (x % A == 0)", chk=lambda x, A: not (x % 18 == 0 or x % 30 == 0) or x % A == 0,
         disp="(ДЕЛ(x, 18) ∨ ДЕЛ(x, 30)) → ДЕЛ(x, A)", want="max", what="натурального числа A",
         expl="Импликация ложна, только если x делится на 18 или на 30, но не делится на A. Значит, A должно быть делителем и 18, и 30, "
              "наибольшее такое A = НОД(18, 30) = 6."),
    dict(ty=1, f="(x % A == 0) <= ((x % 28 == 0) <= (x % 49 == 0))", chk=lambda x, A: not (x % A == 0 and x % 28 == 0 and x % 49 != 0),
         disp="ДЕЛ(x, A) → (ДЕЛ(x, 28) → ДЕЛ(x, 49))", want="min", what="натурального числа A",
         expl="Выражение ложно, когда x делится на A и на 28, но не делится на 49. Чтобы такого x не было, любое общее кратное A и 28 "
              "должно делиться на 49, то есть 49 | НОК(A, 28). Так как 28 = 4·7, нужно, чтобы A делилось на 49. Наименьшее A = 49."),
    dict(ty=2, f="(x & 29 != 0) <= ((x & 12 == 0) <= (x & A != 0))", chk=lambda x, A: not ((x & 29) and not (x & 12) and not (x & A)),
         disp="(x & 29 ≠ 0) → ((x & 12 = 0) → (x & A ≠ 0))", want="min", what="неотрицательного целого числа A",
         expl="29 = 11101₂, 12 = 01100₂. Выражение ложно, если x имеет хотя бы один бит из 29, ни одного бита из 12 и ни одного бита из A. "
              "Биты 29, не входящие в 12: 10001₂ = 17. Чтобы ложных случаев не было, A должно содержать все эти биты: A & 17 = 17, "
              "наименьшее A = 17."),
    dict(ty=2, f="((x & 52 == 0) or (x & 41 == 0)) <= (x & A == 0)", chk=lambda x, A: not ((x & 52 == 0 or x & 41 == 0) and (x & A)),
         disp="((x & 52 = 0) ∨ (x & 41 = 0)) → (x & A = 0)", want="max", what="неотрицательного целого числа A",
         expl="52 = 110100₂, 41 = 101001₂; общий бит у них один — 100000₂ = 32. Выражение ложно, если посылка истинна (x не пересекается "
              "с 52 или с 41), а x & A ≠ 0. Пусть A содержит бит 2^k ≠ 32. Возьмём x = 2^k: этот бит не входит хотя бы в одно из чисел 52, 41, "
              "значит, посылка истинна, а x & A ≠ 0 — выражение ложно. Поэтому в A может быть только бит 32. Если же x содержит бит 32, то "
              "x & 52 ≠ 0 и x & 41 ≠ 0, посылка ложна и выражение истинно; если не содержит — x & 32 = 0. Значит, A = 32 подходит и это наибольшее A."),
    dict(ty=3, P=(17, 46), Q=(33, 61), kind="seg1", want="min",
         disp="(x ∈ P) → (((x ∈ Q) ∧ ¬(x ∈ A)) → ¬(x ∈ P))",
         expl="Выражение ложно, только если x ∈ P, x ∈ Q и x ∉ A. Значит, A должен покрывать пересечение P ∩ Q = [33, 46]. "
              "Наименьшая длина A равна 46 − 33 = 13."),
    dict(ty=3, P=(10, 40), Q=(25, 60), kind="seg2", want="min",
         disp="¬(x ∈ A) → ((x ∈ P) ≡ (x ∈ Q))",
         expl="Выражение ложно, если x ∉ A и x принадлежит ровно одному из отрезков P, Q. Значит, A должен покрывать [10, 25) и (40, 60]; "
              "так как A — один отрезок, он покрывает и всё между ними: A ⊇ [10, 60], длина 50."),
    dict(ty=3, P=(2, 20), Q=(15, 40), kind="seg3", want="max",
         disp="((x ∈ A) → (x ∈ P)) ∨ (x ∈ Q)",
         expl="Выражение ложно, если x ∈ A, x ∉ P и x ∉ Q. Значит, A должен целиком лежать в P ∪ Q = [2, 40]. Наибольшая длина A = 38."),
    dict(ty=4, f="(2 * x + 3 * y != 60) or (A > x) or (A > y)", chk=lambda x, y, A: 2 * x + 3 * y != 60 or A > x or A > y,
         disp="(2x + 3y ≠ 60) ∨ (A > x) ∨ (A > y)", want="min",
         expl="Выражение ложно, если 2x + 3y = 60 и одновременно x ≥ A и y ≥ A. Решения уравнения в неотрицательных целых: (0; 20), (3; 18), "
              "(6; 16), (9; 14), (12; 12), (15; 10), … Наибольшее значение min(x, y) равно 12 (при x = y = 12). Чтобы этот случай не давал "
              "ложь, нужно A > 12, наименьшее A = 13."),
    dict(ty=1, f="(x % A == 0) or ((x % 21 == 0) <= (x % 35 != 0))", chk=lambda x, A: x % A == 0 or not (x % 21 == 0 and x % 35 == 0),
         disp="ДЕЛ(x, A) ∨ (ДЕЛ(x, 21) → ¬ДЕЛ(x, 35))", want="max", what="натурального числа A",
         expl="Импликация ДЕЛ(x, 21) → ¬ДЕЛ(x, 35) ложна, только если x делится и на 21, и на 35, то есть на НОК(21, 35) = 105. "
              "Тогда должно выполняться ДЕЛ(x, A) для каждого кратного 105, в том числе для x = 105: A — делитель 105. Наибольшее A = 105."),
    dict(ty=2, f="(x & 26 == 0) <= ((x & 13 != 0) <= (x & A != 0))", chk=lambda x, A: not (x & 26 == 0 and x & 13 and not x & A),
         disp="(x & 26 = 0) → ((x & 13 ≠ 0) → (x & A ≠ 0))", want="min", what="неотрицательного целого числа A",
         expl="26 = 11010₂, 13 = 01101₂. Выражение ложно, если у x нет битов из 26, есть хотя бы один бит из 13 и нет битов из A. "
              "Биты 13, не входящие в 26: 00101₂ = 5 (биты 1 и 4). Значит, x = 1 и x = 4 дают ложь, если A их не содержит; A должно включать оба бита: "
              "A & 5 = 5, наименьшее A = 5."),
    dict(ty=3, P=(12, 48), Q=(30, 70), kind="seg4", want="min",
         disp="(x ∈ Q) → ((x ∈ A) ∨ (x ∈ P))",
         expl="Выражение ложно, только если x ∈ Q, x ∉ P и x ∉ A. Значит, A должен покрывать часть Q вне P, то есть (48, 70]. "
              "Наименьший такой отрезок — [48, 70], его длина 22 (рисунок помогает увидеть, какая часть Q не покрыта отрезком P)."),
    dict(ty=3, P=(5, 30), Q=(14, 23), kind="seg5", want="max",
         disp="(x ∈ P) → ((x ∈ Q) ≡ (x ∈ A))",
         expl="Выражение ложно, если x ∈ P и принадлежность x отрезкам Q и A различается. Значит, внутри P отрезок A должен совпадать с Q: "
              "A ⊇ [14, 23], и A не содержит точек P вне Q. Отрезок A не может выйти за 14 влево и за 23 вправо, потому что там ещё идут точки P. "
              "Поэтому A = [14, 23], его длина 9 — она же и наибольшая."),
    dict(ty=4, f="(x + 2 * y < A) or (y > x) or (x > 30)", chk=lambda x, y, A: x + 2 * y < A or y > x or x > 30,
         disp="(x + 2y < A) ∨ (y > x) ∨ (x > 30)", want="min",
         expl="Выражение ложно, если x + 2y ≥ A, y ≤ x и x ≤ 30. При таких x, y наибольшее значение x + 2y = 30 + 2·30 = 90 (x = y = 30). "
              "Чтобы ложных случаев не было, нужно A > 90, наименьшее A = 91."),
    dict(ty=4, f="(x * y < A) or (x + y != 20)", chk=lambda x, y, A: x * y < A or x + y != 20,
         disp="(x · y < A) ∨ (x + y ≠ 20)", want="min",
         expl="Выражение ложно, если x + y = 20 и x · y ≥ A. При x + y = 20 произведение наибольшее при x = y = 10 и равно 100. "
              "Значит, нужно A > 100, наименьшее A = 101."),
]


def render(t):
    w = "наибольшего" if t["want"] == "max" else "наименьшего"
    if t["ty"] == 1:
        text = (DEL_INTRO + f"Для какого {w} {t['what']} формула\n\n{t['disp']}\n\nтождественно истинна (то есть принимает значение 1 при любом "
                "натуральном значении переменной x)?")
        rng = "range(1, 1001)" if t["want"] == "min" else "range(1000, 0, -1)"
        code = f"""for A in {rng}:
    if all({t['f']} for x in range(1, 10001)):
        print(A)
        break
"""
    elif t["ty"] == 2:
        text = (BIT_INTRO + f"Для какого {w} {t['what']} формула\n\n{t['disp']}\n\nтождественно истинна (то есть принимает значение 1 при любом "
                "неотрицательном целом значении переменной x)?")
        rng = "range(0, 1024)" if t["want"] == "min" else "range(1023, -1, -1)"
        code = f"""for A in {rng}:
    if all({t['f']} for x in range(1024)):
        print(A)
        break
"""
    elif t["ty"] == 3:
        text = (SEG_INTRO.format(p0=t["P"][0], p1=t["P"][1], q0=t["Q"][0], q1=t["Q"][1]) +
                f"Укажите {'наименьшую' if t['want'] == 'min' else 'наибольшую'} возможную длину такого отрезка A, что логическое выражение\n\n"
                f"{t['disp']}\n\nистинно (т. е. принимает значение 1) при любом значении переменной x.")
        F = {"seg1": "not inn(x, P) or not (inn(x, Q) and not inn(x, A)) or not inn(x, P)",
             "seg2": "inn(x, A) or (inn(x, P) == inn(x, Q))",
             "seg3": "(not inn(x, A) or inn(x, P)) or inn(x, Q)",
             "seg4": "not inn(x, Q) or inn(x, A) or inn(x, P)",
             "seg5": "not inn(x, P) or (inn(x, Q) == inn(x, A))"}[t["kind"]]
        agg = "min" if t["want"] == "min" else "max"
        code = f"""P, Q = {t['P']}, {t['Q']}

def inn(x, s):
    return s[0] <= x <= s[1]

def F(x, A):
    return {F}

ends = sorted(set(P + Q))                  # концы A выгодно брать в концах P и Q
xs = [i / 4 for i in range(0, 4 * 100)]    # проверяем x с шагом 0,25
ok = [b - a for a in ends for b in ends if a <= b and all(F(x, (a, b)) for x in xs)]
print({agg}(ok))
"""
    else:
        text = (f"Для какого {w} целого неотрицательного числа A выражение\n\n{t['disp']}\n\nтождественно истинно, то есть принимает значение 1 "
                "при любых целых неотрицательных x и y?")
        code = f"""for A in range(0, 1000):
    if all({t['f']} for x in range(0, 100) for y in range(0, 100)):
        print(A)
        break
"""
    expl = t["expl"] + "\n\nПроверка перебором (стандартный приём на КЕГЭ: перебираем A и для каждого проверяем выражение на большом диапазоне x):"
    return text, expl, code


def solve(t):
    if t["ty"] == 1:
        ok = [A for A in range(1, 1001) if all(t["chk"](x, A) for x in range(1, 5041))]
        return max(ok) if t["want"] == "max" else min(ok)
    if t["ty"] == 2:
        ok = [A for A in range(0, 2048) if all(t["chk"](x, A) for x in range(2048))]
        return max(ok) if t["want"] == "max" else min(ok)
    if t["ty"] == 4:
        return min(A for A in range(0, 200) if all(t["chk"](x, y, A) for x in range(0, 61) for y in range(0, 61)))
    P, Q = t["P"], t["Q"]

    def inn(x, s):
        return s[0] <= x <= s[1]

    def F(x, A):
        p, q, a = inn(x, P), inn(x, Q), inn(x, A)
        if t["kind"] == "seg1":
            return (not p) or (not (q and not a)) or (not p)
        if t["kind"] == "seg2":
            return a or (p == q)
        if t["kind"] == "seg4":
            return (not q) or a or p
        if t["kind"] == "seg5":
            return (not p) or (q == a)
        return (not a) or p or q

    # точный перебор в восьмых долях (целые числа): концы A — с шагом 1/2
    P, Q = (8 * P[0], 8 * P[1]), (8 * Q[0], 8 * Q[1])
    cand = sorted({v for v in P + Q} | {4 * v for v in range(0, 200)})
    # F кусочно-постоянна между точками излома (концы P, Q, A); все они кратны 4, поэтому достаточно проверить
    # сами точки излома, точки на 1/8 левее и правее и две точки далеко за краями
    base = {-8, 8 * 100} | {c + d for c in P + Q for d in (-1, 0, 1)}
    lens = [b - a for a in cand for b in cand
            if a <= b and all(F(x, (a, b)) for x in base | {c + d for c in (a, b) for d in (-1, 0, 1)})]
    v = min(lens) if t["want"] == "min" else max(lens)
    assert v % 8 == 0
    return v // 8


def figure(t):
    """Отрезки P и Q на числовой прямой (только для заданий с отрезками)."""
    if t["ty"] != 3:
        return None
    return segs_svg([("P", t["P"]), ("Q", t["Q"])], f"Отрезки P = [{t['P'][0]}, {t['P'][1]}] и Q = [{t['Q'][0]}, {t['Q'][1]}] на числовой прямой")


def check_figure(t, fig):
    check_segs(fig, [("P", t["P"]), ("Q", t["Q"])])


# ---------- v138: генератор аналогов (ответ по теории сверяется с перебором) ----------
import gen  # noqa: E402
from math import gcd  # noqa: E402

REF = {1: "по образцу заданий КЕГЭ, №15 (предикат ДЕЛ)", 2: "по образцу заданий КЕГЭ, №15 (поразрядная конъюнкция)",
       3: "по образцу демоверсии КЕГЭ ФИПИ 2026, №15 (числовые отрезки)", 4: "по образцу заданий КЕГЭ, №15 (неравенства с двумя переменными)"}


def _lcm(a, b):
    return a * b // gcd(a, b)


def _bin(v):
    return format(v, "b")


def _ty1(r):
    a, b = r.sample(range(4, 61), 2)
    k = r.choice(["or_imp", "imp_imp", "or_neg", "and_imp"])
    if k == "or_imp":
        g = gcd(a, b)
        if g < 2:
            return None
        t = dict(ty=1, f=f"(x % {a} == 0 or x % {b} == 0) <= (x % A == 0)", chk=lambda x, A, a=a, b=b: not (x % a == 0 or x % b == 0) or x % A == 0,
                 disp=f"(ДЕЛ(x, {a}) ∨ ДЕЛ(x, {b})) → ДЕЛ(x, A)", want="max", what="натурального числа A",
                 expl=f"Импликация ложна, только если x делится на {a} или на {b}, но не делится на A. Значит, A должно быть делителем и {a}, и {b}; "
                      f"наибольшее такое A = НОД({a}, {b}) = {g}.")
        return t, g
    if k == "and_imp":
        m = _lcm(a, b)
        if m > 1000 or m in (a, b):
            return None
        t = dict(ty=1, f=f"(x % {a} == 0 and x % {b} == 0) <= (x % A == 0)", chk=lambda x, A, a=a, b=b: not (x % a == 0 and x % b == 0) or x % A == 0,
                 disp=f"(ДЕЛ(x, {a}) ∧ ДЕЛ(x, {b})) → ДЕЛ(x, A)", want="max", what="натурального числа A",
                 expl=f"Посылка истинна для чисел, кратных НОК({a}, {b}) = {m}. Для всех таких x должно выполняться ДЕЛ(x, A), в том числе для x = {m}: "
                      f"A — делитель {m}. Наибольшее A = {m}.")
        return t, m
    if k == "or_neg":
        m = _lcm(a, b)
        if m > 1000 or m in (a, b):
            return None
        t = dict(ty=1, f=f"(x % A == 0) or ((x % {a} == 0) <= (x % {b} != 0))", chk=lambda x, A, a=a, b=b: x % A == 0 or not (x % a == 0 and x % b == 0),
                 disp=f"ДЕЛ(x, A) ∨ (ДЕЛ(x, {a}) → ¬ДЕЛ(x, {b}))", want="max", what="натурального числа A",
                 expl=f"Импликация ДЕЛ(x, {a}) → ¬ДЕЛ(x, {b}) ложна, только если x делится и на {a}, и на {b}, то есть на НОК({a}, {b}) = {m}. "
                      f"Тогда должно выполняться ДЕЛ(x, A) для каждого кратного {m}, в том числе для x = {m}: A — делитель {m}. Наибольшее A = {m}.")
        return t, m
    # imp_imp: ДЕЛ(x, A) → (ДЕЛ(x, a) → ДЕЛ(x, b)), наименьшее A: b | НОК(A, a)
    if b % a == 0 or a % b == 0:
        return None
    need = b // gcd(a, b)
    ans = min(A for A in range(1, 1001) if _lcm(A, a) % b == 0)
    if ans < 2 or ans * a > 5000:
        return None
    t = dict(ty=1, f=f"(x % A == 0) <= ((x % {a} == 0) <= (x % {b} == 0))", chk=lambda x, A, a=a, b=b: not (x % A == 0 and x % a == 0 and x % b != 0),
             disp=f"ДЕЛ(x, A) → (ДЕЛ(x, {a}) → ДЕЛ(x, {b}))", want="min", what="натурального числа A",
             expl=f"Выражение ложно, когда x делится на A и на {a}, но не делится на {b}. Чтобы такого x не было, любое общее кратное A и {a} "
                  f"должно делиться на {b}, то есть {b} | НОК(A, {a}). Для этого A должно делиться на {b} / НОД({a}, {b}) = {need} "
                  f"с учётом общих множителей; наименьшее подходящее A = {ans}.")
    return t, ans


def _ty2(r):
    a, b = r.sample(range(5, 64), 2)
    k = r.choice(["B1", "B2", "B3"])
    if k == "B1":
        v = a & ~b
        if v in (0, a):
            return None
        t = dict(ty=2, f=f"(x & {a} != 0) <= ((x & {b} == 0) <= (x & A != 0))", chk=lambda x, A, a=a, b=b: not ((x & a) and not (x & b) and not (x & A)),
                 disp=f"(x & {a} ≠ 0) → ((x & {b} = 0) → (x & A ≠ 0))", want="min", what="неотрицательного целого числа A",
                 expl=f"{a} = {_bin(a)}₂, {b} = {_bin(b)}₂. Выражение ложно, если x имеет хотя бы один бит из {a}, ни одного бита из {b} и ни одного бита из A. "
                      f"Биты {a}, не входящие в {b}: {_bin(v)}₂ = {v}. Чтобы ложных случаев не было, A должно содержать все эти биты: A & {v} = {v}, наименьшее A = {v}.")
        return t, v
    if k == "B2":
        v = a & b
        if v == 0:
            return None
        t = dict(ty=2, f=f"((x & {a} == 0) or (x & {b} == 0)) <= (x & A == 0)", chk=lambda x, A, a=a, b=b: not ((x & a == 0 or x & b == 0) and (x & A)),
                 disp=f"((x & {a} = 0) ∨ (x & {b} = 0)) → (x & A = 0)", want="max", what="неотрицательного целого числа A",
                 expl=f"{a} = {_bin(a)}₂, {b} = {_bin(b)}₂; их общие биты: {_bin(v)}₂ = {v}. Если A содержит бит 2^k не из {v}, то x = 2^k не пересекается "
                      f"хотя бы с одним из чисел {a}, {b} — посылка истинна, а x & A ≠ 0, выражение ложно. Если A ⊆ {v} и x & A ≠ 0, то x пересекается "
                      f"и с {a}, и с {b}, посылка ложна. Наибольшее A = {v}.")
        return t, v
    v = b & ~a
    if v in (0, b):
        return None
    t = dict(ty=2, f=f"(x & {a} == 0) <= ((x & {b} != 0) <= (x & A != 0))", chk=lambda x, A, a=a, b=b: not (x & a == 0 and x & b and not x & A),
             disp=f"(x & {a} = 0) → ((x & {b} ≠ 0) → (x & A ≠ 0))", want="min", what="неотрицательного целого числа A",
             expl=f"{a} = {_bin(a)}₂, {b} = {_bin(b)}₂. Выражение ложно, если у x нет битов из {a}, есть хотя бы один бит из {b} и нет битов из A. "
                  f"Биты {b}, не входящие в {a}: {_bin(v)}₂ = {v}. A должно включать все эти биты: A & {v} = {v}, наименьшее A = {v}.")
    return t, v


_SEGD = {"seg1": ("(x ∈ P) → (((x ∈ Q) ∧ ¬(x ∈ A)) → ¬(x ∈ P))", "min",
                  "Выражение ложно, только если x ∈ P, x ∈ Q и x ∉ A. Значит, A должен покрывать пересечение P ∩ Q."),
         "seg2": ("¬(x ∈ A) → ((x ∈ P) ≡ (x ∈ Q))", "min",
                  "Выражение ложно, если x ∉ A и x принадлежит ровно одному из отрезков P, Q. Значит, A должен покрывать все такие точки; так как A — один "
                  "отрезок, он покрывает и всё, что лежит между ними."),
         "seg3": ("((x ∈ A) → (x ∈ P)) ∨ (x ∈ Q)", "max",
                  "Выражение ложно, если x ∈ A, x ∉ P и x ∉ Q. Значит, A должен целиком лежать в объединении P ∪ Q (в одном его сплошном куске)."),
         "seg4": ("(x ∈ Q) → ((x ∈ A) ∨ (x ∈ P))", "min",
                  "Выражение ложно, только если x ∈ Q, x ∉ P и x ∉ A. Значит, A должен покрывать часть Q, не покрытую отрезком P (рисунок помогает её увидеть)."),
         "seg5": ("(x ∈ P) → ((x ∈ Q) ≡ (x ∈ A))", "max",
                  "Выражение ложно, если x ∈ P и принадлежность x отрезкам Q и A различается. Значит, внутри P отрезок A должен совпадать с Q, а за пределами P "
                  "может быть любым — ищем самый длинный такой отрезок.")}


def _ty3(r):
    kind = r.choice(sorted(_SEGD))
    p0 = r.randint(2, 50)
    p1 = p0 + r.randint(8, 40)
    q0 = r.randint(2, 60)
    q1 = q0 + r.randint(8, 40)
    if len({p0, p1, q0, q1}) < 4 or max(p1, q1) > 95:
        return None
    disp, want, ex = _SEGD[kind]
    t = dict(ty=3, P=(p0, p1), Q=(q0, q1), kind=kind, want=want, disp=disp, expl=ex)
    try:
        v = solve.raw(t) if hasattr(solve, "raw") else solve(t)
    except (ValueError, AssertionError):
        return None
    # тот же перебор, что в коде разбора (концы A — в концах P и Q, x с шагом 0,25): ответы должны совпасть
    P, Q = t["P"], t["Q"]

    def F(x, A):
        p, q, a = P[0] <= x <= P[1], Q[0] <= x <= Q[1], A[0] <= x <= A[1]
        return {"seg1": (not p) or not (q and not a), "seg2": a or (p == q), "seg3": (not a) or p or q,
                "seg4": (not q) or a or p, "seg5": (not p) or (q == a)}[kind]
    ends = sorted(set(P + Q))
    xs = [i / 4 for i in range(0, 400)]
    ok = [b - a for a in ends for b in ends if a <= b and all(F(x, (a, b)) for x in xs)]
    if not ok or (min(ok) if want == "min" else max(ok)) != v or v == 0:
        return None
    t["expl"] = ex + f" {'Наименьшая' if want == 'min' else 'Наибольшая'} длина A равна {v}."
    return t, v


def _ty4(r):
    k = r.choice(["lin", "sum", "prod", "low"])
    if k == "lin":
        a, b = r.randint(1, 5), r.randint(1, 5)
        C = r.randint(20, 90)
        sols = [(x, y) for x in range(0, 61) for y in range(0, 61) if a * x + b * y == C]
        if not sols or a == b:
            return None
        v = max(min(x, y) for x, y in sols) + 1
        ax = "x" if a == 1 else f"{a}x"
        by = "y" if b == 1 else f"{b}y"
        t = dict(ty=4, f=f"({a} * x + {b} * y != {C}) or (A > x) or (A > y)", chk=lambda x, y, A, a=a, b=b, C=C: a * x + b * y != C or A > x or A > y,
                 disp=f"({ax} + {by} ≠ {C}) ∨ (A > x) ∨ (A > y)", want="min",
                 expl=f"Выражение ложно, если {ax} + {by} = {C} и одновременно x ≥ A и y ≥ A. Среди неотрицательных целых решений уравнения наибольшее "
                      f"значение min(x, y) равно {v - 1}. Чтобы этот случай не давал ложь, нужно A > {v - 1}, наименьшее A = {v}.")
        return t, v
    if k == "sum":
        kk = r.randint(2, 4)
        M = r.randint(10, 40)
        v = M + kk * M + 1
        t = dict(ty=4, f=f"(x + {kk} * y < A) or (y > x) or (x > {M})", chk=lambda x, y, A, kk=kk, M=M: x + kk * y < A or y > x or x > M,
                 disp=f"(x + {kk}y < A) ∨ (y > x) ∨ (x > {M})", want="min",
                 expl=f"Выражение ложно, если x + {kk}y ≥ A, y ≤ x и x ≤ {M}. При таких x, y наибольшее значение x + {kk}y = {M} + {kk}·{M} = {v - 1} "
                      f"(x = y = {M}). Чтобы ложных случаев не было, нужно A > {v - 1}, наименьшее A = {v}.")
        return t, v
    if k == "prod":
        S = r.randint(10, 26)
        v = (S // 2) * (S - S // 2) + 1
        t = dict(ty=4, f=f"(x * y < A) or (x + y != {S})", chk=lambda x, y, A, S=S: x * y < A or x + y != S,
                 disp=f"(x · y < A) ∨ (x + y ≠ {S})", want="min",
                 expl=f"Выражение ложно, если x + y = {S} и x · y ≥ A. При x + y = {S} произведение наибольшее, когда x и y как можно ближе друг к другу: "
                      f"{S // 2} · {S - S // 2} = {v - 1}. Значит, нужно A > {v - 1}, наименьшее A = {v}.")
        return t, v
    a, b = r.randint(1, 4), r.randint(1, 4)
    C = r.randint(30, 150)
    v = C // (a + b) + 1
    if v > 60:
        return None
    ax = "x" if a == 1 else f"{a}x"
    by = "y" if b == 1 else f"{b}y"
    t = dict(ty=4, f=f"(x < A) or (y < A) or ({a} * x + {b} * y > {C})", chk=lambda x, y, A, a=a, b=b, C=C: x < A or y < A or a * x + b * y > C,
             disp=f"(x < A) ∨ (y < A) ∨ ({ax} + {by} > {C})", want="min",
             expl=f"Выражение ложно, если x ≥ A, y ≥ A и {ax} + {by} ≤ {C}. Худший случай — x = y = A: ({a} + {b})·A ≤ {C}, то есть A ≤ {C // (a + b)}. "
                  f"Чтобы ложных случаев не было, нужно ({a} + {b})·A > {C}, наименьшее A = {v}.")
    return t, v


def _wrap(fn):
    def mk(r):
        res = fn(r)
        if not res:
            return None
        t, v = res
        t["_want"] = v
        return t
    mk.__name__ = fn.__name__
    return mk


def _accept(t, a):
    return a == str(t.pop("_want", a))


gen.extend(sys.modules[__name__], [_wrap(_ty1), _wrap(_ty2), _wrap(_ty3), _wrap(_ty4), _wrap(_ty3)], 300, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
