"""v139: независимая проверка заданий «как на экзамене» — с файлами (tasks/*_f.json).

Файлы заданий строит генератор на Node (server/src/inf-files, его же использует сервер). Здесь они выгружаются на диск
(node scripts/inf_files.mjs <папка>) и разбираются заново своими средствами Python — без кода генератора:
  * *.ods / *.odt — это zip-контейнеры OpenDocument: проверяем «mimetype» (первый, без сжатия), META-INF/manifest.xml,
    разбираем content.xml (xml.etree): клетки с учётом number-columns-repeated / number-rows-repeated, даты, строки;
    у №18 стены восстанавливаются по жирным границам клеток (стили fo:border-*);
  * *.zip (ОГЭ №11–13) — распаковываем zipfile, PNG проверяем по сигнатуре, IHDR и распаковке IDAT;
  * *.txt — читаем как есть.
По прочитанным данным и параметрам вопроса (q) ответ считается заново отдельным решателем и сравнивается с answer в JSON.
Затем код из разбора выполняется в папке с файлами (рядом кладутся «сохранённые как CSV/TXT» версии таблиц и документа и
распакованные архивы — как сделал бы ученик) и должен напечатать ровно answer. Плюс: размеры файлов в JSON = настоящим,
в условии упомянуто имя каждого файла, последняя строка разбора — «Ответ: …».

Запуск: python3 -I content/inf/verify/files.py [ege_17 …]   (вызывается и из run_all.py)
"""
import csv
import io
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
import zlib
import xml.etree.ElementTree as ET
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
INF = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(INF))
TASKS = os.path.join(INF, "tasks")
NS = {
    "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
    "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
    "style": "urn:oasis:names:tc:opendocument:xmlns:style:1.0",
    "fo": "urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0",
}
A = lambda ns, k: "{%s}%s" % (NS[ns], k)  # noqa: E731
WORD = re.compile(r"[A-Za-zА-Яа-яЁё]+")


# ---------- чтение OpenDocument ----------
MAN = "urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"
# атрибуты, которые ссылаются на стили (каждый такой стиль должен быть описан в content.xml или styles.xml)
STYLE_REFS = [("table", "style-name"), ("table", "default-cell-style-name"), ("text", "style-name"), ("style", "parent-style-name"),
              ("style", "data-style-name"), ("style", "next-style-name"), ("style", "page-layout-name")]


def odf_open(path, mime):
    """Контейнер OpenDocument по правилам ODF 1.2 (часть 3, «Packages»): «mimetype» — первый, без сжатия и без extra-поля
    (по нему тип файла узнают по смещению 38); manifest перечисляет все части пакета с типами; content/styles/meta — правильный
    XML с office:version; корень content.xml — office:document-content с office:body; все ссылки на стили описаны."""
    raw = open(path, "rb").read()
    assert raw[:4] == b"PK\x03\x04" and raw[30:38] == b"mimetype" and raw[26:28] == b"\x08\x00" and raw[28:30] == b"\x00\x00", \
        "mimetype: первый, без extra-поля"
    assert raw[38:38 + len(mime)] == mime.encode(), "mimetype по смещению 38"
    z = zipfile.ZipFile(path)
    first = z.infolist()[0]
    assert first.filename == "mimetype" and first.compress_type == zipfile.ZIP_STORED, "mimetype должен идти первым и без сжатия"
    assert z.read("mimetype").decode() == mime, "mimetype"
    man = ET.fromstring(z.read("META-INF/manifest.xml"))
    assert man.tag == "{%s}manifest" % MAN and man.get("{%s}version" % MAN) == "1.2", "manifest: корень и версия"
    ent = {e.get("{%s}full-path" % MAN): e.get("{%s}media-type" % MAN) for e in man}
    assert ent.get("/") == mime, "manifest: тип документа"
    parts = {i.filename for i in z.infolist() if not i.filename.endswith("/")} - {"mimetype", "META-INF/manifest.xml"}
    assert parts == set(ent) - {"/"}, f"manifest: части пакета {sorted(parts ^ (set(ent) - {'/'}))}"
    assert all(ent[k] for k in parts), "manifest: у каждой части — media-type"
    assert z.testzip() is None, "CRC"
    docs = {}
    for nm, tag in (("content.xml", "document-content"), ("styles.xml", "document-styles"), ("meta.xml", "document-meta")):
        r = ET.fromstring(z.read(nm))
        assert r.tag == A("office", tag) and r.get(A("office", "version")) == "1.2", f"{nm}: корень и office:version"
        docs[nm] = r
    body = docs["content.xml"].find(A("office", "body"))
    kind = "spreadsheet" if mime.endswith("spreadsheet") else "text"
    assert body is not None and body.find(A("office", kind)) is not None, "office:body/office:" + kind
    defined = {"Default", "Standard"}
    for r in (docs["content.xml"], docs["styles.xml"]):
        for el in r.iter():
            if el.tag in (A("style", "style"), A("style", "default-style"), A("style", "page-layout"), A("style", "master-page")) \
                    or el.tag.startswith("{urn:oasis:names:tc:opendocument:xmlns:datastyle:1.0}"):
                if el.get(A("style", "name")):
                    defined.add(el.get(A("style", "name")))
    for r in (docs["content.xml"], docs["styles.xml"]):
        for el in r.iter():
            for ns, k in STYLE_REFS:
                v = el.get(A(ns, k))
                assert v is None or v in defined, f"стиль «{v}» не описан"
    return docs["content.xml"]


