// v149: проверка генераторов ЕГЭ №12 (src/bank/n12.js) — отдельно от перепроверки внутри генераторов.
// Ответ пересчитывается заново по описанию функции (_chk) своим способом: плотная сетка 200 000 точек без уточнения,
// для точек экстремума — смена знака конечной разности. Плюс проверки оформления. Запуск:
//   cd server && node --disable-warning=ExperimentalWarning scripts/v149/check12.mjs [сколько] [зерно]
import { RNG, DupFilter } from "../v141/lib.mjs";
import { G12 } from "../../src/bank/n12.js";

const COUNT = +(process.argv[2] || 3000), SEED = +(process.argv[3] || 149012);
const R = RNG(SEED), dup = DupFilter([], 0.999), exact = new Set(), out = [], fails = [];
let gi = 0, tries = 0, thrown = 0;
while (out.length < COUNT && tries++ < COUNT * 30) {
  const g = G12[gi++ % G12.length]; let r = null;
  for (let t = 0; t < 60 && !r; t++) { try { r = g(R); } catch (e) { thrown++; fails.push(`${g.name}: ${e.message}`); r = null; break; } }
  if (!r || exact.has(r.text) || !dup.test(r.text)) continue; exact.add(r.text); dup.add(r.text); out.push(r);
}
const toNum = (s) => +String(s).replace(",", ".");
function brute(c) {
  const N = 200000, { f, lo, hi, kind } = c, h = (hi - lo) / N;
  if (kind === "max" || kind === "min") { let v = kind === "max" ? -Infinity : Infinity; for (let i = 0; i <= N; i++) { const y = f(lo + i * h); if (Number.isFinite(y)) v = kind === "max" ? Math.max(v, y) : Math.min(v, y); } return { v }; }
  const pts = []; let prev = null;
  for (let i = 1; i < N; i++) { const x = lo + i * h, d = f(x + h / 2) - f(x - h / 2); if (!Number.isFinite(d)) { prev = null; continue; } const s = Math.sign(d); if (prev !== null && s !== prev && s !== 0) { if ((kind === "argmax" && prev > 0 && s < 0) || (kind === "argmin" && prev < 0 && s > 0)) pts.push(x); } if (s !== 0) prev = s; }
  return { pts };
}
const bad = [];
const byTy = {};
for (const t of out) {
  byTy[t.tyName] = (byTy[t.tyName] || 0) + 1;
  const a = toNum(t.answer), b = brute(t._chk);
  if (b.v !== undefined) { if (Math.abs(b.v - a) > 2e-4 * Math.max(1, Math.abs(a))) bad.push(`значение: ответ ${t.answer}, перебор ${b.v} | ${t.text}`); }
  else if (b.pts.length !== 1 || Math.abs(b.pts[0] - a) > 1e-3 * Math.max(1, Math.abs(a))) bad.push(`точка: ответ ${t.answer}, перебор ${JSON.stringify(b.pts.map((x) => +x.toFixed(4)))} | ${t.text}`);
  if (!/^-?\d+(,\d{1,4})?$/.test(t.answer)) bad.push("формат ответа: " + t.answer);
  for (const s of [t.text, t.solution]) {
    if (/undefined|NaN|Infinity|\+-|--|\+ -|\$\$|\{,\}0\b(?!\d)|\b1x\b|\(\+|\^\{1\}|\^1(?![0-9.,{])/.test(s)) bad.push("оформление: " + s.slice(0, 160));
    if ((s.match(/\$/g) || []).length % 2) bad.push("нечётное число $: " + s.slice(0, 120));
  }
  if (!t.solution.endsWith(`Ответ: ${t.answer}`)) bad.push("последняя строка решения: " + t.solution.slice(-40));
}
console.log("Типов:", Object.keys(byTy).length, "заданий:", out.length, "исключений в генераторах:", thrown);
for (const [k, v] of Object.entries(byTy).sort((a, b) => b[1] - a[1])) console.log(String(v).padStart(5), k);
if (process.argv.includes("--show")) { const seen = {}; for (const t of out) { if ((seen[t.ty] = (seen[t.ty] || 0) + 1) > 2) continue; console.log("\n#" + t.ty, t.tyName, "\n" + t.text + "\n— " + t.solution); } }
if (fails.length) console.log("Исключения (первые 10):\n" + [...new Set(fails)].slice(0, 10).join("\n"));
if (bad.length) { console.log("ОШИБКИ:", bad.length); console.log(bad.slice(0, 20).join("\n")); process.exit(1); }
if (thrown) { console.log("Генераторы бросали исключения — это ошибки генераторов"); process.exit(1); }
console.log("OK: все ответы совпали с независимым перебором, оформление без замечаний");
