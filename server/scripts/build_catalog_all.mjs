// v154: ЕДИНЫЙ воспроизводимый конвейер каталога заданий (математика + информатика + русский).
//
//   node --disable-warning=ExperimentalWarning scripts/build_catalog_all.mjs            — собрать во ВРЕМЕННЫЙ каталог и сверить с текущим (по умолчанию, ничего не меняет)
//   node --disable-warning=ExperimentalWarning scripts/build_catalog_all.mjs --out=DIR  — то же, результат оставить в DIR (catalog.json, inf-catalog.json, rus-catalog.json)
//   node --disable-warning=ExperimentalWarning scripts/build_catalog_all.mjs --force    — ПЕРЕЗАПИСАТЬ src/bank/*.json (только если сборка совпала с манифестом, иначе отказ)
//   node --disable-warning=ExperimentalWarning scripts/build_catalog_all.mjs --skip-check  — не запускать check_bank.mjs (он занимает ~15 с)
//   node --disable-warning=ExperimentalWarning scripts/build_catalog_all.mjs --make-seed --force — пересоздать «зерно» математики из ТЕКУЩЕГО catalog.json (после осознанных правок каталога)
//
// Из чего собирается каталог (44 335 записей):
//   1) математика, 26 320 записей = ЕГЭ профиль 10 220 + ЕГЭ база 8 600 + ОГЭ 7 500:
//        зерно scripts/seed/catalog-math.seed.json.gz   (ЗАМОРОЖЕННАЯ часть: шаблонные задания build_catalog.mjs с Math.random,
//                                                         импорт открытого банка ФИПИ import-fipi-oge.py, практикумы владельца, правки решений)
//        → add_math_v135 → add_math_v141 → add_math_v144 → add_math_v145 → fipi19_v149   (ДЕТЕРМИНИРОВАННЫЕ скрипты, свои зёрна)
//        → порядок записей — по манифесту зерна (`order`), чтобы файл совпал побайтно.
//   2) информатика, 9 685 записей: ../scripts/build_inf.mjs из content/inf (детерминирован, совпадает побайтно)
//   3) русский язык, 8 330 записей: ../scripts/build_rus.mjs из content/rus (детерминирован, совпадает побайтно)
//
// Что НЕ воспроизводится «с нуля» (и почему): зерно содержит задания, которые 1) выдавали шаблоны на Math.random (build_catalog.mjs; повтор даст другие числа),
// 2) пришли из импорта открытого банка ФИПИ (import-fipi-oge.py: нужны папка сверки all.json/answers.json/heads.json и решения match/*.json — их нет в репозитории).
// Эти задания лежат в зерне как есть; всё, что делали детерминированные скрипты (≈ 11 тыс. записей математики), зерно НЕ содержит и пересобирается.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import zlib from "node:zlib";
import crypto from "node:crypto";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url)); // server/scripts
const ROOT = path.resolve(here, "../.."); // корень проекта
const BANK = path.join(ROOT, "server/src/bank");
const SEED = path.join(here, "seed/catalog-math.seed.json.gz");
const args = process.argv.slice(2);
const flag = (n) => args.includes("--" + n);
const opt = (n) => (args.find((a) => a.startsWith("--" + n + "=")) || "").slice(n.length + 3);
const sha = (b) => crypto.createHash("sha256").update(b).digest("hex");
const die = (m) => { console.error("✗ " + m); process.exit(1); };

// ---- ожидаемый состав (то, что есть в каталоге v154) ----
const EXPECT = {
  math: { total: 26320, ege: 10220, base: 8600, oge: 7500 },
  inf: 9685, rus: 8330, all: 44335,
  hidden: { total: 785, "ege:5": 300, "ege:16": 350, "oge:1": 135 },
};

