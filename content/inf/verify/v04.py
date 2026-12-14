"""№4 — неравномерное двоичное кодирование, условие Фано."""
import itertools
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402
from figs import check_tree, tree_svg  # noqa: E402

N = 4
TY = {1: "Условие Фано: минимальная суммарная длина", 2: "Условие Фано: кратчайшее кодовое слово",
      3: "Оптимальный префиксный код для сообщения", 4: "Условие Фано: длина сообщения при известных кодах"}
TASKS = [
    dict(ty=1, letters="АБВГД", fixed={"А": "00", "Б": "011", "В": "101"}),
    dict(ty=1, letters="АБВГДЕ", fixed={"А": "1", "Б": "010", "В": "0110"}),
    dict(ty=2, letters="АБВГД", fixed={"А": "00", "Б": "10", "В": "110"}, target="Г"),
    dict(ty=2, letters="АБВГДЕ", fixed={"А": "01", "Б": "100", "В": "1110", "Г": "001"}, target="Д"),
    dict(ty=3, msg="ПАРАПАРАПАРАПАН"),
    dict(ty=1, letters="АБВГДЕ", fixed={"А": "000", "Б": "001", "В": "10"}),
    dict(ty=1, letters="АБВГДЕЖ", fixed={"А": "1", "Б": "01", "В": "001"}),
    dict(ty=3, msg="МАТЕМАТИКА"),
    dict(ty=2, letters="АБВГДЕ", fixed={"А": "11", "Б": "011", "В": "0100", "Г": "101"}, target="Д"),
    dict(ty=1, letters="АБВГДЕЖ", fixed={"А": "01", "Б": "110", "В": "0001", "Г": "101"}),
    dict(ty=2, letters="АБВГДЕЖ", fixed={"А": "10", "Б": "000", "В": "0011", "Г": "111"}, target="Д"),
    dict(ty=2, letters="КЛМНОП", fixed={"К": "0", "Л": "101", "М": "1101"}, target="Н"),
    dict(ty=4, letters="АБВГД", fixed={"А": "10", "Б": "011"}, cnt={"А": 6, "Б": 4, "В": 15, "Г": 9, "Д": 3}),
    dict(ty=4, letters="ПРСТУ", fixed={"П": "00", "Р": "1100"}, cnt={"П": 12, "Р": 2, "С": 20, "Т": 8, "У": 5}),
]
MAXL = 6
REF = "по образцу демоверсии КЕГЭ ФИПИ 2026, №4 (условие Фано)"


def is_fano(codes):
    return all(a == b or not b.startswith(a) for a in codes for b in codes) and len(set(codes)) == len(codes)


