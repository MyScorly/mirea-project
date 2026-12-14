#!/usr/bin/env node
// v121: собирает материалы по русскому языку из content/rus/ в файлы сайта:
//   content/rus/theory/*.json  →  public/js/rus/data.js (window.RUS_TH)     — справочник по номерам
//   content/rus/cards.json     →  public/js/rus/data.js (window.RUS_CARDS)  — колоды карточек
//   content/rus/tasks/*.json   →  server/src/bank/rus-catalog.json          — задания банка (коды RE..-NNNN / RO..-NNNN)
// Запуск: node scripts/build_rus.mjs  (проверяет формат и падает с понятной ошибкой)
import fs from "node:fs";
import path from "node:path";
const ROOT = path.resolve(new URL(".", import.meta.url).pathname, "..");
const C = path.join(ROOT, "content/rus");
const read = (f) => JSON.parse(fs.readFileSync(f, "utf8"));
const list = (d) => (fs.existsSync(d) ? fs.readdirSync(d).filter((f) => f.endsWith(".json")).sort().map((f) => path.join(d, f)) : []);
const die = (m) => { console.error("✗ " + m); process.exit(1); };
const NUMS = { rege: 27, roge: 13 };

// --- справочник ---
const TH = { rege: {}, roge: {} };
for (const f of list(path.join(C, "theory"))) {
  const j = read(f);
  for (const ex of Object.keys(j)) { if (!NUMS[ex]) die(`${f}: неизвестный экзамен ${ex}`);
    for (const [n, v] of Object.entries(j[ex])) { if (!(+n >= 1 && +n <= NUMS[ex])) die(`${f}: ${ex} №${n} вне диапазона`);
      if (typeof v.rule !== "string" || v.rule.length < 200) die(`${f}: ${ex} №${n} — короткое правило`);
      for (const k of ["algo", "traps", "memo"]) if (v[k] !== undefined && !Array.isArray(v[k])) die(`${f}: ${ex} №${n}.${k} должен быть массивом`);
      if (TH[ex][n]) console.warn(`! ${ex} №${n} задан дважды — берём ${path.basename(f)}`);
      TH[ex][n] = { rule: v.rule, algo: v.algo || [], traps: v.traps || [], memo: v.memo || [] }; } }
}
// --- карточки ---
let CARDS = { decks: [] };
const cf = path.join(C, "cards.json");
if (fs.existsSync(cf)) { CARDS = read(cf); if (!Array.isArray(CARDS.decks)) die("cards.json: нет decks");
  for (const d of CARDS.decks) { if (!d.id || !d.title || !Array.isArray(d.cards)) die(`cards.json: колода без id/title/cards`); d.cards = d.cards.filter((c) => c && c.f && c.b); } }