# ---------- v141: копия таблицы для Excel (*.xlsx, Office Open XML) ----------
SML = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
OREL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
S_ = lambda k: "{%s}%s" % (SML, k)  # noqa: E731


def col_index(ref):
    """«B3» → (2, 1): строка и столбец с нуля"""
    m = re.fullmatch(r"([A-Z]+)(\d+)", ref)
    c = 0
    for ch in m.group(1):
        c = c * 26 + ord(ch) - 64
    return int(m.group(2)) - 1, c - 1


def cell_name(r, c):
    name = ""
    c += 1
    while c:
        c, k = divmod(c - 1, 26)
        name = chr(65 + k) + name
    return f"{name}{r + 1}"


def read_xlsx(path):
    """Своё чтение *.xlsx (zipfile + xml.etree): пакет ([Content_Types].xml, связи), общие строки, стили (формат даты, границы).
    → ({лист: [[значение…]…]}, {лист: [[(l, r, t, b)…]…]}) — как read_ods; даты — «ГГГГ-ММ-ДД»."""
    import datetime
    z = zipfile.ZipFile(path)
    assert z.testzip() is None, "xlsx: CRC"
    ct = ET.fromstring(z.read("[Content_Types].xml"))
    over = {e.get("PartName"): e.get("ContentType") for e in ct if e.tag.endswith("Override")}
    assert over.get("/xl/workbook.xml", "").endswith("spreadsheetml.sheet.main+xml"), "xlsx: тип книги"
    for part in over:
        assert part[1:] in z.namelist(), f"xlsx: нет части {part}"
    for nm in z.namelist():
        if nm.endswith(".xml") or nm.endswith(".rels"):
            ET.fromstring(z.read(nm))
    rel = ET.fromstring(z.read("_rels/.rels"))
    assert any(e.get("Target") == "xl/workbook.xml" and e.get("Type") == OREL + "/officeDocument" for e in rel), "xlsx: связь с книгой"
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    wrel = {e.get("Id"): e.get("Target") for e in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    sst = ["".join(t.itertext()) for t in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(S_("si"))] if "xl/sharedStrings.xml" in z.namelist() else []
    st = ET.fromstring(z.read("xl/styles.xml"))
    datefmt = {int(f.get("numFmtId")) for f in st.iter(S_("numFmt")) if re.search(r"[dmy]", f.get("formatCode"))} | {14, 15, 16, 17, 22}
    bd = []
    for b in st.find(S_("borders")):
        bd.append(tuple((b.find(S_(sd)) is not None and b.find(S_(sd)).get("style") in ("thick", "medium")) for sd in ("left", "right", "top", "bottom")))
    xfs = [(int(x.get("numFmtId", "0")), int(x.get("borderId", "0"))) for x in st.find(S_("cellXfs"))]
    sheets, borders = {}, {}
    for sh in wb.find(S_("sheets")):
        root = ET.fromstring(z.read("xl/" + wrel[sh.get("{%s}id" % OREL)]))
        cells = {}
        for c in root.iter(S_("c")):
            i, j = col_index(c.get("r"))
            num, b = xfs[int(c.get("s", "0"))]
            v, t = c.find(S_("v")), c.get("t")
            if v is None:
                val = None
            elif t == "s":
                val = sst[int(v.text)]
            elif t == "str":
                val = v.text
            elif num in datefmt:
                val = (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(float(v.text)))).isoformat()
            else:
                val = int(v.text) if re.fullmatch(r"-?\d+", v.text) else float(v.text)
            cells[i, j] = (val, bd[b])
        n = max([i for i, _ in cells] + [-1]) + 1
        m = max([j for _, j in cells] + [-1]) + 1
        rows = [[cells.get((i, j), (None, None))[0] for j in range(m)] for i in range(n)]
        brd = [[cells.get((i, j), (None, (False,) * 4))[1] for j in range(m)] for i in range(n)]
        for r, b in zip(rows, brd):
            while r and r[-1] is None:
                r.pop()
                b.pop()
        sheets[sh.get("name")] = rows
        borders[sh.get("name")] = brd
    return sheets, borders


def check_xlsx(ods_path, xlsx_path):
    """Копия для Excel = таблица экзамена: те же листы, значения клеток и жирные границы; если есть openpyxl — читаем и им."""
    so, bo = read_ods(ods_path)
    sx, bx = read_xlsx(xlsx_path)
    assert list(so) == list(sx), f"xlsx: листы {list(sx)}"
    for nm in so:
        assert so[nm] == sx[nm], f"xlsx: данные листа «{nm}» не совпадают с ods"
        if any(any(x) for r in bo[nm] for x in r):
            assert bo[nm] == bx[nm], f"xlsx: жирные границы листа «{nm}» не совпадают с ods"
    try:
        import openpyxl  # noqa: PLC0415 — необязательная проверка (pip install openpyxl)
    except ImportError:
        return
    wb = openpyxl.load_workbook(xlsx_path)
    assert wb.sheetnames == list(so), "openpyxl: листы"
    for nm in so:
        got = []
        for r in wb[nm].iter_rows(values_only=True):
            r = [x.date().isoformat() if hasattr(x, "date") else x for x in r]
            while r and r[-1] is None:
                r.pop()
            got.append(r)
        while got and not got[-1]:
            got.pop()
        assert got == so[nm], f"openpyxl: данные листа «{nm}»"
        if nm == "Лист1" and any(any(x) for r in bo[nm] for x in r):
            ws = wb[nm]
            for i, row in enumerate(bo[nm]):
                for j, th in enumerate(row):
                    b = ws.cell(i + 1, j + 1).border
                    assert tuple(getattr(b, sd).style == "thick" for sd in ("left", "right", "top", "bottom")) == th, "openpyxl: границы"


