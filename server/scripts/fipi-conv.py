# Разбор сборника ФИПИ ОГЭ (PDF из LaTeX) в задачи с формулами в LaTeX.
# Дроби — по горизонтальной черте с символами сверху и снизу, корни — по знаку √ и черте над подкоренным,
# степени и индексы — по мелкому шрифту выше/ниже строки. Текст — шрифт без имени (кириллица), формулы — шрифты CM*.
import pdfplumber, re, json, sys, unicodedata

F = "/mnt/user-data/attachments/d04b740a-0bdb-5c17-9209-2efe999e9cae/5f6fc99a-Otkryty_bank_zadach_OGE_po_matematike.pdf"

def ital(ch):
    if len(ch) != 1: return ch
    # Mathematical italic / bold etc. → латиница/греческие
    try:
        name = unicodedata.name(ch)
    except ValueError:
        return ch
    m = re.match(r"MATHEMATICAL (?:BOLD |ITALIC |BOLD ITALIC |SANS-SERIF |DOUBLE-STRUCK |SCRIPT )*(CAPITAL|SMALL) (\w+)", name)
    if m:
        cap, nm = m.groups()
        if len(nm) == 1:
            return nm if cap == "CAPITAL" else nm.lower()
        greek = {"ALPHA": "\\alpha", "BETA": "\\beta", "GAMMA": "\\gamma", "DELTA": "\\delta", "PI": "\\pi", "PHI": "\\varphi", "EPSILON": "\\varepsilon", "LAMDA": "\\lambda", "MU": "\\mu", "OMEGA": "\\omega", "THETA": "\\theta", "RHO": "\\rho", "SIGMA": "\\sigma", "TAU": "\\tau"}
        if nm in greek:
            g = greek[nm]
            return (g if cap == "SMALL" else g[0] + g[1].upper() + g[2:]) + " "
    return ch

SYM = {"·": "\\cdot ", "−": "-", "×": "\\times ", "≤": "\\le ", "≥": "\\ge ", "⩽": "\\le ", "⩾": "\\ge ", "∠": "\\angle ", "△": "\\triangle ", "∞": "\\infty ",
       "∪": "\\cup ", "∩": "\\cap ", "≠": "\\ne ", "∈": "\\in ", "⊥": "\\perp ", "∥": "\\parallel ", "°": "^\\circ", "∘": "\\circ", "π": "\\pi ", "α": "\\alpha ", "β": "\\beta ",
       "γ": "\\gamma ", "φ": "\\varphi ", "→": "\\to ", "±": "\\pm ", "÷": ":", "′": "'", "⋅": "\\cdot ", "∗": "*", "≈": "\\approx ", "⇒": "\\Rightarrow ", "{": "\\{", "}": "\\}", "%": "\\%", "⌒": "\\smile "}

def is_math(c):
    return "CM" in c["fontname"] or "MSB" in c["fontname"] or "rsfs" in c["fontname"].lower()

class Atom:
    def __init__(s, x0, x1, bl, tex, math, size=12, kind="ch", top=None, bot=None):
        s.x0, s.x1, s.bl, s.tex, s.math, s.size, s.kind = x0, x1, bl, tex, math, size, kind
        s.top = bl - 9 if top is None else top
        s.bot = bl + 3 if bot is None else bot
    @property
    def xc(s): return (s.x0 + s.x1) / 2

