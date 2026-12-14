"""ОГЭ №14 — обработка данных в электронной таблице (мини-версия: таблица в условии, два числа в ответе)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main, md_table  # noqa: E402

N = 14
PREF = "oge"
TY = {1: "Ученики и баллы (мини-версия без файла)", 2: "Погода (мини-версия без файла)", 3: "Магазин (мини-версия без файла)"}
SUR = ["Иванов", "Петрова", "Сидоров", "Кузнецова", "Орлов", "Белова", "Зайцев", "Морозова", "Волков", "Лебедева", "Соколов", "Новикова", "Фёдоров", "Егорова", "Павлов", "Голубева"]
RAI = ["Центр", "Север", "Юг", "Запад"]
CITY = ["Тверь", "Псков", "Курск"]
GOODS = [("Тетрадь", "Канцтовары"), ("Ручка", "Канцтовары"), ("Пенал", "Канцтовары"), ("Линейка", "Канцтовары"), ("Мяч", "Спорт"), ("Скакалка", "Спорт"),
         ("Гантели", "Спорт"), ("Кеды", "Спорт"), ("Атлас", "Книги"), ("Словарь", "Книги"), ("Энциклопедия", "Книги"), ("Сборник задач", "Книги"),
         ("Краски", "Творчество"), ("Пластилин", "Творчество"), ("Кисти", "Творчество")]


def data(t):
    R = random.Random(t["seed"])
    if t["ty"] == 1:
        head = ["Фамилия", "Район", "Математика", "Физика", "Информатика"]
        rows = [[s, R.choice(RAI), R.randint(30, 100), R.randint(25, 100), R.randint(20, 100)] for s in SUR[:t["rows"]]]
    elif t["ty"] == 2:
        head = ["Дата", "Город", "Температура", "Осадки, мм"]
        rows = [[f"{d:02d}.11", R.choice(CITY), R.randint(-9, 8), R.choice([0, 0, 0, 1, 2, 3, 5, 8])] for d in range(1, t["rows"] + 1)]
    else:
        head = ["Товар", "Категория", "Цена, руб.", "Продано, шт."]
        rows = [[g, c, R.choice([25, 40, 55, 70, 120, 180, 250, 340, 600, 900, 1500]), R.randint(0, 30)] for g, c in GOODS[:t["rows"]]]
    return head, rows


TASKS = [
    dict(ty=1, seed=11, rows=14, q1=("count", "Район", "Север", "Информатика", ">", 60), q2=("avg", "Район", "Юг", "Математика")),
    dict(ty=1, seed=12, rows=15, q1=("count", "Район", "Центр", "Физика", ">=", 50), q2=("avg", "Район", "Запад", "Информатика")),
    dict(ty=1, seed=13, rows=16, q1=("sum3", None, None, None, ">", 200), q2=("avg", "Район", "Север", "Физика")),
    dict(ty=2, seed=21, rows=15, q1=("count", "Город", "Тверь", "Температура", "<", 0), q2=("avg", "Город", "Курск", "Температура")),
    dict(ty=2, seed=22, rows=16, q1=("count", "Город", "Псков", "Осадки, мм", ">", 0), q2=("sum", "Город", "Тверь", "Осадки, мм")),
    dict(ty=3, seed=31, rows=15, q1=("count", "Категория", "Спорт", "Продано, шт.", ">", 5), q2=("rev", "Категория", "Книги", None)),
    dict(ty=3, seed=32, rows=15, q1=("count", "Категория", "Канцтовары", "Продано, шт.", ">=", 10), q2=("avg", "Категория", "Творчество", "Цена, руб.")),
    dict(ty=1, seed=14, rows=16, q1=("count", "Район", "Юг", "Математика", "<", 50), q2=("avg", None, None, "Информатика")),
]
OPS = {">": "больше", ">=": "не меньше", "<": "меньше"}
COLS = "ABCDE"


def ask(t, head, q, k):
    kind, ck, cv, col, op, num = (list(q) + [None] * 6)[:6]
    if kind == "count":
        return f"{k}. Сколько записей, у которых «{ck}» — {cv}, а «{col}» {OPS[op]} {num}?"
    if kind == "sum3":
        return f"{k}. У скольких учеников сумма баллов по трём предметам больше {num}?"
    if kind == "avg":
        who = f"для записей, у которых «{ck}» — {cv}" if ck else "по всем записям"
        return f"{k}. Каково среднее значение столбца «{col}» {who}? Ответ округлите до двух знаков после запятой."
    if kind == "sum":
        return f"{k}. Какова сумма значений столбца «{col}» для записей, у которых «{ck}» — {cv}?"
    return f"{k}. Какова общая выручка (цена × количество, руб.) по товарам категории «{cv}»?"


def formula(head, q):
    kind, ck, cv, col, op, num = (list(q) + [None] * 6)[:6]
    L = lambda c: COLS[head.index(c)]  # noqa: E731
    if kind == "count":
        return f'=СЧЁТЕСЛИМН({L(ck)}2:{L(ck)}100; "{cv}"; {L(col)}2:{L(col)}100; "{op}{num}")'
    if kind == "sum3":
        return f"в столбце F: =C2+D2+E2 (протянуть), затем =СЧЁТЕСЛИ(F2:F100; \">{num}\")"
    if kind == "avg":
        return f'=СРЗНАЧЕСЛИ({L(ck)}2:{L(ck)}100; "{cv}"; {L(col)}2:{L(col)}100)' if ck else f"=СРЗНАЧ({L(col)}2:{L(col)}100)"
    if kind == "sum":
        return f'=СУММЕСЛИ({L(ck)}2:{L(ck)}100; "{cv}"; {L(col)}2:{L(col)}100)'
    return f'в столбце E: =C2*D2 (протянуть), затем =СУММЕСЛИ(B2:B100; "{cv}"; E2:E100)'


def pyexpr(head, q):
    kind, ck, cv, col, op, num = (list(q) + [None] * 6)[:6]
    i = lambda c: head.index(c)  # noqa: E731
    if kind == "count":
        return f"sum(1 for r in rows if r[{i(ck)}] == '{cv}' and r[{i(col)}] {op} {num})"
    if kind == "sum3":
        return f"sum(1 for r in rows if r[2] + r[3] + r[4] > {num})"
    if kind == "avg":
        sel = f"[r[{i(col)}] for r in rows if r[{i(ck)}] == '{cv}']" if ck else f"[r[{i(col)}] for r in rows]"
        return f"'%.2f' % (sum({sel}) / len({sel}))"
    if kind == "sum":
        return f"sum(r[{i(col)}] for r in rows if r[{i(ck)}] == '{cv}')"
    return f"sum(r[2] * r[3] for r in rows if r[1] == '{cv}')"


def render(t):
    head, rows = data(t)
    tab = md_table(head, rows)
    text = (f"В электронной таблице (на экзамене — файл *.ods с сотнями строк) хранятся данные:\n\n{tab}\n\n"
            "Ответьте на два вопроса:\n\n" + ask(t, head, t["q1"], 1) + "\n" + ask(t, head, t["q2"], 2)
            + "\n\nВ ответе запишите два числа через пробел: сначала ответ на первый вопрос, затем на второй.")
    expl = ("1. В таблице (LibreOffice Calc / Excel) используем функции с условием. Первый вопрос: "
            f"`{formula(head, t['q1'])}`\n"
            f"2. Второй вопрос: `{formula(head, t['q2'])}`\n"
            "3. На экзамене есть и третий пункт — построить диаграмму по данным; здесь он не проверяется. "
            "Не забудьте: ответы пишутся в указанные ячейки таблицы, файл сохраняется в формате *.ods.")
    code = f"""rows = {rows!r}
