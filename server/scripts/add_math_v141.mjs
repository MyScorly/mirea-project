// v141: «Ещё больше заданий» — собственные задания в тонкие номера математики:
//   ОГЭ №1–5 (новые практико-ориентированные сюжеты), ОГЭ №24 (доказательства), ОГЭ №25 (сложная геометрия),
//   ЕГЭ база №2, №7, №8, №9 (новые подтипы).
// Условия, числа и рисунки составлены здесь (не из открытого банка ФИПИ); ответы и решения вычисляет код,
// каждый ответ перепроверяется вторым способом (см. scripts/v141/*.mjs: функции same/ok).
// Запуск: cd server && node --disable-warning=ExperimentalWarning scripts/add_math_v141.mjs
// Повторный запуск даёт тот же результат: у каждой части своё зерно, коды заданий фиксированы (START), существующие коды не меняются —
// новые задания дописываются в конец своего номера; задания с теми же кодами (от прошлого запуска) заменяются тем же содержимым.
import fs from "node:fs";
import { RNG, DupFilter } from "./v141/lib.mjs";
import { BLOCK_GENS } from "./v141/blocks.mjs";
import { T24, oge24 } from "./v141/oge24.mjs";
import { T25, oge25 } from "./v141/oge25.mjs";
import * as B from "./v141/base.mjs";

const FILE = new URL("../src/bank/catalog.json", import.meta.url);
const CAT = JSON.parse(fs.readFileSync(FILE, "utf8"));
// коды фиксированы: продолжаем нумерацию собственных заданий номера, какой она была до v141
const START = { "oge:1": 33, "oge:24": 13, "oge:25": 1, "base:2": 31, "base:7": 1, "base:8": 26, "base:9": 21 };
const COUNT = { "oge:1": 150, "oge:24": 135, "oge:25": 100, "base:2": 170, "base:7": 125, "base:8": 142, "base:9": 142 };
const idOf = (exam, n, no) => `${exam === "base" ? "B" : "O"}${String(n).padStart(2, "0")}-${String(no).padStart(4, "0")}`;
const mine = new Set(); for (const k in START) { const [e, n] = k.split(":"); for (let i = 0; i < COUNT[k]; i++) mine.add(idOf(e, +n, START[k] + i)); }
const old = CAT.filter((x) => !mine.has(x.id));
// v144: задания более поздних выпусков (коды после диапазона v141) и пометка hidden у блоков v141 сохраняются при повторном запуске
const later = (x) => { const k = x.exam + ":" + x.n; return k in START && /-\d{4}$/.test(x.id) && +x.id.slice(-4) >= START[k] + COUNT[k]; };
const HID = new Set(CAT.filter((x) => x.hidden && mine.has(x.id)).map((x) => x.id));
// коды до v141 не должны пересекаться с новыми
for (const k in START) { const [e, n] = k.split(":"); const pre = old.filter((x) => x.exam === e && x.n === +n && /-\d{4}$/.test(x.id) && !later(x)); /* v144: коды после диапазона v141 (O01-0183…) — более поздние выпуски */ const mx = pre.reduce((m, x) => Math.max(m, +x.id.slice(-4)), 0); if (mx >= START[k]) throw new Error(`${k}: код ${mx} уже занят`); }

const out = [];
const textOf = (x) => (x.block ? x.block.context + "\n" + x.block.tasks.map((t) => t.text).join("\n") : x.text);
// почти-дубликаты: для заданий без рисунка — по словам условия (Жаккар ≥ 0,9) со всеми заданиями номера; с рисунком — точное совпадение условия и рисунка
function series(exam, n, gen, { jac = 0.9, byFig = false } = {}) {
  const k = exam + ":" + n, count = COUNT[k]; let no = START[k], tries = 0;
  const same = old.filter((x) => x.exam === exam && x.n === n);
  const dup = DupFilter(byFig ? [] : same.map(textOf), jac), exact = new Set(same.map((x) => textOf(x) + JSON.stringify(x.fig || x.block?.fig || "")));
  while (no < START[k] + count && tries++ < 20000) {
    const r = gen(no - START[k]); if (!r) continue;
    const t = r.block ? { block: r.block } : r; const T = textOf(t), key = T + JSON.stringify(r.fig || r.block?.fig || "");
    if (exact.has(key) || (!byFig && !dup.test(T))) continue; exact.add(key); if (!byFig) dup.add(T);
    const it = r.block ? { id: idOf(exam, n, no), exam, n, ty: r.ty, tyName: r.tyName, block: r.block } : { id: idOf(exam, n, no), exam, n, text: r.text, answer: String(r.answer), solution: r.solution.endsWith("Ответ: " + r.answer) ? r.solution : r.solution + "\nОтвет: " + r.answer, ...(r.fig ? { fig: r.fig } : {}), ty: r.ty, tyName: r.tyName };
    if (HID.has(it.id)) it.hidden = 1; out.push(it); no++;
  }
  if (no < START[k] + count) throw new Error(`${k}: удалось только ${no - START[k]} из ${count}`);
}