def render(t):
    if t["ty"] == 3:
        cnt = Counter(t["msg"])
        letters = "".join(sorted(cnt, key=lambda c: t["msg"].index(c)))
        text = (f"Для кодирования сообщения «{t['msg']}» используется неравномерный двоичный код, удовлетворяющий условию Фано "
                "(никакое кодовое слово не является началом другого кодового слова). Каждая буква кодируется своим кодовым "
                "словом, буквы, которых нет в сообщении, кодировать не нужно.\n\n"
                "Какое наименьшее количество двоичных знаков может содержать закодированное сообщение?")
        freq = ", ".join(f"{c} — {cnt[c]}" for c in letters)
        expl = (f"1. Считаем, сколько раз встречается каждая буква: {freq}.\n"
                "2. Оптимальный префиксный код строится алгоритмом Хаффмана: многократно объединяем две самые редкие «вершины» "
                "в одну с суммарной частотой. Каждое объединение добавляет к длине сообщения сумму частот объединённых вершин.\n"
                "3. Сумма всех таких «объединённых частот» и есть минимальная длина закодированного сообщения "
                "(частые буквы получают короткие коды, редкие — длинные).")
        code = f"""import heapq
from collections import Counter

msg = '{t['msg']}'
heap = list(Counter(msg).values())
heapq.heapify(heap)
total = 0
while len(heap) > 1:
    a = heapq.heappop(heap)
    b = heapq.heappop(heap)
    total += a + b          # каждая буква в поддереве получает +1 бит
    heapq.heappush(heap, a + b)
print(total)
"""
        return text, expl, code
    fx = t["fixed"]
    rest = [c for c in t["letters"] if c not in fx]
    lst = ", ".join(t["letters"][:-1]) + " и " + t["letters"][-1]
    known = ", ".join(f"{c} — {w}" for c, w in fx.items())
    base = (f"По каналу связи передаются сообщения, содержащие только буквы {lst}. Для передачи используется неравномерный "
            "двоичный код, удовлетворяющий условию Фано: никакое кодовое слово не является началом другого кодового слова "
            f"(это обеспечивает однозначное декодирование). Для букв {', '.join(fx)} уже выбраны кодовые слова: {known}.\n\n")
    if t["ty"] == 4:
        cnt = t["cnt"]
        text = base + ("Известно, сколько раз каждая буква встречается в сообщении: "
                       + ", ".join(f"{c} — {cnt[c]}" for c in t["letters"]) + ".\n\n"
                       f"Кодовые слова для букв {', '.join(rest)} можно выбирать любые (с соблюдением условия Фано). "
                       "Какое наименьшее количество двоичных знаков может содержать закодированное сообщение?")
        fixed_bits = sum(cnt[c] * len(w) for c, w in fx.items())
        expl = (f"1. Буквы с известными кодами дают {' + '.join(f'{cnt[c]}·{len(w)}' for c, w in fx.items())} = {fixed_bits} бит.\n"
                f"2. Для букв {', '.join(rest)} ищем {len(rest)} {'свободную вершину' if len(rest) == 1 else 'свободные вершины' if 2 <= len(rest) <= 4 else 'свободных вершин'} дерева, {'не конфликтующую' if len(rest) == 1 else 'не конфликтующие' if 2 <= len(rest) <= 4 else 'не конфликтующих'} с кодами {', '.join(fx.values())} и друг с другом.\n"
                "3. Короткие коды отдаём самым частым буквам: при заданном наборе длин сумма частота × длина минимальна, "
                "если длины упорядочены по возрастанию, а частоты — по убыванию.\n"
                "4. Перебираем наборы свободных кодовых слов и берём наименьшую сумму. Рисунок — дерево уже выбранных кодов.\n"
                "Проверка перебором:")
        rc = [cnt[c] for c in rest]
        code = f"""from itertools import product, combinations

fixed = {fx!r}
cnt = {cnt!r}
rest = sorted({rc!r}, reverse=True)   # частоты букв без кода — по убыванию

def fano(codes):
    return all(i == j or not b.startswith(a) for i, a in enumerate(codes) for j, b in enumerate(codes))

words = [''.join(p) for L in range(1, 6) for p in product('01', repeat=L)]
free = [w for w in words if fano(list(fixed.values()) + [w])]
best = min(sum(f * l for f, l in zip(rest, sorted(map(len, c))))
           for c in combinations(free, len(rest)) if fano(c))
print(best + sum(cnt[c] * len(w) for c, w in fixed.items()))
"""
        return text, expl, code
    if t["ty"] == 1:
        text = base + (f"Какова наименьшая возможная суммарная длина всех кодовых слов (для всех букв {lst})?")
        expl = (f"1. Строим двоичное дерево: от корня ветви 0 и 1, кодовые слова — листья. Отмечаем занятые листья {', '.join(fx.values())}; "
                "всё, что под ними и на пути к ним, использовать нельзя.\n"
                f"2. Ищем свободные вершины минимальной глубины для букв {', '.join(rest)}: если свободная вершина нужна под две буквы, "
                "её приходится «раздваивать» (длина растёт на 1).\n"
                "3. Перебираем варианты и выбираем минимальную сумму длин; к ней прибавляем длины уже известных кодов.\n"
                "Проверка перебором (все наборы кодовых слов длиной до 5):")
        code = f"""from itertools import product, combinations

fixed = {fx!r}
k = {len(rest)}                       # сколько букв ещё нужно закодировать

def fano(codes):
    return all(i == j or not b.startswith(a) for i, a in enumerate(codes) for j, b in enumerate(codes))

words = [''.join(p) for L in range(1, 6) for p in product('01', repeat=L)]
free = [w for w in words if fano(list(fixed.values()) + [w])]
best = min(sum(map(len, c)) for c in combinations(free, k) if fano(c))
print(best + sum(len(w) for w in fixed.values()))
"""
        return text, expl, code
    tg = t["target"]
    others = [c for c in rest if c != tg]
    text = base + (f"Укажите кратчайшее возможное кодовое слово для буквы {tg}, при котором код будет удовлетворять условию Фано "
                   f"и для {'буквы' if len(others) == 1 else 'букв'} {', '.join(others)} тоже можно будет подобрать {'кодовое слово' if len(others) == 1 else 'кодовые слова'}. "
                   "Если таких кодов несколько, укажите код с наименьшим числовым значением.")
    expl = (f"1. Строим дерево из занятых кодов {', '.join(fx.values())} и ищем свободные вершины.\n"
            f"2. Кандидат для {tg} — свободная вершина наименьшей глубины, но после её выбора должно остаться место для "
            f"{', '.join(others)} (нельзя занять последнюю свободную ветку).\n"
            "3. Среди подходящих кодов минимальной длины выбираем наименьший как двоичное число.\n"
            "Проверка перебором:")
    code = f"""from itertools import product, combinations

fixed = {fx!r}
k = {len(others)}                       # сколько букв останется после {tg}

def fano(codes):
    return all(i == j or not b.startswith(a) for i, a in enumerate(codes) for j, b in enumerate(codes))

words = [''.join(p) for L in range(1, 7) for p in product('01', repeat=L)]
used = list(fixed.values())
ok = []
for w in words:
    if not fano(used + [w]):
        continue
    free = [v for v in words if fano(used + [w, v])]
    if any(fano(c) for c in combinations(free, k)):
        ok.append(w)
L = min(map(len, ok))
print(min(w for w in ok if len(w) == L))
"""
    return text, expl, code


