// v145: ЕГЭ база — №3 (диаграммы, графики, таблицы), №18 (соответствия), №19 (числа и цифры), №20 (текстовые задачи).
// Свои сюжеты и числа; ответ каждого задания перепроверяется вторым способом (перебор, моделирование, другой порядок вычислений).
import { fix, tx, pl, num, fin, same, ok, gcd, LET } from "../v141/lib.mjs";

const T = (x) => tx(x);
const mk = (ty, tyName, text, answer, steps, fig) => { const a = String(answer); return { ty, tyName, text, answer: a, solution: [...steps, "Ответ: " + a].join("\n"), ...(fig ? { fig } : {}) }; };
const word = (n, f1, f2, f5) => { const m = n % 100, k = n % 10; return m > 10 && m < 20 ? f5 : k === 1 ? f1 : k >= 2 && k <= 4 ? f2 : f5; };

// =====================================================================================
// №3. Диаграммы и графики
const MON = ["янв", "фев", "мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя", "дек"];
const MONP = ["январе", "феврале", "марте", "апреле", "мае", "июне", "июле", "августе", "сентябре", "октябре", "ноябре", "декабре"];
const MONN = ["январь", "февраль", "март", "апрель", "май", "июнь", "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"];
const CITY = ["Казани", "Самаре", "Перми", "Томске", "Омске", "Уфе", "Твери", "Калуге", "Вологде", "Кирове", "Иркутске", "Барнауле", "Архангельске", "Тюмени"];
// среднемесячная температура: столбчатая диаграмма с отрицательными значениями
export function b3temp(R) {
  const amp = R.int(14, 22), mean = R.int(-2, 6), shift = R.pick([0, 0, 1]);
  const v = MON.map((_, i) => Math.round(mean + amp * -Math.cos(((i - shift) * Math.PI) / 6) * 0.95 + R.int(-2, 2)));
  if (new Set(v).size < 9) return null; const max = Math.max(...v), min = Math.min(...v); if (v.filter((x) => x === max).length > 1 || v.filter((x) => x === min).length > 1) return null;
  const yMin = Math.floor((min - 2) / 4) * 4, yMax = Math.ceil((max + 2) / 4) * 4;
  const q = R.pick(["max", "min", "neg", "diff", "above"]), city = R.pick(CITY), year = R.int(1975, 2019), X = R.pick([-4, 0, 4, 8, 12, 16]);
  let ask, ans, steps;
  const sorted = [...v].sort((a, b) => a - b), iMax = v.indexOf(max), iMin = v.indexOf(min);
  same(sorted[11], max, "максимум"); same(sorted[0], min, "минимум");
  if (q === "max") { ask = "Определите по диаграмме наибольшую среднемесячную температуру в указанном году. Ответ дайте в градусах Цельсия."; ans = max; steps = [`Самый высокий столбец — ${MONN[iMax]}, его высота соответствует $${max}^\\circ$C.`]; }
  else if (q === "min") { ask = "Определите по диаграмме наименьшую среднемесячную температуру в указанном году. Ответ дайте в градусах Цельсия."; ans = min; steps = [`Самый низкий столбец — ${MONN[iMin]}, он соответствует $${min}^\\circ$C.`]; }
  else if (q === "neg") { const c = v.filter((x) => x < 0).length; let c2 = 0; for (const x of v) if (!(x >= 0)) c2++; same(c, c2, "отрицательные"); if (c === 0) return null; ask = "Определите по диаграмме, сколько месяцев в указанном году среднемесячная температура была отрицательной."; ans = c; steps = [`Столбцы ниже нуля: ${v.map((x, i) => (x < 0 ? `${MONN[i]} ($${x}^\\circ$)` : null)).filter(Boolean).join(", ")} — всего ${c}.`]; }
  else if (q === "diff") { ask = "Определите по диаграмме, на сколько градусов Цельсия наибольшая среднемесячная температура в указанном году больше наименьшей."; ans = max - min; steps = [`Наибольшая температура — $${max}^\\circ$C (${MONN[iMax]}), наименьшая — $${min}^\\circ$C (${MONN[iMin]}).`, `Разность: $${max}-(${min})=${max - min}$.`]; }
  else { const c = v.filter((x) => x > X).length; if (c === 0 || c === 12) return null; ask = `Определите по диаграмме, сколько месяцев в указанном году среднемесячная температура была выше $${X}^\\circ$C.`; ans = c; steps = [`Столбцы выше уровня $${X}^\\circ$: ${v.map((x, i) => (x > X ? MONN[i] : null)).filter(Boolean).join(", ")} — всего ${c}.`]; }
  const text = `На диаграмме показана среднемесячная температура воздуха в ${city} за каждый месяц ${year} года. По горизонтали указаны месяцы, по вертикали — температура в градусах Цельсия. ${ask}`;
  return mk(101, "Диаграмма: среднемесячная температура", text, ans, steps, { type: "chart", x: { cat: MON }, y: { min: yMin, max: yMax, step: 4, minor: 2 }, bars: v.map((x, i) => [i, x]), w: 560, h: 300 });
}
// суточные значения: точечный график с линией (осадки, курс, посетители)
const SER = [
  { what: "суточное количество осадков, выпавших в {c}", unit: "миллиметрах", u: "мм", lo: 0, hi: 14, step: 2, int: 0.5, place: true },
  { what: "среднесуточная температура воздуха в {c}", verb: "показана", unit: "градусах Цельсия", u: "°C", lo: -6, hi: 18, step: 2, int: 1, place: true },
  { what: "цена акций компании на момент закрытия торгов", verb: "показана", unit: "рублях", u: "руб.", lo: 120, hi: 160, step: 4, int: 1 },
  { what: "количество посетителей сайта городской библиотеки (в сотнях человек)", unit: "сотнях человек", u: "сот.", lo: 10, hi: 40, step: 2, int: 1 },
];
export function b3daily(R) {
  const S = R.pick(SER), n = R.int(12, 16), d0 = R.int(1, 31 - n), mon = R.int(0, 11), city = R.pick(CITY);
  const span = S.hi - S.lo, base = S.lo + span * R.int(25, 55) / 100; let cur = base; const v = [];
  for (let i = 0; i < n; i++) { cur += R.pick([-3, -2, -1, 0, 1, 2, 3]) * S.step / 2; cur = Math.max(S.lo + S.int, Math.min(S.hi - S.int, cur)); v.push(Math.round(cur / S.int) * S.int); }
  if (S.lo === 0) for (let i = 0; i < n; i++) if (R.chance(0.25)) v[i] = 0;
  const max = Math.max(...v), min = Math.min(...v); if (v.filter((x) => x === max).length > 1 || v.filter((x) => x === min).length > 1 || max === min) return null;
  const days = v.map((_, i) => d0 + i), q = R.pick(["maxday", "max", "min", "diff", "count"]);
  let ask, ans, steps;
  if (q === "maxday") { ask = `Определите по рисунку, какого числа ${S.what.includes("осадк") ? "выпало наибольшее количество осадков" : "значение было наибольшим"} за указанный период.`; ans = days[v.indexOf(max)]; let bi = 0; for (let i = 1; i < n; i++) if (v[i] > v[bi]) bi = i; same(days[bi], ans, "день максимума"); steps = [`Самая высокая точка графика соответствует ${ans} числу (значение ${pl(max)} ${S.u}).`]; }
  else if (q === "max") { ask = `Определите по рисунку наибольшее значение за указанный период. Ответ дайте в ${S.unit}.`; ans = max; steps = [`Самая высокая точка графика — ${days[v.indexOf(max)]} число, значение $${T(max)}$.`]; }
  else if (q === "min") { ask = `Определите по рисунку наименьшее значение за указанный период. Ответ дайте в ${S.unit}.`; ans = min; steps = [`Самая низкая точка графика — ${days[v.indexOf(min)]} число, значение $${T(min)}$.`]; }
  else if (q === "diff") { ask = `Определите по рисунку разность наибольшего и наименьшего значений за указанный период. Ответ дайте в ${S.unit}.`; ans = fix(max - min); steps = [`Наибольшее значение $${T(max)}$ (${days[v.indexOf(max)]} число), наименьшее $${T(min)}$ (${days[v.indexOf(min)]} число).`, `Разность: $${T(max)}-${min < 0 ? `(${T(min)})` : T(min)}=${T(ans)}$.`]; }
  else { const X = v[R.int(0, n - 1)] + S.int / 2, c = v.filter((x) => x > X).length; if (c === 0 || c === n) return null; ask = `Определите по рисунку, сколько дней из данного периода значение было больше $${T(X)}$.`; ans = c; steps = [`Точки выше уровня $${T(X)}$: ${days.filter((_, i) => v[i] > X).join(", ")} числа — всего ${c}.`]; }
  if (!fin(ans, 2)) return null;
  const what = S.what.replace("{c}", city), yr = R.int(2003, 2023);
  const text = `На рисунке жирными точками ${S.verb || "показано"} ${what} в каждый день с ${d0} по ${d0 + n - 1} ${["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"][mon]} ${yr} года. По горизонтали указаны числа месяца, по вертикали — значение в ${S.unit}. Для наглядности жирные точки соединены линией. ${ask}`;
  const yMin = Math.floor(Math.min(S.lo, min) / S.step) * S.step, yMax = Math.ceil(max / S.step) * S.step + S.step;
  return mk(102, "График: значения по дням", text, num(ans), steps, { type: "chart", x: { cat: days.map(String) }, y: { min: yMin, max: yMax, step: S.step, minor: S.int < S.step / 2 ? S.int : S.step / 2, dec: S.int < 1 ? 1 : 0 }, line: { pts: v.map((x, i) => [i, x]) }, w: 570, h: 300 });
}
// таблица: покупка набора товаров в разных магазинах (с доставкой)
const GOODS = [["Молоко, л", 70, 110], ["Хлеб, шт.", 35, 60], ["Сыр, кг", 600, 900], ["Яблоки, кг", 90, 160], ["Гречка, кг", 80, 140], ["Масло, шт.", 150, 260], ["Кофе, шт.", 350, 600]];
export function b3shops(R) {
  const goods = R.shuffle(GOODS).slice(0, 3), need = goods.map(() => R.int(1, 4)), shops = R.shuffle(["«Ромашка»", "«Север»", "«Пятёрочка у дома»", "«Магнит»", "«Лента»", "«Перекрёсток»"]).slice(0, 4);
  const price = shops.map(() => goods.map(([, a, b]) => R.int(a / 5, b / 5) * 5)), deliv = shops.map(() => R.pick([0, 0, 99, 149, 199, 250]));
  const tot = price.map((p, i) => p.reduce((s, x, j) => s + x * need[j], 0) + deliv[i]); const best = Math.min(...tot); if (tot.filter((x) => x === best).length > 1) return null;
  // второй способ: перебор по магазинам в обратном порядке
  let b2 = Infinity; for (let i = shops.length - 1; i >= 0; i--) { let s = deliv[i]; for (let j = 0; j < 3; j++) s += need[j] * price[i][j]; b2 = Math.min(b2, s); } same(b2, best, "дешевле всего");
  const rows = [["Магазин", ...goods.map((g) => g[0].split(",")[0] + ", руб."), "Доставка, руб."], ...shops.map((s, i) => [s, ...price[i].map(String), deliv[i] ? String(deliv[i]) : "бесплатно"])];
  const list = goods.map((g, j) => `${g[0].split(",")[0].toLowerCase()} (${need[j]} ${g[0].split(", ")[1]})`).join(", ");
  const text = `В таблице указаны цены (в рублях) на некоторые продукты в четырёх магазинах и стоимость доставки заказа. Покупатель хочет заказать с доставкой: ${list}. В каком магазине стоимость такого заказа вместе с доставкой будет наименьшей? В ответе запишите эту стоимость в рублях.`;
  return mk(103, "Таблица: самый дешёвый заказ", text, best, [
    ...shops.map((s, i) => `${s}: $${price[i].map((p, j) => `${need[j]}\\cdot${p}`).join("+")}${deliv[i] ? `+${deliv[i]}` : ""}=${tot[i]}$ руб.`),
    `Наименьшая стоимость — ${best} руб. (${shops[tot.indexOf(best)]}).`,
  ], { type: "table", rows });
}
export const G3 = [b3temp, b3daily, b3shops, b3daily, b3temp];