# ---------- v141: №18 — решение в электронной таблице из разбора, выполненное на настоящем поле ----------
REF = re.compile(r"\$?([A-Z]+)\$?(\d+)")


def shift(formula, dr, dc):
    """Копирование формулы на dr строк и dc столбцов: относительные ссылки сдвигаются (с $ — нет), как в Calc и Excel"""
    def sub(m):
        s = m.group(0)
        ca, ra = s.startswith("$"), "$" in s[1:]
        r, c = col_index(m.group(1) + m.group(2))
        nm = cell_name(r if ra else r + dr, c if ca else c + dc)
        if ca or ra:
            col, row = re.fullmatch(r"([A-Z]+)(\d+)", nm).groups()
            nm = ("$" if ca else "") + col + ("$" if ra else "") + row
        return nm
    return REF.sub(sub, formula)


def sheet_eval(cells):
    """Значение клетки: число или формула вида =A1, =A1+B2, =МАКС(A1;B2)+C3, =МИН(…). Пустые клетки МАКС/МИН пропускают
    (МАКС только от пустых = 0), в сложении пустая клетка — 0 — так считают LibreOffice Calc и Excel."""
    memo = {}

    def val(ref):
        if ref not in memo:
            v = cells.get(ref)
            memo[ref] = expr(v[1:]) if isinstance(v, str) else v
        return memo[ref]

    def expr(s):
        parts, depth, cur = [], 0, ""
        for ch in s:
            depth += (ch == "(") - (ch == ")")
            if ch == "+" and depth == 0:
                parts.append(cur)
                cur = ""
            else:
                cur += ch
        parts.append(cur)
        return sum((term(p.strip()) or 0) for p in parts)

    def term(t):
        m = re.fullmatch(r"(МАКС|МИН)\((.*)\)", t)
        if m:
            vs = [x for x in (term(a.strip()) for a in m.group(2).split(";")) if x is not None]
            return (max if m.group(1) == "МАКС" else min)(vs) if vs else 0
        assert REF.fullmatch(t), f"формула: «{t}»"
        return val(t.replace("$", ""))
    return val


def sheet18(solution, g):
    """Выполняет шаги «В электронной таблице» из разбора №18 на поле из файла: «в X — `=…`, копируем на X:Y» (копирование
    со сдвигом относительных ссылок), «оставляем пустыми …: A1:B2, …» (очистка), затем значение в клетке ответа с МАКС и с МИН."""
    n = len(g)
    cells = {cell_name(i, j): g[i][j] for i in range(n) for j in range(n)}
    part = solution.split("**Программой")[0]
    for m in re.finditer(r"в ([A-Z]+\d+) — `(=[^`]+)`(?:[^,;\n]*?, копируем на ([A-Z]+\d+):([A-Z]+\d+))?", part):
        src, f = m.group(1), m.group(2)
        cells[src] = f
        if m.group(3):
            r0, c0 = col_index(src)
            a, b = col_index(m.group(3)), col_index(m.group(4))
            assert a[0] <= r0 <= b[0] and a[1] <= c0 <= b[1], f"{src} вне диапазона копирования"
            for r in range(a[0], b[0] + 1):
                for c in range(a[1], b[1] + 1):
                    cells[cell_name(r, c)] = shift(f, r - r0, c - c0)
    m = re.search(r"оставляем пустыми[^:]*: ([A-Z0-9:, ]+)\.", part)
    if m:
        for rg in m.group(1).split(", "):
            a, b = (rg.split(":") + [rg])[:2]
            (r0, c0), (r1, c1) = col_index(a), col_index(b)
            for r in range(r0, r1 + 1):
                for c in range(c0, c1 + 1):
                    cells.pop(cell_name(r, c), None)
    m = re.search(r"Максимальная сумма — в ([A-Z]+\d+).*?выделяем область ([A-Z]+\d+):([A-Z]+\d+) и заменяем МАКС на МИН", part, re.S)
    assert m, "в разборе нет клетки ответа и замены МАКС на МИН"
    (r0, c0), (r1, c1) = col_index(m.group(2)), col_index(m.group(3))
    assert (r0, c0, r1, c1) == (n + 1, 0, 2 * n, n - 1), "область формул — под полем, через пустую строку"
    for r in range(r0, r1 + 1):   # в области — только формулы (или пусто), ни одного числа
        for c in range(c0, c1 + 1):
            assert not isinstance(cells.get(cell_name(r, c)), (int, float)), "в области формул осталось число"
    mx = sheet_eval(cells)(m.group(1))
    mn = sheet_eval({k: (v.replace("МАКС", "МИН") if isinstance(v, str) else v) for k, v in cells.items()})(m.group(1))
    return f"{mx} {mn}"