def words_upto(L):
    return ["".join(p) for n in range(1, L + 1) for p in itertools.product("01", repeat=n)]


def extend(used, k):
    """Все способы добавить k кодов (возвращает генератор наборов) — рекурсивно, без повторов."""
    W = words_upto(MAXL)

    def rec(cur, start, left):
        if left == 0:
            yield cur
            return
        for i in range(start, len(W)):
            w = W[i]
            if all(not w.startswith(u) and not u.startswith(w) for u in cur):
                yield from rec(cur + [w], i + 1, left - 1)
    yield from rec(list(used), 0, k)


def can_place(used, prefix, lens):
    """v138: можно ли разместить кодовые слова длин lens (кортеж) в поддереве узла prefix, не задевая коды used
    (точная рекурсия по двоичному дереву: каждое слово — лист, ни одно не префикс другого)."""
    if not lens:
        return True
    d = len(prefix)
    if any(prefix.startswith(u) for u in used) or min(lens) < d or max(lens) > MAXL:
        return False
    inside = any(u.startswith(prefix) for u in used)
    if d in lens:
        return len(lens) == 1 and not inside
    n = len(lens)
    seen = set()
    for mask in range(1 << n):
        a = tuple(sorted(lens[i] for i in range(n) if mask >> i & 1))
        b = tuple(sorted(lens[i] for i in range(n) if not mask >> i & 1))
        if (a, b) in seen:
            continue
        seen.add((a, b))
        if can_place(used, prefix + "0", a) and can_place(used, prefix + "1", b):
            return True
    return False


def length_sets(used, k):
    """Все мультимножества длин (1…MAXL) для k новых слов, которые можно добавить к used с соблюдением условия Фано."""
    return [ls for ls in itertools.combinations_with_replacement(range(1, MAXL + 1), k) if can_place(tuple(used), "", ls)]


def solve(t):
    if t["ty"] == 3:
        cnt = sorted(Counter(t["msg"]).values(), reverse=True)
        n = len(cnt)
        best = None
        for ls in itertools.product(range(1, n), repeat=n):
            if sum(2 ** -l for l in ls) <= 1:  # неравенство Крафта — критерий существования префиксного кода
                v = sum(f * l for f, l in zip(cnt, ls))
                best = v if best is None else min(best, v)
        return best
    fx = t["fixed"]
    rest = [c for c in t["letters"] if c not in fx]
    used = list(fx.values())
    assert is_fano(used)
    if t["ty"] == 1:
        return sum(map(len, used)) + min(sum(ls) for ls in length_sets(used, len(rest)))
    if t["ty"] == 4:
        fr = [t["cnt"][c] for c in rest]
        base = sum(t["cnt"][c] * len(w) for c, w in fx.items())
        best = None
        for new in length_sets(used, len(rest)):
            # оптимальное назначение: перебор всех перестановок (независимо от «жадного» правила в разборе)
            v = min(sum(f * l for f, l in zip(fr, p)) for p in set(itertools.permutations(new)))
            best = v if best is None else min(best, v)
        return base + best
    ok = []
    for w in words_upto(MAXL):
        if all(not w.startswith(u) and not u.startswith(w) for u in used):
            if next(extend(used + [w], len(rest) - 1), None) is not None:
                ok.append(w)
    L = min(map(len, ok))
    return min((w for w in ok if len(w) == L), key=lambda s: int(s, 2))


