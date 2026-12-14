// v145: «Математика: вторая часть».
//  1) ЕГЭ №14: у 42 заданий-оригиналов практикума (f14.js) отбор корней в п. б) расписан полностью — для каждой серии двойное
//     неравенство для n (или оценка арктангенса); найденные корни сверены с ключом. Решения этих заданий в каталоге обновляются.
//  2) Свои задания в тонкие номера: ЕГЭ №17 (оптимизация), №18 (планиметрия с чертежом), №19 (параметр), №20 (числа);
//     база №3 (диаграммы и таблицы), №18 (соответствия), №19 (числа и цифры), №20 (текстовые задачи).
//     Генераторы — scripts/v145/*.mjs; каждый ответ перепроверяется независимо (численный экстремум, координаты чертежа,
//     подсчёт решений при граничных и промежуточных значениях параметра, перебор/ДП, моделирование).
// Коды фиксированы (START), прежние коды не меняются; повторный запуск даёт тот же catalog.json (у каждого номера своё зерно).
// Запуск: cd server && node --disable-warning=ExperimentalWarning scripts/add_math_v145.mjs
import fs from "node:fs";
import { RNG, DupFilter } from "./v141/lib.mjs";
import { G17 } from "./v145/ege17.mjs";
import { G18, spreadOk } from "./v145/ege18.mjs";
import { G19 } from "./v145/ege19.mjs";
import { G20 } from "./v145/ege20.mjs";
import { G3, G18b, G19b, G20b } from "./v145/base.mjs";
import { ORIG14 } from "../src/bank/f14.js";

const FILE = new URL("../src/bank/catalog.json", import.meta.url);
const CAT = JSON.parse(fs.readFileSync(FILE, "utf8"));

// ---------- 1) ЕГЭ №14: полный отбор корней у оригиналов ----------
let patched = 0;
{ const byText = new Map(ORIG14.map((o) => [o.text, o]));
  for (const x of CAT) if (x.exam === "ege" && x.n === 14 && byText.has(x.text)) { const o = byText.get(x.text); if (o.answer !== x.answer) continue; if (x.solution !== o.solution) { x.solution = o.solution; patched++; } } }

// ---------- 1б) база №3: в решениях к диаграммам месяц был записан сокращением с подписи оси («— июл,») ----------
let months = 0;
{ const FULL = { янв: "январь", фев: "февраль", мар: "март", апр: "апрель", май: "май", июн: "июнь", июл: "июль", авг: "август", сен: "сентябрь", окт: "октябрь", ноя: "ноябрь", дек: "декабрь" };
  for (const x of CAT) if (x.exam === "base" && x.n === 3) { const s = x.solution.replace(/ — (янв|фев|мар|апр|май|июн|июл|авг|сен|окт|ноя|дек)(?=[,. ])/g, (_, m) => " — " + FULL[m]); if (s !== x.solution) { x.solution = s; months++; } } }

// ---------- 2) новые задания ----------
const PLAN = [
  // [exam, n, START, COUNT, generators, seed, opts]
  ["ege", 17, 251, 100, G17, 145017, {}],
  ["ege", 18, 201, 150, G18, 145018, { fig: true, exactOnly: true }],
  ["ege", 19, 251, 100, G19, 145019, {}],
  ["ege", 20, 201, 150, G20, 145020, {}],
  ["base", 3, 1, 75, G3, 145103, { fig: true, exactOnly: true }],
  ["base", 18, 1, 77, G18b, 145118, { exactOnly: true }],
  ["base", 19, 1, 63, G19b, 145119, {}],
  ["base", 20, 21, 123, G20b, 145120, {}],
];
const idOf = (exam, n, no) => `${exam === "base" ? "B" : "E"}${String(n).padStart(2, "0")}-${String(no).padStart(4, "0")}`;
const mine = new Set(); for (const [e, n, s, c] of PLAN) for (let i = 0; i < c; i++) mine.add(idOf(e, n, s + i));
const old = CAT.filter((x) => !mine.has(x.id));
for (const [e, n, s] of PLAN) { const mx = old.filter((x) => x.exam === e && x.n === n && /-\d{4}$/.test(x.id)).reduce((m, x) => Math.max(m, +x.id.slice(-4)), 0); if (mx >= s) throw new Error(`${e}:${n}: код ${mx} уже занят`); }

const out = [];
for (const [exam, n, START, COUNT, gens, seed, opt] of PLAN) {
  const R = RNG(seed), same = old.filter((x) => x.exam === exam && x.n === n);
  const dup = DupFilter(same.map((x) => x.text), 0.999), exact = new Set(same.map((x) => x.text + JSON.stringify(x.fig || "")));
  let no = START, tries = 0, gi = 0;
  while (no < START + COUNT && tries++ < 40000) {
    const g = gens[gi % gens.length]; let r = null; for (let t = 0; t < 60 && !r; t++) r = g(R); if (!r) { gi++; continue; }
    if (opt.fig && (!r.fig || (r.fig.type === "plane" && !spreadOk(r.fig)))) continue;
    const key = r.text + JSON.stringify(r.fig || ""); if (exact.has(key) || (!opt.exactOnly && !dup.test(r.text))) continue; exact.add(key); dup.add(r.text);
    out.push({ id: idOf(exam, n, no), exam, n, text: r.text, answer: String(r.answer), solution: r.solution, ...(r.fig ? { fig: r.fig } : {}), ty: r.ty, tyName: r.tyName });
    no++; gi++;
  }
  if (no < START + COUNT) throw new Error(`${exam}:${n}: удалось только ${no - START} из ${COUNT}`);
}

// ---------- сборка: новые задания — сразу за последним заданием своего номера ----------
const tail = new Map(); for (const x of out) { const k = x.exam + ":" + x.n; if (!tail.has(k)) tail.set(k, []); tail.get(k).push(x); }
const lastIdx = new Map(); old.forEach((x, i) => lastIdx.set(x.exam + ":" + x.n, i));
const res = []; old.forEach((x, i) => { res.push(x); const k = x.exam + ":" + x.n; if (lastIdx.get(k) === i && tail.has(k)) { res.push(...tail.get(k)); tail.delete(k); } });
for (const L of tail.values()) res.push(...L);
fs.writeFileSync(FILE, JSON.stringify(res));
const tot = {}; for (const [e, n] of PLAN) tot[`${e} №${n}`] = res.filter((x) => x.exam === e && x.n === n && !x.hidden).length;
console.log(`ЕГЭ №14: решений с полным отбором корней обновлено ${patched}; база №3: месяцев в решениях исправлено ${months}; добавлено/обновлено заданий: ${out.length}`, "\nВсего в номерах:", tot);
