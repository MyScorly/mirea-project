// №4 — орфоэпия (ударение). Источник слов — орфоэпический словник ФИПИ (приложение к материалам КИМ ЕГЭ),
// он же в content/rus/extra.json (страница «stress»). Каждое слово: верная форма (ударная — заглавная) + подсказка.
// Неверная форма строится кодом: ударение переносится на соседний слог (ё → е). Ответ вычисляется из разметки.
import fs from "node:fs";
import path from "node:path";
import { ROOT, many, task, digits, nCorrect, VOW, cap } from "./lib.mjs";

const UP = "АЕЁИОУЫЭЮЯ";
export function stressList() {
  const ex = JSON.parse(fs.readFileSync(path.join(ROOT, "content/rus/extra.json"), "utf8"));
  const body = ex.pages.find((p) => p.id === "stress").body.split("## Закономерности")[0];
  const out = [], seen = new Set();
  for (const line of body.split("\n")) {
    const m = line.match(/^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|$/); if (!m || m[1] === "Слово") continue;
    for (const w of m[1].split(/,\s*/)) {
      const ups = [...w].filter((c) => UP.includes(c)); if (ups.length !== 1 || !/^[а-яёА-ЯЁ-]+$/.test(w) || seen.has(w.toLowerCase())) continue;
      seen.add(w.toLowerCase()); out.push({ w, hint: m[2].replace(/\s+/g, " ") });
    }
  }
  return out;
}
const vowelsIdx = (w) => [...w].map((c, i) => (VOW.includes(c) ? i : -1)).filter((i) => i >= 0);
function wrongForm(r, w) {
  const v = vowelsIdx(w), s = v.find((i) => UP.includes(w[i])); if (v.length < 2) return null;
  const k = v.indexOf(s), cand = [v[k - 1], v[k + 1]].filter((x) => x !== undefined);
  const j = r.pick(cand);
  return [...w].map((c, i) => (i === s ? (c === "Ё" ? "е" : c.toLowerCase()) : i === j ? (c === "ё" ? "Е" : c.toUpperCase()) : c)).join("");
}

export function gen(N) {
  const L = stressList();
  return many(N, "rege4-v1", (r, i, ov) => {
    const k = nCorrect(r), pool = L.filter((x) => vowelsIdx(x.w).length >= 1);
    const pick = r.sample(pool, 5); const bad = new Set(r.sample([0, 1, 2, 3, 4], 5 - k));
    const items = pick.map((x, j) => { if (!bad.has(j)) return { ...x, shown: x.w, ok: true }; const wf = wrongForm(r, x.w); return wf ? { ...x, shown: wf, ok: false } : { ...x, shown: x.w, ok: true }; });
    const okN = items.filter((x) => x.ok).length; if (okN < 2 || okN > 4) return null;
    const ans = digits(items.map((x, j) => (x.ok ? j + 1 : 0)).filter(Boolean));
    const text = "Укажите варианты ответов, в которых верно выделена буква, обозначающая ударный гласный звук. Запишите номера ответов.\n" + items.map((x, j) => `${j + 1}) ${x.shown}`).join("\n");
    const sol = ["Сверяем каждое слово с орфоэпическим словником ФИПИ.", ""].concat(items.map((x, j) => `${j + 1}) ${x.shown} — ${x.ok ? "верно" : "неверно, правильно: " + x.w}. ${cap(x.hint).replace(/[.;]?$/, ".")}`));
    return { task: task(4, x5Name(items), text, ans, sol), keys: pick.map((x) => x.w) };
  }, 2);
}
const x5Name = (items) => "Ударение: орфоэпический словник ФИПИ";
