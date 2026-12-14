"""№8 — комбинаторика: подсчёт слов, номера в списке."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 8
TY = {1: "Количество слов с ограничениями", 2: "Номер слова в упорядоченном списке", 3: "Количество чисел в системе счисления"}

VOW = set("АЕЁИОУЫЭЮЯ")

TASKS = [
    dict(ty=1, letters="ГИОПР", L=5,
         text="Петя составляет пятибуквенные слова из букв П, И, Р, О, Г. Каждая буква может встречаться в слове любое количество раз "
              "или не встречаться совсем. Буква Г должна встретиться в слове ровно один раз, а слово не может начинаться с буквы И. "
              "Сколько различных слов может составить Петя?",
         cond="w.count('Г') == 1 and w[0] != 'И'",
         chk=lambda w: sum(c == "Г" for c in w) == 1 and w[0] != "И",
         expl="Комбинаторно: выбираем позицию Г (5 способов). Если Г стоит первой, остальные 4 позиции — любые из 4 букв: 4^4 = 256. "
              "Если Г не первая (4 способа), первая буква — одна из П, Р, О (3 способа), остальные 3 позиции — по 4 варианта: 4·3·4^3 = 768. Итого 1024."),
    dict(ty=1, letters="АКЛОШ", L=6,
         text="Из букв Ш, К, О, Л, А составляются шестибуквенные слова. Буквы могут повторяться. Сколько существует слов, в которых "
              "никакие две гласные буквы не стоят рядом?",
         cond="all(not (w[i] in 'ОА' and w[i + 1] in 'ОА') for i in range(5))",
         chk=lambda w: not any(a in VOW and b in VOW for a, b in zip(w, w[1:])),
         expl="Можно решить динамикой: пусть g(k) и s(k) — число слов длины k, оканчивающихся на гласную и на согласную. "
              "g(k) = 2·s(k−1), s(k) = 3·(g(k−1) + s(k−1)). Но проще и надёжнее перебрать все 5^6 слов."),
    dict(ty=2, letters="АЛМОТ", L=4, query="index", target="ТОМА",
         text="Все четырёхбуквенные слова, составленные из букв А, Л, М, О, Т (буквы могут повторяться), записаны в алфавитном порядке и "
              "пронумерованы, начиная с 1. Начало списка:\n1. АААА\n2. АААЛ\n3. АААМ\n4. АААО\n5. АААТ\n6. ААЛА\n…\n"
              "Под каким номером в списке стоит слово ТОМА?",
         expl="Слова в алфавитном порядке — это числа в пятеричной системе, где А = 0, Л = 1, М = 2, О = 3, Т = 4. "
              "ТОМА = 4320₅ = 4·125 + 3·25 + 2·5 + 0 = 585. Нумерация начинается с 1, поэтому номер 585 + 1 = 586."),
    dict(ty=3, letters="0123456", L=5,
         text="Сколько существует пятизначных чисел, записанных в семеричной системе счисления, в записи которых ровно две цифры 5, "
              "причём эти цифры не стоят рядом?",
         cond="w[0] != '0' and w.count('5') == 2 and '55' not in w",
         chk=lambda w: w[0] != "0" and sum(c == "5" for c in w) == 2 and not any(a == b == "5" for a, b in zip(w, w[1:])),
         expl="Перебираем все пятизначные «слова» из цифр 0–6 и отбрасываем те, что начинаются с 0 (это не пятизначные числа). "
              "Остаются числа, где цифра 5 встречается ровно два раза и сочетания «55» нет."),
    dict(ty=1, letters="ЯНВАРЬ", L=5, distinct=True,
         text="Вася составляет пятибуквенные слова из букв слова ЯНВАРЬ. Каждая буква может входить в слово не более одного раза. "
              "Буква Ь не может стоять первой и не может стоять сразу после гласной. Сколько слов может составить Вася?",
         cond="len(set(w)) == 5 and w[0] != 'Ь' and 'ЯЬ' not in w and 'АЬ' not in w",
         chk=lambda w: len(set(w)) == 5 and w[0] != "Ь" and not any(b == "Ь" and a in VOW for a, b in zip(w, w[1:])),
         expl="Слова без повторов: перестановки по 5 из 6 букв. Удобно перебрать product и оставить слова с 5 различными буквами, "
              "без Ь в начале и без сочетаний «ЯЬ», «АЬ»."),
    dict(ty=2, letters="АВИКЛ", L=5, query="first", cond2="w[0] == 'Л' and w.count('К') == 2",
         chk2=lambda w: w[0] == "Л" and sum(c == "К" for c in w) == 2,
         text="Все пятибуквенные слова, составленные из букв В, И, Л, К, А (буквы могут повторяться), записаны в алфавитном порядке "
              "и пронумерованы, начиная с 1. Под каким номером стоит первое слово, которое начинается с буквы Л и содержит ровно две буквы К?",
         expl="Алфавитный порядок: А < В < И < К < Л, то есть кодируем буквы цифрами 0–4. Первое подходящее слово: после Л ставим "
              "как можно меньшие буквы — ЛААКК = 40033₅ = 4·625 + 3·5 + 3 = 2518, номер на 1 больше: 2519."),
    dict(ty=3, letters="01234567", L=6,
         text="Сколько существует шестизначных восьмеричных чисел, все цифры которых различны и никакие две чётные цифры не стоят рядом?",
         cond="w[0] != '0' and len(set(w)) == 6 and all(int(w[i]) % 2 or int(w[i + 1]) % 2 for i in range(5))",
         chk=lambda w: w[0] != "0" and len(set(w)) == 6 and not any(int(a) % 2 == 0 and int(b) % 2 == 0 for a, b in zip(w, w[1:])),
         expl="Восьмеричные цифры: чётные 0, 2, 4, 6 и нечётные 1, 3, 5, 7. Перебираем все шестизначные записи (8^6 ≈ 262 тыс.), "
              "оставляем записи без ведущего нуля, с различными цифрами и без двух соседних чётных."),
    dict(ty=1, letters="ЕЛОП", L=6,
         text="Игорь составляет коды длиной 6 из букв П, О, Л, Е. Буква П должна встречаться в коде ровно 2 раза, остальные буквы — "
              "любое количество раз. Коды, в которых буквы О и Е стоят рядом (в любом порядке), Игорь не использует. Сколько кодов может составить Игорь?",
         cond="w.count('П') == 2 and 'ОЕ' not in w and 'ЕО' not in w",
         chk=lambda w: sum(c == "П" for c in w) == 2 and not any({a, b} == {"О", "Е"} for a, b in zip(w, w[1:])),
         expl="Перебираем все 4^6 = 4096 кодов и проверяем два условия: ровно две буквы П и отсутствие соседних О и Е."),
    dict(ty=1, letters="АКЛОТ", L=5,
         text="Маша составляет пятибуквенные слова из букв К, О, Т, Л, А. Буквы могут повторяться. В каждом слове должно быть ровно две гласные, "
              "и эти гласные не должны стоять рядом. Сколько слов может составить Маша?",
         cond="sum(c in 'АО' for c in w) == 2 and all(not (w[i] in 'АО' and w[i + 1] in 'АО') for i in range(4))",
         chk=lambda w: sum(c in VOW for c in w) == 2 and not any(a in VOW and b in VOW for a, b in zip(w, w[1:])),
         expl="Комбинаторно: две несоседние позиции из пяти можно выбрать C(5, 2) − 4 = 6 способами; на каждую гласную позицию — 2 варианта (А или О), "
              "на каждую из трёх оставшихся — 3 согласные: 6 · 2² · 3³ = 648."),
    dict(ty=1, letters="АГЗОР", L=5, distinct=True,
         text="Сколько различных слов можно получить, переставляя буквы слова ГРОЗА, если гласные не могут стоять рядом, "
              "а буква Г не может быть последней? Каждая буква используется ровно один раз.",
         cond="len(set(w)) == 5 and 'АО' not in w and 'ОА' not in w and w[-1] != 'Г'",
         chk=lambda w: len(set(w)) == 5 and not any(a in VOW and b in VOW for a, b in zip(w, w[1:])) and w[-1] != "Г",
         expl="Всего перестановок 5! = 120. Гласные А и О стоят рядом в 2 · 4! = 48 из них, остаётся 72. Среди этих 72 слов с Г на конце: "
              "переставляем 4 остальные буквы так, чтобы А и О не стояли рядом: 4! − 2 · 3! = 12. Ответ: 72 − 12 = 60."),
    dict(ty=2, letters="ДЕМНО", L=4, query="last", cond2="w[0] in 'ЕО' and all(w[i] != w[i + 1] for i in range(3))",
         chk2=lambda w: w[0] in VOW and all(a != b for a, b in zip(w, w[1:])),
         text="Все четырёхбуквенные слова, составленные из букв Д, Е, М, О, Н (буквы могут повторяться), записаны в алфавитном порядке "
              "и пронумерованы, начиная с 1. Под каким номером стоит последнее слово, которое начинается с гласной буквы и в котором "
              "никакие две соседние буквы не совпадают?",
         expl="Алфавитный порядок: Д < Е < М < Н < О — это цифры 0–4 пятеричной системы. Последнее подходящее слово начинается с О и дальше "
              "берёт наибольшие буквы, не повторяя соседнюю: ОНОН = 4343₅ = 4·125 + 3·25 + 4·5 + 3 = 598, его номер 599."),
    dict(ty=2, letters="ВИКОР", L=5, query="index", target="РОВИК",
         text="Все пятибуквенные слова, составленные из букв К, О, Р, В, И (буквы могут повторяться), записаны в алфавитном порядке и "
              "пронумерованы, начиная с 1. Начало списка:\n1. ВВВВВ\n2. ВВВВИ\n3. ВВВВК\n4. ВВВВО\n5. ВВВВР\n6. ВВВИВ\n…\n"
              "Под каким номером в списке стоит слово РОВИК?",
         expl="В < И < К < О < Р соответствуют цифрам 0–4. РОВИК = 43012₅ = 4·625 + 3·125 + 0·25 + 1·5 + 2 = 2882, номер на 1 больше: 2883."),
    dict(ty=3, letters="0123456789ABCDEF", L=4,
         text="Сколько существует четырёхзначных чисел, записанных в шестнадцатеричной системе счисления, цифры которых идут "
              "в порядке невозрастания (каждая следующая цифра не больше предыдущей) и среди цифр есть хотя бы одна цифра A?",
         cond="w[0] != '0' and all(int(w[i], 16) >= int(w[i + 1], 16) for i in range(3)) and 'A' in w",
         chk=lambda w: w[0] != "0" and list(w) == sorted(w, key=lambda c: int(c, 16), reverse=True) and "A" in w,
         expl="Невозрастающие наборы из 4 цифр (с повторами) однозначно задаются мультимножеством цифр. Без ведущего нуля — значит, не все "
              "цифры нулевые. Удобнее перебрать все 16^4 = 65 536 записей и проверить условия программой."),
    dict(ty=3, letters="012345678", L=5,
         text="Сколько существует пятизначных чисел в девятеричной системе счисления, в записи которых ровно одна цифра 8, "
              "а никакие две нечётные цифры не стоят рядом?",
         cond="w[0] != '0' and w.count('8') == 1 and all(int(w[i]) % 2 == 0 or int(w[i + 1]) % 2 == 0 for i in range(4))",
         chk=lambda w: w[0] != "0" and sum(c == "8" for c in w) == 1 and not any(int(a) % 2 and int(b) % 2 for a, b in zip(w, w[1:])),
         expl="Девятеричные цифры 0–8: нечётные 1, 3, 5, 7. Перебираем все пятизначные записи (9^5 = 59 049), отбрасываем ведущий ноль "
              "и проверяем: цифра 8 ровно одна, соседних нечётных нет."),
]


def render(t):
    L, letters = t["L"], t["letters"]
    if t["ty"] == 2 and t["query"] == "index":
        code = f"""from itertools import product