// ---- коды, которые создают детерминированные скрипты (старая 20-номерная нумерация ЕГЭ: fipi19_v149 переводит их в 19-номерную) ----
// Зерно эти записи не содержит. Таблицы взяты из самих скриптов (START/COUNT/PLAN); если скрипт поменяют — сборка перестанет совпадать, и это будет видно.
const idOf = (p, n, k) => `${p}${String(n).padStart(2, "0")}-${String(k).padStart(4, "0")}`;
function generatedIds() {
  const s = new Set(); const add = (p, n, from, cnt) => { for (let i = 0; i < cnt; i++) s.add(idOf(p, n, from + i)); };
  // add_math_v135.mjs
  add("B", 2, 1, 30); add("B", 8, 1, 25); add("B", 9, 1, 20); add("B", 20, 1, 20); add("O", 7, 248, 20); add("O", 11, 201, 15); add("O", 18, 251, 15); add("O", 19, 201, 25);
  // add_math_v141.mjs
  for (const [k, from, cnt] of [["O1", 33, 150], ["O24", 13, 135], ["O25", 1, 100], ["B2", 31, 170], ["B7", 1, 125], ["B8", 26, 142], ["B9", 21, 142]]) add(k[0], +k.slice(1), from, cnt);
  // add_math_v144.mjs: O01-0183… (число блоков = сумма PLAN в v144/blocks.mjs)
  add("O", 1, 183, 137);
  // add_math_v145.mjs
  for (const [p, n, from, cnt] of [["E", 17, 251, 100], ["E", 18, 201, 150], ["E", 19, 251, 100], ["E", 20, 201, 150], ["B", 3, 1, 75], ["B", 18, 1, 77], ["B", 19, 1, 63], ["B", 20, 21, 123]]) add(p, n, from, cnt);
  return s;
}

// ---- обратный перевод ЕГЭ в 20-номерную нумерацию (чтобы скрипты v145 работали как в своё время) ----
const NEW2OLD = { 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 7, 7: 8, 8: 9, 9: 10, 10: 11, 11: 12, 13: 14, 14: 15, 15: 16, 16: 13, 17: 18, 18: 19, 19: 20 };
const GONE_SHIFT = 9000;
function toOldNumbering(cat) {
  const out = [];
  for (const x of cat) {
    if (x.exam !== "ege") { out.push(x); continue; }
    if (x.n === 12 && !x.hidden) continue; // новый №12 создаёт fipi19_v149.mjs
    const m = /^E(\d\d)-(\d{4})$/.exec(x.id); if (!m) throw new Error("странный код ЕГЭ: " + x.id);
    const k = +m[2], y = { ...x };
    if (x.hidden) { if (!(k > GONE_SHIFT) || !x.was) throw new Error("скрытое ЕГЭ без was: " + x.id); y.n = x.was; y.id = idOf("E", x.was, k - GONE_SHIFT); delete y.hidden; delete y.was; }
    else { if (!NEW2OLD[x.n]) throw new Error("нет обратного номера: " + x.id); y.n = NEW2OLD[x.n]; y.id = idOf("E", y.n, k); }
    out.push(y);
  }
  return out;
}

function readJSON(f) { return JSON.parse(fs.readFileSync(f, "utf8")); }

// ---- создание зерна из текущего каталога ----
if (flag("make-seed")) {
  if (!flag("force")) die("--make-seed перезапишет " + path.relative(ROOT, SEED) + "; добавьте --force");
  const raw = fs.readFileSync(path.join(BANK, "catalog.json")); const cat = JSON.parse(raw);
  const gen = generatedIds(); const old = toOldNumbering(cat);
  const items = old.filter((x) => !gen.has(x.id));
  const seed = { note: "Зерно математики: задания, которые нельзя пересобрать скриптами (Math.random-шаблоны build_catalog.mjs, импорт ФИПИ, правки). ЕГЭ — в старой 20-номерной нумерации (до fipi19_v149).", expect: { sha256: sha(raw), count: cat.length }, order: cat.map((x) => x.id), items };
  fs.mkdirSync(path.dirname(SEED), { recursive: true });
  fs.writeFileSync(SEED, zlib.gzipSync(JSON.stringify(seed), { level: 9 }));
  console.log(`зерно: ${items.length} записей из ${cat.length} (остальные ${cat.length - items.length} создают скрипты v135/141/144/145/149), файл ${(fs.statSync(SEED).size / 1048576).toFixed(2)} МБ`);
  process.exit(0);
}

