# v90: импорт открытого банка ФИПИ ОГЭ в catalog.json.
# Наши типы, которых нет в ФИПИ, удаляются; совпавшие получают номер типа прототипа ФИПИ; задачи ФИПИ встают первыми.
# Вход (папка сверки): all.json (задачи), answers.json, heads.json (названия разделов), match/decision_*.json (решения по нашим типам).
import json, re, sys, collections
SRC, CAT = sys.argv[1], sys.argv[2]
PHASE = set(int(x) for x in sys.argv[3].split(","))  # номера, задачи ФИПИ которых загружаем сейчас
T = json.load(open(SRC + "/all.json")); A = json.load(open(SRC + "/answers.json")); H = json.load(open(SRC + "/heads.json"))
DEC = {}
for f in ("decision_06_12", "decision_13_19", "decision_20_25"):
    for n, d in json.load(open(f"{SRC}/match/{f}.json")).items():
        DEC[int(n)] = {o["ty"]: o for o in d["ours"]}
FIX = json.load(open(SRC + "/fixes.json")) if __import__("os").path.exists(SRC + "/fixes.json") else {}
cat = json.load(open(CAT))

def ans(n, v):
    v = (v or "").strip()
    if n == 24 or not v: return "доказательство"
    plain = re.sub(r"^\$(.*)\$$", r"\1", v).strip()
    if n == 19: return re.sub(r"[^0-9]", "", plain)
    p2 = plain.replace("{,}", ",").replace("\\,", "").strip()
    if re.fullmatch(r"-?\d[\d ]*(,\d+)?(\s*;\s*-?\d[\d ]*(,\d+)?)*", p2): return re.sub(r"(?<=\d) (?=\d)", "", p2)
    return v if v.startswith("$") or " и " in v else "$" + plain + "$"

name = lambda n, p: (H.get(f"{n}.{p}") or "").replace("№1–№5. ", "")
fipi = collections.defaultdict(list)
for t in T:
    if t["n"] not in PHASE or t["fig"] or set(t["tags"]) & {"OLD", "SIM"}: continue
    k = f"{t['n']}.{t['p']}" + (f".{t['a']}" if t["a"] else "")
    text = FIX.get(k, {}).get("text", t["text"]); a = FIX.get(k, {}).get("answer", A.get(k))
    if FIX.get(k, {}).get("drop"): continue
    fipi[t["n"]].append({"id": f"O{t['n']:02d}-F{t['p']}.{t['a']}", "exam": "oge", "n": t["n"], "text": text, "answer": ans(t["n"], a), "solution": "", "ty": t["p"], "tyName": name(t["n"], t["p"]), "src": "fipi"})
out, dropped, kept = [], collections.Counter(), collections.Counter()
byn = collections.defaultdict(list)
for x in cat:
    if x["exam"] == "oge" and not x.get("block") and x["n"] in DEC:
        d = DEC[x["n"]].get(x.get("ty", 0))
        if not d or not d["keep"]: dropped[x["n"]] += 1; continue
        x = {**x, "ty": d["fipi"], "tyName": name(x["n"], d["fipi"])}; kept[x["n"]] += 1
    byn[(x["exam"], x["n"])].append(x)
order = []
for x in cat:
    k = (x["exam"], x["n"])
    if k not in order: order.append(k)
for k in order:
    if k[0] == "oge": out += sorted(fipi.get(k[1], []), key=lambda x: (x["ty"], int(x["id"].split(".")[-1])))
    out += byn[k]
json.dump(out, open(CAT, "w"), ensure_ascii=False, separators=(",", ":"))
print("ФИПИ добавлено:", {n: len(v) for n, v in sorted(fipi.items())})
print("наших удалено:", dict(sorted(dropped.items()))); print("наших оставлено:", dict(sorted(kept.items())))
print("всего в каталоге:", len(out))
