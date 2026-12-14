// DEPRECATED (v154): скрипт НЕ воспроизводит каталог. Используйте scripts/build_catalog_all.mjs (единый конвейер, см. docs/catalog.md).
//   Почему устарел: собирает только ЕГЭ профиль и часть ОГЭ из шаблонов на Math.random (каждый запуск даёт другие числа); PLAN.oge устарел
//   (например, №7: здесь 250, фактически 291); базовая математика (8 600 записей «B…»), задания add_math_v135/141/144/145, fipi19_v149 и импорт ФИПИ
//   в этот скрипт не входят, поэтому ЛЮБАЯ запись в catalog.json (в том числе без --all) стёрла бы их.
//   Защита: запись в src/bank/catalog.json только с --force; без --force результат пишется во временный файл (или в --out=ФАЙЛ).
// Собирает каталог уникальных заданий из шаблонов банка:
//   node scripts/build_catalog.mjs          — дополняет каталог недостающими номерами (уже собранные номера не меняются, их коды заданий сохраняются)
//   node scripts/build_catalog.mjs --all    — пересобирает весь каталог заново
// Результат: src/bank/catalog.json (задания с номерами, ответами, решениями и рисунками).
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
await import("../src/bank/index.js"); // подключает все расширения банка
const { EGE } = await import("../src/bank/ege.js");
const { OGE, OGE_BLOCK } = await import("../src/bank/oge.js");
const { ORIG } = await import("../src/bank/fipi1.js"); // оригиналы практикумов идут первыми (E01-0001…), затем аналоги

const PLAN = { // DEPRECATED v154: устарел (oge №7 — 250, фактически 291; №1–5 и база не учтены); состав каталога — в seed и скриптах build_catalog_all.mjs
  // v149: номера — по утверждённой структуре ФИПИ 2027 (19 заданий); каталог переведён scripts/fipi19_v149.mjs, №12 собирается там же
  ege: { 1: 1000, 2: 500, 3: 600, 4: 550, 5: 450, 6: 550, 7: 650, 8: 750, 9: 550, 10: 600, 11: 420, 12: 500, 13: 400, 14: 300, 15: 400, 16: 300, 17: 350, 18: 350, 19: 350 },
  oge: { 6: 300, 7: 250, 8: 300, 9: 250, 10: 250, 11: 200, 12: 300, 13: 200, 14: 250, 15: 400, 16: 250, 17: 350, 18: 250, 19: 200, 20: 300, 21: 300, 22: 200, 23: 300, 24: 40, 25: 200 },
  blocks: 150,
};
const key = (t) => t.text + "|" + JSON.stringify(t.fig || "");
const REAL = path.join(here, "../src/bank/catalog.json");
const ALL = process.argv.includes("--all");
console.warn("⚠ build_catalog.mjs УСТАРЕЛ (deprecated, v154): он не воспроизводит каталог. Используйте scripts/build_catalog_all.mjs.");
// v154: защита — по умолчанию настоящий каталог не перезаписывается (ни с --all, ни без него)
const OUTARG = (process.argv.find((a) => a.startsWith("--out=")) || "").slice(6);
const FORCE = process.argv.includes("--force");
if (ALL && !FORCE) { console.error("✗ --all перезапишет catalog.json без базовой математики (8 600 записей) и без заданий add_math_*, fipi19_v149, import-fipi-oge; без --force отказываюсь. Результат можно получить отдельно: --all --out=/tmp/x.json (не трогая настоящий каталог)."); if (!OUTARG) process.exit(2); }
const FILE = OUTARG ? path.resolve(OUTARG) : FORCE ? REAL : path.join(os.tmpdir(), "build_catalog_deprecated.json");
if (!OUTARG && !FORCE) console.warn("  без --force результат пишется во временный файл " + FILE);
const OLD = ALL ? [] : (() => { try { return JSON.parse(fs.readFileSync(REAL, "utf8")); } catch { return []; } })();
const REDO = (process.argv.find((a) => a.startsWith("--redo=")) || "").slice(7).split(",").filter(Boolean); // напр. --redo=ege:14,oge:20
const have = new Set(OLD.map((x) => x.exam + ":" + x.n).filter((k) => !REDO.includes(k)));
const out = [];
function fill(exam, B, n, want) {
  if (have.has(exam + ":" + n)) { const keep = OLD.filter((x) => x.exam === exam && x.n === n); out.push(...keep); return keep.length + " (без изменений)"; }
  const gens = B[n], seen = new Set(), origText = new Set(), got = [];
  if (exam === "ege" && ORIG[n]) for (const o of ORIG[n]) { const { src, ...tk } = o; const k = key(tk); if (seen.has(k)) continue; seen.add(k); origText.add(tk.text); got.push(tk); }
  for (let round = 0; got.length < want && round < 1500; round++) {
    for (let s = 0; s < gens.length; s++) { const gi = (s + round) % gens.length, g = gens[gi]; if (got.length >= want) break; const tk = g(); tk.ty = gi; delete tk._chk; if (exam === "ege" && n === 8 && !tk.fig) continue; const k = key(tk); if (seen.has(k) || (origText.has(tk.text) && (n >= 13 || !tk.fig)) || (n >= 13 && origText.has("§" + tk.text))) continue; seen.add(k); if (n >= 13) origText.add("§" + tk.text); got.push(tk); }
  }
  got.forEach((tk, i) => out.push({ id: `${exam === "ege" ? "E" : "O"}${String(n).padStart(2, "0")}-${String(i + 1).padStart(4, "0")}`, exam, ...tk }));
  return got.length;
}
const report = {};
for (const [n, w] of Object.entries(PLAN.ege)) report["ЕГЭ №" + n] = fill("ege", EGE, +n, w);
for (const [n, w] of Object.entries(PLAN.oge)) report["ОГЭ №" + n] = fill("oge", OGE, +n, w);
const seenB = new Set(); let b = 0;
if (have.has("oge:1")) { const keep = OLD.filter((x) => x.exam === "oge" && x.n === 1); out.push(...keep); b = keep.length; }
else for (let i = 0; b < PLAN.blocks && i < 2000; i++) { const blk = OGE_BLOCK(); const k = blk.context + JSON.stringify(blk.fig); if (seenB.has(k)) continue; seenB.add(k); b++;
  out.push({ id: `O01-${String(b).padStart(4, "0")}`, exam: "oge", n: 1, block: blk }); }
report["ОГЭ №1–5 (блоки)"] = b + " блоков = " + b * 5 + " заданий";
const total = out.reduce((s, x) => s + (x.block ? 5 : 1), 0);
const withFig = out.reduce((s, x) => s + (x.block ? 5 : x.fig ? 1 : 0), 0);
fs.writeFileSync(FILE, JSON.stringify(out));
console.log(report); console.log("Всего заданий:", total, "с рисунками:", withFig);
