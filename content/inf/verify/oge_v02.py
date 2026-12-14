"""ОГЭ №2 — декодирование сообщения."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main, md_table  # noqa: E402

N = 2
PREF = "oge"
TY = {1: "Расшифровка по префиксному коду", 2: "Какая шифровка расшифровывается однозначно"}
TASKS = [
    dict(ty=1, who="Разведчик передал в штаб", code={"А": "00", "Б": "010", "В": "011", "Г": "10", "Д": "110", "Е": "111"}, word="БЕДА"),
    dict(ty=1, who="Робот-курьер получил", code={"К": "0", "Л": "100", "М": "101", "Н": "1100", "О": "1101", "П": "111"}, word="ПОЛК"),
    dict(ty=1, who="Метеостанция отправила", code={"Р": "11", "С": "10", "Т": "011", "У": "010", "Ф": "001", "Х": "000"}, word="ХРУСТ"),
    dict(ty=1, who="Школьный сервер записал", code={"Л": "1", "И": "01", "М": "001", "А": "0001", "Е": "00001", "К": "00000"}, word="МИЛА"),
    dict(ty=2, code={"К": "11", "О": "00", "Т": "000", "Р": "100", "А": "0"}, msgs=["1100000", "0000011", "100011"]),
    dict(ty=2, code={"Л": "01", "Е": "100", "С": "110", "Н": "011", "О": "0"}, msgs=["01100110", "1100011", "01100011"]),
    dict(ty=2, code={"М": "00", "И": "010", "Р": "1", "А": "011", "Ш": "10"}, msgs=["000101", "100111", "101000"]),
    dict(ty=2, code={"Д": "011", "У": "01", "Б": "001", "Ы": "100", "Г": "010"}, msgs=["01101001", "01001001100", "0010101101"]),
    dict(ty=2, code={"В": "000", "О": "110", "Л": "11", "Н": "001", "А": "011"}, msgs=["00011011001011", "001110000011", "11011000011"]),
]


def encode(word, code):
    return "".join(code[c] for c in word)


def table(code):
    return md_table(list(code), [list(code.values())])


def render(t):
    code = t["code"]
    if t["ty"] == 1:
        msg = encode(t["word"], code)
        text = (f"{t['who']} сообщение, закодированное двоичным кодом. Каждая буква кодируется так:\n\n{table(code)}\n\n"
                f"Получена цепочка:\n\n`{msg}`\n\nРасшифруйте сообщение и запишите в ответе получившееся слово.")
        expl = ("1. Код префиксный: ни одно кодовое слово не является началом другого. Значит, цепочку можно читать слева "
                "направо, отрезая каждый раз единственный подходящий код.\n"
                "2. Программа перебирает все способы разрезать цепочку на коды букв — способ получается один.")
    else:
        ms = t["msgs"]
        text = (f"Мальчик шифрует слова, записывая вместо каждой буквы её код:\n\n{table(code)}\n\n"
                "Некоторые цепочки можно расшифровать не единственным способом. Даны три шифровки:\n\n"
                + "\n".join(f"- `{m}`" for m in ms)
                + "\n\nТолько одна из них расшифровывается однозначно. Найдите её и запишите в ответе расшифрованное слово.")
        expl = ("1. Код не префиксный (например, один код — начало другого), поэтому у цепочки может быть несколько расшифровок.\n"
                "2. Для каждой шифровки перебираем все способы разрезать её на коды букв (рекурсией).\n"
                "3. Ответ — та шифровка, у которой ровно одна расшифровка.")
    msgs = [encode(t["word"], code)] if t["ty"] == 1 else t["msgs"]
    code_py = f"""code = {code!r}

def decode(s):
    \"\"\"все способы расшифровать цепочку s\"\"\"
    if s == '':
        return ['']
    res = []
    for letter, c in code.items():
        if s.startswith(c):
            res += [letter + rest for rest in decode(s[len(c):])]
    return res

for s in {msgs!r}:
    words = decode(s)
    if len(words) == 1:
        print(words[0])
