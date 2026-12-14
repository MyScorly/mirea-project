"""Общие игры для заданий 19–21 и независимый решатель (минимакс с глубиной выигрыша)."""
from functools import lru_cache

# kind: "inc1" — одна куча, ходы увеличивают; "dec1" — одна куча, ходы уменьшают; "inc2" — две кучи, ход в любую кучу
GAMES = {
    "G1": dict(kind="inc1", ops=["+1", "+4", "*3"], W=71, lo=1, hi=70),
    "G2": dict(kind="inc1", ops=["+2", "*2"], W=45, lo=1, hi=44),
    "G3": dict(kind="inc1", ops=["+1", "+3", "*2"], W=97, lo=1, hi=96),
    "G4": dict(kind="dec1", ops=["-2", "-5", "//3"], W=25, lo=26, hi=300),
    "G5": dict(kind="inc2", ops=["+1", "*2"], W=77, first=7, lo=1, hi=69),
    "G6": dict(kind="inc2", ops=["+2", "*2"], W=86, first=9, lo=1, hi=76),
    "G7": dict(kind="inc2", ops=["+1", "*3"], W=60, first=5, lo=1, hi=54),
    "G8": dict(kind="dec1", ops=["-1", "-4", "/2"], W=18, lo=19, hi=200),
    "G9": dict(kind="inc2", ops=["+1", "*2"], W=51, first=4, lo=1, hi=46),
    "G10": dict(kind="inc1", ops=["+1", "+2", "*2"], W=53, lo=1, hi=52),
    # v135: новые игры
    "G11": dict(kind="inc1", ops=["+1", "+5", "*3"], W=80, lo=1, hi=79),
    "G12": dict(kind="inc1", ops=["+2", "+3", "*2"], W=61, lo=1, hi=60),
    "G13": dict(kind="inc2", ops=["+1", "*3"], W=72, first=8, lo=1, hi=63),
    "G14": dict(kind="inc2", ops=["+2", "*2"], W=97, first=11, lo=1, hi=85),
    "G15": dict(kind="dec1", ops=["-3", "-4", "//2"], W=30, lo=31, hi=300),
    "G16": dict(kind="inc1", ops=["+1", "*4"], W=100, lo=1, hi=99),
    "G17": dict(kind="dec1", ops=["-1", "-3", "//3"], W=20, lo=21, hi=300),
}

OPS_RU = {"+1": "добавить в кучу один камень", "+2": "добавить в кучу два камня", "+3": "добавить в кучу три камня",
          "+4": "добавить в кучу четыре камня", "+5": "добавить в кучу пять камней",
          "*4": "увеличить количество камней в куче в четыре раза", "-3": "убрать из кучи три камня",
          "//2": "уменьшить количество камней в куче в два раза (количество камней, полученное при делении, округляется до меньшего)", "*2": "увеличить количество камней в куче в два раза",
          "*3": "увеличить количество камней в куче в три раза", "-1": "убрать из кучи один камень", "-2": "убрать из кучи два камня",
          "-5": "убрать из кучи пять камней", "-4": "убрать из кучи четыре камня",
          "//3": "уменьшить количество камней в куче в три раза (количество камней, полученное при делении, округляется до меньшего)",
          "/2": "уменьшить количество камней в куче в два раза, если количество камней в куче чётно"}


def apply(op, s):
    if op[0] == "+":
        return s + int(op[1:])
    if op[0] == "*":
        return s * int(op[1:])
    if op.startswith("//"):
        return s // int(op[2:])
    if op[0] == "/":
        return s // 2 if s % 2 == 0 else None
    return s - int(op[1:])


def moves(g, pos):
    out = []
    if g["kind"] == "inc2":
        a, b = pos
        for op in g["ops"]:
            out.append((apply(op, a), b))
            out.append((a, apply(op, b)))
        return out
    for op in g["ops"]:
        v = apply(op, pos)
        if v is not None and v >= 0:
            out.append(v)
    return out


def terminal(g, pos):
    if g["kind"] == "inc2":
        return sum(pos) >= g["W"]
    if g["kind"] == "inc1":
        return pos >= g["W"]
    return pos <= g["W"]


def start(g, s):
    return (g["first"], s) if g["kind"] == "inc2" else s


@lru_cache(None)
def _value(name, pos):
    """+k: игрок, делающий ход, выигрывает за k своих ходов; -k: проигрывает, соперник выигрывает за k своих ходов."""
    g = GAMES[name]
    ch = moves(g, pos)
    if any(terminal(g, c) for c in ch):
        return 1
    vals = [_value(name, c) for c in ch]
    neg = [-v for v in vals if v < 0]
    if neg:
        return min(neg) + 1
    return -max(vals)


def value(name, s):
    return _value(name, start(GAMES[name], s))


def ans19_demo(name):  # Петя не может выиграть за один ход, Ваня выигрывает первым ходом при любом ходе Пети
    g = GAMES[name]
    return [s for s in range(g["lo"], g["hi"] + 1) if value(name, s) == -1]