def pt(v):
    """толщина границы «2.5pt solid #000000» → пункты"""
    if not v or v == "none":
        return 0.0
    m = re.match(r"([\d.]+)(pt|cm|mm|in)", v)
    if not m:
        return 0.0
    k = {"pt": 1, "cm": 28.3465, "mm": 2.83465, "in": 72}[m.group(2)]
    return float(m.group(1)) * k


def read_ods(path):
    """→ {лист: [[значение…]…]}, {лист: [[(l, r, t, b)…]…]} (жирные границы клеток)"""
    root = odf_open(path, "application/vnd.oasis.opendocument.spreadsheet")
    thick = {}
    for st in root.iter(A("style", "style")):
        p = st.find(A("style", "table-cell-properties"))
        if p is None:
            continue
        b = p.get(A("fo", "border"))
        sides = [p.get(A("fo", "border-" + s), b) for s in ("left", "right", "top", "bottom")]
        thick[st.get(A("style", "name"))] = tuple(pt(x) >= 1.0 for x in sides)
    sheets, borders = {}, {}
    for tb in root.iter(A("table", "table")):
        rows, brd = [], []
        for tr in tb.iter(A("table", "table-row")):
            row, br = [], []
            for tc in tr:
                if tc.tag not in (A("table", "table-cell"), A("table", "covered-table-cell")):
                    continue
                rep = int(tc.get(A("table", "number-columns-repeated"), "1"))
                t = tc.get(A("office", "value-type"))
                if t in ("float", "percentage", "currency"):
                    s = tc.get(A("office", "value"))
                    v = int(s) if re.fullmatch(r"-?\d+", s) else float(s)
                elif t == "date":
                    v = tc.get(A("office", "date-value"))[:10]
                elif t is not None:
                    v = "\n".join("".join(p.itertext()) for p in tc.findall(A("text", "p")))
                else:
                    v = None
                th = thick.get(tc.get(A("table", "style-name")), (False,) * 4)
                row += [v] * min(rep, 1000)
                br += [th] * min(rep, 1000)
            while row and row[-1] is None:
                row.pop()
                br.pop()
            rrep = int(tr.get(A("table", "number-rows-repeated"), "1"))
            for _ in range(min(rrep, 100000) if row else 1):
                rows.append(row)
                brd.append(br)
        while rows and not rows[-1]:
            rows.pop()
            brd.pop()
        sheets[tb.get(A("table", "name"))] = rows
        borders[tb.get(A("table", "name"))] = brd
    return sheets, borders


def read_odt(path):
    """→ список (вид, текст): ("h", "Глава I") или ("p", абзац) в порядке документа"""
    root = odf_open(path, "application/vnd.oasis.opendocument.text")
    body = root.find(A("office", "body")).find(A("office", "text"))
    out = []
    for el in body:
        if el.tag in (A("text", "p"), A("text", "h")):
            out.append(("h" if el.tag == A("text", "h") else "p", "".join(el.itertext())))
    return out


def check_png(data):
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "PNG: сигнатура"
    pos, idat, w, h = 8, b"", 0, 0
    while pos < len(data):
        ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        assert zlib.crc32(typ + body) == struct.unpack(">I", data[pos + 8 + ln:pos + 12 + ln])[0], "PNG: CRC"
        if typ == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", body[:10])
            assert bd == 8 and ct in (2, 6), "PNG: формат"
        elif typ == b"IDAT":
            idat += body
        pos += 12 + ln
    raw = zlib.decompress(idat)
    assert len(raw) == h * (w * 3 + 1), "PNG: размер данных"
    return w, h


# ---------- «сохранить как» (то, что сделал бы ученик перед программой) ----------
def cell_csv(v):
    if v is None:
        return ""
    if isinstance(v, float):
        return repr(v).replace(".", ",")
    if isinstance(v, int):
        return str(v)
    if re.fullmatch(r"\d{4}-\d\d-\d\d", v):
        return f"{v[8:10]}.{v[5:7]}.{v[:4]}"
    return v


def save_csv(rows, path):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\n")
        for r in rows:
            w.writerow([cell_csv(v) for v in r])


# ---------- независимые решатели по номерам ----------
def s_ege17(q, d):
    a = [int(x) for x in open(os.path.join(d, "17.txt")).read().split()]
    nd = lambda x: len(str(abs(x)))  # noqa: E731
    res = []
    if q["kind"] == 1:
        m = min(x for x in a if x > 0 and nd(x) == q["k"] and str(x).endswith(str(q["e"])))
        res = [x + y for x, y in zip(a, a[1:]) if (nd(x) == q["k"]) + (nd(y) == q["k"]) == 1 and (x + y) % m == 0]
    elif q["kind"] == 2:
        tot, n = sum(a), len(a)
        res = [x + y for x, y in zip(a, a[1:]) if (x % q["m"] == 0 or y % q["m"] == 0) and Fraction(x + y) < Fraction(tot, n)]
    elif q["kind"] == 3:
        m = max(x for x in a if str(abs(x))[-1] == str(q["e"]))
        res = [x * x + y * y for x, y in zip(a, a[1:]) if x * x + y * y >= m * m]
    else:
        m = max(x for x in a if str(abs(x))[-1] == str(q["e"]))
        res = [x + y + z for x, y, z in zip(a, a[1:], a[2:]) if [nd(x), nd(y), nd(z)].count(q["k"]) == 2 and x + y + z <= m]
    return f"{len(res)} {max(res)}"