def lin(atoms, marks=True):
    """Атомы одной строки → LaTeX; мелкие символы — степени/индексы предыдущего атома."""
    if not atoms: return ""
    atoms = sorted(atoms, key=lambda a: a.x0)
    res = []
    mains = [round(a.bl, 1) for a in atoms if a.size >= 10.5 and a.kind == "ch"]
    base = max(set(mains), key=mains.count) if mains else None
    for a in atoms:
        if a.size < 10.5 and a.kind == "ch" and res and a.x0 - res[-1][3] < 3.5 and (res[-1][0].size >= 10.5 or res[-1][0].kind != "ch") and abs(a.bl - res[-1][0].bl) > 1.0:
            host = res[-1][0]
            hb = host.bl if host.kind in ("ch", "sqrt", "frac") or base is None else base
            (res[-1][1] if a.bl < hb - 1.5 else res[-1][2]).append(a)
            res[-1][3] = max(res[-1][3], a.x1)
        else:
            res.append([a, [], [], a.x1])
    s, prevx = "", None
    for a, sup, sub, xe in res:
        t = a.tex
        if sup: t += "^{" + lin([Atom(b.x0, b.x1, b.bl, b.tex, b.math, 12) for b in sup], False) + "}"
        if sub: t += "_{" + lin([Atom(b.x0, b.x1, b.bl, b.tex, b.math, 12) for b in sub], False) + "}"
        if prevx is not None and a.x0 - prevx > 2.2: s += " "
        if not a.math and marks and (sup or sub):
            s += a.tex + "\x01" + t[len(a.tex):] + "\x02"
        else:
            s += ("\x01" + t + "\x02") if (a.math and marks) else t
        prevx = xe
    return s