def ans19_classic(name):  # Ваня выиграл первым ходом после неудачного первого хода Пети
    g = GAMES[name]
    res = []
    for s in range(g["lo"], g["hi"] + 1):
        if any(not terminal(g, c) and _value(name, c) == 1 for c in moves(g, start(g, s))):
            res.append(s)
    return res


def ans20(name):
    g = GAMES[name]
    return [s for s in range(g["lo"], g["hi"] + 1) if value(name, s) == 2]


def ans21(name):
    g = GAMES[name]
    return [s for s in range(g["lo"], g["hi"] + 1) if value(name, s) == -2]


def _or(items):
    """v139: ходы — списком, как в демоверсии КЕГЭ 2026 («За один ход игрок может:» и пункты через «;»)."""
    items = list(items)
    return ":\n" + "\n".join(f"- {x}{';' if i < len(items) - 1 else '.'}" for i, x in enumerate(items)) + "\n"


def describe(name):
    g = GAMES[name]
    ops = g["ops"]
    lst = _or(OPS_RU[o] for o in ops)
    if g["kind"] == "inc2":
        lst2 = _or(OPS_RU[o].replace("в кучу", "в одну из куч").replace("в куче", "в одной из куч") for o in ops)
        return (f"Два игрока, Петя и Ваня, играют в следующую игру. Перед игроками лежат две кучи камней. Игроки ходят по очереди, первый ход "
                f"делает Петя. За один ход игрок может{lst2}Для того чтобы делать ходы, у каждого игрока есть неограниченное количество камней.\n"
                f"Игра завершается в тот момент, когда суммарное количество камней в кучах становится не менее {g['W']}. Победителем считается "
                f"игрок, сделавший последний ход, то есть первым получивший такую позицию, при которой в кучах будет {g['W']} или больше камней.\n"
                f"В начальный момент в первой куче было {g['first']} камней, во второй куче — S камней; {g['lo']} ≤ S ≤ {g['hi']}.\n"
                "Будем говорить, что игрок имеет выигрышную стратегию, если он может выиграть при любых ходах противника. Описать стратегию "
                "игрока — значит описать, какой ход он должен сделать в любой ситуации, которая ему может встретиться при различной игре противника.")
    if g["kind"] == "inc1":
        return (f"Два игрока, Петя и Ваня, играют в следующую игру. Перед игроками лежит куча камней. Игроки ходят по очереди, первый ход делает "
                f"Петя. За один ход игрок может{lst}Для того чтобы делать ходы, у каждого игрока есть неограниченное количество камней.\n"
                f"Игра завершается в тот момент, когда количество камней в куче становится не менее {g['W']}. Победителем считается игрок, "
                f"сделавший последний ход, то есть первым получивший кучу, в которой будет {g['W']} или больше камней.\n"
                f"В начальный момент в куче было S камней; {g['lo']} ≤ S ≤ {g['hi']}.\n"
                "Будем говорить, что игрок имеет выигрышную стратегию, если он может выиграть при любых ходах противника. Описать стратегию "
                "игрока — значит описать, какой ход он должен сделать в любой ситуации, которая ему может встретиться при различной игре противника.")
    return (f"Два игрока, Петя и Ваня, играют в следующую игру. Перед игроками лежит куча камней. Игроки ходят по очереди, первый ход делает "
            f"Петя. За один ход игрок может{lst}"
            f"Игра завершается в тот момент, когда количество камней в куче становится не более {g['W']}. Победителем считается игрок, "
            f"сделавший последний ход, то есть первым получивший кучу, в которой будет {g['W']} или меньше камней.\n"
            f"В начальный момент в куче было S камней; S ≥ {g['lo']}.\n"
            "Будем говорить, что игрок имеет выигрышную стратегию, если он может выиграть при любых ходах противника. Описать стратегию "
            "игрока — значит описать, какой ход он должен сделать в любой ситуации, которая ему может встретиться при различной игре противника.")


def code_f(name):
    """Стандартная рекурсивная функция для КЕГЭ: f(..., m) — может ли нужный игрок выиграть не более чем за m полуходов."""
    g = GAMES[name]
    W = g["W"]
    if g["kind"] == "inc2":
        ms = []
        for o in g["ops"]:
            e = o.replace("//", "// ")
            ms.append(f"f(a {o[0]} {o[1:]}, b, m - 1)".replace("a * ", "a * ").replace("a + ", "a + "))
            ms.append(f"f(a, b {o[0]} {o[1:]}, m - 1)")
        return (f"def f(a, b, m):\n    if a + b >= {W}:\n        return m % 2 == 0\n    if m == 0:\n        return False\n"
                f"    h = [{', '.join(ms)}]\n    return any(h) if m % 2 != 0 else all(h)\n")
    if g["kind"] == "inc1":
        ms = [f"f(s {o[0]} {o[1:]}, m - 1)" for o in g["ops"]]
        return (f"def f(s, m):\n    if s >= {W}:\n        return m % 2 == 0\n    if m == 0:\n        return False\n"
                f"    h = [{', '.join(ms)}]\n    return any(h) if m % 2 != 0 else all(h)\n")
    ms = []
    for o in g["ops"]:
        if o.startswith("//"):
            ms.append(f"f(s // {o[2:]}, m - 1)")
        elif o == "/2":
            ms.append("*([f(s // 2, m - 1)] if s % 2 == 0 else [])")
        else:
            ms.append(f"f(s - {o[1:]}, m - 1)")
    return (f"def f(s, m):\n    if s <= {W}:\n        return m % 2 == 0\n    if m == 0:\n        return False\n"
            f"    h = [{', '.join(ms)}]\n    return any(h) if m % 2 != 0 else all(h)\n")