def s_ege24(q, d):
    s = open(os.path.join(d, "24.txt")).read()
    assert set(s) <= set(q["al"]), "в файле лишние символы"
    if q["kind"] == 1:
        runs = re.split(r"(?<=(.))(?=\1)", s)  # режем между одинаковыми соседями
        return str(max(len(x) for x in runs[::2]))
    if q["kind"] == 2:
        c, k = q["c"], q["k"]
        idx = [i for i, ch in enumerate(s) if ch == c]
        best = 0
        for i in range(len(idx) - k + 1):
            left = idx[i - 1] + 1 if i > 0 else 0
            right = idx[i + k] - 1 if i + k < len(idx) else len(s) - 1
            best = max(best, right - left + 1)
        return str(best)
    p = q["p"]
    best, start = 0, 0
    for m in re.finditer("(?=" + re.escape(p) + ")", s):
        best = max(best, m.start() + 1 - start)
        start = m.start() + 1
    best = max(best, len(s) - start)
    return str(best)


def s_ege26(q, d):
    L = open(os.path.join(d, "26.txt")).read().split("\n")
    if q["kind"] == 1:
        S, N = map(int, L[0].split())
        a = sorted(int(x) for x in L[1:N + 1])
        assert len(a) == N
        from itertools import accumulate
        k = sum(1 for p in accumulate(a) if p <= S)
        # наибольший файл: перебираем кандидата на роль самого большого среди взятых
        rest = sum(a[:k - 1])
        big = max(x for x in a[k - 1:] if rest + x <= S)
        return f"{k} {big}"
    n = int(L[0])
    occ = defaultdict(set)
    for s in L[1:n + 1]:
        r_, c_ = map(int, s.split())
        occ[r_].add(c_)
    for r_ in sorted(occ, reverse=True):
        S = occ[r_]
        w = [c + 1 for c in S if c + 3 in S and c + 1 not in S and c + 2 not in S]
        if w:
            return f"{r_} {min(w)}"
    raise AssertionError("нет ответа")


def s_ege27(q, d):
    import numpy as np
    out = []
    # v152.3: формат 2027 — один файл 27.txt с q["k"] кластерами (раньше файлы 27_A.txt и 27_B.txt)
    for name, ncl in (("27.txt", q["k"]),):
        lines = open(os.path.join(d, name)).read().strip().split("\n")
        assert lines[0].strip() == "X Y", "заголовок"
        P = np.array([[float(v.replace(",", ".")) for v in s.split()] for s in lines[1:]])
        n = len(P)
        lab = -np.ones(n, dtype=int)
        cur = 0
        for s0 in range(n):  # компоненты связности с порогом h (поиск в ширину на numpy)
            if lab[s0] >= 0:
                continue
            lab[s0] = cur
            fr = [s0]
            while fr:
                D = np.sqrt(((P[None, :, :] - P[fr][:, None, :]) ** 2).sum(-1)) <= q["h"]
                nb = np.where(D.any(0) & (lab < 0))[0]
                lab[nb] = cur
                fr = list(nb)
            cur += 1
        assert cur == ncl, f"{name}: кластеров {cur}, ожидалось {ncl}"
        cs = []
        for c in range(cur):
            Q = P[lab == c]
            S = np.sqrt(((Q[:, None, :] - Q[None, :, :]) ** 2).sum(-1)).sum(1)
            o = np.sort(S)
            assert len(o) < 2 or o[1] - o[0] > 1e-7, "центр неоднозначен"
            cs.append((Q[int(np.argmin(S))], len(Q)))
        if q["kind"] == 1:
            px = sum(Fraction(repr(float(c[0][0]))) for c in cs) / len(cs)
            py = sum(Fraction(repr(float(c[0][1]))) for c in cs) / len(cs)
        else:
            m = max(c[1] for c in cs)
            assert [c[1] for c in cs].count(m) == 1
            c = [c for c in cs if c[1] == m][0][0]
            px, py = Fraction(repr(float(c[0]))), Fraction(repr(float(c[1])))
        out += [math.floor(px * 10000), math.floor(py * 10000)]
    return " ".join(map(str, out))


def s_ege09(q, d):
    rows = read_ods(os.path.join(d, "9.ods"))[0]
    rows = list(rows.values())[0]
    assert all(len(r) == q["w"] and all(isinstance(x, int) and x > 0 for x in r) for r in rows), "строки таблицы"
    good = []
    for r in rows:
        cnt = {x: r.count(x) for x in r}
        if q["kind"] == 1:
            ok = sorted(cnt.values()) == [1] * (q["w"] - 2) + [2]
            if ok:
                rep = [x for x in cnt if cnt[x] == 2][0]
                u = [x for x in r if x != rep]
                ok = Fraction(sum(u), len(u)) <= rep
        elif q["kind"] == 2:
            ok = len(cnt) == len(r) and 2 * (max(r) + min(r)) >= sum(r) - max(r) - min(r)
        else:
            t = sorted(r)
            ok = sum(x % 2 == 0 for x in r) == q["ev"] and (t[0] + t[-1]) ** 2 > sum(x * x for x in t[1:-1])
        good.append(ok)
    if q.get("ask") == "last":
        return str(max(i + 1 for i, g in enumerate(good) if g))
    if q.get("ask") == "sum":
        return str(sum(sum(r) for r, g in zip(rows, good) if g))
    return str(sum(good))


