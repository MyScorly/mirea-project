"""ОГЭ №12 — количество файлов в каталоге (мини-версия: дерево каталогов в условии)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import main  # noqa: E402

N = 12
PREF = "oge"
TY = {1: "Файлы с расширением (мини-версия без файла)", 2: "Файлы с расширением и размером (мини-версия без файла)", 3: "Файлы в папке с подпапками (мини-версия без файла)", 4: "Файлы с одним из двух расширений (мини-версия без файла)"}
# дерево: папка — dict, файл — размер в Кбайтах
TREES = {
    "Школа": {"Отчёт.docx": 120, "Расписание.xlsx": 45, "Фото": {"сбор.jpg": 2300, "линейка.jpg": 1800, "кружок.png": 640, "Выпуск": {"зал.jpg": 3100, "сцена.jpg": 2900, "видео.mp4": 51000}},
              "Документы": {"устав.pdf": 900, "приказ.docx": 64, "план.docx": 88, "Архив": {"2024.docx": 70, "2023.docx": 66, "старый.pdf": 1500}}, "логотип.png": 35},
    "Проект": {"main.py": 6, "utils.py": 3, "README.txt": 2, "data": {"input.txt": 410, "output.txt": 12, "big.csv": 8800, "tests": {"t1.txt": 1, "t2.txt": 1, "t3.txt": 2, "check.py": 4}},
               "img": {"plot.png": 210, "scheme.png": 95, "icon.svg": 4}, "old": {"main_v1.py": 5, "notes.txt": 7}},
    "Музыка": {"Классика": {"Бах.mp3": 7300, "Моцарт.mp3": 6100, "Чайковский.flac": 32000}, "Рок": {"трек1.mp3": 4200, "трек2.mp3": 3900, "Концерт": {"живьём.mp3": 9800, "обложка.jpg": 450, "тексты.txt": 6}},
               "плейлист.txt": 2, "обложка.jpg": 380},
}
TASKS = [
    dict(ty=1, tree="Школа", ext=".jpg"),
    dict(ty=2, tree="Школа", ext=".docx", size=68),
    dict(ty=3, tree="Школа", folder="Документы"),
    dict(ty=1, tree="Проект", ext=".txt"),
    dict(ty=2, tree="Проект", ext=".py", size=4),
    dict(ty=3, tree="Проект", folder="data"),
    dict(ty=1, tree="Музыка", ext=".mp3"),
    dict(ty=2, tree="Музыка", ext=".mp3", size=5000),
    dict(ty=3, tree="Музыка", folder="Рок"),
]


def listing(name, node, ind=0):
    out = [("    " * ind) + f"📁 {name}/"]
    for k, v in node.items():
        if isinstance(v, dict):
            out += listing(k, v, ind + 1)
        else:
            out.append(("    " * (ind + 1)) + f"{k}  ({v} Кбайт)")
    return out


def render(t):
    tree = TREES[t["tree"]]
    lst = "\n".join(listing(t["tree"], tree))
    if t["ty"] == 1:
        ask = f"Сколько файлов с расширением **{t['ext']}** содержится в каталоге **{t['tree']}** и во всех его подкаталогах?"
    elif t["ty"] == 2:
        ask = (f"Сколько файлов с расширением **{t['ext']}** размером **больше {t['size']} Кбайт** содержится в каталоге "
               f"**{t['tree']}** и во всех его подкаталогах?")
    elif t["ty"] == 4:   # v138: два расширения (как в демоверсии 2026)
        ask = (f"Сколько файлов с расширением **{t['ext']}** или **{t['ext2']}** содержится в каталоге **{t['tree']}** и во всех его "
               "подкаталогах?")
    else:
        ask = f"Сколько всего файлов (любых) содержится в папке **{t['folder']}** и во всех её подпапках?"
    text = f"Ниже показано содержимое каталога (на экзамене — настоящая папка на компьютере):\n\n```text\n{lst}\n```\n\n{ask}"
    expl = ("1. На экзамене удобно воспользоваться поиском в проводнике: в папке ввести маску `*" + (t.get("ext") or "") +
            "` — поиск идёт и по подпапкам" + (f" (затем то же для `*{t['ext2']}` и сложить)" if t.get("ext2") else "") + ". Для размера — сортировка по столбцу «Размер».\n"
            "2. Здесь считаем по дереву: заходим в каждую подпапку, не пропуская вложенные.")
    tree_py = repr(tree)
    if t["ty"] == 1:
        cond, start = f"name.endswith('{t['ext']}')", "tree"
    elif t["ty"] == 2:
        cond, start = f"name.endswith('{t['ext']}') and size > {t['size']}", "tree"
    elif t["ty"] == 4:
        cond, start = f"name.endswith('{t['ext']}') or name.endswith('{t['ext2']}')", "tree"
    else:
        cond, start = "True", f"tree['{t['folder']}']"
    code = f"""tree = {tree_py}

