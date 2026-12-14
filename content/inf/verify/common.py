"""Общий движок проверки заданий по информатике: ЕГЭ (content/inf/tasks/ege_NN.json, модули vNN.py)
и ОГЭ (content/inf/tasks/oge_NN.json, модули oge_vNN.py с PREF = "oge").

Модуль ОГЭ может объявить OPEN = True — задания с развёрнутым ответом (№13, 15 ОГЭ): тогда render(t) -> (text, solution_md),
ответа нет (answer = "", kind = "развёрнутый"), а check(t) возвращает список замечаний (например, симуляция Робота).

Каждый модуль vNN.py описывает задания номера NN:
  N      — номер задания КЕГЭ;
  TY     — {ty: tyName};
  TASKS  — список словарей с исходными данными (ключ "ty" обязателен);
  render(t) -> (text, explanation, code)  — текст условия, пояснение, код на Python;
  solve(t)  -> ответ (str | int | tuple | list) — НЕЗАВИСИМОЕ вычисление ответа по данным.

Проверка (python3 -I vNN.py):
  1) solve(t) пересчитывает ответ по данным задания;
  2) условие, отрисованное из тех же данных, совпадает с text в JSON (данные в условии те же);
  3) код из блока ```python в solution (взятый из JSON) выполняется и печатает ровно ответ;
  4) answer в JSON == ответ из solve(t) == вывод кода; разбор кончается строкой «Ответ: …»;
  5) если модуль рисует рисунок (figure(t)), fig в JSON совпадает с построенным, а check_figure(t, fig)
     разбирает сам SVG и сверяет его с данными задания (рёбра графа, точки).
Запись файла заданий из модулей: python3 -I vNN.py --write
"""
import ast
import contextlib
import io
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
INF = os.path.dirname(HERE)
TASK_DIR = os.path.join(INF, "tasks")
FILE_NUMS = {3, 9, 10, 17, 18, 22, 24, 26, 27}  # v139: к ним есть задания с файлами (tasks/ege_NN_f.json, проверка — files.py)
MINI = "мини-версия без файла"


def norm(ans):
    """Ответ → строка: числа через пробел, слово как есть."""
    if isinstance(ans, (list, tuple)):
        return " ".join(norm(a) for a in ans)
    return " ".join(str(ans).split())


def md_table(header, rows):
    """Markdown-таблица (пустая ячейка — пустая строка)."""
    head = "| " + " | ".join(str(h) for h in header) + " |"
    sep = "|" + "|".join("---" for _ in header) + "|"
    body = ["| " + " | ".join("" if c is None else str(c) for c in r) + " |" for r in rows]
    return "\n".join([head, sep] + body)


def pl(n, one, few, many):
    """v139: согласование с числом: pl(3, "единица", "единицы", "единиц") → «единицы»."""
    n = abs(int(n))
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def wrap_items(items, width=78, indent="    "):
    """v139: содержимое длинного литерала {…}/[…] для кода в разборе — в одну строку, если коротко, иначе по нескольку
    элементов в строке с отступом (на телефоне блок кода не уезжает на сотни символов вправо)."""
    items = [str(x) for x in items]
    one = ", ".join(items)
    if len(one) <= width - 20:
        return one
    lines, cur = [], ""
    for x in items:
        nxt = (cur + ", " + x) if cur else x
        if cur and len(indent + nxt) > width:
            lines.append(cur + ",")
            cur = x
        else:
            cur = nxt
    lines.append(cur + ",")
    return "\n" + "\n".join(indent + l for l in lines) + "\n"


LONG = 100    # v141: строки кода в разборе длиннее — переносим (данные мини-заданий: тексты, списки, деревья каталогов)
WIDTH = 79
_LIT = (ast.List, ast.Tuple, ast.Set, ast.Dict)


def _seg(src_lines, node):
    """исходный текст узла (ast считает col_offset в байтах UTF-8)"""
    line = src_lines[node.lineno - 1].encode()
    return line[node.col_offset:node.end_col_offset].decode()