def figure(t):
    """Дерево уже выбранных кодовых слов (ветвь 0 — влево, 1 — вправо, буква — у листа)."""
    if t["ty"] == 3:
        return None
    return tree_svg(t["fixed"], "Двоичное дерево уже выбранных кодовых слов: " + ", ".join(f"{c} — {w}" for c, w in t["fixed"].items()))


def check_figure(t, fig):
    check_tree(fig, t["fixed"])


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

_ALPH = ["АБВГДЕЖ", "КЛМНОПР", "ПРСТУФХ", "ВГДЕЖЗИ", "ЛМНОПРС", "АЕИОУЫЭ"]
_WORDS = ["АБРАКАДАБРА", "КАРАКАТИЦА", "КОЛОКОЛА", "ПЕРЕПЕЛКА", "ТРАКТОРА", "КАРТОШКА", "МОЛОКОВОЗ", "ПОДОКОННИК",
          "КОЛОБОК", "ТАРАТОРКА", "ОБОРОНА", "ПАПАРАЦЦИ", "БАРАБАНЩИКА", "ПАРАШЮТИСТ", "ЛОКОМОТИВ", "ВОДОПРОВОД",
          "КОРОБОЧКА", "ПОТОЛОК", "ПЕРЕВЕРТЕНЬ", "МАРМЕЛАДКА", "КАЛАМБУРА", "ТИТИКАКА", "ОГОРОДНИКИ", "ПОПУГАЙЧИКИ",
          "ЛИЛИПУТИЯ", "САМОСВАЛ", "ШАЛАШИКИ", "ДОРОГОЙ", "КОМОДИК", "ВЕРЕТЕНО", "МИНИМАКС", "ТЕЛЕТЕКСТ", "КОНОВАЛОВ",
          "ПЕРЕКРЕСТОК", "ОКОЛОТОК", "НАРАСПАШКУ", "ПОЛОСАТИК", "КАНАРЕЙКА", "ЗАЗЕРКАЛЬЕ", "ПРОПОРЦИЯ"]


def _prefix_set(r, k):
    for _ in range(100):
        out = []
        for _j in range(k):
            L = r.choice([1, 2, 2, 3, 3, 3, 4, 4])
            w = "".join(r.choice("01") for _ in range(L))
            if all(not w.startswith(u) and not u.startswith(w) for u in out):
                out.append(w)
        if len(out) == k and sum(2 ** -len(w) for w in out) <= 0.75:
            return out
    return None


def _mk(ty):
    def mk(r):
        if ty == 3:
            w = r.choice(_WORDS)
            if not 4 <= len(set(w)) <= 6:
                return None
            if r.random() < 0.4:   # иногда — слово, повторённое дважды с другим словом
                w2 = r.choice(_WORDS)
                if len(set(w + w2)) <= 6 and len(w + w2) <= 22:
                    w = w + w2
            return dict(ty=3, msg=w)
        al = r.choice(_ALPH)
        nl = r.randint(5, 7)
        letters = al[:nl]
        k = r.randint(2, min(4, nl - 2))
        if nl - k > 4:
            k = nl - 4
        codes = _prefix_set(r, k)
        if not codes:
            return None
        fixed = dict(zip(letters[:k], codes))
        if ty == 1:
            return dict(ty=1, letters=letters, fixed=fixed)
        if ty == 2:
            return dict(ty=2, letters=letters, fixed=fixed, target=letters[k])
        cnt = {c: r.randint(2, 25) for c in letters}
        return dict(ty=4, letters=letters, fixed=fixed, cnt=cnt)
    mk.__name__ = f"ty{ty}"
    return mk


def _accept(t, a):
    if t["ty"] == 3:
        return True
    rest = len(t["letters"]) - len(t["fixed"])
    # кодовые слова свободных букв должны умещаться в длину 5 (так перебирает код из разбора)
    if t["ty"] == 2:
        return len(a) <= 4
    return any(max(ls) <= 5 for ls in length_sets(list(t["fixed"].values()), rest))


gen.extend(sys.modules[__name__], [_mk(1), _mk(2), _mk(4), _mk(1), _mk(2), _mk(3), _mk(4)], 300, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