def count(folder):
    c = 0
    for name, size in folder.items():
        if isinstance(size, dict):        # подпапка
            c += count(size)
        elif {cond}:
            c += 1
    return c

print(count({start}))
"""
    return text, expl, code


def solve(t):
    # независимо: «плоский» список путей
    flat = []

    def walk(path, node):
        for k, v in node.items():
            if isinstance(v, dict):
                walk(path + k + "/", v)
            else:
                flat.append((path + k, v))
    walk(t["tree"] + "/", TREES[t["tree"]])
    if t["ty"] == 1:
        return sum(1 for p, s in flat if os.path.splitext(p)[1] == t["ext"])
    if t["ty"] == 2:
        return sum(1 for p, s in flat if os.path.splitext(p)[1] == t["ext"] and s > t["size"])
    if t["ty"] == 4:
        return sum(1 for p, s in flat if os.path.splitext(p)[1] in (t["ext"], t["ext2"]))
    pre = f"/{t['folder']}/"
    return sum(1 for p, s in flat if pre in "/" + p)


# ---------- v138: генератор аналогов: новые деревья каталогов ----------
import gen  # noqa: E402

REF = {1: "по образцу заданий ОГЭ, №12 (файлы с расширением)", 2: "по образцу заданий ОГЭ, №12 (файлы с расширением и размером)",
       3: "по образцу заданий ОГЭ, №12 (все файлы папки)", 4: "по образцу демоверсии ОГЭ ФИПИ 2026, №12 (файлы двух расширений)"}
_ROOTS = ["Учёба", "Каникулы", "Олимпиада", "Кружок", "Дача", "Спорт", "Библиотека", "Конференция", "Путешествие", "Робототехника",
          "Сайт", "Альбом", "Экзамены", "Газета", "Театр", "Лаборатория", "Хор", "Поход"]
_SUB = ["Фото", "Документы", "Архив", "Видео", "Черновики", "Задачи", "Отчёты", "Музыка", "Таблицы", "Презентации", "Старое", "Новое",
        "Код", "Тесты", "Картинки", "2025", "2026", "Итоги"]
_NAMES = ["план", "отчёт", "итоги", "список", "заметки", "схема", "фото", "задача", "решение", "таблица", "слайды", "запись", "обложка",
          "карта", "грамота", "анкета", "черновик", "песня", "клип", "данные", "проект", "тест", "лекция", "конспект"]
_EXT = {".docx": (20, 300), ".odt": (15, 250), ".pdf": (100, 3000), ".jpg": (300, 5000), ".png": (50, 1500), ".mp3": (2000, 9000),
        ".txt": (1, 40), ".xlsx": (10, 200), ".ods": (8, 180), ".py": (1, 12), ".mp4": (20000, 90000), ".pptx": (500, 6000)}


def _tree(r, depth, used):
    node = {}
    exts = sorted(_EXT)
    for _ in range(r.randint(2, 4)):
        ext = r.choice(exts)
        nm = r.choice(_NAMES) + (str(r.randint(1, 9)) if r.random() < 0.3 else "") + ext
        if nm in node:
            continue
        lo, hi = _EXT[ext]
        node[nm] = r.randint(lo, hi)
    if depth > 0:
        for _ in range(r.randint(1, 3) if depth > 1 else r.randint(0, 2)):
            free = [x for x in _SUB if x not in used]
            if not free:
                break
            sub = r.choice(free)
            used.add(sub)
            node[sub] = _tree(r, depth - 1, used)
    return node


_R = gen.rng(sys.modules[__name__], "trees")
_NEW = []
for _name in _ROOTS:
    TREES[_name] = _tree(_R, 2 + (_R.random() < 0.4), set())
    _NEW.append(_name)


def _files(node, acc=None):
    acc = [] if acc is None else acc
    for k, v in node.items():
        if isinstance(v, dict):
            _files(v, acc)
        else:
            acc.append((k, v))
    return acc


def _mk(r):
    name = r.choice(_NEW)
    tree = TREES[name]
    fl = _files(tree)
    exts = sorted({os.path.splitext(k)[1] for k, _ in fl})
    ty = r.choice([1, 2, 3, 4, 4])
    if ty == 3:
        subs = [k for k, v in tree.items() if isinstance(v, dict)]
        if not subs:
            return None
        return dict(ty=3, tree=name, folder=r.choice(subs))
    ext = r.choice(exts)
    if ty == 1:
        return dict(ty=1, tree=name, ext=ext)
    if ty == 4:
        if len(exts) < 2:
            return None
        e1, e2 = r.sample(exts, 2)
        return dict(ty=4, tree=name, ext=e1, ext2=e2)
    sizes = sorted(v for k, v in fl if k.endswith(ext))
    if len(sizes) < 3:
        return None
    return dict(ty=2, tree=name, ext=ext, size=sizes[len(sizes) // 2])


gen.extend(sys.modules[__name__], [_mk], 64, accept=lambda t, a: int(a) >= 2)

if __name__ == "__main__":
    main(sys.modules[__name__])
