"""№19 — теория игр: выигрыш за один ход."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import games as G  # noqa: E402
from common import main  # noqa: E402

N = 19
TY = {1: "Игра: Ваня выигрывает первым ходом при любом ходе Пети", 2: "Игра: Ваня выиграл после неудачного хода Пети"}

TASKS = [dict(ty=1, g="G1"), dict(ty=2, g="G2"), dict(ty=1, g="G3"), dict(ty=1, g="G4"), dict(ty=2, g="G5"),
         dict(ty=1, g="G6"), dict(ty=1, g="G7"), dict(ty=2, g="G8"), dict(ty=1, g="G9"), dict(ty=2, g="G10"),
         dict(ty=1, g="G11"), dict(ty=2, g="G14"), dict(ty=1, g="G16"), dict(ty=2, g="G17")]


def render(t):
    name = t["g"]
    g = G.GAMES[name]
    if t["ty"] == 1:
        ask = ("Укажите минимальное значение S, при котором Петя не может выиграть за один ход, но при любом ходе Пети Ваня может "
               "выиграть своим первым ходом.")
        s = G.ans19_demo(name)[0]
        pos = G.start(g, s)
        parts = []
        for lab, c in G.labeled_moves(g, pos):
            wl, wc = G.win_move(name, c)
            parts.append(f"{lab} → {G.fmt(g, c)}, Ваня отвечает {wl} → {G.fmt(g, wc)}")
        expl = ("1. Позиция, из которой игрок выигрывает одним ходом, — «выигрышная за 1». Нам нужна позиция, из которой каждый ход Пети "
                "ведёт в такую позицию (а сам Петя одним ходом выиграть не может).\n"
                f"2. Проверим S = {s} (начальная позиция {G.fmt(g, pos)}): " + "; ".join(parts) + ".\n"
                f"3. При меньших S хотя бы один ход Пети ведёт в позицию, из которой Ваня одним ходом не выигрывает (это проверяет программа).\n"
                "Стандартное решение на КЕГЭ — рекурсивная функция f(позиция, m): может ли нужный игрок выиграть не более чем за m "
                "полуходов (m нечётно — ходит «наш» игрок, достаточно одного хорошего хода; m чётно — ходит соперник, нужны все ходы).")
        code = G.code_f(name) + f"\nprint(min(s for s in {G.rng(name)} if {G.call(name, 2)}))\n"
    else:
        ask = ("Известно, что Ваня выиграл своим первым ходом после неудачного первого хода Пети. Укажите минимальное значение S, "
               "при котором такая ситуация возможна.")
        s = G.ans19_classic(name)[0]
        pos = G.start(g, s)
        lab, c = next((lab, c) for lab, c in G.labeled_moves(g, pos) if not G.terminal(g, c) and G.win_move(name, c))
        wl, wc = G.win_move(name, c)
        expl = ("1. Здесь не требуется выигрышная стратегия: достаточно, чтобы у Пети нашёлся хотя бы один «неудачный» ход, после которого "
                "Ваня выигрывает одним ходом.\n"
                f"2. При S = {s}: Петя делает ход {lab} и получает {G.fmt(g, c)}; Ваня отвечает {wl} и получает {G.fmt(g, wc)} — игра окончена.\n"
                "3. При меньших S ни один ход Пети не даёт Ване выигрыша одним ходом.\nПроверка программой:")
        start_expr = f"({g['first']}, s)" if g["kind"] == "inc2" else "s"
        code = (G.moves_code(name) + f"\nfor s in {G.rng(name)}:\n    p = {start_expr}\n"
                "    if any(not end(c) and any(end(d) for d in moves(c)) for c in moves(p)):\n        print(s)\n        break\n")
    return G.describe(name) + "\n\n" + ask, expl, code


def solve(t):
    return (G.ans19_demo if t["ty"] == 1 else G.ans19_classic)(t["g"])[0]


# ---------- v138: генератор аналогов (новые игры из games.NEW_GAMES) ----------
import gen  # noqa: E402

REF = {1: "по образцу демоверсии КЕГЭ ФИПИ 2026, №19 (теория игр)", 2: "по образцу заданий КЕГЭ, №19 (теория игр: неудачный ход Пети)"}
_Q = [(name, ty) for name in G.NEW_GAMES for ty in (1, 2)]


def _mk(r):
    if not _Q:
        return None
    name, ty = _Q.pop(0)
    return dict(ty=ty, g=name)


gen.extend(sys.modules[__name__], [_mk], 180)

if __name__ == "__main__":
    main(sys.modules[__name__])