def _fmt(node, lines, ind):
    """узел-литерал → многострочный текст с отступом ind (закрывающая скобка — на уровне ind)"""
    sub = ind + "    "
    seg = _seg(lines, node)
    if len(ind) + len(seg) <= WIDTH or not isinstance(node, _LIT + (ast.Constant, ast.Call)):
        return seg
    if isinstance(node, ast.Constant):
        if not isinstance(node.value, str):
            return seg
        s, parts, w = node.value, [], max(30, WIDTH - len(sub) - 4)
        while len(s) > w:
            k = s.rfind(" ", 0, w)
            k = w if k < w // 2 else k + 1
            parts.append(s[:k])
            s = s[k:]
        if s:
            parts.append(s)
        return "(\n" + "\n".join(sub + repr(p) for p in parts) + "\n" + ind + ")"
    if isinstance(node, ast.Call):   # sorted([...]), set([...]) — переносим длинный аргумент
        if len(node.args) == 1 and not node.keywords and isinstance(node.args[0], _LIT + (ast.Constant,)):
            fn = _seg(lines, node.func)
            return fn + "(" + _fmt(node.args[0], lines, ind) + ")"
        return seg
    if isinstance(node, ast.Dict):
        if any(k is None for k in node.keys):
            return seg
        items = [(_seg(lines, k) + ": ", v) for k, v in zip(node.keys, node.values)]
        op, cl = "{", "}"
    else:
        items = [("", e) for e in node.elts]
        if any(isinstance(e, ast.Starred) for e in node.elts):
            return seg
        op, cl = {ast.List: "[]", ast.Tuple: "()", ast.Set: "{}"}[type(node)]
    flat = [p + _seg(lines, v) for p, v in items]
    if all(len(sub) + len(x) + 1 <= WIDTH for x in flat):   # короткие элементы — по нескольку в строке
        out, cur = [], ""
        for x in flat:
            nxt = cur + ", " + x if cur else x
            if cur and len(sub + nxt) + 1 > WIDTH:
                out.append(sub + cur + ",")
                cur = x
            else:
                cur = nxt
        out.append(sub + cur + ",")
    else:                                                    # длинные — по одному, каждый переносим внутри
        out = [sub + p + _fmt(v, lines, sub) + "," for p, v in items]
    return op + "\n" + "\n".join(out) + "\n" + ind + cl


def wrap_code(code):
    """v141: переносит длинные литералы в коде разбора (строки > LONG символов): списки, словари, кортежи и множества — по
    нескольку элементов в строке, вложенные — лесенкой, длинная строка в присваивании — частями в скобках (Python склеивает
    их сам). Смысл кода не меняется: дерево ast до и после совпадает (проверяется)."""
    tree0 = ast.dump(ast.parse(code))
    skip = set()
    for _ in range(200):
        lines = code.split("\n")
        tree = ast.parse(code)
        fs = {id(x) for j in ast.walk(tree) if isinstance(j, ast.JoinedStr) for x in ast.walk(j)}   # f-строки не трогаем
        val = {id(a.value) for a in ast.walk(tree) if isinstance(a, ast.Assign)}
        best = None
        for nd in ast.walk(tree):
            if not isinstance(nd, _LIT + (ast.Constant, ast.Call)) or id(nd) in fs or nd.lineno != nd.end_lineno:
                continue
            if len(lines[nd.lineno - 1]) <= LONG or (nd.lineno, nd.col_offset) in skip:
                continue
            if isinstance(nd, ast.Call) and not (len(nd.args) == 1 and not nd.keywords and isinstance(nd.args[0], _LIT)):
                continue
            if isinstance(nd, ast.Constant) and not (isinstance(nd.value, str) and id(nd) in val):
                continue
            ln = nd.end_col_offset - nd.col_offset
            if ln > 40 and (best is None or (nd.lineno, -ln) < (best[1].lineno, -best[0])):
                best = (ln, nd)
        if not best:
            break
        nd = best[1]
        line = lines[nd.lineno - 1]
        ind = re.match(r"\s*", line).group(0)
        b = line.encode()
        rep = _fmt(nd, lines, ind)
        if rep == _seg(lines, nd):
            skip.add((nd.lineno, nd.col_offset))
            continue
        lines[nd.lineno - 1] = b[:nd.col_offset].decode() + rep + b[nd.end_col_offset:].decode()
        code = "\n".join(lines)
        skip = set()
    assert ast.dump(ast.parse(code)) == tree0, "wrap_code изменил смысл кода"
    return code


