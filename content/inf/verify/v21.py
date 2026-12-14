"""№21 — теория игр: выигрыш Вани первым или вторым ходом."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import games as G  # noqa: E402
from common import main  # noqa: E402

N = 21
TY = {1: "Игра: Ваня выигрывает первым или вторым ходом"}

TASKS = [dict(ty=1, g=f"G{i}") for i in (1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 14, 15, 17)]


def render(t):
    name = t["g"]
    g = G.GAMES[name]
    s = G.ans21(name)[0]
    ask = ("Найдите минимальное значение S, при котором одновременно выполняются два условия:\n"
           "— у Вани есть выигрышная стратегия, позволяющая ему выиграть первым или вторым ходом при любой игре Пети;\n"
           "— у Вани нет стратегии, которая позволит ему гарантированно выиграть первым ходом.")
    pos = G.start(g, s)
    parts = []
    for lab, c in G.labeled_moves(g, pos):
        v = G._value(name, c) if not G.terminal(g, c) else None
        parts.append(f"{lab} → {G.fmt(g, c)} ({'Ваня выигрывает первым ходом' if v == 1 else 'Ваня выигрывает вторым ходом'})")
    expl = ("1. Ищем позицию, из которой каждый ход Пети ведёт либо в позицию «выигрыш за 1» для Вани, либо в позицию «выигрыш за 2» "
            "для Вани (это позиции из задания 20), причём хотя бы один ход ведёт именно в «выигрыш за 2» — иначе Ваня гарантированно "
            "выигрывал бы первым ходом.\n"
            f"2. Для S = {s}: " + "; ".join(parts) + ".\n"
            "3. В программе: f(…, 4) — Ваня выигрывает не более чем за 4 полухода (своим первым или вторым ходом), not f(…, 2) — "
            "исключаем гарантированный выигрыш первым ходом.")
    code = G.code_f(name) + f"\nprint(min(s for s in {G.rng(name)} if {G.call(name, 4)} and not {G.call(name, 2)}))\n"
    return G.describe(name) + "\n\n" + ask, expl, code


def solve(t):
    return G.ans21(t["g"])[0]


# ---------- v138: генератор аналогов (новые игры из games.NEW_GAMES) ----------
import gen  # noqa: E402

REF = "по образцу демоверсии КЕГЭ ФИПИ 2026, №21 (теория игр: выигрыш Вани первым или вторым ходом)"
_Q = list(G.NEW_GAMES)


def _mk(r):
    if not _Q:
        return None
    return dict(ty=1, g=_Q.pop(0))


gen.extend(sys.modules[__name__], [_mk], 100)

if __name__ == "__main__":
    main(sys.modules[__name__])