def s_ege22(q, d):
    sh = read_ods(os.path.join(d, "22.ods"))[0]
    rows = list(sh.values())[0]
    assert rows[0][0].startswith("ID процесса"), "заголовок"
    T, dep = {}, {}
    for pid, t, a in rows[1:]:
        T[pid] = t
        dep[pid] = [] if a == 0 else [a] if isinstance(a, int) else [int(x) for x in a.split(";")]
    memo = {}

    def fin(p):  # рекурсия с запоминанием — не опирается на порядок строк
        if p not in memo:
            memo[p] = max((fin(x) for x in dep[p]), default=0) + T[p]
        return memo[p]
    F = {p: fin(p) for p in T}
    if q["kind"] == 1:
        return str(max(F.values()))
    if q["kind"] == 2:
        return str(sum(1 for v in F.values() if v <= q["t"]))
    return str(F[q["x"]])


def s_ege18(q, d):
    sh, br = read_ods(os.path.join(d, "18.ods"))
    g, b = list(sh.values())[0], list(br.values())[0]
    n = q["n"]
    assert len(g) == n and all(len(r) == n for r in g), "размер поля"
    # стена между (i,j) и (i,j+1): жирная правая у левой клетки или левая у правой; аналогично по вертикали
    wr = lambda i, j: b[i][j][1] or b[i][j + 1][0]  # noqa: E731
    wd = lambda i, j: b[i][j][3] or b[i + 1][j][2]  # noqa: E731
    assert all(b[i][0][0] and b[i][n - 1][1] for i in range(n)) and all(b[0][j][2] and b[n - 1][j][3] for j in range(n)), "внешняя стена"
    INF_ = None
    res = []
    for f in (max, min):
        D = {}
        order = [(i, j) for i in range(n) for j in range(n)] if q["kind"] == 1 else [(i, j) for i in range(n - 1, -1, -1) for j in range(n)]
        start = (0, 0) if q["kind"] == 1 else (n - 1, 0)
        for i, j in order:
            if (i, j) == start:
                D[i, j] = g[i][j]
                continue
            c = []
            if j > 0 and not wr(i, j - 1) and D.get((i, j - 1)) is not None:
                c.append(D[i, j - 1])
            if q["kind"] == 1 and i > 0 and not wd(i - 1, j) and D.get((i - 1, j)) is not None:
                c.append(D[i - 1, j])
            if q["kind"] == 2 and i < n - 1 and not wd(i, j) and D.get((i + 1, j)) is not None:
                c.append(D[i + 1, j])
            D[i, j] = f(c) + g[i][j] if c else INF_
        res.append(D[(n - 1, n - 1) if q["kind"] == 1 else (0, n - 1)])
    return f"{res[0]} {res[1]}"


def s_ege03(q, d):
    sh = read_ods(os.path.join(d, "3.ods"))[0]
    assert list(sh) == ["Движение товаров", "Товар", "Магазин"], "листы"
    shop = {r[0]: r[1] for r in sh["Магазин"][1:]}
    good = {r[0]: r for r in sh["Товар"][1:]}
    tot = Fraction(0)
    for oid, date, sid, art, typ, n, price in sh["Движение товаров"][1:]:
        day = int(date[8:10])
        assert date[:7] == "2026-09"
        if shop[sid] != q["R"] or not q["d1"] <= day <= q["d2"]:
            continue
        if q["kind"] == 1 and art == q["g"]:
            tot += n if typ == "Поступление" else -n
        elif q["kind"] == 2 and good[art][1] == q["dep"] and typ == "Продажа":
            tot += n * price
        elif q["kind"] == 3 and good[art][1] == q["dep"] and typ == "Поступление":
            tot += n * Fraction(str(good[art][4]))
    assert tot.denominator == 1
    return str(tot.numerator)


def s_ege10(q, d):
    doc = read_odt(os.path.join(d, "10.odt"))
    chapters, cur = [], None
    for kind, t in doc:
        if kind == "h":
            cur = []
            chapters.append((t, cur))
        elif cur is not None:
            cur.append(t)
    assert len(chapters) == q["chapters"] and [h for h, _ in chapters][:3] == ["Глава I", "Глава II", "Глава III"], "главы"
    if q["kind"] == 1:
        part = chapters[q["a"] - 1:q["b"]]
        return str(sum(WORD.findall(p).count(q["w"]) for _, ps in part for p in ps))
    allw = [w for _, ps in chapters for p in ps for w in WORD.findall(p)]
    if q["kind"] == 2:
        return str(sum(1 for w in allw if w.lower() == q["w"]))
    c = q["w"]
    return str(sum(len(re.findall(re.escape(c), w.lower())) for w in allw if w.lower() != c))


def unzip_to(path, dst):
    z = zipfile.ZipFile(path)
    assert z.testzip() is None, "CRC архива"
    for i in z.infolist():
        assert not i.filename.startswith("/") and ".." not in i.filename, "путь в архиве"
    z.extractall(dst)
    return z


