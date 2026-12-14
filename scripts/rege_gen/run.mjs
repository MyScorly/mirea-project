#!/usr/bin/env node
// Генерация расширенного банка ЕГЭ по русскому: node scripts/rege_gen/run.mjs [номера через запятую]
// Пишет content/rus/tasks/rege_gen_NN.json (по файлу на номер; тексты №1–3, №22–27 — rege_gen_text.json).
// Детерминированно (seed по номеру): повторный запуск даёт те же задания в том же порядке → коды стабильны.
// ВАЖНО: имена rege_gen_* идут по алфавиту после всех прежних файлов заданий, поэтому build_rus.mjs (коды позиционные
// по номеру) только дописывает новые задания в конец — коды RE..-NNNN уже выданных заданий не меняются.
import fs from "node:fs";
import path from "node:path";
import { ROOT } from "./lib.mjs";

// сколько НОВЫХ заданий по номеру (вместе с уже имеющимися — не меньше 200)
// v148.2: до ~300 на номер (новые задания только дописываются в конец — генерация последовательная, первые N те же)
export const PLAN = { 4: 232, 5: 242, 6: 252, 7: 242, 8: 271, 9: 242, 10: 242, 11: 242, 12: 242, 13: 252, 14: 252, 15: 155, 16: 150, 17: 247, 18: 247, 19: 150, 20: 150, 21: 180 };
// v141: вторая волна — дописывается В КОНЕЦ файла номера (коды первой волны не сдвигаются)
export const PLAN2 = { 15: 97, 16: 97, 19: 129, 20: 127 };
// v148.2: сколько заданий третьей волны (новые данные data_v149.mjs)
export const PLAN3 = { 6: 87, 9: 50, 10: 48, 12: 9, 17: 92 };
async function addV149(n) {
  const D = await import("./data_v149.mjs");
  const uniq = (arr, add, key = (x) => x) => { const s = new Set(arr.map(key)); for (const x of add) if (!s.has(key(x))) { arr.push(x); s.add(key(x)); } };
  const w = (x) => String(x).split("|")[0];
  if (n === 6) { const M = await import("./data06.mjs"); uniq(M.PL, D.PL2, (x) => x.s[0]); uniq(M.RP, D.RP2, (x) => x.s); }
  if (n === 9) { const M = await import("./data09_12.mjs"); for (const t of ["P", "N", "A"]) { const all = Object.values(M.R9).flat().map(w); uniq(M.R9[t], D.R9_3[t].filter((x) => !all.includes(w(x))), w); } }
  if (n === 10) { const M = await import("./data09_12.mjs"); uniq(M.R10, D.R10_2, w); }
  if (n === 12) { const M = await import("./data09_12.mjs"); uniq(M.R12, D.R12_2, w); }
  if (n === 17) { const M = await import("./data17.mjs"); uniq(M.B17, D.B17_2, (x) => x[0] + x[1]); uniq(M.FIX, D.FIX2, (x) => x.join()); }
}
// v148.5: в №12 форма на «..т» неоднозначна (строИт / строЯт). Лицо и число берём из восстановленного слова в разборе
// и дописываем в условие подсказку «(он)» или «(они)». Текст меняется, буквы и ответ — нет.
function hint12(T) {
  for (const t of T) {
    const sol = String(t.solution || "");
    t.text = t.text.replace(/^(\d)\) (.*)$/gm, (line, k, row) => {
      const sl = (sol.match(new RegExp("^" + k + "\\) .*$", "m")) || [""])[0];
      return k + ") " + row.replace(/([а-яё]+)\.\.(т|тся)(?=,|$)/gi, (w, stem, end) => {
        const m = sl.match(new RegExp("(?:^|[^а-яё])" + stem + "([А-ЯЁ])" + end + "(?![а-яё])", "i"));
        if (!m) return w; const L = m[1].toLowerCase();
        return w + (/[яаюу]/.test(L) ? " (они)" : /[еиё]/.test(L) ? " (он)" : "");
      });
    });
  }
}
const only = process.argv[2] ? process.argv[2].split(",").map(Number) : null;
const out = path.join(ROOT, "content/rus/tasks");
for (const n of Object.keys(PLAN).map(Number)) {
  if (only && !only.includes(n)) continue;
  const f = path.join(new URL(".", import.meta.url).pathname, `n${String(n).padStart(2, "0")}.mjs`); if (!fs.existsSync(f)) continue;
  const { gen } = await import(f); const T = gen(PLAN[n], PLAN2[n] || 0);
  if (PLAN3[n]) { // v148.2: третья волна — новые слова/предложения из data_v149.mjs, задания дописываются в конец
    await addV149(n); globalThis.__V149 = { salt: "-v149", prior: T };
    const T3 = gen(PLAN3[n]); globalThis.__V149 = null; T.push(...T3);
  }
  if (n === 12) hint12(T); // v148.5: «стро..т» без подсказки читается и как строИт, и как строЯт — добавляем «(он)» / «(они)»
  fs.writeFileSync(path.join(out, `rege_gen_${String(n).padStart(2, "0")}.json`), JSON.stringify(T, null, 1) + "\n");
  console.log(`№${n}: ${T.length}`);
}
if (!only || only.includes(1) || only.includes(21)) { // тексты: наборы №1–3, 22–27 и №21 по фрагментам тех же текстов
  const { genAll } = await import(path.join(new URL(".", import.meta.url).pathname, "texts.mjs"));
  const { sets, d21, n } = await genAll();
  fs.writeFileSync(path.join(out, "rege_gen_text.json"), JSON.stringify(sets, null, 1) + "\n");
  fs.writeFileSync(path.join(out, "rege_gen_21.json"), JSON.stringify(d21, null, 1) + "\n");
  console.log(`тексты: ${n} (заданий в наборах — ${sets.length}); №21: ${d21.length}`);
}
