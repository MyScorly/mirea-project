"""№22 — параллельные процессы с зависимостями (мини-версия без файла)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main, md_table  # noqa: E402

N = 22
TY = {1: "Процессы: минимальное общее время (мини-версия без файла)", 2: "Процессы: состояние в момент времени (мини-версия без файла)",
      3: "Процессы: изменение длительности (мини-версия без файла)"}


def make(seed, n):
    r = random.Random(seed)
    procs = []
    for i in range(1, n + 1):
        k = 0 if i <= 2 else r.choice([0, 1, 1, 2, 2, 3])
        deps = sorted(r.sample(range(1, i), min(k, i - 1))) if i > 1 else []
        procs.append((i, r.randint(2, 15), deps))
    return procs


TASKS = [
    dict(ty=1, seed=1, n=11, q="total"),
    dict(ty=2, seed=2, n=12, q="done_by", T=20),
    dict(ty=3, seed=3, n=11, q="max_time_same"),
    dict(ty=1, seed=4, n=12, q="total"),
    dict(ty=2, seed=5, n=12, q="finish_of"),
    dict(ty=2, seed=6, n=11, q="running_at", T=8),
    dict(ty=3, seed=7, n=12, q="max_time_same"),
    dict(ty=1, seed=8, n=13, q="total"),
    dict(ty=1, seed=9, n=14, q="total"),
    dict(ty=2, seed=10, n=12, q="max_parallel"),
    dict(ty=2, seed=11, n=13, q="latest_start"),
    dict(ty=2, seed=12, n=13, q="done_by", T=25),
    dict(ty=3, seed=13, n=13, q="max_time_same"),
    dict(ty=3, seed=14, n=12, q="shrink"),
]


def finish_times(procs, override=None):
    """Независимый расчёт: релаксация в топологическом порядке (алгоритм Кана)."""
    t = {i: (override[1] if override and override[0] == i else d) for i, d, _ in procs}
    deps = {i: ds for i, _, ds in procs}
    indeg = {i: len(ds) for i, ds in deps.items()}
    children = {i: [] for i in deps}
    for i, ds in deps.items():
        for d in ds:
            children[d].append(i)
    start = {i: 0 for i in deps}
    queue = [i for i in deps if indeg[i] == 0]
    fin = {}
    while queue:
        v = queue.pop()
        fin[v] = start[v] + t[v]
        for c in children[v]:
            start[c] = max(start[c], fin[v])
            indeg[c] -= 1
            if indeg[c] == 0:
                queue.append(c)
    return start, fin


def target(t):
    procs = make(t["seed"], t["n"])
    if t["q"] == "finish_of":
        return procs[-1][0]
    if t["q"] == "shrink":
        # самый долгий процесс на критическом пути (его ускорение сокращает общее время)
        start, fin = finish_times(procs)
        total = max(fin.values())
        crit = [i for i, d, _ in procs if latest_finish(procs, i, total) == fin[i]]
        return max(crit, key=lambda i: (dict((a, d) for a, d, _ in procs)[i], -i))
    if t["q"] == "max_time_same":
        # процесс, не лежащий на критическом пути, с запасом
        _, fin = finish_times(procs)
        total = max(fin.values())
        for i, d, _ in reversed(procs):
            best = max_same(procs, i, total)
            if best > d:
                return i
    return None


def latest_finish(procs, i, total):
    """Самый поздний допустимый момент окончания процесса i, не сдвигающий общее время (обратный проход)."""
    dur = {a: d for a, d, _ in procs}
    kids = {a: [b for b, _, ds in procs if a in ds] for a, _, _ in procs}
    memo = {}

    def lf(v):
        if v not in memo:
            memo[v] = min((lf(c) - dur[c] for c in kids[v]), default=total)
        return memo[v]
    return lf(i)


def max_same(procs, i, total):
    best = None
    for x in range(1, 200):
        if max(finish_times(procs, (i, x))[1].values()) == total:
            best = x
    return best


def render(t):
    procs = make(t["seed"], t["n"])
    rows = [(i, d, "; ".join(map(str, ds)) if ds else "0") for i, d, ds in procs]
    tab = md_table(["ID процесса B", "Время выполнения процесса B (мс)", "ID процесса(-ов) A"], rows)
    intro = ("В таблице (в экзамене — файл электронной таблицы; здесь — мини-версия без файла) содержится информация о взаимозависимых "
             "процессах, выполняемых вычислительной системой. Процесс B может начаться только после завершения всех процессов A, от "
             "которых он зависит (если зависимостей нет, в столбце записан 0). Количество процессов, выполняемых одновременно, не ограничено; "
             "каждый процесс начинается сразу, как только это становится возможным. Время переключения между процессами пренебрежимо мало.\n\n"
             f"{tab}\n\n")
    q = t["q"]
    if q == "total":
        ask = "Определите минимальное время (в мс), через которое завершится выполнение всей совокупности процессов, если все независимые процессы (без зависимостей) начинаются в момент 0."
        fin_line = "print(max(F(i) for i in t))"
    elif q == "done_by":
        ask = (f"Определите максимальное количество процессов, которые завершатся за первые {t['T']} мс (то есть закончатся в момент "
               f"времени не позднее {t['T']} мс), если все независимые процессы начинаются в момент 0.")
        fin_line = f"print(sum(1 for i in t if F(i) <= {t['T']}))"
    elif q == "finish_of":
        x = target(t)
        ask = f"Определите, в какой самый ранний момент времени (в мс) может завершиться процесс с ID {x}."
        fin_line = f"print(F({x}))"
    elif q == "running_at":
        ask = (f"Определите, сколько процессов будут выполняться в момент времени {t['T']} мс (процесс считается выполняющимся в момент T, "
               "если он начался не позднее T и завершится строго позже T).")
        fin_line = f"print(sum(1 for i in t if F(i) - t[i] <= {t['T']} < F(i)))"
    elif q == "max_parallel":
        ask = ("Определите наибольшее количество процессов, которые выполняются одновременно в какой-либо момент времени (процесс "
               "выполняется в момент T, если он начался не позднее T и завершится строго позже T).")
        fin_line = ("starts = [F(i) - t[i] for i in t]\n"
                    "print(max(sum(1 for i in t if F(i) - t[i] <= T < F(i)) for T in starts))   # максимум достигается в момент чьего-то старта")
    elif q == "latest_start":
        ask = "Определите самый поздний момент времени (в мс), в который начнётся какой-либо из процессов, если каждый процесс начинается как можно раньше."
        fin_line = "print(max(F(i) - t[i] for i in t))"
    elif q == "shrink":
        x = target(t)
        ask = (f"Время выполнения процесса с ID {x} уменьшили до 1 мс, время остальных процессов не изменилось. Определите минимальное время "
               "(в мс), через которое теперь завершится выполнение всей совокупности процессов.")
        fin_line = f"t[{x}] = 1\nprint(max(F(i) for i in t))"
    else:
        x = target(t)
        ask = (f"Какое наибольшее время выполнения (в мс) можно установить для процесса с ID {x}, чтобы минимальное время завершения всей "
               "совокупности процессов не изменилось? Время выполнения остальных процессов не меняется.")
        fin_line = (f"total = max(F(i) for i in t)\nbest = 0\nfor x in range(1, 200):\n    t[{x}] = x\n    F.cache_clear()\n"
                    f"    if max(F(i) for i in t) == total:\n        best = x\nprint(best)")
    tt = "{" + ", ".join(f"{i}: {d}" for i, d, _ in procs) + "}"
    dd = "{" + ", ".join(f"{i}: {ds}" for i, _, ds in procs) + "}"
    code = f"""from functools import lru_cache