for k, w in enumerate(product('{letters}', repeat={L}), 1):   # алфавитный порядок
    if ''.join(w) == '{t['target']}':
        print(k)
"""
    elif t["ty"] == 2 and t["query"] == "last":
        code = f"""from itertools import product

last = 0
for k, p in enumerate(product('{letters}', repeat={L}), 1):   # алфавитный порядок
    w = ''.join(p)
    if {t['cond2']}:
        last = k
print(last)
"""
    elif t["ty"] == 2:
        code = f"""from itertools import product

for k, p in enumerate(product('{letters}', repeat={L}), 1):   # алфавитный порядок
    w = ''.join(p)
    if {t['cond2']}:
        print(k)
        break
"""
    else:
        code = f"""from itertools import product

cnt = 0
for p in product('{letters}', repeat={L}):
    w = ''.join(p)
    if {t['cond']}:
        cnt += 1
print(cnt)
"""
    expl = t["expl"] + "\n\nПроверка перебором: itertools.product перебирает слова именно в алфавитном порядке, если буквы в строке отсортированы."
    return t["text"], expl, code


def words(letters, L):
    """Независимое перечисление через запись числа в системе с основанием len(letters)."""
    b = len(letters)
    for x in range(b ** L):
        d = []
        for _ in range(L):
            d.append(letters[x % b])
            x //= b
        yield "".join(reversed(d))


def solve(t):
    letters = "".join(sorted(t["letters"]))
    if t["ty"] == 2 and t["query"] == "index":
        return next(i for i, w in enumerate(words(letters, t["L"]), 1) if w == t["target"])
    if t["ty"] == 2 and t["query"] == "last":
        return max(i for i, w in enumerate(words(letters, t["L"]), 1) if t["chk2"](w))
    if t["ty"] == 2:
        return next(i for i, w in enumerate(words(letters, t["L"]), 1) if t["chk2"](w))
    return sum(1 for w in words(letters, t["L"]) if t["chk"](w))


# ---------- v138: генератор аналогов (ограничения из библиотеки, условие и проверка — двумя независимыми записями) ----------
import gen  # noqa: E402

REF = {1: "по образцу демоверсии КЕГЭ ФИПИ 2026, №8 (подсчёт слов)",
       2: "по образцу демоверсии КЕГЭ ФИПИ 2026, №8 (номер слова в алфавитном списке)",
       3: "по образцу демоверсии КЕГЭ ФИПИ 2026, №8 (числа в системе счисления)"}
_LW = {4: "четырёхбуквенные", 5: "пятибуквенные", 6: "шестибуквенные"}
_LN = {3: "трёхзначных", 4: "четырёхзначных", 5: "пятизначных", 6: "шестизначных"}
_BN = {4: "четверичной", 5: "пятеричной", 6: "шестеричной", 7: "семеричной", 8: "восьмеричной", 9: "девятеричной", 16: "шестнадцатеричной"}
_KW = {1: "ровно один раз", 2: "ровно два раза", 3: "ровно три раза"}
_SRC = ["ГРОЗА", "КОМПАС", "ВЕСНА", "ШКОЛА", "ПЕСОК", "ЛИМОН", "ТРАВА", "МОРЕ", "СОКОЛ", "ЗАМОК", "РАКЕТА", "ПЛАНЕТ", "СТОЛИК",
        "ОБЛАКО", "КАРТИНА", "МЕТРО", "ПОРТАЛ", "КЛЮЧ", "ФОРМУЛА", "БУКЕТ", "ДИСК", "ЛАДЬЯ", "ТЕОРИЯ", "ВОЛНА", "КУБИК"]
_NAMES = ["Петя", "Вася", "Маша", "Аня", "Игорь", "Оля", "Дима", "Катя", "Саша", "Лена"]


def _cons_letters(r, letters, L):
    """Ограничение на слово: (текст, условие для кода, независимая проверка)."""
    vow = "".join(c for c in letters if c in VOW)
    con = "".join(c for c in letters if c not in VOW)
    kinds = ["cnt", "first", "last", "adjeq", "pair", "atleast"]
    if vow and con:
        kinds += ["vv", "nvow", "cc"]
    k = r.choice(kinds)
    x, y = r.sample(letters, 2)
    if k == "cnt":
        m = r.choice([1, 2] if L < 6 else [1, 2, 3])
        return (f"Буква {x} должна встретиться в слове {_KW[m]}.", f"w.count('{x}') == {m}",
                lambda w, x=x, m=m: sum(1 for c in w if c == x) == m)
    if k == "atleast":
        return (f"Буква {x} должна встретиться в слове хотя бы один раз.", f"'{x}' in w", lambda w, x=x: any(c == x for c in w))
    if k == "first":
        return (f"Слово не может начинаться с буквы {x}.", f"w[0] != '{x}'", lambda w, x=x: w[:1] != x)
    if k == "last":
        return (f"Слово не может заканчиваться буквой {x}.", f"w[-1] != '{x}'", lambda w, x=x: w[len(w) - 1] != x)
    if k == "adjeq":
        return ("Никакие две одинаковые буквы не стоят рядом.", "all(w[i] != w[i + 1] for i in range(len(w) - 1))",
                lambda w: not any(a == b for a, b in zip(w, w[1:])))
    if k == "pair":
        return (f"Буквы {x} и {y} не могут стоять рядом (в любом порядке).", f"'{x}{y}' not in w and '{y}{x}' not in w",
                lambda w, x=x, y=y: not any({a, b} == {x, y} for a, b in zip(w, w[1:])))
    if k == "vv":
        return ("Никакие две гласные буквы не стоят рядом.", f"all(not (w[i] in '{vow}' and w[i + 1] in '{vow}') for i in range(len(w) - 1))",
                lambda w: not any(a in VOW and b in VOW for a, b in zip(w, w[1:])))
    if k == "cc":
        return ("Никакие две согласные буквы не стоят рядом.", f"all(not (w[i] in '{con}' and w[i + 1] in '{con}') for i in range(len(w) - 1))",
                lambda w: not any(a not in VOW and b not in VOW for a, b in zip(w, w[1:])))
    m = r.randint(1, L - 2)
    return (f"В слове {'должна' if m == 1 else 'должно'} быть ровно {['', 'одна гласная', 'две гласные', 'три гласные', 'четыре гласные'][m]}.",
            f"sum(c in '{vow}' for c in w) == {m}", lambda w, m=m: len([c for c in w if c in VOW]) == m)


def _letters(r):
    src = r.choice(_SRC)
    ls = sorted(set(src))
    if len(ls) < 4:
        return None, None
    if len(ls) > 6:
        ls = sorted(r.sample(ls, 6))
    return src, "".join(ls)


def _ty1(r):
    src, letters = _letters(r)
    if not letters:
        return None
    L = r.choice([4, 5, 5, 6]) if len(letters) <= 5 else r.choice([4, 5])
    distinct = r.random() < 0.2 and L <= len(letters)
    cs = [_cons_letters(r, letters, L) for _ in range(r.choice([1, 2, 2]))]
    if len({c[1] for c in cs}) < len(cs):
        return None
    tags = " ".join(c[0] for c in cs)
    if "гласн" in tags and ("гласные буквы не стоят" in tags or "согласные буквы не стоят" in tags) and tags.count("гласн") > 1:
        return None
    if tags.count("Буква") > 1 or ("Слово не может" in tags and tags.count("Слово не может") > 1):
        return None
    name = r.choice(_NAMES)
    shown = ", ".join(r.sample(list(letters), len(letters)))
    if distinct:
        intro = (f"{name} составляет {_LW[L]} слова из букв {shown}. Каждая буква может входить в слово не более одного раза.")
        cond = f"len(set(w)) == {L} and " + " and ".join(c[1] for c in cs)
        chks = [lambda w: all(w.count(c) <= 1 for c in w)] + [c[2] for c in cs]
    else:
        intro = (f"{name} составляет {_LW[L]} слова из букв {shown}. Каждая буква может встречаться в слове любое количество раз "
                 "или не встречаться совсем.")
        cond = " and ".join(c[1] for c in cs)
        chks = [c[2] for c in cs]
    text = intro + " " + " ".join(c[0] for c in cs) + f" Сколько различных слов может составить {name}{'а' if name in ('Петя', 'Вася', 'Дима', 'Саша') and False else ''}?"
    expl = (f"Всего слов длины {L} из {len(letters)} букв {len(letters)}^{L} = {len(letters) ** L}. "
            "Комбинаторный подсчёт возможен, но легко ошибиться с пересечениями условий, поэтому перебираем все слова и проверяем условия: "
            + "; ".join(c[0][:1].lower() + c[0][1:].rstrip(".") for c in cs) + ".")     # v139: буквы-названия не в нижний регистр
    return dict(ty=1, letters=letters, L=L, text=text, cond=cond, chk=lambda w, chks=chks: all(f(w) for f in chks), expl=expl,
                **({"distinct": True} if distinct else {}))


def _ty2(r):
    src, letters = _letters(r)
    if not letters:
        return None
    L = r.choice([4, 5]) if len(letters) <= 5 else 4
    shown = ", ".join(r.sample(list(letters), len(letters)))
    import itertools as _it
    first = ["".join(p) for p in _it.islice(_it.product(letters, repeat=L), 6)]
    head = (f"Все {_LW[L]} слова, составленные из букв {shown} (буквы могут повторяться), записаны в алфавитном порядке и пронумерованы, "
            "начиная с 1. Начало списка:\n" + "\n".join(f"{i + 1}. {w}" for i, w in enumerate(first)) + "\n…\n")
    q = r.choice(["index", "index", "first", "last"])
    order = " < ".join(letters)
    if q == "index":
        target = "".join(r.choice(letters) for _ in range(L))
        text = head + f"Под каким номером в списке стоит слово {target}?"
        expl = (f"Алфавитный порядок: {order}. Слова в таком списке — это записи чисел в системе с основанием {len(letters)}, где буквы — "
                f"цифры 0–{len(letters) - 1}. Переводим {target} в десятичную систему и прибавляем 1, потому что нумерация начинается с 1.")
        return dict(ty=2, letters=letters, L=L, query="index", target=target, text=text, expl=expl)
    c = _cons_letters(r, letters, L)
    cc = c[0].rstrip(".").replace("должна встретиться в слове", "встречается в слове").replace("В слове должно быть", "В слове").replace("В слове должна быть", "В слове").replace("не могут стоять", "не стоят").replace("Слово не может начинаться с", "Слово не начинается с").replace("Слово не может заканчиваться", "Слово не заканчивается")
    text = head + f"Под каким номером стоит {'первое' if q == 'first' else 'последнее'} слово, для которого выполнено условие «{cc}»?"
    expl = (f"Алфавитный порядок: {order} — это цифры 0–{len(letters) - 1} системы с основанием {len(letters)}. "
            f"{'Первое' if q == 'first' else 'Последнее'} подходящее слово ищем, двигаясь по списку {'с начала' if q == 'first' else 'с конца'}; "
            "его номер — значение записи плюс 1.")
    return dict(ty=2, letters=letters, L=L, query=q, cond2=c[1], chk2=c[2], text=text, expl=expl)


def _ty3(r):
    b = r.choice([4, 5, 6, 7, 8, 9, 16])
    L = {4: [5, 6], 5: [4, 5, 6], 6: [4, 5], 7: [4, 5], 8: [4, 5], 9: [4, 5], 16: [3, 4]}[b]
    L = r.choice(L)
    letters = "0123456789ABCDEF"[:b]
    d = r.choice(letters[1:])
    k = r.choice(["cnt", "odd", "even", "distinct", "nondec", "noteq", "cntd"])
    if k == "cnt":
        m = r.choice([1, 2])
        ph, cd, ch = (f"ровно {'одна цифра' if m == 1 else 'две цифры'} {d}", f"w.count('{d}') == {m}", lambda w: sum(c == d for c in w) == m)
    elif k == "cntd":
        ph, cd, ch = (f"хотя бы одна цифра {d}", f"'{d}' in w", lambda w: d in list(w))
    elif k == "odd":
        ph, cd, ch = ("никакие две нечётные цифры не стоят рядом", f"all(int(w[i], {b}) % 2 == 0 or int(w[i + 1], {b}) % 2 == 0 for i in range({L - 1}))",
                      lambda w: not any(int(x, 16) % 2 and int(y, 16) % 2 for x, y in zip(w, w[1:])))
    elif k == "even":
        ph, cd, ch = ("никакие две чётные цифры не стоят рядом", f"all(int(w[i], {b}) % 2 or int(w[i + 1], {b}) % 2 for i in range({L - 1}))",
                      lambda w: not any(int(x, 16) % 2 == 0 and int(y, 16) % 2 == 0 for x, y in zip(w, w[1:])))
    elif k == "distinct":
        ph, cd, ch = ("все цифры различны", f"len(set(w)) == {L}", lambda w: len(set(w)) == len(w))
    elif k == "nondec":
        ph, cd, ch = ("цифры идут в порядке неубывания (каждая следующая не меньше предыдущей)",
                      f"all(int(w[i], {b}) <= int(w[i + 1], {b}) for i in range({L - 1}))", lambda w: list(w) == sorted(w, key=lambda c: int(c, 16)))
    else:
        ph, cd, ch = ("никакие две одинаковые цифры не стоят рядом", f"all(w[i] != w[i + 1] for i in range({L - 1}))",
                      lambda w: not any(x == y for x, y in zip(w, w[1:])))
    extra = r.random() < 0.5 and k not in ("cnt", "cntd")
    if extra:
        m = r.choice([1, 2])
        ph += f", и в записи ровно {'одна цифра' if m == 1 else 'две цифры'} {d}"
        cd += f" and w.count('{d}') == {m}"
        ch0 = ch
        ch = (lambda w, ch0=ch0, m=m: ch0(w) and sum(c == d for c in w) == m)
    text = f"Сколько существует {_LN[L]} чисел, записанных в {_BN[b]} системе счисления, в записи которых {ph}?"
    expl = (f"Цифры {_BN[b]} системы: 0–{letters[-1]}. Перебираем все {L}-значные записи ({b}^{L} = {b ** L}), отбрасываем записи с ведущим "
            f"нулём (это не {_LN[L]} числа) и проверяем условие: {ph}.")
    return dict(ty=3, letters=letters, L=L, text=text, cond="w[0] != '0' and " + cd, chk=lambda w, ch=ch: w[0] != "0" and ch(w), expl=expl)


def _accept(t, a):
    if int(a) <= 0:
        return False
    if t["ty"] == 2 and t["query"] == "first":
        return int(a) > 6
    if t["ty"] == 2 and t["query"] == "last":
        return int(a) < len(t["letters"]) ** t["L"] - 3
    return True


gen.extend(sys.modules[__name__], [_ty1, _ty2, _ty3, _ty1, _ty2], 300, accept=_accept)

if __name__ == "__main__":
    main(sys.modules[__name__])