def s_oge11(q, d, ex):
    texts = {}
    for root, _, fs in os.walk(os.path.join(ex, "Тексты")):
        for f in fs:
            assert f.endswith(".txt")
            texts[os.path.join(root, f)] = open(os.path.join(root, f), encoding="utf-8").read()
    assert len(texts) >= 30
    if q["kind"] == 1:
        a, b = q["gap"].split("…")
        hits = [m.group(1) for t in texts.values() for m in re.finditer(re.escape(a) + r"(\w+)" + re.escape(b), t)]
        assert len(hits) == 1, f"совпадений {len(hits)}"
        return hits[0]
    if q["kind"] == 2:
        return str(sum(1 for t in texts.values() if q["w"] in {w.lower() for w in WORD.findall(t)}))
    hits = [p for p, t in texts.items() if q["s"] in t]
    assert len(hits) == 1
    return os.path.splitext(os.path.basename(hits[0]))[0]


def s_oge12(q, d, ex):
    root = os.path.join(ex, q["root"])
    n = 0
    for r_, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(r_, f)
            ext = f.rsplit(".", 1)[-1]
            data = open(p, "rb").read()
            if ext == "png":
                check_png(data)
            if ext in ("odt", "ods"):
                odf_open(p, "application/vnd.oasis.opendocument." + ("text" if ext == "odt" else "spreadsheet"))
            if ext == "json":
                json.loads(data)
            k = q["kind"]
            if (k == 1 and ext == q["e"]) or (k == 2 and ext in (q["e"], q["e2"])) or (k == 3 and ext == q["e"] and os.path.abspath(r_) != os.path.abspath(root)) \
                    or (k == 4 and ext == "txt" and len(data) > q["kb"] * 1024):
                n += 1
    return str(n)


