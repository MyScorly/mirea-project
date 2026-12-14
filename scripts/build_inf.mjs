// v129: сборка информатики. content/inf/{spec.json, theory/ege.json, tasks/ege_*.json} → public/js/inf/data.js (window.INF)
//                                                                          и server/src/bank/inf-catalog.json (банк для ДЗ)
// v133: + ОГЭ (spec_oge.json, theory/oge.json, tasks/oge_*.json) → public/js/inf/data-oge.js (window.INF_OGE),
//       карточки content/inf/cards.json → public/js/inf/cards.js (window.INF_CARDS). Оба файла грузятся по требованию.
// v138: банк вырос до тысяч заданий, поэтому данные клиента разбиты: data.js / data-oge.js — только индекс
//       (spec, справочник, число заданий по номерам, хэши частей), а задания номера — отдельные файлы
//       public/js/inf/ege/NN.js и oge/NN.js; inf.js подгружает их, когда открыт номер (справочник, тренажёр, банк).
//       Каталог для сервера (inf-catalog.json) по-прежнему целиком.
// Запуск: node scripts/build_inf.mjs
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url"; import crypto from "node:crypto";
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const C = path.join(ROOT, "content", "inf");
const die = (m) => { console.error("✗ " + m); process.exit(1); };
const read = (f) => JSON.parse(fs.readFileSync(f, "utf8"));
if (!fs.existsSync(C)) die("нет content/inf");
let spec = read(path.join(C, "spec.json")); spec = Array.isArray(spec) ? spec : spec.numbers || spec.spec || spec.tasks;
if (!Array.isArray(spec) || spec.length !== 27) die("spec.json: нужно 27 номеров");
const KIND = (k) => String(k || "число");
spec = spec.map((x) => ({ n: +x.n, s: String(x.s || x.title || ""), t: String(x.t || x.desc || x.description || ""), kind: KIND(x.kind || x.answer || x.answerKind), pts: +(x.pts || x.points || x.max || 1), file: !!(x.file || x.hasFile || x.files) }));
// рисунок к условию: в tasks/*.json — SVG-строка (или массив строк), её рисуют verify/vNN.py из данных задания.
// Сюда и в каталог он попадает как { type: "isvg", svg } — так его рисует общий figSVG() (FIGX.isvg в inf.js) в ДЗ, банке и пробнике.
// SVG свой, но на всякий случай чистим: без <script>, <foreignObject>, on*-атрибутов и javascript:-ссылок.
const cleanSvg = (s, where) => {
  s = String(s || "").trim();
  if (!/^<svg[\s>]/.test(s) || !/<\/svg>$/.test(s)) die(`${where}: fig — не SVG`);
  s = s.replace(/<script[\s\S]*?<\/script\s*>/gi, "").replace(/<script[^>]*\/?>/gi, "").replace(/<foreignObject[\s\S]*?<\/foreignObject\s*>/gi, "")
    .replace(/\s+on[a-z]+\s*=\s*("[^"]*"|'[^']*'|[^\s>]+)/gi, "").replace(/(href\s*=\s*["']?)\s*javascript:[^"'\s>]*/gi, "$1#");
  if (s.length > 20000) die(`${where}: fig больше 20 КБ`);
  return s;
};
const figOf = (f, where) => (f == null || f === "" ? null : Array.isArray(f) ? f.map((x) => ({ type: "isvg", svg: cleanSvg(x, where) })) : { type: "isvg", svg: cleanSvg(f, where) });
const theory = (f) => { let th = read(path.join(C, "theory", f)); th = th.inf || th;
  for (const [n, v] of Object.entries(th)) { if (!v.rule) die(`${f} №${n}: нет rule`); v.algo = v.algo || []; v.traps = v.traps || []; v.memo = v.memo || ""; }
  return th; };
const th = theory("ege.json");
const CAT = []; let NFIG = 0;

