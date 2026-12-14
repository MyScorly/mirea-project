"""ОГЭ №7 — адрес файла в Интернете (URL из фрагментов)."""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main, md_table  # noqa: E402

N = 7
PREF = "oge"
TY = {1: "Собрать адрес файла из фрагментов"}
L7 = "АБВГДЕЖ"
# frags — фрагменты в том порядке, в каком они стоят в таблице (буквы А, Б, В, …)
TASKS = [
    dict(ty=1, proto="https", host="sport.ru", path="", file="team.htm", frags=[".htm", "sport", "/", "://", "team", ".ru", "https"]),
    dict(ty=1, proto="ftp", host="data.org", path="", file="map.zip", frags=["map", "ftp", ".org", "://", ".zip", "/", "data"]),
    dict(ty=1, proto="http", host="zoo.net", path="", file="cat.jpg", frags=["zoo", "/", "http", ".jpg", ".net", "cat", "://"]),
    dict(ty=1, proto="https", host="lib.edu", path="books/", file="list.txt", frags=["books/", "://", "list", "lib", "https", ".txt", ".edu/"]),
    dict(ty=1, proto="ftp", host="music.com", path="", file="song.mp3", frags=["://", ".mp3", "music", ".com", "ftp", "song", "/"]),
    dict(ty=1, proto="http", host="news.info", path="", file="today.pdf", frags=["today", ".info", "http", "/", ".pdf", "news", "://"]),
    dict(ty=1, proto="https", host="game.org", path="", file="level.dat", frags=["game", "level", "://", ".org", "https", "/", ".dat"]),
    dict(ty=1, proto="ftp", host="photo.ru", path="", file="sea.png", frags=[".ru", "ftp", "sea", "photo", "://", ".png", "/"]),
    dict(ty=1, proto="http", host="school.ru", path="", file="plan.doc", frags=[".doc", "://", "school", "plan", "http", "/", ".ru"]),
]


def url(t):
    return f"{t['proto']}://{t['host']}/{t['path']}{t['file']}"


def render(t):
    tab = md_table(["Буква", "Фрагмент"], [[L7[i], f"`{f}`"] for i, f in enumerate(t["frags"])])
    text = (f"Доступ к файлу **{t['file']}**, находящемуся на сервере **{t['host']}**"
            + (f" в каталоге **{t['path'].rstrip('/')}**" if t["path"] else "")
            + f", осуществляется по протоколу **{t['proto']}**. Фрагменты адреса файла закодированы буквами от А до Ж:\n\n{tab}\n\n"
            "Запишите последовательность букв, кодирующую адрес указанного файла в сети Интернет.")
    expl = ("1. Адрес файла устроен так: **протокол** `://` **сервер** `/` **каталог/** **имя файла**.\n"
            f"2. Собираем: `{url(t)}`.\n3. Подставляем вместо фрагментов их буквы по порядку.")
    code = f"""frags = {dict(zip(L7, t['frags']))!r}
target = '{url(t)}'
from itertools import permutations
for p in permutations(frags):
    if ''.join(frags[c] for c in p) == target:
        print(''.join(p))
"""
    return text, expl, code


def solve(t):
    target = url(t)
    # независимо: жадно-рекурсивный разбор адреса на фрагменты, каждый ровно один раз
    res = []

    def go(rest, used, acc):
        if not rest:
            if len(used) == len(t["frags"]):
                res.append(acc)
            return
        for i, f in enumerate(t["frags"]):
            if i not in used and rest.startswith(f):
                go(rest[len(f):], used | {i}, acc + L7[i])
    go(target, frozenset(), "")
    assert len(res) == 1, res
    assert sum(1 for p in itertools.permutations(t["frags"]) if "".join(p) == target) == 1
    return res[0]


# ---------- v138: генератор аналогов ----------
import gen  # noqa: E402

REF = "по образцу демоверсии ОГЭ ФИПИ 2026, №7 (адрес файла в Интернете)"
_HOST = ["sport", "data", "zoo", "lib", "music", "news", "game", "photo", "school", "city", "shop", "tour", "kino", "art", "math",
         "code", "site", "mail", "geo", "chess", "bio", "space", "auto", "travel", "lab", "quiz", "film", "park"]
_TLD = [".ru", ".com", ".org", ".net", ".edu", ".info", ".su"]
_FILE = ["team", "map", "cat", "list", "song", "today", "level", "sea", "plan", "report", "photo", "notes", "task", "menu", "price",
         "story", "draw", "graph", "rules", "table", "result", "poem"]
_EXT = [".htm", ".txt", ".doc", ".pdf", ".zip", ".jpg", ".png", ".mp3", ".dat", ".xls", ".gif", ".odt", ".ods", ".csv", ".py"]
_DIR = ["docs/", "books/", "img/", "files/", "data/", "home/", "pub/", "load/"]


def _mk(r):
    proto = r.choice(["http", "https", "ftp"])
    h, tld = r.choice(_HOST), r.choice(_TLD)
    fn, ext = r.choice(_FILE), r.choice(_EXT)
    if fn == h:
        return None
    if r.random() < 0.3:
        d = r.choice(_DIR)
        frags = [proto, "://", h, tld + "/", d, fn, ext]
        t = dict(ty=1, proto=proto, host=h + tld, path=d, file=fn + ext)
    else:
        frags = [proto, "://", h, tld, "/", fn, ext]
        t = dict(ty=1, proto=proto, host=h + tld, path="", file=fn + ext)
    r.shuffle(frags)
    t["frags"] = frags
    return t


gen.extend(sys.modules[__name__], [_mk], 250)

if __name__ == "__main__":
    main(sys.modules[__name__])