_FENCE = re.compile(r"(```.*?```|`[^`\n]*`)", re.S)
_AGREE = re.compile(r"(?<![\d.,])(\d+) (бит|байт)\b(?!а)")


def ru_fix(s):
    """v139: согласование «2–4 бита / байта» (было «4 бит», «32 бит → 4 байт») — вне блоков кода; 11–14 и прочие — без изменений."""
    def agree(m):
        n = int(m.group(1))
        if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
            return f"{m.group(1)} {m.group(2)}а"
        return m.group(0)
    parts = _FENCE.split(s)
    return "".join(x if i % 2 else _AGREE.sub(agree, x) for i, x in enumerate(parts))


def solution_text(expl, code, ans):
    return f"{expl.strip()}\n\n```python\n{code.strip()}\n```\n\nОтвет: {ans}"


def extract_code(solution):
    blocks = re.findall(r"```python\n(.*?)```", solution, re.S)
    if len(blocks) != 1:
        raise AssertionError(f"в разборе {len(blocks)} блоков ```python (нужен 1)")
    return blocks[0]


def run_code(code, timeout_note=""):
    buf = io.StringIO()
    g = {"__name__": "__main__"}
    t0 = time.time()
    with contextlib.redirect_stdout(buf):
        exec(compile(code, "<solution>", "exec"), g)
    return " ".join(buf.getvalue().split()), time.time() - t0


def pref(mod):
    return getattr(mod, "PREF", "ege")


def meta(mod, t):
    """Общие поля задания: exam, n, ty, tyName (+ kim: "oge" у ОГЭ)."""
    o = {"exam": "inf", "n": mod.N, "ty": t["ty"], "tyName": mod.TY[t["ty"]]}
    if pref(mod) != "ege":
        o["kim"] = pref(mod)
    r = ref_of(mod, t)
    if r:
        o["ref"] = r
    return o


def ref_of(mod, t):
    """v138: источник формата подтипа — «по образцу демоверсии ФИПИ 2026, №7» (REF = {ty: строка} или одна строка на модуль)."""
    R = getattr(mod, "REF", None)
    if isinstance(R, dict):
        return R.get(t["ty"]) or R.get(0)
    return R or None


def build_open(mod):
    out = []
    for i, t in enumerate(mod.TASKS):
        errs = mod.check(t)
        if errs:
            raise AssertionError(f"№{mod.N} задача {i + 1}: " + "; ".join(errs))
        text, sol = mod.render(t)
        o = {**meta(mod, t), "kind": "развёрнутый", "text": ru_fix(text.strip()), "answer": "", "solution": ru_fix(sol.strip()), "src": "own"}
        fig = figure_of(mod, t)          # v139: рисунки и у развёрнутых заданий (поле Робота ОГЭ №15)
        if fig:
            mod.check_figure(t, fig)
            o["fig"] = fig
        out.append(o)
    return out


def build(mod):
    strict_figures()
    if getattr(mod, "OPEN", False):
        return build_open(mod)
    out = []
    for i, t in enumerate(mod.TASKS):
        text, expl, code = mod.render(t)
        code = wrap_code(code)
        ans = norm(mod.solve(t))
        got, _ = run_code(code)
        if got != ans:
            raise AssertionError(f"№{mod.N} задача {i + 1}: код печатает «{got}», solve даёт «{ans}»")
        ty = t["ty"]
        o = {
            **meta(mod, t),
            "text": ru_fix(text.strip()), "answer": ans,
            "solution": ru_fix(solution_text(expl, code, ans)), "src": "own",
        }
        fig = figure_of(mod, t)
        if fig:
            mod.check_figure(t, fig)
            o["fig"] = fig
        out.append(o)
    return out


def figure_of(mod, t):
    """Рисунок к условию (SVG-строка) или None. Модуль с рисунками задаёт figure(t) и check_figure(t, svg)."""
    f = getattr(mod, "figure", None)
    return f(t) if f else None


def strict_figures():
    """v139: при сборке и проверке JSON рисунки проверяются строго (качество раскладки, подписи в рисунке);
    при отборе аналогов в gen.extend — только соответствие данным, чтобы набор заданий не менялся."""
    f = sys.modules.get("figs")
    if f is not None:
        f.STRICT = True