def build(chars, hlines, H):
    atoms = []
    for c in chars:
        t = re.sub("[\ufe00-\ufe0f]", "", c["text"])
        if not t.strip(): continue
        m = is_math(c) or t in "∠△⃒∣°∘"
        if t in "⃒∣": t = "|"
        tx = ital(t)
        if m: tx = SYM.get(tx, tx)
        elif t == "−": tx = "-"
        bl = H - c["matrix"][5]
        a = Atom(c["x0"], c["x1"], bl, tx, m, round(c["size"], 1), top=c["top"], bot=c["bottom"])
        if "CMEX" in c["fontname"]: a.kind = "big"; a.size = 12  # большие скобки, знаки
        if a.kind == "big" and any(b.kind == "big" and b.tex == a.tex and abs(b.x0 - a.x0) < 2 for b in atoms): continue  # составные части одной скобки
        atoms.append(a)
    used = set(); jobs = []
    # корни: знак √ + черта над подкоренным; дроби: черта с формулами сверху и снизу. Узкие конструкции — первыми (вложенность)
    for r in sorted([a for a in atoms if a.tex.startswith("√")], key=lambda a: -a.x0):
        cand = [(i, l) for i, l in enumerate(hlines) if i not in used and abs(l["x0"] - r.x1) < 2.5 and r.top - 4 < l["top"] < r.top + 5]
        if not cand: continue
        i, l = min(cand, key=lambda il: abs(il[1]["x0"] - r.x1))
        used.add(i); jobs.append((l["x1"] - l["x0"], "sqrt", r, l))
    for i, l in enumerate(hlines):
        if i not in used and l["x1"] - l["x0"] > 2.5: jobs.append((l["x1"] - l["x0"], "frac", None, l))
    for w, kind, r, l in sorted(jobs, key=lambda j: j[0]):
        if kind == "sqrt":
            if r not in atoms: continue
            ins = [a for a in atoms if a is not r and l["x0"] - 0.5 <= a.xc <= l["x1"] + 0.5 and l["top"] < a.bl < l["top"] + (32 if r.kind == "big" else 20)]
            for a in ins: atoms.remove(a)
            atoms.remove(r)
            main = [a for a in ins if a.size >= 10.5] or ins
            bl = max(set(round(a.bl, 1) for a in main), key=[round(a.bl, 1) for a in main].count) if main else r.bl
            atoms.append(Atom(r.x0, l["x1"], bl, "\\sqrt{" + lin(ins, False) + "}", True, 12, "sqrt", top=l["top"]))
            continue
        y = l["top"]
        inx = lambda a: l["x0"] - 1 <= a.xc <= l["x1"] + 1
        num = [a for a in atoms if inx(a) and (y - 15 < a.bl < y - 0.5 or (a.size < 10.5 and y - 24 < a.bl < y - 0.5) or (a.kind == "big" and y - 22 < (a.top + a.bot) / 2 < y))]
        den = [a for a in atoms if inx(a) and (y + 3 < a.bl < y + 20 or (a.size < 10.5 and y + 3 < a.bl < y + 26) or (a.kind == "big" and y < (a.top + a.bot) / 2 < y + 22))]
        num = [a for a in num if a.math]; den = [a for a in den if a.math]  # текст соседних строк — не часть дроби
        mainn = [a for a in num if a.size >= 10.5 and a.kind == "ch" or a.kind in ("frac", "sqrt")]
        if mainn: mb = max(a.bl for a in mainn); num = [a for a in num if a.bl > mb - 6 or a.size < 10.5 or a.kind == "big"]
        maind = [a for a in den if a.size >= 10.5 and a.kind == "ch" or a.kind in ("frac", "sqrt")]
        if maind: md = min(a.bl for a in maind); den = [a for a in den if a.bl < md + 6 or a.kind == "big"]
        if not num or not den or not all(a.math for a in num + den): continue
        for a in num + den: atoms.remove(a)
        atoms.append(Atom(l["x0"], l["x1"], y + 3.3, "\\dfrac{" + lin(num, False) + "}{" + lin(den, False) + "}", True, 12, "frac", top=min(a.top for a in num), bot=max(a.bot for a in den)))
    # системы: большая фигурная скобка слева, строки справа от неё → cases
    pieces = [a for a in atoms if a.tex in ("⎧", "⎨", "⎩", "⎪")]
    if pieces:  # скобка из частей ⎧⎨⎩ — одна большая
        for a in pieces: atoms.remove(a)
        atoms.append(Atom(min(a.x0 for a in pieces), max(a.x1 for a in pieces), pieces[0].bl, "\\{", True, 12, "big", top=min(a.top for a in pieces), bot=max(a.bot for a in pieces)))
    for B in [a for a in atoms if a.kind == "big" and a.tex in ("\\{", "{")]:
        if any(c.kind == "big" and c.tex in ("\\}", "}") and c.x0 > B.x1 and abs(c.top - B.top) < 6 for c in atoms): continue  # {…} — множество, не система
        cand = sorted([a for a in atoms if a is not B and a.x0 > B.x1 - 1 and B.top - 4 < a.bl < B.bot + 60], key=lambda a: a.bl)
        bls = []
        for a in [a for a in cand if a.size >= 10.5]:
            if not bls or a.bl - bls[-1] > 3: 
                if bls and a.bl - bls[-1] > 24: break
                bls.append(a.bl)
        if len(bls) < 2: continue
        rows = [a for a in cand if a.bl <= bls[-1] + 3]
        for a in rows: atoms.remove(a)
        atoms.remove(B)
        grp = [[b, []] for b in bls]
        for a in rows:
            g = min(grp, key=lambda g: abs(g[0] - a.bl) if (a.size >= 10.5 or a.bl <= g[0] + 1) else 99)
            g[1].append(a)
        grp = [g for g in grp if g[1]]
        def row(at):
            t = lin(at)  # с метками: текст → \text{}
            t = re.sub(r"\x02([^\x01]*?)\x01", lambda m: m.group(1) if not re.search("[а-яА-ЯёЁ]", m.group(1)) else "\\text{" + m.group(1) + "}", t)
            t = re.sub(r"^([^\x01]+)\x01", lambda m: "\\text{" + m.group(1) + "}", t)
            t = re.sub(r"\x02([^\x02]+)$", lambda m: "\\text{" + m.group(1) + "}" if re.search("[а-яА-ЯёЁ]", m.group(1)) else m.group(1), t)
            return t.replace("\x01", "").replace("\x02", "").strip()
        tex = "\\begin{cases} " + " \\\\ ".join(row(g[1]) for g in grp) + " \\end{cases}"
        left = [a for a in atoms if a.x1 < B.x0 + 1 and bls[0] - 2 < a.bl < bls[-1] + 2 and a.size >= 10.5]
        cbl = left[-1].bl if left else (bls[0] + bls[-1]) / 2
        atoms.append(Atom(B.x0, max(a.x1 for a in rows), cbl, tex, True, 12, "frac", top=B.top, bot=max(a.bot for a in rows)))
    # строки по базовой линии
    main = sorted([a for a in atoms if a.size >= 10.5 or a.kind != "ch"], key=lambda a: a.bl)
    small = [a for a in atoms if not (a.size >= 10.5 or a.kind != "ch")]
    lines = []
    for a in main:
        if a.kind == "big": continue
        if lines and abs(lines[-1][0] - a.bl) < 3.0: lines[-1][1].append(a)
        else: lines.append([a.bl, [a]])
    for a in [a for a in main if a.kind == "big"] + small:
        if not lines: lines.append([a.bl, [a]]); continue
        if a.kind == "big":
            L = min(lines, key=lambda L: abs((a.top + a.bot) / 2 - (L[0] - 3.5)))
        else:
            L = min(lines, key=lambda L: abs(a.bl - L[0]) if a.bl < L[0] + 6 else 99)
        L[1].append(a)
    return [lin(L[1]) for L in sorted(lines, key=lambda L: L[0])]