t = {tt}      # время выполнения
deps = {dd}   # от каких процессов зависит

@lru_cache(None)
def F(i):            # самый ранний момент завершения процесса i
    return max((F(j) for j in deps[i]), default=0) + t[i]

{fin_line}
"""
    expl = ("1. Для каждого процесса вычисляем самый ранний момент окончания: F(B) = max(F(A) по всем A, от которых зависит B) + время B; "
            "у независимых процессов F = время выполнения. В электронной таблице это столбец с формулой =МАКС(…)+время.\n"
            "2. Так как параллельность не ограничена, каждый процесс выгодно начинать как можно раньше — это одновременно оптимально для всех вопросов.\n"
            "3. Дальше отвечаем на вопрос задачи по найденным моментам начала (F − время) и окончания F.")
    return intro + ask, expl, code


def solve(t):
    procs = make(t["seed"], t["n"])
    start, fin = finish_times(procs)
    q = t["q"]
    if q == "total":
        return max(fin.values())
    if q == "done_by":
        return sum(1 for v in fin.values() if v <= t["T"])
    if q == "finish_of":
        return fin[target(t)]
    if q == "running_at":
        return sum(1 for i in fin if start[i] <= t["T"] < fin[i])
    if q == "max_parallel":
        events = sorted(set(start.values()) | set(fin.values()))
        return max(sum(1 for i in fin if start[i] <= T < fin[i]) for T in events)
    if q == "latest_start":
        return max(start.values())
    if q == "shrink":
        x = target(t)
        return max(finish_times(procs, (x, 1))[1].values())
    return max_same(procs, target(t), max(fin.values()))


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу демоверсии КЕГЭ ФИПИ 2026, №22 (параллельные процессы)",
       2: "по образцу демоверсии КЕГЭ ФИПИ 2026, №22 (процессы, завершившиеся к моменту времени, и др.)",
       3: "по образцу заданий КЕГЭ, №22 (изменение длительности процесса)"}


def _mk(r):
    seed = r.randint(1000, 10 ** 6)
    n = r.randint(10, 16)
    q = r.choice(["total", "done_by", "done_by", "finish_of", "running_at", "max_parallel", "latest_start", "shrink", "max_time_same"])
    ty = {"total": 1, "shrink": 3, "max_time_same": 3}.get(q, 2)
    t = dict(ty=ty, seed=seed, n=n, q=q)
    if q in ("done_by", "running_at"):
        _, fin = finish_times(make(seed, n))
        total = max(fin.values())
        t["T"] = r.randint(max(3, total * 3 // 10), max(4, total * 7 // 10))
    if q in ("shrink", "max_time_same", "finish_of") and target(t) is None:
        return None
    return t


def _accept(t, a):
    if a in ("0", "None"):
        return False
    if t["q"] == "shrink":
        _, fin = finish_times(make(t["seed"], t["n"]))
        return int(a) < max(fin.values())
    if t["q"] == "done_by":
        return int(a) < t["n"] - 1
    return True


gen.extend(sys.modules[__name__], [_mk], 84, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