def s_oge14(q, d):
    sh = read_ods(os.path.join(d, "14.ods"))[0]
    rows = list(sh.values())[0]
    assert len(rows) == 1001, "1000 строк данных"
    R = rows[1:]
    k = q["kind"]
    if k == 1:
        c = sum(1 for r in R if r[1] == q["okr"] and r[3] > q["t"])
        v = [Fraction(r[3]) for r in R if r[2] == q["subj2"]]
    elif k == 2:
        c = sum(1 for r in R if Fraction(str(r[1])) < q["fat"] and Fraction(str(r[2])) > q["prot"])
        v = [Fraction(r[4]) for r in R if Fraction(str(r[3])) > q["carb"]]
    else:
        c = sum(1 for r in R if r[4] == q["wind"] and Fraction(str(r[5])) > q["v"])
        v = [Fraction(str(r[1])) for r in R if int(r[0][5:7]) == q["month"]]
    m = sum(v) / len(v)
    avg = (Decimal(m.numerator) / Decimal(m.denominator)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{c} {avg}"


def check_oge13(q, d, ex):
    tops = os.listdir(ex)
    assert len(tops) == 1, "один каталог темы"
    base = os.path.join(ex, tops[0])
    names = sorted(os.listdir(base))
    assert names == ["Информация.odt", "Рисунок 1.png", "Рисунок 2.png", "Рисунок 3.png"], names
    doc = read_odt(os.path.join(base, "Информация.odt"))
    assert doc[0][1] == q["topic"] and sum(1 for k, _ in doc if k == "p") >= q["facts"] + 3, "документ с информацией"
    for i in (1, 2, 3):
        w, h = check_png(open(os.path.join(base, f"Рисунок {i}.png"), "rb").read())
        assert w >= 400 and h >= 300
    return ""


SOLVERS = {"ege_03": s_ege03, "ege_09": s_ege09, "ege_10": s_ege10, "ege_17": s_ege17, "ege_18": s_ege18, "ege_22": s_ege22,
           "ege_24": s_ege24, "ege_26": s_ege26, "ege_27": s_ege27}
ZIPPED = {"oge_11": s_oge11, "oge_12": s_oge12, "oge_13": check_oge13}


def prepare(base, d, w):
    """Рабочая папка ученика: копии файлов + «сохранённые как» CSV/TXT + распакованные архивы"""
    for f in os.listdir(d):
        shutil.copy(os.path.join(d, f), w)
    if base == "ege_03":
        sh = read_ods(os.path.join(d, "3.ods"))[0]
        for nm, fn in (("Движение товаров", "движение.csv"), ("Товар", "товар.csv"), ("Магазин", "магазин.csv")):
            save_csv(sh[nm], os.path.join(w, fn))
    for b, nm in (("ege_09", "9"), ("ege_22", "22"), ("ege_18", "18"), ("oge_14", "14")):
        if base == b:
            save_csv(list(read_ods(os.path.join(d, nm + ".ods"))[0].values())[0], os.path.join(w, nm + ".csv"))
    if base == "ege_10":
        doc = read_odt(os.path.join(d, "10.odt"))
        root = odf_open(os.path.join(d, "10.odt"), "application/vnd.oasis.opendocument.text")
        del root
        with open(os.path.join(w, "10.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(t for _, t in doc) + "\n")
    for f in os.listdir(d):
        if f.endswith(".zip"):
            unzip_to(os.path.join(d, f), w)


def run_solution(code, w):
    old = os.getcwd()
    buf = io.StringIO()
    try:
        os.chdir(w)
        import contextlib
        with contextlib.redirect_stdout(buf):
            exec(compile(code, "<solution>", "exec"), {"__name__": "__main__"})
    finally:
        os.chdir(old)
    return " ".join(buf.getvalue().split())


def check_task(args):
    base, i, t, dump = args
    tag = f"{base} [{i + 1}]"
    errs = []
    d = os.path.join(dump, f"{base}_{i + 1:04d}")
    try:
        assert t.get("exam") == "inf" and t.get("src") == "own" and t.get("fg") and t.get("ref"), "exam/src/fg/ref"
        names = sorted(os.listdir(d))
        assert names == sorted(f["name"] for f in t["files"]), f"файлы {names}"
        for f in t["files"]:
            assert os.path.getsize(os.path.join(d, f["name"])) == f["size"], f"размер {f['name']} не совпадает с JSON"
            assert f["name"] in t["text"], f"в условии не упомянут файл {f['name']}"
        with tempfile.TemporaryDirectory() as w:
            if base in ZIPPED:
                ex = os.path.join(w, "_ex")
                os.mkdir(ex)
                unzip_to(os.path.join(d, t["files"][0]["name"]), ex)
                got = ZIPPED[base](t["q"], d, ex)
            else:
                got = (SOLVERS.get(base) or globals()["s_" + base.replace("_", "")])(t["q"], d)
            if t.get("kind") == "развёрнутый":
                assert t["answer"] == "" and "Оценивание" in t["solution"], "развёрнутое задание"
                return tag, errs
            assert got == t["answer"], f"независимое решение даёт «{got}», в JSON «{t['answer']}»"
            for f in t["files"]:
                if f["name"].endswith(".ods"):   # v141: копия для Excel
                    check_xlsx(os.path.join(d, f["name"]), os.path.join(dump, "_xlsx", os.path.basename(d), f["name"][:-4] + ".xlsx"))
            if base == "ege_18":   # v141: формулы из разбора, «вписанные» в таблицу с настоящим полем, дают ответ
                g18 = list(read_ods(os.path.join(d, "18.ods"))[0].values())[0]
                got18 = sheet18(t["solution"], g18)
                assert got18 == t["answer"], f"формулы электронной таблицы из разбора дают «{got18}», ожидалось «{t['answer']}»"
            prepare(base, d, w)
            code = re.findall(r"```python\n(.*?)```", t["solution"], re.S)
            assert len(code) == 1, "в разборе должен быть один блок кода"
            out = run_solution(code[0], w)
            assert out == t["answer"], f"код из разбора печатает «{out}», ожидалось «{t['answer']}»"
            assert t["solution"].strip().split("\n")[-1] == f"Ответ: {t['answer']}", "последняя строка разбора"
    except AssertionError as e:
        errs.append(f"{tag}: {e}")
    except Exception as e:  # noqa: BLE001
        errs.append(f"{tag}: исключение {type(e).__name__}: {e}")
    return tag, errs


def main(only=None, verbose=True):
    files = sorted(f for f in os.listdir(TASKS) if f.endswith("_f.json"))
    bases = [f[:-7] for f in files if not only or f[:-7] in only]
    errs, total = [], 0
    dump = tempfile.mkdtemp(prefix="inf-files-")
    try:
        r = subprocess.run(["node", os.path.join(ROOT, "scripts", "inf_files.mjs"), dump, *bases], capture_output=True, text=True)
        if r.returncode:
            return 0, [f"выгрузка файлов: {r.stderr.strip()[-500:]}"]
        jobs = []
        for b in bases:
            arr = json.load(open(os.path.join(TASKS, b + "_f.json"), encoding="utf-8"))
            # одинаковая формулировка у разных заданий допустима (как на экзамене: другой файл — другое задание),
            # но файлы и ключи генератора должны быть разными
            import hashlib
            hs = [hashlib.sha1(b"".join(open(os.path.join(dump, f"{b}_{i + 1:04d}", f["name"]), "rb").read() for f in t["files"])).hexdigest() for i, t in enumerate(arr)]
            if len(set(hs)) != len(hs) or len({t["fg"] for t in arr}) != len(arr):
                errs.append(f"{b}: одинаковые файлы у разных заданий")
            jobs += [(b, i, t, dump) for i, t in enumerate(arr)]
        with ProcessPoolExecutor(max_workers=max(1, min(4, os.cpu_count() or 1))) as ex:
            res = list(ex.map(check_task, jobs, chunksize=1))
        by = defaultdict(list)
        for (tag, e), j in zip(res, jobs):
            by[j[0]] += e
            total += 1
        for b in bases:
            n = sum(1 for j in jobs if j[0] == b)
            if verbose:
                print(f"ФАЙЛЫ {b}: {n:3d} заданий — {'OK' if not by[b] else 'ОШИБОК ' + str(len(by[b]))}")
                for e in by[b]:
                    print("   ✗", e)
            errs += by[b]
    finally:
        shutil.rmtree(dump, ignore_errors=True)
    return total, errs


if __name__ == "__main__":
    n, e = main(sys.argv[1:] or None)
    print(f"\nЗаданий с файлами: {n}; ошибок: {len(e)}")
    sys.exit(1 if e else 0)
