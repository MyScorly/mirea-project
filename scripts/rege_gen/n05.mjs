// №5 — паронимы. Ряды и толкования — словарик паронимов ФИПИ (content/rus/extra.json, «paronyms»),
// предложения — свои (data05.mjs). В задании 5 предложений, в одном выделенное слово заменено паронимом той же формы.
import fs from "node:fs";
import path from "node:path";
import { ROOT, many, task, cap } from "./lib.mjs";
import { CTX } from "./data05.mjs";

function rows() {
  const s = JSON.parse(fs.readFileSync(path.join(ROOT, "content/rus/extra.json"), "utf8")).pages.find((p) => p.id === "paronyms").body;
  const lem = new Map(); let g = -1;
  for (const l of s.split("\n")) {
    const m = l.match(/^\|\s*(\*\*)?([^|*]+?)(\*\*)?\s*\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|/); if (!m || m[2] === "Пароним") continue;
    if (m[1]) g++;
    for (const w of m[2].split("/")) lem.set(w.replace(/\s*\(.*\)/, "").trim(), { g, mean: m[4], ex: m[5] });
  }
  return lem;
}
const lcp = (a, b) => { let i = 0; while (i < a.length && i < b.length && a[i] === b[i]) i++; return i; };
function lemmaOf(L, form) {
  const f = form.toLowerCase().replace(/ё/g, "е"); let best = null, bl = -1, tie = false;
  for (const w of L.keys()) { const k = lcp(f, w.replace(/ё/g, "е")); if (k > bl) { bl = k; best = w; tie = false; } else if (k === bl) tie = true; }
  return { w: best, len: bl, tie };
}
export function parse() {
  const L = rows();
  return CTX.map((c) => {
    const m = c.match(/\{([^|}]+)\|([^}]+)\}/); if (!m) throw new Error("нет {…|…}: " + c);
    // лучшая пара лемм одного ряда: сумма общих начал двух форм с двумя разными словами ряда (ничья — ошибка данных)
    const n = (s) => s.toLowerCase().replace(/ё/g, "е"); let best = null, bs = -1, tie = false;
    const W = [...L.keys()];
    for (const x of W) for (const y of W) { if (x === y || L.get(x).g !== L.get(y).g) continue;
      const s = lcp(n(m[1]), n(x)) * 100 + lcp(n(m[2]), n(y)) * 100 - Math.abs(m[1].length - x.length) - Math.abs(m[2].length - y.length);
      if (s > bs) { bs = s; best = [x, y]; tie = false; } else if (s === bs) tie = true; }
    if (!best || tie || lcp(n(m[1]), n(best[0])) < 3 || lcp(n(m[2]), n(best[1])) < 3) throw new Error(`не найден ряд: ${c} (${best})`);
    const [f1, o1] = m[1].split("@"), [f2, o2] = m[2].split("@"); // «форма@лемма» — явная лемма, где автоматический выбор ошибается
    const a = { w: o1 || best[0] }, b = { w: o2 || best[1] }; if (!L.has(a.w) || !L.has(b.w) || L.get(a.w).g !== L.get(b.w).g) throw new Error("лемма вне ряда: " + c);
    c = c.replace(/@[^|}]+/g, "");
    return { c, ok: f1, bad: f2, la: a.w, lb: b.w, A: L.get(a.w), B: L.get(b.w), g: L.get(a.w).g };
  });
}
const show = (x, form) => x.c.replace(/\{[^}]+\}/, form.toUpperCase());
export function gen(N) {
  const C = parse(); const errOrder = [];
  return many(N, "rege5-v1", (r, i) => {
    if (!errOrder.length) errOrder.push(...r.shuffle(C.map((_, k) => k)));
    const e = C[errOrder.pop()];
    const others = r.shuffle(C.filter((x) => x.g !== e.g)); const pick = [];
    for (const x of others) { if (pick.length === 4) break; if (pick.every((y) => y.g !== x.g)) pick.push(x); }
    const items = r.shuffle([e, ...pick]);
    const text = "В одном из приведённых ниже предложений НЕВЕРНО употреблено выделенное слово. Исправьте лексическую ошибку, подобрав к выделенному слову пароним. Запишите подобранное слово.\n" + items.map((x) => show(x, x === e ? x.bad : x.ok)).join("\n");
    const ans = e.ok.toLowerCase();
    const sol = ["Проверяем значение и сочетаемость каждого выделенного слова (словарик паронимов ФИПИ).", ""].concat(items.map((x) => x === e
      ? `- ${x.bad.toUpperCase()} — ошибка: ${x.lb} — ${x.B.mean}${x.B.ex ? " (" + x.B.ex + ")" : ""}. Здесь нужно ${x.la} — ${x.A.mean}${x.A.ex ? " (" + x.A.ex + ")" : ""}. Правильно: ${x.ok.toLowerCase()}.`
      : `- ${x.ok.toUpperCase()} — верно: ${x.la} — ${x.A.mean}.`));
    return { task: task(5, "Паронимы: найти и исправить ошибку", text, ans, sol), keys: items.map((x) => x.c) };
  }, 2);
}