// ---------- v139: задания с файлами «как на экзамене» ----------
// Генераторы — server/src/inf-files/*.js (их же использует сервер, отдавая файлы по GET /api/inf/file/:taskId/:name).
// Сборка пишет условия, ответы и разборы в content/inf/tasks/<ege|oge>_NN_f.json (поле fg — ключ генератора файлов,
// files — имена и размеры, q — параметры вопроса для независимой проверки verify/files.py). Пересборка идёт, только если
// поменялись исходники генераторов (хэш в tasks/files.hash) или JSON нет; принудительно — флаг --files.
// Старые мини-задания (данные прямо в условии) у этих номеров остаются в каталоге (на них ссылаются старые ДЗ), но с legacy: 1 —
// их не видно в банке, тренажёре, генераторе, пробнике, «Варианте на доску» и тесте уровня.
const IF = await import(new URL("../server/src/inf-files/index.js", import.meta.url));
{
  const srcDir = path.join(ROOT, "server", "src", "inf-files"), hashFile = path.join(C, "tasks", "files.hash");
  const h = crypto.createHash("sha1"); for (const f of fs.readdirSync(srcDir).sort()) h.update(f + "\0" + fs.readFileSync(path.join(srcDir, f)));
  const sig = h.digest("hex"), have = IF.GENS.every((g) => fs.existsSync(path.join(C, "tasks", `${g.exam}_${String(g.n).padStart(2, "0")}_f.json`)));
  if (process.argv.includes("--files") || !have || !fs.existsSync(hashFile) || fs.readFileSync(hashFile, "utf8").trim() !== sig) {
    const t0 = Date.now();
    for (const g of IF.GENS) {
      const arr = [];
      for (let k = 1; k <= g.count; k++) { const t = IF.buildTask(g, k);
        arr.push({ exam: "inf", n: g.n, ty: t.ty, tyName: t.tyName, ...(g.exam === "oge" ? { kim: "oge" } : {}), ref: t.ref, ...(t.open ? { kind: "развёрнутый" } : {}), text: t.text, answer: t.answer, solution: t.solution, src: "own", fg: t.fg, files: t.files, q: t.q }); }
      fs.writeFileSync(path.join(C, "tasks", `${g.exam}_${String(g.n).padStart(2, "0")}_f.json`), JSON.stringify(arr, null, 1) + "\n");
    }
    fs.writeFileSync(hashFile, sig + "\n");
    console.log(`Задания с файлами пересобраны за ${((Date.now() - t0) / 1000).toFixed(1)} с`);
  }
}
let NFILE = 0, NLEG = 0;
/** Задания экзамена: tasks/<pre>_NN.json → { n: [задание] } и записи каталога для ДЗ (коды idp + NN-0001) */
function readTasks(pre, idp, exam, maxN) {
  const tasks = {}, cnt = {};
  for (const f of fs.readdirSync(path.join(C, "tasks")).filter((f) => f.startsWith(pre + "_") && f.endsWith(".json")).sort()) {
    for (const t of read(path.join(C, "tasks", f))) {
      const n = +t.n; if (!(n >= 1 && n <= maxN)) die(`${f}: номер ${t.n}`);
      const open = t.kind === "развёрнутый"; // v133: ОГЭ №13, 15 — развёрнутый ответ, только решение, без автопроверки
      if (!t.text || (!open && (t.answer === undefined || t.answer === ""))) die(`${f}: №${n} без условия или ответа`);
      if (open && !t.solution) die(`${f}: №${n} — развёрнутое задание без решения`);
      cnt[n] = (cnt[n] || 0) + 1;
      const id = idp + String(n).padStart(2, "0") + "-" + String(cnt[n]).padStart(4, "0");
      const fig = figOf(t.fig, `${f}: №${n}`); if (fig) NFIG++;
      // v139: файлы к заданию (имя, размер) и ключ генератора; у номеров с файлами старые мини-задания — legacy (скрыты везде, кроме старых ДЗ)
      const isF = f.endsWith("_f.json"), files = isF ? t.files.map((x) => ({ name: String(x.name), size: +x.size })) : null;
      if (isF && (!t.fg || !files.length)) die(`${f}: №${n} — нет fg/files`);
      const legacy = !isF && IF.legacyHidden(pre, n, t.ty);
      if (isF) NFILE++; if (legacy) NLEG++;
      const o = { id, n, ty: +t.ty || 1, ...(t.tyName ? { tyName: String(t.tyName) } : {}), ...(t.ref ? { ref: String(t.ref) } : {}), ...(open ? { open: 1 } : {}), text: String(t.text).trim(), ...(fig ? { fig } : {}), ...(files ? { files } : {}), answer: String(t.answer || "").trim(), solution: String(t.solution || "").trim() };
      if (!legacy) (tasks[n] = tasks[n] || []).push(o);
      CAT.push({ id, exam, n, ty: o.ty, ...(o.tyName ? { tyName: o.tyName } : {}), text: o.text, ...(fig ? { fig } : {}), ...(files ? { files, fg: String(t.fg) } : {}), ...(legacy ? { legacy: 1 } : {}), answer: o.answer, solution: o.solution, src: t.src || "own" });
    }
  }
  return { tasks, cnt };
}
const E1 = readTasks("ege", "IE", "iege", 27), tasks = E1.tasks;