// ---- сборка во временном дереве ----
if (!fs.existsSync(SEED)) die("нет зерна " + SEED + " (создайте: --make-seed --force при заведомо правильном catalog.json)");
const seed = JSON.parse(zlib.gunzipSync(fs.readFileSync(SEED)));
const W = fs.mkdtempSync(path.join(os.tmpdir(), "catalog-build-"));
const link = (from, to) => fs.symlinkSync(from, to);
fs.mkdirSync(path.join(W, "server/src/bank"), { recursive: true });
for (const f of fs.readdirSync(path.join(ROOT, "server/src"))) if (f !== "bank") link(path.join(ROOT, "server/src", f), path.join(W, "server/src", f));
for (const f of fs.readdirSync(BANK)) if (!/^(catalog|inf-catalog|rus-catalog)\.json$/.test(f)) link(path.join(BANK, f), path.join(W, "server/src/bank", f));
fs.cpSync(here, path.join(W, "server/scripts"), { recursive: true });
fs.cpSync(path.join(ROOT, "scripts"), path.join(W, "scripts"), { recursive: true });
fs.cpSync(path.join(ROOT, "content"), path.join(W, "content"), { recursive: true }); // build_inf может дописывать content/inf/tasks — только во временной копии
fs.mkdirSync(path.join(W, "public/js/inf"), { recursive: true }); fs.mkdirSync(path.join(W, "public/js/rus"), { recursive: true });
fs.writeFileSync(path.join(W, "server/src/bank/catalog.json"), JSON.stringify(seed.items));
const t0 = Date.now();
function run(cwd, script, label) {
  const t = Date.now(); const r = spawnSync(process.execPath, ["--disable-warning=ExperimentalWarning", script], { cwd, encoding: "utf8", maxBuffer: 1 << 28 });
  if (r.status !== 0) { console.error(r.stdout || ""); console.error(r.stderr || ""); die(`этап ${label} упал (код ${r.status})`); }
  console.log(`  ✓ ${label} (${((Date.now() - t) / 1000).toFixed(1)} с)`);
}
console.log("Сборка во временном каталоге " + W);
for (const s of ["add_math_v135", "add_math_v141", "add_math_v144", "add_math_v145", "fipi19_v149"]) run(path.join(W, "server"), `scripts/${s}.mjs`, s);
run(W, "scripts/build_inf.mjs", "build_inf (информатика)");
run(W, "scripts/build_rus.mjs", "build_rus (русский)");

// порядок записей — по манифесту зерна (так файл совпадает побайтно); новые коды — в конец
const mathPath = path.join(W, "server/src/bank/catalog.json"); const math = readJSON(mathPath);
const pos = new Map(seed.order.map((id, i) => [id, i])); const fresh = [];
const sorted = math.map((x, i) => [x, pos.has(x.id) ? pos.get(x.id) : (fresh.push(x.id), 1e9 + i)]).sort((a, b) => a[1] - b[1]).map((p) => p[0]);
fs.writeFileSync(mathPath, JSON.stringify(sorted));