// ---------- ОГЭ №1–5: 10 новых сюжетов по 15 блоков ----------
{ const R = RNG(141001); series("oge", 1, (i) => { const g = BLOCK_GENS[i % BLOCK_GENS.length]; for (let t = 0; t < 400; t++) { const b = g(R); if (b) return b; } return null; }, { jac: 0.955 }); }
// ---------- ОГЭ №24: шаблоны теорем, у каждого до трёх вариантов (другие буквы и другой чертёж) ----------
{ const R = RNG(141024); const plan = []; for (let v = 0; v < 3; v++) for (let i = 0; i < T24.length; i++) plan.push([i, v]);
  let p = 0; series("oge", 24, () => { while (p < plan.length) { const [i, v] = plan[p++]; for (let t = 0; t < 60; t++) { const r = oge24(R, i, v); if (r) return r; } } return null; }, { jac: 0.999 }); }
// ---------- ОГЭ №25: 25 шаблонов × 4 набора чисел ----------
{ const R = RNG(141025); let i = 0; series("oge", 25, () => { const ti = i++ % T25.length; for (let t = 0; t < 200; t++) { const r = oge25(R, ti); if (r) return r; } return null; }, { jac: 0.999 }); }
// ---------- база №2 ----------
{ const R = RNG(141002); const used = new Set(); // наборы величин из прошлых заданий (v135) не повторяем
  for (const x of old.filter((x) => x.exam === "base" && x.n === 2)) { const names = [...x.text.matchAll(/^[АБВГ]\) (.+?)[;.]$/gm)].map((m) => m[1]); if (names.length === 4) used.add(names.sort().join("|")); }
  const TYS = [8, 9, 10, 11, 12, 13, 14]; series("base", 2, (i) => B.base2(R, TYS[i % TYS.length], used), { jac: 0.92 }); }
// ---------- база №7 ----------
{ const R = RNG(141007); const G7 = [B.base7signs, B.base7tangent, B.base7interval, B.base7months, B.base7parab, B.base7table, B.base7signs, B.base7tangent, B.base7interval];
  series("base", 7, (i) => { const g = G7[i % G7.length]; for (let t = 0; t < 50; t++) { const r = g(R); if (r) return r; } return null; }, { byFig: true }); }
// ---------- база №8 ----------
{ const R = RNG(141008); const G8 = [B.base8venn, B.base8limits, B.base8impl, B.base8quant];
  series("base", 8, (i) => { const g = G8[i % G8.length]; for (let t = 0; t < 50; t++) { const r = g(R); if (r) return r; } return null; }, { jac: 0.95 }); }
// ---------- база №9 ----------
{ const R = RNG(141009); const G9 = [B.base9poly, B.base9free, B.base9map, B.base9ring, B.base9dist, B.base9perim, B.base9poly, B.base9map];
  series("base", 9, (i) => { const g = G9[i % G9.length]; for (let t = 0; t < 50; t++) { const r = g(R); if (r) return r; } return null; }, { byFig: true }); }

// ---------- сборка: новые задания встают в конец своего номера ----------
const res = []; const tail = new Map(); for (const x of out) { const k = x.exam + ":" + x.n; if (!tail.has(k)) tail.set(k, []); tail.get(k).push(x); }
const lastIdx = new Map(); old.forEach((x, i) => { if (!later(x)) lastIdx.set(x.exam + ":" + x.n, i); });
old.forEach((x, i) => { res.push(x); const k = x.exam + ":" + x.n; if (lastIdx.get(k) === i && tail.has(k)) { res.push(...tail.get(k)); tail.delete(k); } });
for (const L of tail.values()) res.push(...L);
fs.writeFileSync(FILE, JSON.stringify(res));
const by = {}; for (const x of out) by[x.exam + " №" + x.n] = (by[x.exam + " №" + x.n] || 0) + 1;
const tot = {}; for (const k in START) { const [e, n] = k.split(":"); tot[k] = res.filter((x) => x.exam === e && x.n === +n).length; }
console.log("Добавлено/обновлено:", out.length, by, "\nВсего в номерах:", tot);
