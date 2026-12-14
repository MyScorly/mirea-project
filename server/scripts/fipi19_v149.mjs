// v149: каталог ЕГЭ (профиль) → утверждённая структура ФИПИ 2027 (= 2026): 19 заданий. Таблица перехода — src/bank/fipi19.js.
//   1) задания получают новый номер и новый код (E07-0154 → E06-0154); старые №6 (случайная величина) и №17 (задача-модель)
//      в экзамен не входят — помечаются hidden (в списках, генераторе, пробнике и новых ДЗ их нет; выданные раньше ДЗ открываются);
//   2) новый №12 «наибольшее и наименьшее значение, точки экстремума» — свои задания (scripts/v151/ege12.mjs), каждый ответ
//      перепроверяется численно; коды E12-0001…, зерно фиксировано — повторный запуск даёт тот же catalog.json.
// Запуск: cd server && node --disable-warning=ExperimentalWarning scripts/fipi19_v149.mjs
// Повторный запуск безопасен: уже переведённый каталог распознаётся (есть коды E05-9xxx), пересобирается только №12.
import fs from "node:fs";
import { RNG, DupFilter } from "./v141/lib.mjs";
import { OLD2NEW, GONE, newId, isGoneId } from "../src/bank/fipi19.js";

const FILE = new URL("../src/bank/catalog.json", import.meta.url);
const CAT = JSON.parse(fs.readFileSync(FILE, "utf8"));
const N12 = 500, SEED = 149012;

const done = CAT.some((x) => x.exam === "ege" && isGoneId(x.id));
let moved = 0, hidden = 0;
if (!done) {
  for (const x of CAT) {
    if (x.exam !== "ege") continue;
    const old = x.n, id = newId(x.id); if (!OLD2NEW[old]) throw new Error("неизвестный номер: " + x.id);
    if (id !== x.id || OLD2NEW[old] !== old) moved++;
    x.id = id; x.n = OLD2NEW[old];
    if (GONE.has(old)) { x.hidden = true; x.was = old; hidden++; } // was — каким номером задание было в проекте (для подписи в старых ДЗ)
  }
}
const ids = new Set(); for (const x of CAT) { if (ids.has(x.id)) throw new Error("повтор кода " + x.id); ids.add(x.id); }
for (const x of CAT) if (x.exam === "ege" && !x.hidden && +x.id.slice(1, 3) !== x.n) throw new Error("код не совпадает с номером: " + x.id + " / №" + x.n);

// ---------- новый №12 ----------
let added = 0, byTy = {};
let G12 = null; try { ({ G12 } = await import("./v151/ege12.mjs")); } // v149: генераторы №12 — 28 типов, перепроверка тремя способами (scripts/v151/check12.mjs)
 catch (e) { console.log("№12: генераторы не найдены (" + e.message.split("\n")[0] + ") — номер пока пуст"); }
let rest = CAT.filter((x) => !(x.exam === "ege" && x.n === 12 && !x.hidden));
if (G12) {
  const R = RNG(SEED), dup = DupFilter([], 0.999), exact = new Set(), out = [];
  let no = 1, tries = 0, gi = 0;
  while (no <= N12 && tries++ < 60000) {
    const g = G12[gi % G12.length]; let r = null; for (let t = 0; t < 60 && !r; t++) r = g(R); gi++; if (!r) continue; try { delete r._chk; } catch {}
    if (exact.has(r.text) || !dup.test(r.text)) continue; exact.add(r.text); dup.add(r.text);
    if (!/^-?\d+(,\d{1,4})?$/.test(String(r.answer))) throw new Error("№12: ответ не число: " + r.answer + " | " + r.text);
    out.push({ id: `E12-${String(no).padStart(4, "0")}`, exam: "ege", n: 12, text: r.text, answer: String(r.answer), solution: r.solution, ty: r.ty, tyName: r.tyName });
    byTy[r.tyName] = (byTy[r.tyName] || 0) + 1; no++;
  }
  if (out.length < N12) throw new Error(`№12: удалось только ${out.length} из ${N12}`);
  added = out.length;
  // сразу за последним заданием №11 — чтобы номера в файле шли по порядку
  let last = -1; rest.forEach((x, i) => { if (x.exam === "ege" && x.n === 11) last = i; });
  rest = [...rest.slice(0, last + 1), ...out, ...rest.slice(last + 1)];
}
fs.writeFileSync(FILE, JSON.stringify(rest));
const cnt = {}; for (const x of rest) if (x.exam === "ege" && !x.hidden) cnt[x.n] = (cnt[x.n] || 0) + 1;
console.log(done ? "каталог уже переведён на 19 заданий" : `переведено заданий: ${moved}, скрыто (старые №6 и №17): ${hidden}`);
console.log("№12 добавлено:", added, added ? byTy : "");
console.log("ЕГЭ профиль по номерам:", cnt, "всего:", Object.values(cnt).reduce((a, b) => a + b, 0));