"""
    return text, expl, code_py


def all_decodings(s, code):
    # независимо: динамика по позициям — ways[i] = список расшифровок префикса длины i
    ways = [[] for _ in range(len(s) + 1)]
    ways[0] = [""]
    inv = {v: k for k, v in code.items()}
    for i in range(1, len(s) + 1):
        for j in range(max(0, i - 6), i):
            if s[j:i] in inv:
                ways[i] += [w + inv[s[j:i]] for w in ways[j]]
    return ways[len(s)]


def solve(t):
    code = t["code"]
    assert len(set(code.values())) == len(code)
    if t["ty"] == 1:
        vals = list(code.values())
        assert not any(a != b and b.startswith(a) for a in vals for b in vals), "код не префиксный"
        d = all_decodings(encode(t["word"], code), code)
        assert d == [t["word"]], d
        return t["word"]
    uniq = [all_decodings(m, code) for m in t["msgs"]]
    one = [d[0] for d in uniq if len(d) == 1]
    assert len(one) == 1, [len(d) for d in uniq]
    return one[0]


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = {1: "по образцу заданий ОГЭ, №2 (расшифровка по префиксному коду)",
       2: "по образцу демоверсии ОГЭ ФИПИ 2026, №2 (однозначная расшифровка сообщения)"}
_WORDS = ["ЛАМА", "КОРТ", "МОРС", "ТОРТ", "САЛОН", "ЛОТОК", "КАРТА", "МАРКА", "СТОЛ", "КОТ", "РОМ", "СОК", "КРОТ", "МОСТ", "ЛАСКА",
          "ТРАКТ", "КОЛОС", "СЛОН", "НОРКА", "ОКНО", "ЛЕС", "ВЕСНА", "НЕВА", "СЕНО", "ВАННА", "ЛЕНТА", "ТЕСТО", "СЕТКА", "ВЕТКА",
          "ДОМ", "ДУБ", "БУДКА", "ГУБА", "ДОБРО", "ГРОМ", "БОРТ", "РАДУГА", "ДОРОГА", "ГОРА", "БАРОН", "ПАРК", "ПИРОГ", "ПИЛОТ",
          "ЛИПА", "ПОЛКА", "ПАЛКА", "ТИГР", "КИТ", "ИГРА", "ТРИО", "ЗИМА", "ЗОНТ", "МАЗЬ", "ФОНАРЬ", "ШАР", "ШАРФ", "ФАРШ"]
_WHO = ["Разведчик передал в штаб", "Робот-курьер получил", "Метеостанция отправила", "Школьный сервер записал", "Радиолюбитель принял",
        "Марсоход отправил на Землю", "Дежурный получил по рации", "Датчик передал"]


def _prefix(r, letters):
    """Случайный префиксный код: разбиваем множество букв по двоичному дереву."""
    def build(ls, pre):
        if len(ls) == 1:
            return {ls[0]: pre or "0"}
        k = r.randint(1, len(ls) - 1)
        out = build(ls[:k], pre + "0")
        out.update(build(ls[k:], pre + "1"))
        return out
    ls = list(letters)
    r.shuffle(ls)
    code = build(ls, "")
    if max(len(v) for v in code.values()) > 5:
        return None
    return dict(sorted(code.items()))


def _ty1(r):
    w = r.choice(_WORDS)
    letters = sorted(set(w))
    pool = [c for c in "АБВГДЕИКЛМНОПРСТУ" if c not in letters]
    letters += r.sample(pool, max(0, r.randint(5, 6) - len(letters)))
    code = _prefix(r, sorted(letters))
    if not code:
        return None
    return dict(ty=1, who=r.choice(_WHO), code=code, word=w)


def _ty2(r):
    ws = r.sample(_WORDS, 3)
    letters = sorted(set("".join(ws)))
    if not 4 <= len(letters) <= 6:
        return None
    codes = set()
    code = {}
    for c in letters:
        for _ in range(50):
            v = "".join(r.choice("01") for _ in range(r.choice([1, 2, 2, 3, 3])))
            if v not in codes:
                break
        else:
            return None
        codes.add(v)
        code[c] = v
    msgs = [encode(w, code) for w in ws]
    uniq = [len(all_decodings(m, code)) == 1 for m in msgs]
    if sum(uniq) != 1 or any(len(m) > 18 for m in msgs):
        return None
    return dict(ty=2, code=code, msgs=msgs)


gen.extend(sys.modules[__name__], [_ty1, _ty2, _ty2], 250, max_tries=200000)

if __name__ == "__main__":
    main(sys.modules[__name__])