def call(name, m):
    g = GAMES[name]
    return f"f({g['first']}, s, {m})" if g["kind"] == "inc2" else f"f(s, {m})"


def rng(name):
    g = GAMES[name]
    return f"range({g['lo']}, {g['hi'] + 1})"


SIGN = {"+": "+", "*": "×", "-": "−", "/": "÷"}


def label(op):
    if op.startswith("//"):
        return "÷" + op[2:]
    return SIGN[op[0]] + op[1:]


def labeled_moves(g, pos):
    out = []
    if g["kind"] == "inc2":
        a, b = pos
        for op in g["ops"]:
            out.append((f"{label(op)} в первую кучу", (apply(op, a), b)))
            out.append((f"{label(op)} во вторую кучу", (a, apply(op, b))))
        return out
    for op in g["ops"]:
        v = apply(op, pos)
        if v is not None and v >= 0:
            out.append((label(op), v))
    return out


def fmt(g, pos):
    return f"({pos[0]}, {pos[1]})" if g["kind"] == "inc2" else str(pos)


def win_move(name, pos):
    g = GAMES[name]
    for lab, c in labeled_moves(g, pos):
        if terminal(g, c):
            return lab, c
    return None


def move_to_value(name, pos, v):
    g = GAMES[name]
    for lab, c in labeled_moves(g, pos):
        if not terminal(g, c) and _value(name, c) == v:
            return lab, c
    return None


def moves_code(name):
    """Функции moves/terminal для решения на Python (используются в № 19 «неудачный ход»)."""
    g = GAMES[name]
    if g["kind"] == "inc2":
        ms = []
        for o in g["ops"]:
            ms.append(f"(a {o[0]} {o[1:]}, b)")
            ms.append(f"(a, b {o[0]} {o[1:]})")
        return (f"def moves(p):\n    a, b = p\n    return [{', '.join(ms)}]\n\ndef end(p):\n    return sum(p) >= {g['W']}\n")
    if g["kind"] == "inc1":
        ms = [f"s {o[0]} {o[1:]}" for o in g["ops"]]
        return f"def moves(s):\n    return [{', '.join(ms)}]\n\ndef end(s):\n    return s >= {g['W']}\n"
    ms = []
    for o in g["ops"]:
        if o.startswith("//"):
            ms.append(f"s // {o[2:]}")
        elif o == "/2":
            ms.append("*([s // 2] if s % 2 == 0 else [])")
        else:
            ms.append(f"s - {o[1:]}")
    return f"def moves(s):\n    return [{', '.join(ms)}]\n\ndef end(s):\n    return s <= {g['W']}\n"


# ---------- v138: сгенерированные игры для аналогов №19–21 ----------
def _valid(name):
    try:
        a = ans19_demo(name)
        b = ans19_classic(name)
        c = ans20(name)
        d = ans21(name)
    except (RecursionError, KeyError):
        return False
    return bool(a) and bool(b) and len(c) >= 2 and bool(d)


def _gen_games(count=90):
    import random
    r = random.Random("inf-games-v138")
    names, seen = [], set()
    tries = 0
    while len(names) < count and tries < 20000:
        tries += 1
        kind = r.choice(["inc1", "inc1", "inc2", "inc2", "dec1"])
        if kind == "inc1":
            adds = sorted(r.sample(["+1", "+2", "+3", "+4", "+5"], r.choice([1, 2])), key=lambda o: int(o[1:]))
            ops = adds + [r.choice(["*2", "*3", "*4"])]
            W = r.randint(30, 140)
            g = dict(kind="inc1", ops=ops, W=W, lo=1, hi=W - 1)
        elif kind == "inc2":
            ops = [r.choice(["+1", "+2", "+3"]), r.choice(["*2", "*3"])]
            W = r.randint(40, 120)
            first = r.randint(3, 15)
            g = dict(kind="inc2", ops=ops, W=W, first=first, lo=1, hi=W - first - 1)
        else:
            subs = sorted(r.sample(["-1", "-2", "-3", "-4", "-5"], 2), key=lambda o: int(o[1:]))
            ops = subs + [r.choice(["//2", "//3", "/2"])]
            W = r.randint(10, 40)
            g = dict(kind="dec1", ops=ops, W=W, lo=W + 1, hi=300)
        key = repr(sorted(g.items()))
        if key in seen:
            continue
        seen.add(key)
        name = f"N{len(names) + 1}"
        GAMES[name] = g
        _value.cache_clear()
        if _valid(name):
            names.append(name)
        else:
            del GAMES[name]
    return names


NEW_GAMES = _gen_games()