// =====================================================================================
// №18. Соответствия
const ABCD = (L) => L.map((s, i) => `${LET[i]}) ${s};`).join("\n");
const NUM = (L) => L.map((s, i) => `${i + 1}) ${s}${i === L.length - 1 ? "." : ";"}`).join("\n");
// показательные и логарифмические неравенства ↔ решения
export function b18expLog(R) {
  for (let t = 0; t < 40; t++) {
    const b = R.pick([2, 3, 5]), k = R.int(1, 3), v = b ** k; // b^k = v
    const kinds = R.shuffle([
      { ineq: `${b}^x\\ge ${v}`, sol: `x\\ge ${k}`, f: (x) => b ** x >= v - 1e-9, dom: () => true },
      { ineq: `\\left(\\dfrac1{${b}}\\right)^x\\ge ${v}`, sol: `x\\le -${k}`, f: (x) => (1 / b) ** x >= v - 1e-9 },
      { ineq: `\\log_{${b}}x\\ge ${k}`, sol: `x\\ge ${v}`, f: (x) => x > 0 && Math.log(x) / Math.log(b) >= k - 1e-9 },
      { ineq: `\\log_{${b}}x\\le ${k}`, sol: `0<x\\le ${v}`, f: (x) => x > 0 && Math.log(x) / Math.log(b) <= k + 1e-9 },
      { ineq: `${b}^x\\le ${v}`, sol: `x\\le ${k}`, f: (x) => b ** x <= v + 1e-9 },
      { ineq: `\\left(\\dfrac1{${b}}\\right)^x\\le ${v}`, sol: `x\\ge -${k}`, f: (x) => (1 / b) ** x <= v + 1e-9 },
    ]).slice(0, 4);
    if (new Set(kinds.map((x) => x.sol)).size < 4) continue;
    const order = R.shuffle([0, 1, 2, 3]), sols = order.map((i) => kinds[i].sol), ans = kinds.map((kd) => sols.indexOf(kd.sol) + 1).join(""); if (ans === "1234") continue;
    // проверка: на сетке точек каждое неравенство совпадает со своим ответом и не совпадает с другими
    const solF = (s) => { const m = /^(0<)?x\\(ge|le) (-?\d+)$/.exec(s); const c = +m[3]; return (x) => (m[1] ? x > 0 : true) && (m[2] === "ge" ? x >= c - 1e-9 : x <= c + 1e-9); };
    const grid = []; for (let x = -3 * v - 3; x <= 3 * v + 3; x += 0.25) grid.push(x);
    kinds.forEach((kd, i) => { const want = sols[+ans[i] - 1]; ok(grid.every((x) => kd.f(x) === solF(want)(x)), "неравенство ↔ решение"); sols.forEach((s) => { if (s !== want) ok(grid.some((x) => kd.f(x) !== solF(s)(x)), "решения различимы"); }); });
    const text = `Каждому из четырёх неравенств в левом столбце соответствует одно из решений в правом столбце. Установите соответствие между неравенствами и их решениями.\nНЕРАВЕНСТВА\n${ABCD(kinds.map((k0) => `$${k0.ineq}$`))}\nРЕШЕНИЯ\n${NUM(sols.map((s) => `$${s}$`))}\nВ таблице под каждой буквой укажите соответствующий номер.`;
    const why = (k0) => k0.ineq.startsWith("\\log") ? `$${k0.ineq}$: $\\log_{${b}}x${k0.ineq.includes("ge") ? "\\ge" : "\\le"}\\log_{${b}}${v}$, основание $${b}>1$, функция возрастает, и $x>0$` : k0.ineq.startsWith("\\left") ? `$${k0.ineq}$: $${b}^{-x}${k0.ineq.includes("ge") ? "\\ge" : "\\le"}${b}^{${k}}$, $-x${k0.ineq.includes("ge") ? "\\ge" : "\\le"}${k}$` : `$${k0.ineq}$: $${b}^x${k0.ineq.includes("ge") ? "\\ge" : "\\le"}${b}^{${k}}$, функция $y=${b}^x$ возрастает`;
    return mk(201, "Показательные и логарифмические неравенства", text, ans, kinds.map((k0, i) => `${LET[i]}) ${why(k0)}; $${k0.sol}$ — это ${ans[i]}).`));
  }
  return null;
}
// функции ↔ множества значений
export function b18range(R) {
  for (let t = 0; t < 40; t++) {
    const c = R.int(-5, 6), b = R.pick([2, 3, 4, 5]), cs = c === 0 ? "" : c > 0 ? `+${c}` : `-${-c}`;
    const F = R.shuffle([
      { f: `y=x^2${cs}`, r: `[${c};\\ +\\infty)`, g: (x) => x * x + c },
      { f: `y=${b}^x${cs}`, r: `(${c};\\ +\\infty)`, g: (x) => b ** x + c },
      { f: `y=${c === 0 ? "" : c}-x^2`, r: `(-\\infty;\\ ${c}]`, g: (x) => c - x * x },
      { f: `y=${c === 0 ? "" : c}-${b}^x`, r: `(-\\infty;\\ ${c})`, g: (x) => c - b ** x },
    ]);
    const order = R.shuffle([0, 1, 2, 3]), rs = order.map((i) => F[i].r), ans = F.map((f) => rs.indexOf(f.r) + 1).join("");
    // проверка: значения на сетке лежат в своём множестве, граница достигается/не достигается как указано
    for (const f of F) { const vals = []; for (let x = -6; x <= 6; x += 0.01) vals.push(f.g(x)); const mn = Math.min(...vals), mx = Math.max(...vals);
      if (f.r.startsWith("[")) ok(Math.abs(mn - c) < 1e-6, "минимум достигается"); else if (f.r.startsWith("(" + c)) ok(mn > c, "нижняя граница не достигается");
      if (f.r.endsWith("]")) ok(Math.abs(mx - c) < 1e-6, "максимум достигается"); else if (f.r.endsWith(`${c})`)) ok(mx < c, "верхняя граница не достигается"); }
    const text = `Каждой из четырёх функций в левом столбце соответствует множество её значений в правом столбце. Установите соответствие между функциями и множествами их значений.\nФУНКЦИИ\n${ABCD(F.map((f) => `$${f.f}$`))}\nМНОЖЕСТВА ЗНАЧЕНИЙ\n${NUM(rs.map((r) => `$${r}$`))}\nВ таблице под каждой буквой укажите соответствующий номер.`;
    const why = (f) => f.f.includes("x^2") ? (f.f.includes("-x^2") ? `$x^2\\ge0$, поэтому $y\\le${c}$, и значение $${c}$ достигается при $x=0$` : `$x^2\\ge0$, поэтому $y\\ge${c}$, и значение $${c}$ достигается при $x=0$`) : (f.f.includes(`-${b}^x`) ? `$${b}^x$ принимает все положительные значения, поэтому $y<${c}$ — любые такие значения` : `$${b}^x$ принимает все положительные значения, поэтому $y>${c}$ — любые такие значения`);
    if (c === 0 && R.chance(0.5)) continue;
    return mk(202, "Функции и множества значений", text, ans, F.map((f, i) => `${LET[i]}) $${f.f}$: ${why(f)}; это ${ans[i]}).`));
  }
  return null;
}
// числа ↔ отрезки
export function b18segments(R) {
  for (let t = 0; t < 60; t++) {
    const cands = [
      () => { const n = R.int(5, 99); if (Math.sqrt(n) % 1 === 0) return null; return { s: `\\sqrt{${n}}`, v: Math.sqrt(n), w: `$${Math.floor(Math.sqrt(n)) ** 2}<${n}<${Math.ceil(Math.sqrt(n)) ** 2}$, поэтому $${Math.floor(Math.sqrt(n))}<\\sqrt{${n}}<${Math.ceil(Math.sqrt(n))}$` }; },
      () => { const b = R.pick([2, 3]), n = R.int(5, 70); const v = Math.log(n) / Math.log(b); if (v % 1 === 0 || Math.abs(v - Math.round(v)) < 1e-9) return null; const k = Math.floor(v); return { s: `\\log_{${b}}${n}`, v, w: `$${b}^{${k}}=${b ** k}<${n}<${b ** (k + 1)}=${b}^{${k + 1}}$, поэтому $${k}<\\log_{${b}}${n}<${k + 1}$` }; },
      () => { const q = R.pick([3, 4, 6, 7, 8, 9]), p = R.int(q + 1, 9 * q); if (p % q === 0 || gcd(p, q) !== 1) return null; return { s: `\\dfrac{${p}}{${q}}`, v: p / q, w: `$\\dfrac{${p}}{${q}}=${Math.floor(p / q)}\\dfrac{${p % q}}{${q}}$` }; },
      () => { const a = R.pick([1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.1, 2.2, 2.3, 2.4]), v = a * a; return { s: `${String(a).replace(".", "{,}")}^2`, v, w: `$${String(a).replace(".", "{,}")}^2=${T(fix(v))}$` }; },
      () => { const d = R.pick([0.2, 0.25, 0.4, 0.5, 0.125]), v = 1 / d; if (v % 1 === 0) return null; return { s: `${String(d).replace(".", "{,}")}^{-1}`, v, w: `$${String(d).replace(".", "{,}")}^{-1}=${T(fix(v))}$` }; },
    ];
    const pts = []; for (let i = 0; i < 20 && pts.length < 4; i++) { const x = R.pick(cands)(); if (!x || x.v > 9.9 || x.v < 0.2) continue; const k = Math.floor(x.v); if (Math.abs(x.v - k) < 1e-9) continue; if (pts.some((p) => Math.floor(p.v) === k || p.s === x.s)) continue; pts.push(x); }
    if (pts.length < 4) continue;
    const segs = pts.map((p) => Math.floor(p.v)), order = R.shuffle([0, 1, 2, 3]), S = order.map((i) => segs[i]), ans = pts.map((p) => S.indexOf(Math.floor(p.v)) + 1).join("");
    pts.forEach((p, i) => { const k = S[+ans[i] - 1]; ok(p.v > k && p.v < k + 1, "число в отрезке"); S.forEach((k2) => { if (k2 !== k) ok(p.v < k2 || p.v > k2 + 1, "единственность"); }); });
    const text = `Каждому из четырёх чисел в левом столбце соответствует отрезок, которому оно принадлежит. Установите соответствие между числами и отрезками из правого столбца.\nЧИСЛА\n${ABCD(pts.map((p) => `$${p.s}$`))}\nОТРЕЗКИ\n${NUM(S.map((k) => `$[${k};\\ ${k + 1}]$`))}\nВ таблице под каждой буквой укажите соответствующий номер.`;
    return mk(203, "Числа и отрезки", text, ans, pts.map((p, i) => `${LET[i]}) ${p.w} — отрезок $[${Math.floor(p.v)};\\ ${Math.floor(p.v) + 1}]$, это ${ans[i]}).`));
  }
  return null;
}
export const G18b = [b18expLog, b18range, b18segments];

