"""№20 — теория игр: выигрыш Пети вторым ходом."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import games as G  # noqa: E402
from common import main  # noqa: E402

N = 20
TY = {1: "Игра: Петя выигрывает вторым ходом"}

TASKS = [dict(ty=1, g=f"G{i}") for i in (*range(1, 11), 11, 13, 14, 16)]


def render(t):
    name = t["g"]
    g = G.GAMES[name]
    vals = G.ans20(name)
    if len(vals) == 2:
        intro = "Найдите два таких значения S, при которых у Пети есть выигрышная стратегия, причём одновременно выполняются два условия:"
        tail = "Найденные значения запишите в ответе в порядке возрастания через пробел."
        pick = "res"
    else:
        intro = ("Найдите два наименьших значения S, при которых у Пети есть выигрышная стратегия, причём одновременно выполняются "
                 "два условия:")
        tail = "Найденные значения запишите в ответе в порядке возрастания через пробел."
        pick = "res[:2]"
    ask = (f"{intro}\n— Петя не может выиграть за один ход;\n— Петя может выиграть своим вторым ходом независимо от того, как будет "
           f"ходить Ваня.\n{tail}")
    shown = vals[:2]
    lines = []
    for s in shown:
        pos = G.start(g, s)
        lab, c = G.move_to_value(name, pos, -1)
        lines.append(f"S = {s}: Петя ходит {lab} → {G.fmt(g, c)}; из этой позиции любой ход Вани ведёт в позицию, где Петя выигрывает одним ходом")
    expl = ("1. Петя выигрывает вторым ходом, если он может первым ходом поставить Ваню в позицию, из которой любой ход Вани ведёт в "
            "позицию «выигрыш за 1» для Пети (такие позиции мы искали в задании 19).\n2. " + ";\n   ".join(lines) + ".\n"
            "3. Условие «не может выиграть за один ход» отсекает позиции, где Петя выигрывает сразу: в функции это not f(…, 1).\n"
            "Программа (f(позиция, 3) — Петя выигрывает не более чем за 3 полухода, т. е. своим первым или вторым ходом):")
    code = (G.code_f(name) + f"\nres = [s for s in {G.rng(name)} if {G.call(name, 3)} and not {G.call(name, 1)}]\nprint(*{pick})\n")
    return G.describe(name) + "\n\n" + ask, expl, code


def solve(t):
    return G.ans20(t["g"])[:2]


# ---------- v138: генератор аналогов (новые игры из games.NEW_GAMES) ----------
import gen  # noqa: E402

REF = "по образцу демоверсии КЕГЭ ФИПИ 2026, №20 (теория игр: выигрыш Пети вторым ходом)"
_Q = list(G.NEW_GAMES)


def _mk(r):
    if not _Q:
        return None
    return dict(ty=1, g=_Q.pop(0))


gen.extend(sys.modules[__name__], [_mk], 104)

if __name__ == "__main__":
    main(sys.modules[__name__])
