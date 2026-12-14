import pdfplumber, re, json
from conv import F, build, to_text, is_math
pdf = pdfplumber.open(F)
out = {}
import sys
key_dbg = sys.argv[1:]
for pno in range(1144, 1253):
    pg = pdf.pages[pno - 1]; H = pg.height
    words = pg.extract_words()
    labs = [w for w in words if re.match(r"^№\d+\.\d+(\.\d+)?$", w["text"])]
    if not labs: continue
    xs = sorted(set(round(w["x0"] / 40) for w in labs))
    cols = sorted(set(round(w["x0"]) for w in labs))
    # колонки: группируем по x
    groups = []
    for w in sorted(labs, key=lambda w: w["x0"]):
        if groups and abs(groups[-1][0] - w["x0"]) < 40: groups[-1][1].append(w)
        else: groups.append([w["x0"], [w]])
    for gi, (gx, ws) in enumerate(groups):
        xend = groups[gi + 1][0] - 4 if gi + 1 < len(groups) else pg.width - 30
        ws.sort(key=lambda w: w["top"])
        ctr = lambda w: (w["top"] + w["bottom"]) / 2
        for k, w in enumerate(ws):
            y0 = w["top"] - 14; y1 = (ws[k + 1]["top"] - 2) if k + 1 < len(ws) else H - 75
            near = lambda c: min(ws, key=lambda v: abs((c["top"] + c["bottom"]) / 2 - ctr(v))) is w
            chars = [c for c in pg.chars if w["x1"] + 1 < c["x0"] and c["x1"] < xend and y0 < (c["top"] + c["bottom"]) / 2 < y1 and near(c)]
            hl = [l for l in pg.lines if abs(l["top"] - l["bottom"]) < 0.3 and y0 < l["top"] < y1 and w["x1"] < l["x0"] and l["x1"] < xend]
            hl += [{"x0": r["x0"], "x1": r["x1"], "top": (r["top"] + r["bottom"]) / 2, "bottom": (r["top"] + r["bottom"]) / 2} for r in pg.rects if r["bottom"] - r["top"] < 1.0 and y0 < r["top"] < y1 and w["x1"] < r["x0"] and r["x1"] < xend]
            t = to_text(build(chars, hl, H)).strip()
            if key_dbg and w["text"][1:] in key_dbg: print(w["text"], [(c["text"], round(c["x0"])) for c in chars], [(round(l["x0"]), round(l["x1"]), round(l["top"])) for l in hl], t)
            t = re.sub(r"\.$", "", t.replace("$.", "$").strip()).strip()
            out[w["text"][1:]] = t
json.dump(out, open("answers.json", "w"), ensure_ascii=False, indent=0)
print(len(out))
# простые числовые ответы — берём из текстового слоя (надёжнее, чем по символам)
import glob
lay = {}
for pno in range(1144, 1253):
    for m in re.finditer(r"№(\d+\.\d+(?:\.\d+)?)\s+(−?\d{1,3}(?: \d{3})*(?:,\d+)?)\.(?=\s{2,}|\s*$)", open(f"p{pno}.txt").read()):
        lay[m.group(1)] = m.group(2).replace("−", "-").replace(" ", "")
fixed = 0
for k, v in lay.items():
    cur = re.sub(r"^\$|\$$", "", out.get(k, "")).replace(" ", "").replace("{,}", ",")
    if re.search(r"\\|√", out.get(k, "")): continue  # в ответе корень/дробь — текстовый слой их теряет
    if cur != v: fixed += 1
    out[k] = v
json.dump(out, open("answers.json", "w"), ensure_ascii=False, indent=0)
print("числовые из текста:", len(lay), "исправлено:", fixed)