def to_text(lines):
    txt = ""
    for ln in lines:
        if re.search(r"[а-яё]-$", txt) and re.match(r"[а-яё]", ln): txt = txt[:-1] + ln
        elif txt: txt += " " + ln
        else: txt = ln
    txt = re.sub(r"\x02([\s.,;:]*?)\x01", lambda m: m.group(1) if m.group(1).strip() == "" else m.group(1), txt)
    def fm(m):
        f = re.sub(r"(\d),(\d)", r"\1{,}\2", m.group(1).strip())
        f = re.sub(r"(?<![a-zA-Z\\])(sin|cos|log|ln)(?![a-z])", r"\\\1 ", f)
        f = re.sub(r"(?<![a-zA-Z\\{])(ctg|tg)(?![a-z])", r"\\operatorname{\1}", f)
        f = re.sub(r"\s+([:;,])", r"\1", f)
        return "$" + f + "$"
    out = re.sub(r"\x01(.*?)\x02", fm, txt)
    out = re.sub(r"([а-яё/]+)\$(\^\{-?\d+\})\$", lambda m: "$\\text{" + m.group(1) + "}" + m.group(2) + "$", out)  # м/с² — единица целиком
    out = out.replace("$$", "")  # две формулы подряд — одна
    out = re.sub(r"\s+", " ", out).strip()
    return out

HDR = re.compile(r"^(Задача|Аналог)$")

