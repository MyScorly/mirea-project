"""v138: параметрические генераторы аналогов для банка информатики (ЕГЭ vNN.py и ОГЭ oge_vNN.py).

Каждый модуль номера в конце вызывает
    gen.extend(sys.modules[__name__], makers, target)
где makers — список функций make(r) -> словарь данных задания (тот же формат, что у ручных TASKS) или None,
r — random.Random с фиксированным зерном (строка «inf-<pref>-<N>»), поэтому при каждой пересборке получаются
одни и те же задания в одном и том же порядке: ручные задания остаются первыми (их коды IE..-0001… не меняются),
сгенерированные дописываются в конец.

Отбор аналога:
  * make(r) вернул данные, render(t) и solve(t) отработали без исключений (solve проверяет однозначность ответа там,
    где этого требует формат: одно соответствие в №1, одна перестановка в №2, однозначная расшифровка в ОГЭ №2 и т. п.);
  * если модуль рисует рисунок — figure(t) строится и check_figure(t, svg) его принимает;
  * нет дубля: нормализованный текст условия (без пробелов и регистра) и пара «скелет условия без чисел + ответ»
    ещё не встречались в номере;
  * при необходимости — свой фильтр модуля accept(t, ans).
Подтипы чередуются по кругу (makers[i % len]), поэтому аналоги разных видов идут вперемешку.

Ответ solve(t), посчитанный при отборе, запоминается (кэш по id словаря): проверка (common.verify) сравнивает его
с JSON и с выводом кода из разбора, а второй раз долгий перебор не запускается.
"""
import random
import re
import sys

from common import norm

_CACHE = {}


def rng(mod, salt=""):
    pre = getattr(mod, "PREF", "ege")
    return random.Random(f"inf-{pre}-{mod.N}-{salt}")


def _key(text):
    return re.sub(r"\s+", "", text).lower()


def _skel(text):
    return re.sub(r"\d+", "#", _key(text))


_RCACHE = {}


def cached_solve(mod):
    """Оборачивает mod.solve и mod.render: ответ и условие, найденные генератором, не пересчитываются второй раз
    в той же проверке (render у №1 перебирает все соответствия вершин)."""
    raw = mod.solve
    if not getattr(raw, "_gen", False):
        def solve(t):
            k = id(t)
            if k in _CACHE and _CACHE[k][0] is t:
                return _CACHE[k][1]
            return raw(t)
        solve._gen = True
        solve.raw = raw
        mod.solve = solve
    rraw = mod.render
    if not getattr(rraw, "_gen", False):
        def render(t):
            k = id(t)
            if k in _RCACHE and _RCACHE[k][0] is t:
                return _RCACHE[k][1]
            return rraw(t)
        render._gen = True
        render.raw = rraw
        mod.render = render


def extend(mod, makers, target, accept=None, max_tries=None, salt="", skel_limit=None):
    """Дописывает в mod.TASKS сгенерированные задания, пока их не станет target."""
    tasks = mod.TASKS
    if len(tasks) >= target:
        return
    is_open = getattr(mod, "OPEN", False)
    seen, seen_sk = set(), {}
    for t in tasks:
        text = getattr(mod.render, "raw", mod.render)(t)[0]
        seen.add(_key(text))
    r = rng(mod, salt)
    raw = None if is_open else getattr(mod.solve, "raw", mod.solve)
    rraw = getattr(mod.render, "raw", mod.render)
    fig = getattr(mod, "figure", None)
    tries = 0
    limit = max_tries or target * 60
    i = 0
    fails = {}
    while len(tasks) < target:
        tries += 1
        if tries > limit:
            raise RuntimeError(f"{mod.__name__}: генератор дал {len(tasks)} из {target} заданий за {limit} попыток; отказы: {fails}")
        mk = makers[i % len(makers)]
        i += 1
        try:
            t = mk(r)
            if t is None:
                fails[mk.__name__] = fails.get(mk.__name__, 0) + 1
                continue
            if is_open:
                if mod.check(t):
                    continue
                text = mod.render(t)[0]
                ans = ""
            else:
                rendered = rraw(t)
                text = rendered[0]
                ans = norm(raw(t))
                if ans == "":
                    continue
            if accept and not accept(t, ans):
                continue
            k = _key(text)
            if k in seen:
                continue
            sk = (_skel(text), ans)
            if sk in seen_sk:
                continue
            if fig:
                svg = fig(t)
                if svg:
                    _fm = sys.modules.get("figs")
                    _st = getattr(_fm, "STRICT", False)
                    try:      # v139: при отборе — только соответствие рисунка данным (строгая проверка качества — в verify)
                        if _fm is not None:
                            _fm.STRICT = False
                        mod.check_figure(t, svg)
                    finally:
                        if _fm is not None:
                            _fm.STRICT = _st
        except (AssertionError, ValueError, KeyError, IndexError, ZeroDivisionError, RecursionError, StopIteration) as e:  # отбраковка
            fails[mk.__name__ + ":" + type(e).__name__] = fails.get(mk.__name__ + ":" + type(e).__name__, 0) + 1
            continue
        seen.add(k)
        seen_sk[sk] = 1
        tasks.append(t)
        if not is_open:
            _CACHE[id(t)] = (t, ans)
            _RCACHE[id(t)] = (t, rendered)
    if not is_open:
        cached_solve(mod)


# ---------- мелкие помощники для генераторов ----------
RU_NAMES = ["Аня", "Борис", "Вера", "Глеб", "Даша", "Егор", "Женя", "Зоя", "Илья", "Катя", "Лёва", "Маша", "Никита", "Оля",
            "Паша", "Рита", "Саша", "Таня", "Федя", "Юля", "Яна", "Костя", "Лиза", "Миша", "Соня", "Тимур", "Ульяна", "Вова"]


def pick(r, seq, k=None):
    seq = list(seq)
    if k is None:
        return seq[r.randrange(len(seq))]
    return r.sample(seq, k)