// =====================================================================================
// №19. Числа и их цифры (перебор всех чисел подтверждает список ответов)
const digits = (n) => String(n).split("").map(Number);
const sumD = (n) => digits(n).reduce((s, d) => s + d, 0), prodD = (n) => digits(n).reduce((s, d) => s * d, 1);
const RULE = {
  4: "делится на 4, если две последние цифры образуют число, кратное 4",
  5: "делится на 5, если оканчивается на 0 или 5",
  6: "делится на 6, если оно чётно и сумма его цифр делится на 3",
  9: "делится на 9, если сумма его цифр делится на 9",
  12: "делится на 12, если оно делится на 3 (сумма цифр кратна 3) и на 4 (две последние цифры образуют число, кратное 4)",
  15: "делится на 15, если оно оканчивается на 0 или 5 и сумма его цифр делится на 3",
  18: "делится на 18, если оно чётно и сумма его цифр делится на 9",
  25: "делится на 25, если две последние цифры — 00, 25, 50 или 75",
  36: "делится на 36, если две последние цифры образуют число, кратное 4, и сумма цифр делится на 9",
  45: "делится на 45, если оканчивается на 0 или 5 и сумма его цифр делится на 9",
  22: "делится на 22, если оно чётно и делится на 11 (знакочередующаяся сумма цифр кратна 11)",
  55: "делится на 55, если оканчивается на 0 или 5 и делится на 11 (знакочередующаяся сумма цифр кратна 11)",
};
export function b19digits(R) {
  for (let t = 0; t < 200; t++) {
    const L = R.pick([3, 4, 4]), d = R.pick(Object.keys(RULE).map(Number)), cond = R.pick(["distinctOdd", "distinctEven", "sum", "prod", "distinct+range", "inc", "dec"]);
    const lo = 10 ** (L - 1), hi = 10 ** L - 1; let s = 0, P = 0, A = lo, B = hi, desc = "", test;
    if (cond === "distinctOdd") { desc = "все цифры которого различны и нечётны"; test = (n) => new Set(digits(n)).size === L && digits(n).every((x) => x % 2); }
    else if (cond === "distinctEven") { desc = "все цифры которого различны и чётны"; test = (n) => new Set(digits(n)).size === L && digits(n).every((x) => x % 2 === 0); }
    else if (cond === "sum") { s = R.int(L + 2, 9 * L - 4); desc = `сумма цифр которого равна $${s}$`; test = (n) => sumD(n) === s; }
    else if (cond === "prod") { P = R.pick([12, 16, 18, 20, 24, 30, 36, 40, 42, 48, 60, 72, 90]); desc = `произведение цифр которого равно $${P}$`; test = (n) => prodD(n) === P; }
    else if (cond === "inc") { desc = "каждая следующая цифра которого больше предыдущей"; test = (n) => digits(n).every((x, i, a) => !i || x > a[i - 1]); }
    else if (cond === "dec") { desc = "каждая следующая цифра которого меньше предыдущей"; test = (n) => digits(n).every((x, i, a) => !i || x < a[i - 1]); }
    else { A = R.int(1, 8) * lo; B = A + lo * R.int(1, 3) - 1; if (B > hi) continue; desc = `большее $${A - 1}$, но меньшее $${B + 1}$, все цифры которого различны`; test = (n) => n >= A && n <= B && new Set(digits(n)).size === L; }
    const sol = []; for (let n = lo; n <= hi; n++) if (n % d === 0 && test(n)) sol.push(n);
    if (sol.length < 1 || sol.length > 6) continue;
    // второй способ: перебор кратных d
    const sol2 = []; for (let n = Math.ceil(lo / d) * d; n <= hi; n += d) if (test(n)) sol2.push(n); same(sol2.join(), sol.join(), "перебор кратных");
    const Lw = L === 3 ? "трёхзначное" : "четырёхзначное";
    const text = cond === "distinct+range" ? `Найдите ${Lw} натуральное число, ${desc}, которое делится на $${d}$.\nВ ответе запишите какое-нибудь одно такое число.` : `Найдите ${Lw} натуральное число, кратное $${d}$, ${desc}.\nВ ответе запишите какое-нибудь одно такое число.`;
    const ex = sol[0];
    return mk(301, "Число по признакам делимости", text, sol.join(" или "), [
      `Число ${RULE[d]}.`,
      `Подходит, например, $${ex}$: $${ex}=${d}\\cdot${ex / d}$; ${cond === "sum" ? `сумма цифр $${digits(ex).join("+")}=${s}$` : cond === "prod" ? `произведение цифр $${digits(ex).join("\\cdot")}=${P}$` : cond === "distinct+range" ? `$${A - 1}<${ex}<${B + 1}$, цифры различны` : cond === "inc" ? "цифры возрастают" : cond === "dec" ? "цифры убывают" : cond === "distinctOdd" ? "цифры различны и нечётны" : "цифры различны и чётны"}.`,
      sol.length > 1 ? `Перебор всех ${Lw === "трёхзначное" ? "трёхзначных" : "четырёхзначных"} чисел, кратных $${d}$, показывает, что подходят также: ${sol.slice(1).map((x) => `$${x}$`).join(", ")}.` : `Перебор всех ${Lw === "трёхзначное" ? "трёхзначных" : "четырёхзначных"} чисел, кратных $${d}$, показывает, что других таких чисел нет.`,
    ]);
  }
  return null;
}
// наименьшее / наибольшее число с условиями — один ответ, рассуждение «с конца»
export function b19extreme(R) {
  for (let t = 0; t < 100; t++) {
    const L = R.pick([3, 4]), d = R.pick([4, 5, 6, 9, 12, 15, 18, 25, 36, 45]), big = R.chance(0.5), noDig = R.int(0, 9), lo = 10 ** (L - 1), hi = 10 ** L - 1;
    const test = (n) => n % d === 0 && new Set(digits(n)).size === L && !digits(n).includes(noDig);
    let best = null; if (big) { for (let n = hi; n >= lo; n--) if (test(n)) { best = n; break; } } else { for (let n = lo; n <= hi; n++) if (test(n)) { best = n; break; } } if (!best) continue;
    const all = []; for (let n = lo; n <= hi; n++) if (test(n)) all.push(n); same(big ? Math.max(...all) : Math.min(...all), best, "экстремум");
    const Lw = L === 3 ? "трёхзначное" : "четырёхзначное";
    const text = `Найдите ${big ? "наибольшее" : "наименьшее"} ${Lw} число, кратное $${d}$, все цифры которого различны и среди них нет цифры $${noDig}$.`;
    const prev = []; if (big) { for (let n = hi; n > best && prev.length < 3; n--) if (n % d === 0) prev.push(n); } else { for (let n = lo; n < best && prev.length < 3; n++) if (n % d === 0) prev.push(n); }
    const why = (n) => (new Set(digits(n)).size < L ? "есть одинаковые цифры" : `есть цифра $${noDig}$`);
    const skipped = []; if (big) { for (let n = hi; n > best; n--) if (n % d === 0) skipped.push(n); } else { for (let n = lo; n < best; n++) if (n % d === 0) skipped.push(n); }
    if (skipped.length > 8) continue;
    return mk(302, "Наибольшее или наименьшее число", text, best, [
      `Число ${RULE[d] || `делится на ${d}`}. Будем перебирать ${Lw === "трёхзначное" ? "трёхзначные" : "четырёхзначные"} числа, кратные $${d}$, ${big ? "начиная с наибольшего" : "начиная с наименьшего"}.`,
      skipped.length ? `${skipped.map((n) => `$${n}$ — ${why(n)}`).join("; ")}.` : `Уже первое такое число подходит.`,
      `$${best}=${d}\\cdot${best / d}$ — цифры различны, цифры $${noDig}$ нет. Это ${big ? "наибольшее" : "наименьшее"} подходящее число.`,
    ]);
  }
  return null;
}
export const G19b = [b19digits, b19digits, b19extreme];