def page_tasks(pdf, pno):
    pg = pdf.pages[pno - 1]
    words = pg.extract_words(extra_attrs=["size"])
    heads = []
    for i, w in enumerate(words):
        if w["text"] in ("Задача", "Аналог") and w["x0"] < 80 and i + 1 < len(words):
            m = re.match(r"^(\d+)\.(\d+)(?:\.(\d+))?\.$", words[i + 1]["text"])
            if m:
                tags = []
                j = i + 2
                while j < len(words) and abs(words[j]["top"] - w["top"]) < 3 and re.match(r"^[A-Z]{3,4}$", words[j]["text"]):
                    tags.append(words[j]["text"]); j += 1
                heads.append((w["top"], w["bottom"], int(m[1]), int(m[2]), int(m[3] or 0), tags))
    answ = [w for w in words if w["text"] == "Ответ:"]
    res = []
    H = pg.height
    for k, (top, bot, n, p, a, tags) in enumerate(heads):
        nxt = heads[k + 1][0] if k + 1 < len(heads) else H - 70
        aw = [w for w in answ if top < w["top"] < nxt]
        y0 = bot + 2
        y1 = min(nxt - 2, max(w["bottom"] for w in aw) + 20) if aw else nxt - 2
        boxes = [(w["x0"] - 8, w["top"] - 8, 530, w["bottom"] + 8) for w in aw]
        inbox = lambda o: any(bx0 <= o["x0"] and o["top"] >= by0 and o["bottom"] <= by1 for bx0, by0, bx1, by1 in boxes)
        chars = [c for c in pg.chars if y0 < (c["top"] + c["bottom"]) / 2 and c["top"] < y1 and not inbox(c) and not (c["size"] > 13 and not is_math(c))]
        hl = [l for l in pg.lines if abs(l["top"] - l["bottom"]) < 0.3 and y0 < l["top"] < y1 and l["x1"] - l["x0"] < 230 and not inbox(l)]
        hl += [{"x0": r["x0"], "x1": r["x1"], "top": (r["top"] + r["bottom"]) / 2, "bottom": (r["top"] + r["bottom"]) / 2} for r in pg.rects if r["bottom"] - r["top"] < 1.0 and y0 < r["top"] < y1 and r["x1"] - r["x0"] < 230 and not inbox(r)]
        figobj = [o for o in pg.curves if y0 < o["top"] < y1 and not inbox(o)] + [l for l in pg.lines if y0 < l["top"] < y1 and abs(l["top"] - l["bottom"]) >= 0.3 and not inbox(l)]
        figobj += [r for r in pg.rects if y0 < r["top"] < y1 and r["bottom"] - r["top"] >= 1.0 and r["x1"] - r["x0"] < 450 and not inbox(r)]
        fig, figchars = None, []
        if figobj:
            fig = [min(o["x0"] for o in figobj), min(o["top"] for o in figobj), max(o["x1"] for o in figobj), max(o["bottom"] for o in figobj)]
            # горизонтальные линии рисунка (оси, отрезки) — тоже рисунок, если касаются его рамки
            for l in list(hl):
                if l["top"] >= fig[1] - 3 and l["top"] <= fig[3] + 3 and l["x1"] >= fig[0] - 3 and l["x0"] <= fig[2] + 3 and (l["x1"] - l["x0"] > 60 or (fig[2] - fig[0]) > 40):
                    pass
            for l in hl:
                if fig[1] - 4 <= l["top"] <= fig[3] + 4 and l["x1"] >= fig[0] - 4 and l["x0"] <= fig[2] + 4 and not any(abs(l["top"] - c["top"]) < 30 and l["x0"] - 1 <= c["x0"] <= l["x1"] and is_math(c) and c["size"] >= 10.5 and c["bottom"] < l["top"] and l["top"] - c["bottom"] < 4 for c in []):
                    fig = [min(fig[0], l["x0"]), min(fig[1], l["top"]), max(fig[2], l["x1"]), max(fig[3], l["top"])]
            fx0, fy0, fx1, fy1 = fig[0] - 14, fig[1] - 16, fig[2] + 14, fig[3] + 18
            infig = lambda c: fx0 <= c["x0"] and c["x1"] <= fx1 and fy0 <= c["top"] and c["bottom"] <= fy1
            figchars = [c for c in chars if infig(c)]
            # текстовые слова (кириллица) внутри рамки — не подписи, оставляем в тексте
            figchars = [c for c in figchars if is_math(c) or not re.match(r"[а-яА-ЯёЁ]", c["text"])]
            chars = [c for c in chars if c not in figchars]
            hl = [l for l in hl if not (fx0 <= l["x0"] and l["x1"] <= fx1 and fy0 <= l["top"] <= fy1)]
        lines = build(chars, hl, H)
        res.append({"n": n, "p": p, "a": a, "tags": tags, "page": pno, "text": to_text(lines), "fig": fig, "figlabels": "".join(c["text"] for c in figchars), "box": [y0, y1]})
    return res

if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    pdf = pdfplumber.open(F)
    out = []
    for p in range(a, b + 1):
        out += page_tasks(pdf, p)
    json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False, indent=0)
    print(len(out))