// ---- результат и сверка ----
const FILES = ["catalog.json", "inf-catalog.json", "rus-catalog.json"];
const built = Object.fromEntries(FILES.map((f) => [f, fs.readFileSync(path.join(W, "server/src/bank", f))]));
const cur = Object.fromEntries(FILES.map((f) => [f, fs.existsSync(path.join(BANK, f)) ? fs.readFileSync(path.join(BANK, f)) : null]));
const problems = [];
const M = sorted, I = JSON.parse(built["inf-catalog.json"]), R = JSON.parse(built["rus-catalog.json"]);
const by = (k) => M.filter((x) => x.exam === k).length;
const counts = { math: M.length, ege: by("ege"), base: by("base"), oge: by("oge"), inf: I.length, rus: R.length, all: M.length + I.length + R.length };
const want = { math: EXPECT.math.total, ege: EXPECT.math.ege, base: EXPECT.math.base, oge: EXPECT.math.oge, inf: EXPECT.inf, rus: EXPECT.rus, all: EXPECT.all };
for (const k in want) if (counts[k] !== want[k]) problems.push(`состав: ${k} = ${counts[k]}, ожидалось ${want[k]}`);
const hid = {}; let hidTotal = 0; for (const x of [...M, ...I, ...R]) if (x.hidden || x.legacy) { /* legacy — мини-задания информатики, считаются отдельно */ if (x.hidden) { const k = x.exam + ":" + x.n; hid[k] = (hid[k] || 0) + 1; hidTotal++; } }
for (const k of ["ege:5", "ege:16", "oge:1"]) if (hid[k] !== EXPECT.hidden[k]) problems.push(`скрытых ${k} = ${hid[k]}, ожидалось ${EXPECT.hidden[k]}`);
if (hidTotal !== EXPECT.hidden.total) problems.push(`скрытых всего (hidden у математики) = ${hidTotal}, ожидалось ${EXPECT.hidden.total}`);
if (fresh.length) problems.push(`кодов вне манифеста порядка: ${fresh.length} (напр. ${fresh.slice(0, 3)})`);
const same = {}; for (const f of FILES) same[f] = cur[f] ? sha(built[f]) === sha(cur[f]) : false;
for (const f of FILES) if (!same[f]) problems.push(`${f}: хэш не совпал с текущим файлом в src/bank`);
if (sha(built["catalog.json"]) !== seed.expect.sha256) problems.push("catalog.json: хэш не совпал с манифестом зерна");
console.log("\nСостав:", counts, "\nСкрытых (hidden):", hid, "всего", hidTotal);
console.log("sha256 (первые 16): " + FILES.map((f) => `${f} ${sha(built[f]).slice(0, 16)} ${same[f] ? "= текущему" : "≠ ТЕКУЩЕМУ"}`).join("; "));
if (!same["catalog.json"] && cur["catalog.json"]) { // подробности: что именно разошлось
  const a = JSON.parse(cur["catalog.json"]), ma = new Map(a.map((x) => [x.id, JSON.stringify(x)])), mb = new Map(sorted.map((x) => [x.id, JSON.stringify(x)]));
  console.log(`  только в текущем: ${[...ma.keys()].filter((i) => !mb.has(i)).length}; только в сборке: ${[...mb.keys()].filter((i) => !ma.has(i)).length}; различаются: ${[...ma.keys()].filter((i) => mb.has(i) && ma.get(i) !== mb.get(i)).length}`);
}

// check_bank.mjs на собранных файлах (каталог берётся из BANK_CATALOG_DIR)
if (!flag("skip-check")) {
  const r = spawnSync(process.execPath, ["--disable-warning=ExperimentalWarning", path.join(here, "check_bank.mjs")], { cwd: path.join(ROOT, "server"), encoding: "utf8", env: { ...process.env, BANK_CATALOG_DIR: path.join(W, "server/src/bank") }, maxBuffer: 1 << 28 });
  const tail = (r.stdout || "").trim().split("\n").slice(-6).join("\n"); console.log("\ncheck_bank.mjs:\n" + tail);
  if (r.status !== 0) problems.push("check_bank.mjs нашёл замечания");
}

const outDir = opt("out");
if (flag("force") && !outDir) {
  if (problems.length) { console.error("\n✗ --force отклонён, сборка не совпала:\n  - " + problems.join("\n  - ")); process.exit(2); }
  for (const f of FILES) fs.writeFileSync(path.join(BANK, f), built[f]); // совпала побайтно — запись ничего не меняет, но подтверждает конвейер
  console.log("\n✓ src/bank/*.json записаны (содержимое побайтно совпало с манифестом)");
} else if (outDir) { fs.mkdirSync(outDir, { recursive: true }); for (const f of FILES) fs.writeFileSync(path.join(outDir, f), built[f]); console.log("\nРезультат записан в " + outDir); }
if (!outDir && !flag("keep")) fs.rmSync(W, { recursive: true, force: true }); else if (!outDir) console.log("Временное дерево оставлено: " + W);
console.log(`\nВремя: ${((Date.now() - t0) / 1000).toFixed(0)} с`);
if (problems.length) { console.error("\n✗ ПРОБЛЕМЫ:\n  - " + problems.join("\n  - ")); process.exit(1); }
console.log("✓ каталог воспроизведён: " + counts.all + " записей, побайтно совпадает с текущим");