a = {pyexpr(head, t['q1'])}
b = {pyexpr(head, t['q2'])}
print(a, b)
"""
    return text, expl, code


def answer(head, rows, q):
    kind, ck, cv, col, op, num = (list(q) + [None] * 6)[:6]
    cmp = {">": lambda x, y: x > y, ">=": lambda x, y: x >= y, "<": lambda x, y: x < y}
    if kind == "count":
        c = 0
        for r in rows:
            d = dict(zip(head, r))
            if d[ck] == cv and cmp[op](d[col], num):
                c += 1
        return str(c)
    if kind == "sum3":
        return str(len([1 for r in rows if sum(r[2:5]) > num]))
    if kind == "avg":
        vals = [dict(zip(head, r))[col] for r in rows if not ck or dict(zip(head, r))[ck] == cv]
        assert vals
        from decimal import Decimal, ROUND_HALF_UP
        return str((Decimal(sum(vals)) / Decimal(len(vals))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    if kind == "sum":
        return str(sum(dict(zip(head, r))[col] for r in rows if dict(zip(head, r))[ck] == cv))
    tot = 0
    for r in rows:
        if r[1] == cv:
            tot += r[2] * r[3]
    return str(tot)


def solve(t):
    head, rows = data(t)
    a, b = answer(head, rows, t["q1"]), answer(head, rows, t["q2"])
    assert a != "0"
    return f"{a} {b}"


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = "по образцу демоверсии ОГЭ ФИПИ 2026, №14 (обработка большой таблицы: два вычисляемых значения)"
_NUMCOL = {1: ["Математика", "Физика", "Информатика"], 2: ["Температура", "Осадки, мм"], 3: ["Цена, руб.", "Продано, шт."]}
_KEY = {1: ("Район", RAI), 2: ("Город", CITY), 3: ("Категория", sorted({c for _, c in GOODS}))}


def _q(r, ty, first):
    ck, vals = _KEY[ty]
    cv = r.choice(vals)
    if first:
        col = r.choice(_NUMCOL[ty])
        op = r.choice([">", ">=", "<"])
        num = {"Математика": 60, "Физика": 55, "Информатика": 50, "Температура": 0, "Осадки, мм": 1, "Цена, руб.": 100, "Продано, шт.": 10}[col]
        num += r.choice([-10, -5, 0, 5, 10]) if col not in ("Осадки, мм", "Температура") else r.choice([-2, -1, 0, 1, 2])
        if ty == 1 and r.random() < 0.2:
            return ("sum3", None, None, None, ">", r.choice([180, 200, 210, 220, 240]))
        return ("count", ck, cv, col, op, num)
    k = r.choice(["avg", "avg", "sum", "rev"] if ty == 3 else ["avg", "avg", "sum"] if ty == 2 else ["avg"])
    if k == "rev":
        return ("rev", ck, cv, None)
    col = r.choice(_NUMCOL[ty])
    if k == "avg" and r.random() < 0.15:
        return ("avg", None, None, col)
    return (k, ck, cv, col)


def _mk(r):
    ty = r.choice([1, 2, 3])
    rows = r.randint(12, 16) if ty != 3 else r.randint(12, 15)
    return dict(ty=ty, seed=r.randint(1000, 10 ** 6), rows=rows, q1=_q(r, ty, True), q2=_q(r, ty, False))


def _accept(t, a):
    head, rows = data(t)
    ns = {"rows": rows}
    try:
        b = eval(pyexpr(head, t["q2"]), ns)   # то, что напечатает код разбора ('%.2f' округляет иначе, чем «половина вверх»)
    except ZeroDivisionError:
        return False
    return str(b) == a.split()[1]


gen.extend(sys.modules[__name__], [_mk], 64, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
