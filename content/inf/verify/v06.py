"""№6 — исполнитель Черепаха: точки с целыми координатами внутри фигур."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 6
TY = {1: "Черепаха: одна фигура", 2: "Черепаха: две фигуры (объединение, пересечение, разность)",
      3: "Черепаха: многоугольник сложной формы"}


def rect(a, b):
    return ("rep", 2, [("fd", a), ("rt", 90), ("fd", b), ("rt", 90)])


TASKS = [
    dict(ty=1, prog=[rect(9, 14)], q="union"),
    dict(ty=1, prog=[("rep", 4, [("fd", 13), ("lt", 90)])], q="strict"),
    dict(ty=2, prog=[rect(10, 20), ("up",), ("fd", 4), ("rt", 90), ("fd", 6), ("lt", 90), ("down",), rect(15, 8)], q="union"),
    dict(ty=2, prog=[rect(10, 20), ("up",), ("fd", 4), ("rt", 90), ("fd", 6), ("lt", 90), ("down",), rect(15, 8)], q="inter"),
    dict(ty=2, prog=[rect(12, 18), ("up",), ("bk", 3), ("rt", 90), ("fd", 5), ("lt", 90), ("down",), rect(9, 20)], q="union_strict"),
    dict(ty=2, prog=[("rep", 4, [("fd", 16), ("rt", 90)]), ("up",), ("fd", 4), ("rt", 90), ("fd", 3), ("lt", 90), ("down",), rect(6, 9)], q="diff"),
    dict(ty=1, prog=[("fd", 8), ("rt", 90), ("fd", 4), ("rt", 90), ("fd", 4), ("lt", 90), ("fd", 6), ("rt", 90), ("fd", 4), ("rt", 90), ("fd", 10)], q="union"),
    dict(ty=2, prog=[rect(11, 7), ("up",), ("fd", 5), ("rt", 90), ("fd", 3), ("lt", 90), ("down",), rect(11, 7)], q="lines"),
    dict(ty=2, prog=[("rep", 2, [("fd", 20), ("rt", 90), ("fd", 5), ("rt", 90)]), ("up",), ("fd", 7), ("lt", 90), ("fd", 6), ("rt", 90), ("down",), ("rep", 2, [("fd", 5), ("rt", 90), ("fd", 17), ("rt", 90)])], q="union"),
    dict(ty=3, prog=[("rep", 2, [("fd", 6), ("rt", 90), ("fd", 4), ("lt", 90)]), ("rt", 180), ("fd", 12), ("rt", 90), ("fd", 8)], q="strict"),
    dict(ty=3, prog=[("fd", 10), ("rt", 90), ("fd", 3), ("rt", 90), ("fd", 6), ("lt", 90), ("fd", 4), ("lt", 90), ("fd", 6), ("rt", 90), ("fd", 3), ("rt", 90), ("fd", 10), ("rt", 90), ("fd", 10)], q="union"),
    dict(ty=2, prog=[rect(4, 16), ("up",), ("bk", 6), ("rt", 90), ("fd", 6), ("lt", 90), ("down",), rect(16, 4)], q="xor"),
    dict(ty=2, prog=[("rep", 4, [("fd", 12), ("lt", 90)]), ("up",), ("fd", 5), ("lt", 90), ("fd", 7), ("rt", 90), ("down",), rect(9, 14)], q="inter"),
    dict(ty=2, prog=[rect(8, 13), ("up",), ("fd", 3), ("rt", 90), ("fd", 4), ("lt", 90), ("down",), ("rep", 4, [("fd", 9), ("rt", 90)])], q="lines"),
]

RU = {"fd": "Вперёд", "bk": "Назад", "rt": "Направо", "lt": "Налево"}


def prog_text(prog):
    out = []
    for c in prog:
        if c[0] == "rep":
            out.append(f"Повтори {c[1]} [{prog_text(c[2])}]")
        elif c[0] == "up":
            out.append("Поднять хвост")
        elif c[0] == "down":
            out.append("Опустить хвост")
        else:
            out.append(f"{RU[c[0]]} {c[1]}")
    return " ".join(out)


def prog_py(prog, ind="    " * 0):
    lines = []
    for c in prog:
        if c[0] == "rep":
            lines.append(f"{ind}for _ in range({c[1]}):")
            lines += prog_py(c[2], ind + "    ")
        elif c[0] in ("up", "down"):
            lines.append(f"{ind}{c[0]}()")
        else:
            lines.append(f"{ind}{c[0]}({c[1]})")
    return lines


ASK = {
    "union": "Определите, сколько точек с целочисленными координатами будут находиться внутри области, ограниченной линиями, "
             "заданными алгоритмом (если фигур несколько — внутри их объединения). Точки на линиях также учитывать.",
    "strict": "Определите, сколько точек с целочисленными координатами будут находиться внутри области, ограниченной линией, "
              "заданной алгоритмом. Точки на линии учитывать не следует.",
    "inter": "Определите, сколько точек с целочисленными координатами будут находиться внутри пересечения фигур, ограниченных "
             "заданными алгоритмом линиями. Точки на линиях также учитывать.",
    "union_strict": "Определите, сколько точек с целочисленными координатами будут находиться внутри объединения фигур, "
                    "ограниченных заданными алгоритмом линиями, и при этом не лежать ни на одной из нарисованных линий.",
    "diff": "Определите, сколько точек с целочисленными координатами находятся внутри первой нарисованной фигуры или на её границе, "
            "но не принадлежат второй фигуре (ни её внутренней области, ни её границе).",
    "xor": "Определите, сколько точек с целочисленными координатами принадлежат ровно одной из двух нарисованных фигур "
           "(фигура включает свою границу; точки, принадлежащие обеим фигурам, не учитывать).",
    "lines": "Определите, сколько точек с целочисленными координатами лежат на нарисованных линиях (точку пересечения линий считать один раз).",
}

HELPERS = '''x, y, dx, dy = 0, 0, 0, 1      # Черепаха в (0, 0), смотрит вверх (вдоль оси Y)
pen = True
figs, cur = [], [(0, 0)]

def fd(n):
    global x, y
    x, y = x + dx * n, y + dy * n
    if pen:
        cur.append((x, y))

def bk(n):
    fd(-n)

def rt(a):
    global dx, dy
    for _ in range(a // 90):
        dx, dy = dy, -dx

def lt(a):
    rt(360 - a)

def up():
    global pen, cur
    pen = False
    if len(cur) > 1:
        figs.append(cur)
    cur = []

def down():
    global pen, cur
    pen, cur = True, [(x, y)]

def on_border(px, py, poly):
    for (x1, y1), (x2, y2) in zip(poly, poly[1:]):
        if (x2 - x1) * (py - y1) == (y2 - y1) * (px - x1) and \\
                min(x1, x2) <= px <= max(x1, x2) and min(y1, y2) <= py <= max(y1, y2):
            return True
    return False

def inside(px, py, poly):        # строго внутри (луч вправо)
    res = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:]):
        if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
            res = not res
    return res

def belongs(px, py, poly):       # внутри или на границе
    return on_border(px, py, poly) or inside(px, py, poly)
'''

COUNT = {
    "union": "cnt = sum(1 for p in pts if any(belongs(*p, f) for f in figs))",
    "strict": "cnt = sum(1 for p in pts if inside(*p, figs[0]) and not on_border(*p, figs[0]))",
    "inter": "cnt = sum(1 for p in pts if all(belongs(*p, f) for f in figs))",
    "union_strict": "cnt = sum(1 for p in pts if any(belongs(*p, f) for f in figs) and not any(on_border(*p, f) for f in figs))",
    "diff": "cnt = sum(1 for p in pts if belongs(*p, figs[0]) and not belongs(*p, figs[1]))",
    "lines": "cnt = sum(1 for p in pts if any(on_border(*p, f) for f in figs))",
    "xor": "cnt = sum(1 for p in pts if belongs(*p, figs[0]) != belongs(*p, figs[1]))",
}


def render(t):
    text = ("Исполнитель Черепаха действует на плоскости с декартовой системой координат. В начальный момент Черепаха находится "
            "в начале координат, её голова направлена вдоль положительного направления оси ординат, хвост опущен. При опущенном "
            "хвосте Черепаха оставляет на поле след в виде линии. Черепаха выполняет команды: Вперёд n (перемещается на n единиц "
            "в направлении головы), Назад n (перемещается на n единиц в противоположном голове направлении), Направо m и Налево m "
            "(поворот на m градусов по и против часовой стрелки), Поднять хвост, Опустить хвост. Запись Повтори k [Команда1 "
            "Команда2 … КомандаS] означает, что последовательность команд в скобках повторится k раз.\n\n"
            f"Черепахе был дан для исполнения следующий алгоритм:\n\n{prog_text(t['prog'])}\n\n{ASK[t['q']]}")
    code = (HELPERS + "\n# программа Черепахи\n" + "\n".join(prog_py(t["prog"])) + "\nup()\n\n"
            "xs = [p[0] for f in figs for p in f]\nys = [p[1] for f in figs for p in f]\n"
            "pts = [(a, b) for a in range(min(xs), max(xs) + 1) for b in range(min(ys), max(ys) + 1)]\n"
            + COUNT[t["q"]] + "\nprint(cnt)\n")
    expl = ("1. Выполняем алгоритм «на бумаге» (или на компьютере в модуле turtle): Черепаха стартует в (0, 0) и смотрит вверх, "
            "поэтому «Вперёд» сначала увеличивает y, а «Направо 90» поворачивает её вдоль оси X.\n"
            f"2. Записываем координаты вершин каждой нарисованной фигуры: {describe(t)}.\n"
            "3. Для прямоугольника со сторонами a и b, параллельными осям, точек внутри вместе с границей (a + 1)·(b + 1), строго "
            "внутри (a − 1)·(b − 1); для объединения пользуемся формулой включений-исключений, для сложных фигур — перебором точек.\n"
            "4. Программа ниже моделирует движение Черепахи, запоминает вершины фигур и проверяет каждую целую точку.")
    return text, expl, code


def trace(prog):
    """Независимое моделирование: список фигур (списков вершин)."""
    st = dict(x=0, y=0, d=0, pen=True)  # d: 0 — вверх, 1 — вправо, 2 — вниз, 3 — влево
    figs, cur = [], [(0, 0)]
    V = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    def run(p):
        nonlocal cur
        for c in p:
            if c[0] == "rep":
                for _ in range(c[1]):
                    run(c[2])
            elif c[0] in ("fd", "bk"):
                n = c[1] if c[0] == "fd" else -c[1]
                st["x"] += V[st["d"]][0] * n
                st["y"] += V[st["d"]][1] * n
                if st["pen"]:
                    cur.append((st["x"], st["y"]))
            elif c[0] == "rt":
                st["d"] = (st["d"] + c[1] // 90) % 4
            elif c[0] == "lt":
                st["d"] = (st["d"] - c[1] // 90) % 4
            elif c[0] == "up":
                st["pen"] = False
                if len(cur) > 1:
                    figs.append(cur)
                cur = []
            elif c[0] == "down":
                st["pen"] = True
                cur = [(st["x"], st["y"])]
    run(prog)
    if len(cur) > 1:
        figs.append(cur)
    for f in figs:
        assert f[0] == f[-1], "фигура не замкнута"
    return figs


def describe(t):
    out = []
    for i, f in enumerate(trace(t["prog"])):
        vs = []
        for p in f[:-1]:
            if not vs or vs[-1] != p:
                vs.append(p)
        # убираем вершины на прямой
        clean = [p for k, p in enumerate(vs) if not (
            (vs[k - 1][0] == p[0] == vs[(k + 1) % len(vs)][0]) or (vs[k - 1][1] == p[1] == vs[(k + 1) % len(vs)][1]))]
        out.append(f"фигура {i + 1}: " + ", ".join(f"({a}; {b})" for a, b in clean))
    return "; ".join(out)


def classify(px, py, poly):
    """2 — на границе, 1 — строго внутри, 0 — снаружи (через число оборотов)."""
    for (x1, y1), (x2, y2) in zip(poly, poly[1:]):
        if x1 == x2 == px and min(y1, y2) <= py <= max(y1, y2):
            return 2
        if y1 == y2 == py and min(x1, x2) <= px <= max(x1, x2):
            return 2
    wn = 0
    for (x1, y1), (x2, y2) in zip(poly, poly[1:]):
        if x1 == x2 and x1 > px:  # вертикальное ребро справа
            if y1 <= py < y2:
                wn += 1
            elif y2 <= py < y1:
                wn -= 1
    return 1 if wn else 0


def solve(t):
    figs = trace(t["prog"])
    xs = [p[0] for f in figs for p in f]
    ys = [p[1] for f in figs for p in f]
    q = t["q"]
    cnt = 0
    for a in range(min(xs) - 1, max(xs) + 2):
        for b in range(min(ys) - 1, max(ys) + 2):
            c = [classify(a, b, f) for f in figs]
            ok = {"union": any(c), "strict": c[0] == 1, "inter": all(c),
                  "union_strict": any(c) and 2 not in c, "diff": c[0] > 0 and c[1] == 0 if len(c) > 1 else False,
                  "lines": 2 in c, "xor": len(c) == 2 and (c[0] > 0) != (c[1] > 0)}[q]
            cnt += ok
    return cnt


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = "по образцу демоверсии КЕГЭ ФИПИ 2026, №6 (исполнитель Черепаха)"


def _shape(r, big=20):
    """Замкнутая фигура со сторонами по осям: прямоугольник «Повтори 2 […]» или квадрат «Повтори 4 […]», повороты направо или налево."""
    turn = r.choice(["rt", "rt", "lt"])
    if r.random() < 0.3:
        a = r.randint(4, big)
        return [("rep", 4, [("fd", a), (turn, 90)])]
    a, b = r.randint(3, big), r.randint(3, big)
    if a == b:
        b += 1
    return [("rep", 2, [("fd", a), (turn, 90), ("fd", b), (turn, 90)])]


def _ty1(r):
    return dict(ty=1, prog=_shape(r, 24), q=r.choice(["union", "strict"]))


def _ty2(r):
    s1, s2 = _shape(r), _shape(r)
    mv = [("up",), (r.choice(["fd", "bk"]), r.randint(1, 9))]
    t1 = r.choice(["rt", "lt"])
    mv += [(t1, 90), ("fd", r.randint(1, 9)), ("lt" if t1 == "rt" else "rt", 90), ("down",)]
    return dict(ty=2, prog=s1 + mv + s2, q=r.choice(["union", "inter", "union_strict", "diff", "xor", "lines", "inter"]))


def _ty3(r):
    k = r.randint(2, 4)
    hs = [r.randint(2, 14) for _ in range(k)]
    ws = [r.randint(2, 9) for _ in range(k)]
    if any(hs[i] == hs[i + 1] for i in range(k - 1)):
        return None
    prog = [("fd", hs[0]), ("rt", 90), ("fd", ws[0])]
    for i in range(1, k):
        d = hs[i] - hs[i - 1]
        if d > 0:
            prog += [("lt", 90), ("fd", d), ("rt", 90)]
        else:
            prog += [("rt", 90), ("fd", -d), ("lt", 90)]
        prog.append(("fd", ws[i]))
    prog += [("rt", 90), ("fd", hs[-1]), ("rt", 90), ("fd", sum(ws))]
    return dict(ty=3, prog=prog, q=r.choice(["union", "strict"]))


def _accept(t, a):
    figs = trace(t["prog"])
    if any(f[0] != f[-1] for f in figs):     # каждая фигура замкнута
        return False
    if t["q"] in ("inter", "diff", "xor", "union_strict") and len(figs) == 2:
        c = solve.raw({**t, "q": "inter"}) if hasattr(solve, "raw") else solve({**t, "q": "inter"})
        u = solve.raw({**t, "q": "union"}) if hasattr(solve, "raw") else solve({**t, "q": "union"})
        f1 = solve.raw({**t, "q": "diff"}) if hasattr(solve, "raw") else solve({**t, "q": "diff"})
        if c == 0 or c == u or f1 == 0:     # фигуры по-настоящему пересекаются, ни одна не внутри другой целиком
            return False
    return int(a) > 0


gen.extend(sys.modules[__name__], [_ty1, _ty2, _ty3, _ty2, _ty3], 300, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