// --- справочные страницы (словники, исключения, шпаргалки, планы) ---
let EXTRA = { pages: [] };
const ef = path.join(C, "extra.json");
if (fs.existsSync(ef)) { EXTRA = read(ef); if (!Array.isArray(EXTRA.pages)) die("extra.json: нет pages"); for (const pg of EXTRA.pages) if (!pg.id || !pg.title || typeof pg.body !== "string") die("extra.json: страница без id/title/body"); }
// --- уроки 1–11 классов (content/rus/lessons/g*.json → public/js/rus/lessons.js, грузится по требованию) ---
const LES = { grades: {} }; let lesN = 0;
for (const f of list(path.join(C, "lessons"))) {
  const j = read(f), g = +j.grade; if (!(g >= 1 && g <= 11)) die(`${f}: grade вне 1–11`); if (!Array.isArray(j.lessons) || !j.lessons.length) die(`${f}: нет lessons`);
  j.lessons.forEach((l, k) => { const tag = `${path.basename(f)} урок ${k + 1}`;
    if (!l.t || !(l.q >= 1 && l.q <= 4)) die(`${tag}: нет названия или q`); if (typeof l.th !== "string" || l.th.length < 300) die(`${tag}: короткая теория`);
    if (!Array.isArray(l.tasks) || l.tasks.length < 4) die(`${tag}: мало заданий`); for (const t of l.tasks) if (!Array.isArray(t) || !t[0] || t[1] === undefined || t[1] === "") die(`${tag}: задание без ответа`);
    l.ex = Array.isArray(l.ex) ? l.ex : []; });
  LES.grades[g] = { info: String(j.info || ""), lessons: j.lessons.map((l) => ({ t: l.t, q: +l.q, th: l.th, ex: l.ex, tasks: l.tasks.map((t) => [String(t[0]), String(t[1]), String(t[2] || "")]), ...(l.tip ? { tip: String(l.tip) } : {}) })) };
  lesN += j.lessons.length;
}
fs.writeFileSync(path.join(ROOT, "public/js/rus/lessons.js"), `/* Собрано scripts/build_rus.mjs из content/rus/lessons — не править руками */\nwindow.RUS_LES=${JSON.stringify(LES)};\n`);
// --- задания ---
const CAT = []; const seen = new Set(); const cnt = {};
for (const f of list(path.join(C, "tasks"))) {
  const arr = read(f); if (!Array.isArray(arr)) die(`${f}: ожидался массив`);
  for (const t of arr) {
    const ex = t.exam; if (!NUMS[ex]) die(`${f}: неизвестный экзамен ${ex}`); const n = +t.n; if (!(n >= 1 && n <= NUMS[ex])) die(`${f}: ${ex} №${t.n} вне диапазона`);
    if (!t.text || !t.answer) die(`${f}: ${ex} №${n} — нет text/answer`);
    const ans = String(t.answer).trim(); if (/\s/.test(ans) && !/\sили\s/.test(ans) && ans !== "сочинение") die(`${f}: ${ex} №${n} — в ответе пробел: «${ans}»`);
    const key = ex + n + String(t.text).replace(/\s+/g, " ").trim(); if (seen.has(key)) { console.warn(`! повтор задания ${ex} №${n}, пропущено`); continue; } seen.add(key);
    const k = ex + ":" + n; cnt[k] = (cnt[k] || 0) + 1;
    const id = (ex === "rege" ? "RE" : "RO") + String(n).padStart(2, "0") + "-" + String(cnt[k]).padStart(4, "0");
    CAT.push({ id, exam: ex, n, ty: +t.ty || 1, ...(t.tyName ? { tyName: String(t.tyName) } : {}), text: String(t.text).trim(), answer: ans, solution: String(t.solution || "").trim(), ...(t.ordered || (ex === "rege" && n === 26) ? { ordered: true } : {}), src: t.src || "own" });
  }
}
fs.writeFileSync(path.join(ROOT, "server/src/bank/rus-catalog.json"), JSON.stringify(CAT));
const js = `/* Собрано scripts/build_rus.mjs из content/rus — не править руками */\nwindow.RUS_TH=${JSON.stringify(TH)};\nwindow.RUS_CARDS=${JSON.stringify(CARDS)};\nwindow.RUS_EXTRA=${JSON.stringify(EXTRA)};\n`;
fs.writeFileSync(path.join(ROOT, "public/js/rus/data.js"), js);
const thN = Object.values(TH).reduce((s, o) => s + Object.keys(o).length, 0), cN = CARDS.decks.reduce((s, d) => s + d.cards.length, 0);
console.log(`Готово: уроков — ${lesN} (классы: ${Object.keys(LES.grades).join(", ") || "нет"}); страниц — ${EXTRA.pages.length}; справочник — ${thN} номеров (ЕГЭ ${Object.keys(TH.rege).length}/27, ОГЭ ${Object.keys(TH.roge).length}/13); карточек — ${cN} в ${CARDS.decks.length} колодах; заданий — ${CAT.length} (${Object.entries(cnt).map(([k, v]) => k + ":" + v).join(", ")})`);