def path_for(n, pre="ege"):
    return os.path.join(TASK_DIR, f"{pre}_{n:02d}.json")


def verify(mod, verbose=True):
    """Возвращает (число заданий, список ошибок)."""
    strict_figures()
    errs = []
    p = path_for(mod.N, pref(mod))
    try:
        arr = json.load(open(p, encoding="utf8"))
    except Exception as e:  # noqa: BLE001
        return 0, [f"{p}: не читается ({e})"]
    if len(arr) != len(mod.TASKS):
        errs.append(f"№{mod.N}: в JSON {len(arr)} заданий, в модуле {len(mod.TASKS)}")
    texts = set()
    slow = 0.0
    for i, (j, t) in enumerate(zip(arr, mod.TASKS)):
        tag = f"№{mod.N} [{i + 1}]"
        try:
            assert j.get("exam") == "inf" and j.get("n") == mod.N and j.get("src") == "own", "exam/n/src"
            assert j.get("ty") == t["ty"] and j.get("tyName") == mod.TY[t["ty"]], "ty/tyName"
            assert j.get("kim", "ege") == pref(mod), "kim"
            assert j.get("ref") == ref_of(mod, t), "ref (источник формата) не совпадает с модулем"
            if getattr(mod, "OPEN", False):
                text, sol = mod.render(t)
                assert j["text"] == ru_fix(text.strip()), "текст условия не совпадает с данными модуля"
                assert j["solution"] == ru_fix(sol.strip()), "решение не совпадает с модулем"
                assert j["text"] not in texts, "дубль условия"
                texts.add(j["text"])
                assert j.get("kind") == "развёрнутый" and j.get("answer") == "", "kind/answer у развёрнутого задания"
                fig = figure_of(mod, t)
                assert j.get("fig") == fig, "рисунок в JSON не совпадает с построенным из данных (запустите --write)"
                if fig:
                    mod.check_figure(t, j["fig"])
                for e in mod.check(t):
                    errs.append(f"{tag}: {e}")
                continue
            if pref(mod) == "ege" and mod.N in FILE_NUMS:
                assert MINI in j["tyName"], "tyName должен говорить «мини-версия без файла»"
            text, _, _ = mod.render(t)
            assert j["text"] == ru_fix(text.strip()), "текст условия не совпадает с данными модуля"
            assert j["text"] not in texts, "дубль условия"
            fig = figure_of(mod, t)
            assert j.get("fig") == fig, "рисунок в JSON не совпадает с построенным из данных (запустите --write)"
            if fig:
                mod.check_figure(t, j["fig"])   # рёбра/точки на рисунке == данные задания
            texts.add(j["text"])
            ans = norm(mod.solve(t))
            assert j["answer"] == ans, f"answer «{j['answer']}» ≠ пересчёт «{ans}»"
            got, dt = run_code(extract_code(j["solution"]))
            slow = max(slow, dt)
            assert got == ans, f"код из разбора печатает «{got}», ожидалось «{ans}»"
            last = j["solution"].strip().split("\n")[-1]
            assert last == f"Ответ: {ans}", f"последняя строка разбора «{last}»"
        except AssertionError as e:
            errs.append(f"{tag}: {e}")
        except Exception as e:  # noqa: BLE001
            errs.append(f"{tag}: исключение {type(e).__name__}: {e}")
    if verbose:
        st = "OK" if not errs else f"ОШИБОК {len(errs)}"
        print(f"{pref(mod).upper()} №{mod.N:2d}: {len(arr):3d} заданий — {st} (самый долгий код {slow:.2f} с)")
        for e in errs:
            print("   ✗", e)
    return len(arr), errs


def main(mod):
    if "--write" in sys.argv:
        arr = build(mod)
        os.makedirs(TASK_DIR, exist_ok=True)
        with open(path_for(mod.N, pref(mod)), "w", encoding="utf8") as f:
            json.dump(arr, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print(f"записано {len(arr)} заданий → {path_for(mod.N, pref(mod))}")
    _, errs = verify(mod)
    sys.exit(1 if errs else 0)
