// v144: ОГЭ №1–5 — только экзаменационные сюжеты (как в открытом банке ФИПИ): Зонт, Квартира, Листы бумаги, ОСАГО, Печь для бани,
// План местности, Тарифы, Теплица, Террасы, Участок, Шины.
//  1) Скрывает (hidden: 1) блоки v141 придуманных сюжетов — «Страхование автомобиля» (учебная схема вместо ОСАГО), «Стадион», «Бытовая техника»,
//     «Каршеринг», «Крыши», «Бассейны», «Заборы», «Поезда», — а также «Теплицы» v141 (вопросы не по образцу ФИПИ; заменены новыми).
//     Коды остаются в каталоге: выданные раньше ДЗ открываются по коду, но в банке, генераторе, тренажёре, пробнике, «Варианте на доску» и тесте уровня их нет.
//  2) Дописывает новые блоки реальных сюжетов (scripts/v144/blocks.mjs) в конец номера; коды фиксированы (START), прежние коды не меняются.
// Повторный запуск даёт тот же catalog.json (своё зерно; блоки с теми же кодами заменяются тем же содержимым).
// Запуск: cd server && node --disable-warning=ExperimentalWarning scripts/add_math_v144.mjs
import fs from "node:fs";
import { RNG, DupFilter } from "./v141/lib.mjs";
import { PLAN } from "./v144/blocks.mjs";

const FILE = new URL("../src/bank/catalog.json", import.meta.url);
const CAT = JSON.parse(fs.readFileSync(FILE, "utf8"));
const START = 183, COUNT = PLAN.reduce((s, [, c]) => s + c, 0);
const idOf = (no) => `O01-${String(no).padStart(4, "0")}`;
// v141: O01-0033…O01-0182, типы 9–18; скрываем все, кроме «Электроэнергии» (тип 10 — тарифы с двухтарифным счётчиком, как в ФИПИ)
const HIDE_TY = new Set([9, 11, 12, 13, 14, 15, 16, 17, 18]);
const v141 = (x) => x.exam === "oge" && x.n === 1 && /^O01-\d{4}$/.test(x.id) && +x.id.slice(-4) >= 33 && +x.id.slice(-4) <= 182;
let hid = 0; for (const x of CAT) if (v141(x) && HIDE_TY.has(x.ty)) { x.hidden = 1; hid++; }
const mine = new Set(Array.from({ length: COUNT }, (_, i) => idOf(START + i)));
const old = CAT.filter((x) => !mine.has(x.id));
{ const mx = old.filter((x) => x.exam === "oge" && x.n === 1 && /^O01-\d{4}$/.test(x.id)).reduce((m, x) => Math.max(m, +x.id.slice(-4)), 0); if (mx >= START) throw new Error(`O01: код ${mx} уже занят`); }

const textOf = (x) => x.block.context + "\n" + x.block.tasks.map((t) => t.text).join("\n");
const same1 = old.filter((x) => x.exam === "oge" && x.n === 1 && x.block && !x.hidden);
const dup = DupFilter(same1.map(textOf), 0.955), exact = new Set(same1.map((x) => textOf(x) + JSON.stringify(x.block.fig)));
// порядок: сюжеты по кругу, пока у каждого не наберётся своё число блоков
const order = []; { const left = PLAN.map(([, c]) => c); while (order.length < COUNT) for (let i = 0; i < PLAN.length; i++) if (left[i]-- > 0) order.push(i); }
const R = RNG(144001), out = [];
for (let k = 0; k < COUNT; k++) {
  const gen = PLAN[order[k]][0]; let got = null;
  for (let t = 0; t < 3000 && !got; t++) { const b = gen(R); if (!b) continue; const T = textOf(b), key = T + JSON.stringify(b.block.fig); if (exact.has(key) || !dup.test(T)) continue; exact.add(key); dup.add(T); got = b; }
  if (!got) throw new Error(`${gen.name}: не удалось составить блок №${k + 1}`);
  out.push({ id: idOf(START + k), exam: "oge", n: 1, ty: got.ty, tyName: got.tyName, block: got.block });
}
// сборка: новые блоки — сразу за последним заданием номера
const res = []; let last = -1; old.forEach((x, i) => { if (x.exam === "oge" && x.n === 1) last = i; });
old.forEach((x, i) => { res.push(x); if (i === last) res.push(...out); });
fs.writeFileSync(FILE, JSON.stringify(res));
const vis = res.filter((x) => x.exam === "oge" && x.n === 1 && x.block && !x.hidden), by = {}; for (const x of vis) by[x.tyName] = (by[x.tyName] || 0) + 1;
console.log(`Скрыто: ${hid}; добавлено/обновлено: ${out.length}; видимых блоков ОГЭ 1–5: ${vis.length}`, by);