// =====================================================================================
// №20. Текстовые задачи (ответ проверяется подстановкой в условие / моделированием)
// прогрессия: каждый день на d больше
export function b20prog(R) {
  for (let t = 0; t < 40; t++) {
    const a = R.int(2, 30), d = R.int(1, 8), n = R.int(5, 20), Sn = (n * (2 * a + (n - 1) * d)) / 2, who = R.pick([["Турист", "прошёл", "км", "километров", "пройдёт"], ["Рабочий", "изготовил", "деталей", "деталей", "изготовит"], ["Студент", "решил", "задач", "задач", "решит"], ["Бегун", "пробежал", "км", "километров", "пробежит"]]);
    const q = R.pick(["n", "last", "a"]); let sim = 0, day = 0, cur = a; while (sim < Sn) { sim += cur; cur += d; day++; } same(day, n, "моделирование по дням");
    if (q === "n") { const text = `${who[0]} в первый день ${who[1]} ${a} ${who[2]}, а в каждый следующий день — на ${d} ${who[2]} больше, чем в предыдущий. За сколько дней он ${who[4]} всего ${Sn} ${who[3]}?`;
      return mk(401, "Арифметическая прогрессия: по дням", text, n, [`Количества по дням образуют арифметическую прогрессию с $a_1=${a}$ и $d=${d}$. Сумма первых $n$ членов: $S_n=\\dfrac{2a_1+(n-1)d}{2}\\cdot n$.`, `$\\dfrac{${2 * a}+${d}(n-1)}{2}\\cdot n=${Sn}$, то есть $${d}n^2+${2 * a - d}n-${2 * Sn}=0$. Положительный корень $n=${n}$ (проверка: $\\dfrac{${2 * a}+${d}\\cdot${n - 1}}{2}\\cdot${n}=${Sn}$).`]); }
    if (q === "last") { const text = `${who[0]} за ${n} дней ${who[1]} ${Sn} ${who[3]}, причём каждый следующий день — на ${d} ${who[2]} больше, чем в предыдущий. Сколько ${who[3]} он ${who[1]} в последний день?`;
      return mk(401, "Арифметическая прогрессия: по дням", text, a + (n - 1) * d, [`Количества по дням — арифметическая прогрессия с разностью $d=${d}$: $S_{${n}}=\\dfrac{2a_1+${n - 1}\\cdot${d}}{2}\\cdot${n}=${Sn}$, откуда $2a_1+${(n - 1) * d}=${(2 * Sn) / n}$, $a_1=${a}$.`, `В последний день: $a_{${n}}=a_1+${n - 1}\\cdot${d}=${a}+${(n - 1) * d}=${a + (n - 1) * d}$.`]); }
    const text = `${who[0]} за ${n} дней ${who[1]} ${Sn} ${who[3]}, причём каждый следующий день — на ${d} ${who[2]} больше, чем в предыдущий. Сколько ${who[3]} он ${who[1]} в первый день?`;
    return mk(401, "Арифметическая прогрессия: по дням", text, a, [`Количества по дням — арифметическая прогрессия с разностью $d=${d}$ и суммой первых ${n} членов $${Sn}$.`, `$S_{${n}}=\\dfrac{2a_1+${n - 1}\\cdot${d}}{2}\\cdot${n}$, $\\dfrac{2a_1+${(n - 1) * d}}{2}\\cdot${n}=${Sn}$, $2a_1+${(n - 1) * d}=${(2 * Sn) / n}$, $a_1=${a}$.`]);
  }
  return null;
}
// проценты: последовательные изменения цены
export function b20percent(R) {
  for (let t = 0; t < 40; t++) {
    const P0 = R.int(4, 60) * 100, p = R.pick([5, 10, 15, 20, 25, 30, 40, 50]), q = R.pick([5, 10, 15, 20, 25, 30, 40]), up = R.chance(0.5);
    const P1 = (P0 * (100 + (up ? p : -p))) / 100, P2 = (P1 * (100 + (up ? -q : q))) / 100; if (!fin(P1, 2) || !fin(P2, 2)) continue;
    const ask = R.pick(["price", "pct"]); const ch = ((P2 - P0) / P0) * 100; if (ask === "pct" && (!fin(ch, 2) || ch === 0)) continue;
    let sim = P0; sim = sim + (sim * (up ? p : -p)) / 100; sim = sim - (sim * (up ? q : -q)) / 100; same(fix(sim), fix(P2), "цена (вторым способом)");
    const txt = `Товар стоил ${pl(P0)} руб. Сначала цену ${up ? "повысили" : "снизили"} на ${p}%, а затем новую цену ${up ? "снизили" : "повысили"} на ${q}%. ${ask === "price" ? "Сколько рублей стал стоить товар?" : `На сколько процентов ${ch > 0 ? "выше" : "ниже"} первоначальной стала окончательная цена?`}`;
    const k1 = (100 + (up ? p : -p)) / 100, k2 = (100 + (up ? -q : q)) / 100;
    const steps = [`После первого изменения: $${T(P0)}\\cdot${T(k1)}=${T(P1)}$ руб.`, `После второго: $${T(P1)}\\cdot${T(k2)}=${T(P2)}$ руб.`];
    if (ask === "pct") steps.push(`$\\dfrac{${T(Math.abs(P2 - P0))}}{${T(P0)}}\\cdot100\\%=${T(Math.abs(ch))}\\%$ — цена стала ${ch > 0 ? "выше" : "ниже"}.`);
    return mk(402, "Проценты: два изменения цены", txt, ask === "price" ? num(P2) : num(Math.abs(fix(ch))), steps);
  }
  return null;
}
// туда и обратно с разными скоростями (квадратное уравнение)
export function b20return(R) {
  for (let t = 0; t < 60; t++) {
    const [who, vlo, vhi, dmax] = R.pick([["Велосипедист", 10, 24, 5], ["Лыжник", 8, 15, 3], ["Мотоциклист", 30, 70, 15]]);
    const v = R.int(vlo, vhi), d = R.int(1, dmax), S = R.int(4, 40) * 5, t1 = S / v, t2 = S / (v + d), dt = t1 - t2; if (!fin(dt, 3) || dt <= 0) continue; const mins = dt * 60; if (mins % 1 || mins < 6 || mins > 120 || t1 > 8) continue;
    // поиск перебором: скорость, при которой разница во времени равна dt
    let found = 0; for (let u = 1; u <= 200; u++) if (Math.abs(S / u - S / (u + d) - dt) < 1e-9) found = u; same(found, v, "перебор скоростей");
    const text = `${who} проехал ${S} км от города до посёлка. На обратном пути его скорость была на ${d} км/ч больше, поэтому на обратный путь он затратил на ${mins} мин меньше. Найдите скорость ${who === "Мотоциклист" ? "мотоциклиста" : who === "Лыжник" ? "лыжника" : "велосипедиста"} на пути от города до посёлка. Ответ дайте в км/ч.`;
    const h = mins / 60;
    return mk(403, "Туда и обратно: разные скорости", text, v, [`Пусть скорость на пути туда $v$ км/ч, обратно $v+${d}$ км/ч; $${mins}$ мин $=${T(fix(h))}$ ч.`, `$\\dfrac{${S}}{v}-\\dfrac{${S}}{v+${d}}=${T(fix(h))}$, $${S}\\cdot${d}=${T(fix(h))}\\,v(v+${d})$, $v^2+${d === 1 ? "" : d}v-${T(fix((S * d) / h))}=0$.`, `$D=${d * d}+4\\cdot${T(fix((S * d) / h))}=${T(fix(d * d + (4 * S * d) / h))}$, $v=\\dfrac{-${d}+${T(fix(Math.sqrt(d * d + (4 * S * d) / h)))}}{2}=${v}$ (отрицательный корень не подходит).`]);
  }
  return null;
}
// рабочие: первый делает в час на k деталей больше
export function b20workers(R) {
  for (let t = 0; t < 60; t++) {
    const x = R.int(4, 30), k = R.int(1, 6), N = R.int(5, 40) * (x * (x + k) / gcd(x, x + k)) / R.pick([1, 1, 2]); if (!Number.isInteger(N) || N > 600) continue;
    const t2 = N / x, t1 = N / (x + k), dt = t2 - t1; if (!Number.isInteger(dt) || !Number.isInteger(t1)) continue;
    let found = 0; for (let u = 1; u <= 300; u++) if (Math.abs(N / u - N / (u + k) - dt) < 1e-9) found = u; same(found, x, "перебор производительностей");
    const text = `Первый рабочий за час делает на ${k} ${word(k, "деталь", "детали", "деталей")} больше, чем второй, и выполняет заказ, состоящий из ${N} деталей, на ${dt} ${word(dt, "час", "часа", "часов")} быстрее, чем второй рабочий, выполняющий такой же заказ. Сколько деталей в час делает второй рабочий?`;
    return mk(404, "Производительность: заказ быстрее на несколько часов", text, x, [`Пусть второй рабочий делает $x$ деталей в час, первый — $x+${k}$. Время: $\\dfrac{${N}}{x}$ и $\\dfrac{${N}}{x+${k}}$ ч.`, `$\\dfrac{${N}}{x}-\\dfrac{${N}}{x+${k}}=${dt}$, $${N * k}=${dt}x(x+${k})$, $x^2+${k === 1 ? "" : k}x-${(N * k) / dt}=0$.`, `$D=${k * k}+${(4 * N * k) / dt}=${k * k + (4 * N * k) / dt}=${Math.round(Math.sqrt(k * k + (4 * N * k) / dt))}^2$, $x=\\dfrac{-${k}+${Math.round(Math.sqrt(k * k + (4 * N * k) / dt))}}{2}=${x}$.`]);
  }
  return null;
}
// поезд проезжает мимо столба / вдоль платформы / лесополосы
export function b20train(R) {
  for (let t = 0; t < 40; t++) {
    const v = R.pick([36, 54, 72, 90, 108, 126, 144]), L = R.int(2, 12) * 50, P = R.int(0, 12) * 50, ms = (v * 1000) / 3600, sec = (L + P) / ms; if (!Number.isInteger(sec)) continue;
    // моделирование: голова поезда движется, пока хвост не пройдёт конец объекта
    let pos = 0, s2 = 0; while (pos < L + P - 1e-9) { pos += ms; s2++; } same(s2, sec, "моделирование");
    const obj = P === 0 ? "мимо придорожного столба" : `мимо платформы длиной ${P} м`;
    const text = `Поезд, двигаясь равномерно со скоростью ${v} км/ч, проезжает ${obj} за ${sec} секунд. Найдите длину поезда в метрах.`;
    return mk(405, "Поезд и платформа", text, L, [`$${v}$ км/ч $=\\dfrac{${v}\\cdot1000}{3600}$ м/с $=${T(ms)}$ м/с. За ${sec} с поезд проходит $${T(ms)}\\cdot${sec}=${L + P}$ м.`, P === 0 ? `Чтобы проехать мимо столба, поезд должен пройти расстояние, равное своей длине: $${L}$ м.` : `Это расстояние равно сумме длин поезда и платформы: длина поезда $${L + P}-${P}=${L}$ м.`]);
  }
  return null;
}
// бассейн: одна труба наполняет, другая сливает
export function b20pipes(R) {
  for (let t = 0; t < 60; t++) {
    const a = R.int(2, 12), b = R.int(a + 1, 30), T0 = (a * b) / (b - a); if (!fin(T0, 2) || T0 > 60) continue;
    let filled = 0, h = 0; const stepH = 1 / 600; while (filled < 1 - 1e-9 && h < 100) { filled += stepH / a - stepH / b; h += stepH; } ok(Math.abs(h - T0) < 0.01, "моделирование");
    const text = `Первая труба наполняет бассейн за ${a} ${word(a, "час", "часа", "часов")}, а вторая труба опорожняет полный бассейн за ${b} ${word(b, "час", "часа", "часов")}. За сколько часов наполнится пустой бассейн, если обе трубы открыть одновременно?`;
    return mk(406, "Наполнение и слив", text, num(T0), [`За час первая труба наполняет $\\dfrac1{${a}}$ бассейна, вторая сливает $\\dfrac1{${b}}$.`, `Вместе за час: $\\dfrac1{${a}}-\\dfrac1{${b}}=\\dfrac{${b - a}}{${a * b}}${gcd(b - a, a * b) > 1 ? `=\\dfrac{${(b - a) / gcd(b - a, a * b)}}{${(a * b) / gcd(b - a, a * b)}}` : ""}$ бассейна. Время: $1:\\dfrac{${(b - a) / gcd(b - a, a * b)}}{${(a * b) / gcd(b - a, a * b)}}=${T(T0)}$ ч.`]);
  }
  return null;
}
// вклад: простые и сложные проценты
export function b20deposit(R) {
  for (let t = 0; t < 40; t++) {
    const S0 = R.int(1, 50) * 10000, p = R.pick([5, 8, 10, 12, 15, 20]), n = R.int(2, 3), Sn = Math.round((S0 * (100 + p) ** n) / 100 ** n * 100) / 100; if (!fin(Sn, 0)) continue;
    let sim = S0; for (let i = 0; i < n; i++) sim += (sim * p) / 100; same(fix(sim), fix(Sn), "начисление по годам");
    const ask = R.pick(["sum", "income"]);
    const text = `Вкладчик положил в банк ${pl(S0)} рублей под ${p}% годовых. Каждый год банк начисляет проценты на сумму, находящуюся на счёте, и добавляет их к вкладу. ${ask === "sum" ? `Какая сумма будет на счёте через ${n} ${word(n, "год", "года", "лет")}?` : `Сколько рублей составит доход вкладчика (начисленные проценты) за ${n} ${word(n, "год", "года", "лет")}?`} Ответ дайте в рублях.`;
    const yrs = []; let cur = S0; for (let i = 1; i <= n; i++) { const nx = Math.round(cur * (100 + p)) / 100; yrs.push(`через ${i} ${word(i, "год", "года", "лет")}: $${T(fix(cur))}\\cdot${T((100 + p) / 100)}=${T(fix(nx))}$`); cur = nx; }
    return mk(407, "Вклад со сложными процентами", text, ask === "sum" ? num(fix(Sn)) : num(fix(Sn - S0)), [`Каждый год сумма увеличивается в $${T((100 + p) / 100)}$ раза:`, yrs.join("; ") + ".", ...(ask === "income" ? [`Доход: $${T(fix(Sn))}-${T(S0)}=${T(fix(Sn - S0))}$ руб.`] : [])]);
  }
  return null;
}
// встречное движение с задержкой выезда
export function b20meet(R) {
  for (let t = 0; t < 60; t++) {
    const v1 = R.int(4, 18) * 5, v2 = R.int(4, 18) * 5, d = R.pick([0.5, 1, 1.5, 2]), tm = R.int(1, 5), S = v1 * (d + tm) + v2 * tm; if (S > 900) continue;
    const ask = R.pick(["t", "x"]);
    let x1 = 0, x2 = S, h = 0; const st = 1 / 120; while (x1 < x2 - 1e-9) { if (h >= d - 1e-12) x2 -= v2 * st; x1 += v1 * st; h += st; } ok(Math.abs(h - (d + tm)) < 0.02, "моделирование");
    const dT = d === 0.5 ? "полчаса" : d === 1 ? "час" : d === 1.5 ? "полтора часа" : "2 часа";
    const text = `Расстояние между городами $A$ и $B$ равно ${S} км. Из города $A$ в город $B$ выехал автомобиль со скоростью ${v1} км/ч, а через ${dT} навстречу ему из города $B$ выехал второй автомобиль со скоростью ${v2} км/ч. ${ask === "t" ? "Через сколько часов после выезда второго автомобиля они встретятся?" : "На каком расстоянии от города $A$ автомобили встретятся? Ответ дайте в километрах."}`;
    return mk(408, "Встречное движение с задержкой", text, ask === "t" ? tm : num(v1 * (d + tm)), [`За ${dT} первый автомобиль проехал $${v1}\\cdot${T(d)}=${T(v1 * d)}$ км, между автомобилями осталось $${S}-${T(v1 * d)}=${T(S - v1 * d)}$ км.`, `Скорость сближения $${v1}+${v2}=${v1 + v2}$ км/ч, время до встречи $\\dfrac{${T(S - v1 * d)}}{${v1 + v2}}=${tm}$ ч.`, ...(ask === "x" ? [`Первый автомобиль до встречи ехал $${T(d)}+${tm}=${T(d + tm)}$ ч и проехал $${v1}\\cdot${T(d + tm)}=${T(v1 * (d + tm))}$ км.`] : [])]);
  }
  return null;
}
export const G20b = [b20prog, b20percent, b20return, b20workers, b20train, b20pipes, b20deposit, b20meet];