// ---------- v133: ОГЭ (9 класс, 16 заданий) ----------
const so = read(path.join(C, "spec_oge.json"));
const metaO = { title: so.title, duration: so.duration, maxPrimary: so.maxPrimary, scale: so.scale, changes: so.changes2026, sources: so.sources || [] };
if (!Array.isArray(so.tasks) || so.tasks.length !== 16) die("spec_oge.json: нужно 16 номеров");
const specO = so.tasks.map((x) => ({ n: +x.n, s: String(x.s), t: String(x.t), kind: KIND(x.answer), pts: +x.max || 1, file: !!x.file, part: +x.part || 1, level: String(x.level || "") }));
const thO = theory("oge.json");
const O1 = readTasks("oge", "IO", "ioge", 16);

// ---------- v133: карточки ----------
const cards = read(path.join(C, "cards.json"));
if (!Array.isArray(cards.decks) || cards.decks.length < 8) die("cards.json: нужно не меньше 8 колод");
for (const d of cards.decks) { if (!d.id || !d.title || !Array.isArray(d.cards) || !d.cards.length) die(`cards.json: колода ${d.id}`); for (const c of d.cards) if (!c.f || !c.b) die(`cards.json: ${d.id} — пустая карточка`); }

const out = path.join(ROOT, "public", "js", "inf"); fs.mkdirSync(out, { recursive: true });
const HEAD = "/* сгенерировано scripts/build_inf.mjs — не править руками */\n";
// v138: части с заданиями номера — public/js/inf/<ege|oge>/NN.js; в индексе — число заданий (cnt), номера только с развёрнутым
// ответом (open) и короткий хэш содержимого части (h) — клиент грузит /js/inf/ege/07.js?v=<h>, кэш браузера не подсунет старую часть.
function chunks(dir, key, T) {
  const d = path.join(out, dir); fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d, { recursive: true });
  const cnt = {}, h = {}, open = []; let maxKb = 0, totKb = 0;
  for (const [n, arr] of Object.entries(T)) {
    const js = HEAD + `(window.INF_T=window.INF_T||{})[${JSON.stringify(key + "/" + n)}]=` + JSON.stringify(arr) + ";\n";
    const f = path.join(d, String(n).padStart(2, "0") + ".js"); fs.writeFileSync(f, js);
    cnt[n] = arr.length; h[n] = crypto.createHash("sha1").update(js).digest("hex").slice(0, 10);
    if (arr.length && arr.every((t) => t.open)) open.push(+n);
    const kb = Buffer.byteLength(js) / 1024; maxKb = Math.max(maxKb, kb); totKb += kb;
  }
  return { cnt, h, open, maxKb: Math.round(maxKb), totKb: Math.round(totKb) };
}
const CE = chunks("ege", "ege", tasks), CO = chunks("oge", "oge", O1.tasks);
fs.writeFileSync(path.join(out, "data.js"), HEAD + "window.INF=" + JSON.stringify({ spec, th, cnt: CE.cnt, h: CE.h, open: CE.open, tasks: {} }) + ";\n");
fs.writeFileSync(path.join(out, "data-oge.js"), HEAD + "window.INF_OGE=" + JSON.stringify({ meta: metaO, spec: specO, th: thO, cnt: CO.cnt, h: CO.h, open: CO.open, tasks: {} }) + ";\n");
fs.writeFileSync(path.join(out, "cards.js"), HEAD + "window.INF_CARDS=" + JSON.stringify(cards) + ";\n");
fs.writeFileSync(path.join(ROOT, "server", "src", "bank", "inf-catalog.json"), JSON.stringify(CAT));
const kb = (f) => Math.round(fs.statSync(f).size / 1024);
const line = (c) => Object.entries(c).map(([n, k]) => n + ":" + k).join(" "), sum = (c) => Object.values(c).reduce((a, b) => a + b, 0);
console.log(`Готово: информатика ЕГЭ — ${spec.length} номеров, теория ${Object.keys(th).length}, задач ${sum(E1.cnt)}, с рисунком ${NFIG} (${line(E1.cnt)}); индекс data.js ${kb(path.join(out, "data.js"))} КБ, части ege/NN.js — всего ${CE.totKb} КБ, наибольшая ${CE.maxKb} КБ`);
console.log(`        ОГЭ — ${specO.length} номеров, теория ${Object.keys(thO).length}, задач ${sum(O1.cnt)} (${line(O1.cnt)}); индекс data-oge.js ${kb(path.join(out, "data-oge.js"))} КБ, части oge/NN.js — всего ${CO.totKb} КБ, наибольшая ${CO.maxKb} КБ`);
console.log(`        с файлами «как на экзамене» — ${NFILE} заданий; скрытых мини-заданий (только для старых ДЗ) — ${NLEG}`);
console.log(`        карточки — ${cards.decks.length} колод, ${cards.decks.reduce((a, d) => a + d.cards.length, 0)} карточек; cards.js ${kb(path.join(out, "cards.js"))} КБ; каталог ДЗ — ${CAT.length} заданий`);
