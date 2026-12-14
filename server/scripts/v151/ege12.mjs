// v151: ЕГЭ №12 (КИМ 2026/2027 — исследование функции с помощью производной: точки экстремума, наибольшее и наименьшее
// значение). Типология открытого банка, числа свои. Каждый генератор строит функцию, ответ получает по формуле решения,
// а mk() перепроверяет его численно (сетка + золотое сечение, производная не используется) и бросает ошибку при расхождении.
// К заданию прикладывается неперечислимое поле _chk { f, lo, hi, kind, open?, parts? } — по нему check12.mjs пересчитывает
// ответ ещё раз своим перебором.
import { fix, num, tx, fin, same, ok, gcd } from "../v141/lib.mjs";

const L = String.raw;
const T = (x) => tx(x);
const co = (c) => (c === 1 ? "" : c === -1 ? "-" : T(c)); // коэффициент перед буквой
// сумма слагаемых [[коэффициент, "буквенная часть"], …]: нулевые пропускаются, единичный коэффициент не пишется
function sum(terms) {
  let s = "";
  for (const [c0, v] of terms) { const c = fix(c0); if (!c) continue; const a = Math.abs(c); s += (c < 0 ? "-" : s ? "+" : "") + (v ? (a === 1 ? "" : T(a)) + v : T(a)); }
  return s || "0";
}
const xa = (a, v = "x") => (fix(a) === 0 ? v : `${v}${a > 0 ? "+" : "-"}${T(Math.abs(a))}`); // x+a
const fac = (r) => (fix(r) === 0 ? "x" : `(${xa(-r)})`); // множитель (x − r)
const br = (x) => (x < 0 ? `(${T(x)})` : T(x)); // число при подстановке
const pm = (c) => (fix(c) === 0 ? "" : (c > 0 ? "+" : "-") + T(Math.abs(c)));
const eq = (...xs) => xs.filter((x, i) => i === 0 || x !== xs[i - 1]).join("="); // цепочка равенств без повторов
const vals = (vs) => sum(vs.map((v) => [v, ""])); // «8-12+2»
function frac(p, q) { if (q < 0) { p = -p; q = -q; } const g = gcd(p, q) || 1; p /= g; q /= g; return q === 1 ? String(p) : `${p < 0 ? "-" : ""}\\dfrac{${Math.abs(p)}}{${q}}`; }
// p·π/q
function piS(p, q) { if (q < 0) { p = -p; q = -q; } if (p === 0) return "0"; const g = gcd(p, q); p /= g; q /= g; const a = Math.abs(p), n = (a === 1 ? "" : a) + "\\pi"; return (p < 0 ? "-" : "") + (q === 1 ? n : `\\dfrac{${n}}{${q}}`); }
const piAbs = (p, q) => piS(Math.abs(p), Math.abs(q));
const seg = (a, b) => `[${a};${b}]`;
const segB = (a, b) => `\\left[${a};${b}\\right]`;
const WORD = { max: "наибольшее", min: "наименьшее" }, PT = { max: "максимума", min: "минимума" };
const CHG = { max: "с «+» на «−»", min: "с «−» на «+»" };
const other = (k) => (k === "max" ? "min" : "max");

// ---------- независимая численная перепроверка ----------
const GR = (Math.sqrt(5) - 1) / 2;
function golden(g, a, b) { for (let k = 0; k < 160; k++) { const c = b - GR * (b - a), d = a + GR * (b - a); if (g(c) > g(d)) b = d; else a = c; } return (a + b) / 2; }
export function verify(c, ans, what) {
  const parts = c.parts || [[c.lo, c.hi]], isArg = c.kind.startsWith("arg"), sg = c.kind.endsWith("max") ? 1 : -1, g = (x) => sg * c.f(x), N = 24000;
  if (!isArg) {
    ok(parts.length === 1, what + ": один промежуток"); const [lo, hi] = parts[0]; let bv = -Infinity, bi = -1;
    const X = (i) => (i === N ? hi : lo + ((hi - lo) * i) / N);
    for (let i = c.open ? 1 : 0; i <= (c.open ? N - 1 : N); i++) { const v = g(X(i)); ok(Number.isFinite(v), `${what}: функция не определена в ${X(i)}`); if (v > bv) { bv = v; bi = i; } }
    if (c.open) ok(bi > 2 && bi < N - 2, what + ": экстремум на краю окна");
    const xr = golden(g, X(Math.max(c.open ? 1 : 0, bi - 1)), X(Math.min(c.open ? N - 1 : N, bi + 1))); bv = Math.max(bv, g(xr));
    same(fix(sg * bv), ans, what); return;
  }
  const found = [];
  for (const [lo, hi] of parts) {
    const X = (i) => lo + ((hi - lo) * i) / N, v = new Float64Array(N + 1);
    for (let i = 1; i < N; i++) { v[i] = g(X(i)); ok(Number.isFinite(v[i]), `${what}: функция не определена в ${X(i)}`); }
    for (let i = 2; i < N - 1; i++) if (v[i] > v[i - 1] && v[i] >= v[i + 1]) found.push(golden(g, X(i - 1), X(i + 1)));
  }
  ok(found.length === 1, `${what}: точек экстремума нужного вида ${found.length}`);
  ok(Math.abs(found[0] - ans) < 1e-4, `${what}: точка ${found[0]} ≠ ${ans}`);
}
function mk(ty, tyName, text, ans0, steps, chk) {
  const ans = fix(ans0); ok(fin(ans, 4) && Math.abs(ans) < 1e5, `${tyName}: ответ ${ans0} не конечная десятичная дробь`);
  verify(chk, ans, tyName);
  const answer = num(ans), t = { ty, tyName, text, answer, solution: [...steps, "Ответ: " + answer].join("\n") };
  Object.defineProperty(t, "_chk", { value: chk, enumerable: false });
  return t;
}
// выбор вопроса на отрезке по значениям в концах и критических точках
function segPick(R, f, l, r, crits, pCrit = 0.75) {
  const inside = crits.filter((x) => x > l && x < r); if (!inside.length || crits.some((x) => x === l || x === r)) return null;
  const c = [l, ...inside, r].map((x) => ({ x, v: fix(f(x)), crit: x !== l && x !== r })); if (c.some((p) => !fin(p.v, 2) || Math.abs(p.v) > 500)) return null;
  const opt = [];
  for (const ask of ["max", "min"]) { const e = ask === "max" ? Math.max(...c.map((p) => p.v)) : Math.min(...c.map((p) => p.v)); const at = c.filter((p) => p.v === e); if (at.length === 1 && Math.abs(e) <= 200) opt.push({ ask, ans: e, at: at[0] }); }
  if (!opt.length) return null;
  const oc = opt.filter((o) => o.at.crit), pool = oc.length && R.chance(pCrit) ? oc : opt, o = R.pick(pool);
  return { ...o, c, inside };
}
const insideLine = (l, r, S, inside, all) => (inside.length === all.length && all.length > 1 ? `Обе точки принадлежат отрезку $${S}$.` : `Отрезку $${S}$ принадлежит только точка $x=${T(inside[0])}$.`);

// ================= многочлены =================
function cubicData(R) {
  const p = R.int(-7, 6), q = p + R.int(1, 8), m = (p + q) % 2 ? 2 : 1, s = R.chance(0.3) ? -1 : 1;
  const a3 = s * m, a2 = (-s * m * 3 * (p + q)) / 2, a1 = s * m * 3 * p * q, d = R.int(-20, 20);
  if (Math.abs(a2) > 48 || Math.abs(a1) > 150) return null;
  const terms = [[a3, "x^3"], [a2, "x^2"], [a1, "x"], [d, ""]];
  return { p, q, s, a3, a2, a1, d, terms, str: sum(s > 0 ? terms : terms.slice().reverse()), f: (x) => ((a3 * x + a2) * x + a1) * x + d,
    der: sum([[3 * a3, "x^2"], [2 * a2, "x"], [a1, ""]]), fact: co(3 * a3) + (q === 0 ? fac(q) + fac(p) : fac(p) + fac(q)) };
}
// 1
function cubicPoint(R) {
  const D = cubicData(R); if (!D) return null; const { p, q, s } = D, kind = R.pick(["max", "min"]), ans = (kind === "max") === (s > 0) ? p : q;
  return mk(1, "Точка экстремума: кубический многочлен", `Найдите точку ${PT[kind]} функции $y=${D.str}$.`, ans, [
    `$y'=${eq(D.der, D.fact)}$.`,
    `$y'=0$ при $x=${p}$ и $x=${q}$.`,
    `При $x<${p}$ и при $x>${q}$ производная ${s > 0 ? "положительна" : "отрицательна"}, при $${p}<x<${q}$ — ${s > 0 ? "отрицательна" : "положительна"}.`,
    `В точке $x=${ans}$ производная меняет знак ${CHG[kind]} — это точка ${PT[kind]}.`,
  ], { f: D.f, lo: p - 30, hi: q + 30, kind: "arg" + kind, open: true });
}
// 2
function cubicSeg(R) {
  const D = cubicData(R); if (!D) return null; const { p, q } = D, l = R.int(p - 3, q + 1), r = l + R.int(2, 6);
  const o = segPick(R, D.f, l, r, [p, q]); if (!o) return null; const S = seg(l, r);
  const show = (x) => { const tv = D.terms.map(([c, v]) => c * (v === "x^3" ? x ** 3 : v === "x^2" ? x * x : v === "x" ? x : 1)); return `$y(${x})=${eq(vals(D.s > 0 ? tv : tv.slice().reverse()), T(D.f(x)))}$`; };
  return mk(2, "Наибольшее и наименьшее значение на отрезке: кубический многочлен", `Найдите ${WORD[o.ask]} значение функции $y=${D.str}$ на отрезке $${S}$.`, o.ans, [
    `$y'=${eq(D.der, D.fact)}$.`,
    `$y'=0$ при $x=${p}$ и $x=${q}$. ${insideLine(l, r, S, o.inside, [p, q])}`,
    `Значения в ${o.inside.length > 1 ? "этих точках" : "этой точке"} и на концах отрезка: ${o.c.map((c) => show(c.x)).join(", ")}.`,
    `${o.ask === "max" ? "Наибольшее" : "Наименьшее"} из них равно $${T(o.ans)}$.`,
  ], { f: D.f, lo: l, hi: r, kind: o.ask });
}
function sqData(R) {
  const a = R.int(-9, 9), d = R.pick([-3, -2, -1, 1, 2, 3]), b = a - 3 * d, c = R.int(-15, 15); if (!a || !b || Math.abs(b) > 12) return null;
  const r = [-a, -a + 2 * d].sort((x, y) => x - y), m = a + 2 * b;
  return { a, b, c, d, r, f: (x) => (x + a) ** 2 * (x + b) + c, str: L`(${xa(a)})^2(${xa(b)})${pm(c)}`,
    der: L`2(${xa(a)})(${xa(b)})+(${xa(a)})^2=` + (m === 0 ? `3x(${xa(a)})` : `(${xa(a)})(${sum([[3, "x"], [m, ""]])})=3(${xa(a)})${fac(-m / 3)}`) };
}
// 3
function sqPoint(R) {
  const D = sqData(R); if (!D) return null; const [p, q] = D.r, kind = R.pick(["max", "min"]), ans = kind === "max" ? p : q;
  return mk(3, "Точка экстремума: (x+a)²(x+b)+c", `Найдите точку ${PT[kind]} функции $y=${D.str}$.`, ans, [
    `$y'=${D.der}$.`,
    `$y'=0$ при $x=${p}$ и $x=${q}$.`,
    `При $x<${p}$ и при $x>${q}$ производная положительна, при $${p}<x<${q}$ — отрицательна.`,
    `В точке $x=${ans}$ производная меняет знак ${CHG[kind]} — это точка ${PT[kind]}.`,
  ], { f: D.f, lo: p - 30, hi: q + 30, kind: "arg" + kind, open: true });
}
// 4
function sqSeg(R) {
  const D = sqData(R); if (!D) return null; const [p, q] = D.r, { a, b, c } = D, l = R.int(p - 3, q + 1), r = l + R.int(2, 6);
  const o = segPick(R, D.f, l, r, [p, q]); if (!o) return null; const S = seg(l, r);
  const show = (x) => `$y(${x})=${eq(L`${br(x + a)}^2\cdot${br(x + b)}${pm(c)}`, T(D.f(x)))}$`;
  return mk(4, "Наибольшее и наименьшее значение на отрезке: (x+a)²(x+b)+c", `Найдите ${WORD[o.ask]} значение функции $y=${D.str}$ на отрезке $${S}$.`, o.ans, [
    `$y'=${D.der}$.`,
    `$y'=0$ при $x=${p}$ и $x=${q}$. ${insideLine(l, r, S, o.inside, [p, q])}`,
    `Значения в ${o.inside.length > 1 ? "этих точках" : "этой точке"} и на концах отрезка: ${o.c.map((c) => show(c.x)).join(", ")}.`,
    `${o.ask === "max" ? "Наибольшее" : "Наименьшее"} из них равно $${T(o.ans)}$.`,
  ], { f: D.f, lo: l, hi: r, kind: o.ask });
}

// ================= дроби =================
// 5
function fracPoint(R) {
  const a = R.int(1, 15), k = a * a, form = R.pick(["A", "A", "B", "N"]), s = form === "N" ? -1 : 1, c = form === "A" ? R.int(-15, 15) : 0, kind = R.pick(["max", "min"]);
  const str = form === "A" ? sum([[1, "x"], [1, L`\dfrac{${k}}{x}`], [c, ""]]) : form === "B" ? L`\dfrac{x^2+${k}}{x}` : L`-\dfrac{x^2+${k}}{x}`;
  const ans = (kind === "max") === (s > 0) ? -a : a, W = 20 * a + 40;
  return mk(5, "Точка экстремума: x + k/x", `Найдите точку ${PT[kind]} функции $y=${str}$.`, ans, [
    `Область определения: $x\\ne0$.${form === "A" ? "" : L` Запишем функцию в виде $y=${s > 0 ? "" : "-"}x${s > 0 ? "+" : "-"}\dfrac{${k}}{x}$.`}`,
    s > 0 ? L`$y'=1-\dfrac{${k}}{x^2}=\dfrac{x^2-${k}}{x^2}$.` : L`$y'=-1+\dfrac{${k}}{x^2}=\dfrac{${k}-x^2}{x^2}$.`,
    `$y'=0$ при $x=-${a}$ и $x=${a}$.`,
    `При $x<-${a}$ и при $x>${a}$ производная ${s > 0 ? "положительна" : "отрицательна"}, при $-${a}<x<0$ и при $0<x<${a}$ — ${s > 0 ? "отрицательна" : "положительна"}.`,
    `В точке $x=${ans}$ производная меняет знак ${CHG[kind]} — это точка ${PT[kind]}.`,
  ], { f: (x) => s * (x + k / x) + c, lo: -W, hi: W, parts: [[-W, 0], [0, W]], kind: "arg" + kind, open: true });
}
// 6
function fracSeg(R) {
  const a = R.int(2, 12), k = a * a, form = R.pick(["A", "A", "B"]), c = form === "A" ? R.int(-15, 15) : 0, side = R.chance(0.3) ? -1 : 1;
  const ls = [], rs = []; for (let x = 1; x < a; x++) if (fin(k / x, 1)) ls.push(x); for (let x = a + 1; x <= 4 * a && x <= 40; x++) if (fin(k / x, 1)) rs.push(x);
  const l0 = R.pick(ls), r0 = R.pick(rs), l = side > 0 ? l0 : -r0, r = side > 0 ? r0 : -l0, f = (x) => x + k / x + c;
  const o = segPick(R, f, l, r, [side * a], 0.8); if (!o) return null; const S = seg(l, r);
  const str = form === "A" ? sum([[1, "x"], [1, L`\dfrac{${k}}{x}`], [c, ""]]) : L`\dfrac{x^2+${k}}{x}`;
  const show = (x) => `$y(${x})=${eq(vals([x, k / x, c]), T(f(x)))}$`;
  return mk(6, "Наибольшее и наименьшее значение на отрезке: x + k/x", `Найдите ${WORD[o.ask]} значение функции $y=${str}$ на отрезке $${S}$.`, o.ans, [
    `Область определения: $x\\ne0$; отрезок $${S}$ входит в неё.${form === "A" ? "" : L` Запишем функцию в виде $y=x+\dfrac{${k}}{x}$.`}`,
    L`$y'=1-\dfrac{${k}}{x^2}=\dfrac{x^2-${k}}{x^2}$; $y'=0$ при $x=-${a}$ и $x=${a}$.`,
    `Отрезку $${S}$ принадлежит только точка $x=${side * a}$.`,
    `Значения в этой точке и на концах отрезка: ${o.c.map((p) => show(p.x)).join(", ")}.`,
    `${o.ask === "max" ? "Наибольшее" : "Наименьшее"} из них равно $${T(o.ans)}$.`,
  ], { f, lo: l, hi: r, kind: o.ask });
}
// 7
function ratPoint(R) {
  const a = R.int(1, 20), k = a * a, m = R.pick([1, 1, 1, 1, 2, 3, 4, 5]), s = R.chance(0.6) ? -1 : 1, M = s * m, kind = R.pick(["max", "min"]);
  const str = L`${s < 0 ? "-" : ""}\dfrac{${co(m)}x}{x^2+${k}}`, ans = (kind === "max") === (s > 0) ? a : -a, W = 20 * a + 50;
  const numr = s > 0 ? (m === 1 ? `${k}-x^2` : `${m}(${k}-x^2)`) : m === 1 ? `x^2-${k}` : `${m}(x^2-${k})`;
  return mk(7, "Точка экстремума: дробь x/(x²+a²)", `Найдите точку ${PT[kind]} функции $y=${str}$.`, ans, [
    `Знаменатель $x^2+${k}$ положителен, функция определена при всех $x$.`,
    L`$y'=${M === 1 ? "" : M === -1 ? "-" : T(M) + "\\cdot"}\dfrac{(x^2+${k})-x\cdot2x}{(x^2+${k})^2}=\dfrac{${numr}}{(x^2+${k})^2}$.`,
    `$y'=0$ при $x=-${a}$ и $x=${a}$; знак производной совпадает со знаком числителя.`,
    `При $x<-${a}$ и при $x>${a}$ производная ${s > 0 ? "отрицательна" : "положительна"}, при $-${a}<x<${a}$ — ${s > 0 ? "положительна" : "отрицательна"}.`,
    `В точке $x=${ans}$ производная меняет знак ${CHG[kind]} — это точка ${PT[kind]}.`,
  ], { f: (x) => (M * x) / (x * x + k), lo: -W, hi: W, kind: "arg" + kind, open: true });
}

// ================= корни =================
// y = σ(A·x√x − B·x) + c
function rootData(R, needVal) {
  const fam = R.pick([1, 2, 3]), m = fam === 1 ? R.int(1, 5) : fam === 2 ? R.int(1, 7) : needVal ? R.pick([3, 6]) : R.int(1, 10);
  const A = fam === 1 ? 1 : fam === 2 ? 2 : 2 / 3, B = fam === 3 ? m : 3 * m, t = fam === 1 ? 2 * m : m, x0 = t * t, sg = R.chance(0.4) ? -1 : 1, c = R.int(-20, 20), pw = R.chance(0.3);
  const body = pw ? L`x^{\frac{3}{2}}` : L`x\sqrt{x}`, lead = (fam === 1 ? "" : fam === 2 ? "2" : L`\dfrac{2}{3}`) + body;
  const tr = [[sg, lead], [-sg * B, "x"], [c, ""]], str = sum(sg > 0 || R.chance(0.5) ? tr : tr.slice().reverse());
  const dl = (fam === 1 ? L`\dfrac{3}{2}` : fam === 2 ? "3" : "") + L`\sqrt{x}`, der = sg > 0 ? `${dl}-${B}` : `${B}-${dl}`;
  const f = (x) => sg * (A * x * Math.sqrt(x) - B * x) + c;
  return { fam, A, B, t, x0, sg, c, str, der, f, kind: sg > 0 ? "min" : "max", pw, tv: [sg * A * t ** 3, -sg * B * x0, c] };
}
const rootSteps = (D, dom) => [
  `Область определения: $x\\ge0$${dom}.${D.pw ? "" : L` Так как $x\sqrt{x}=x^{\frac{3}{2}}$, то $\left(x\sqrt{x}\right)'=\dfrac{3}{2}\sqrt{x}$.`}`,
  L`$y'=${D.der}$; $y'=0$ при $\sqrt{x}=${D.t}$, то есть при $x=${D.x0}$.`,
];
// 8
function rootPoint(R) {
  const D = rootData(R, false), { x0, kind } = D;
  return mk(8, "Точка экстремума: x√x − kx", `Найдите точку ${PT[kind]} функции $y=${D.str}$.`, x0, [
    ...rootSteps(D, ""),
    `При $0<x<${x0}$ производная ${kind === "min" ? "отрицательна" : "положительна"}, при $x>${x0}$ — ${kind === "min" ? "положительна" : "отрицательна"}.`,
    `В точке $x=${x0}$ производная меняет знак ${CHG[kind]} — это точка ${PT[kind]}.`,
  ], { f: D.f, lo: 0, hi: 4 * x0 + 20, kind: "arg" + kind, open: true });
}
// 9
function rootSeg(R) {
  const D = rootData(R, true), { x0, t, kind } = D, i = R.int(Math.max(0, t - 3), t - 1), j = t + R.int(1, 3), l = i * i, r = j * j, S = seg(l, r);
  const ans = fix(D.f(x0)); if (!fin(ans, 2)) return null;
  return mk(9, "Наибольшее и наименьшее значение на отрезке: x√x − kx", `Найдите ${WORD[kind]} значение функции $y=${D.str}$ на отрезке $${S}$.`, ans, [
    ...rootSteps(D, `, отрезок $${S}$ входит в неё`),
    `Точка $x=${x0}$ принадлежит отрезку. На отрезке при $x<${x0}$ производная ${kind === "min" ? "отрицательна" : "положительна"}, при $x>${x0}$ — ${kind === "min" ? "положительна" : "отрицательна"}, поэтому в этой точке функция принимает ${WORD[kind]} значение на отрезке.`,
    `$y(${x0})=${eq(vals(D.tv), T(ans))}$.`,
  ], { f: D.f, lo: l, hi: r, kind });
}
// y = √(x²+bx+c) или √(c+bx−x²)
function sqrtData(R, needVal) {
  const up = R.chance(0.5), b = needVal || R.chance(0.8) ? 2 * R.pick([-9, -8, -7, -6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7, 8, 9]) : R.pick([-9, -7, -5, -3, -1, 1, 3, 5, 7, 9]);
  const x0 = up ? -b / 2 : b / 2, n = R.int(1, 9), tv = needVal ? n * n : R.int(1, 40) + (b % 2 ? 0.25 : 0), c = fix(up ? tv + (b * b) / 4 : tv - (b * b) / 4);
  if (!Number.isInteger(c) || Math.abs(c) > 120) return null;
  const rad = up ? sum([[1, "x^2"], [b, "x"], [c, ""]]) : sum([[c, ""], [b, "x"], [-1, "x^2"]]), q = (x) => (up ? x * x + b * x + c : c + b * x - x * x);
  const dn = up ? sum([[2, "x"], [b, ""]]) : sum([[b, ""], [-2, "x"]]), h = Math.sqrt(tv), kind = up ? "min" : "max";
  const dom = up ? `Дискриминант трёхчлена $${rad}$ отрицателен ($D=${b * b}-${4 * c}=${b * b - 4 * c}$), поэтому подкоренное выражение положительно при всех $x$.`
    : `Функция определена там, где $${rad}\\ge0$, — на отрезке между корнями этого трёхчлена ($D=${b * b}${pm(4 * c)}=${b * b + 4 * c}>0$).`;
  const steps = [dom, L`$y'=\dfrac{${dn}}{2\sqrt{${rad}}}$; знаменатель положителен, $y'=0$ при $x=${T(x0)}$${up ? "" : ` (в этой точке подкоренное выражение равно $${T(tv)}>0$, она лежит внутри области определения)`}.`,
    `${up ? "При" : "В области определения при"} $x<${T(x0)}$ производная ${up ? "отрицательна" : "положительна"}, при $x>${T(x0)}$ — ${up ? "положительна" : "отрицательна"}: $x=${T(x0)}$ — точка ${PT[kind]}${up ? "" : ", и других точек экстремума нет"}.`];
  const chk = up ? { f: (x) => Math.sqrt(q(x)), lo: x0 - 50, hi: x0 + 50, open: true } : { f: (x) => Math.sqrt(Math.max(0, q(x))), lo: x0 - h, hi: x0 + h, open: true };
  return { up, b, c, x0, tv, n, rad, kind, steps, chk };
}
// 10
function sqrtPoint(R) {
  const D = sqrtData(R, false); if (!D) return null;
  return mk(10, "Точка экстремума: корень из квадратного трёхчлена", `Найдите точку ${PT[D.kind]} функции $y=\\sqrt{${D.rad}}$.`, D.x0, D.steps, { ...D.chk, kind: "arg" + D.kind });
}
// 11
function sqrtVal(R) {
  const D = sqrtData(R, true); if (!D) return null;
  return mk(11, "Наибольшее и наименьшее значение: корень из квадратного трёхчлена", `Найдите ${WORD[D.kind]} значение функции $y=\\sqrt{${D.rad}}$.`, D.n, [
    ...D.steps, `В этой точке функция принимает ${WORD[D.kind]} значение: $y(${T(D.x0)})=\\sqrt{${D.tv}}=${D.n}$.`,
  ], { ...D.chk, kind: D.kind });
}

// ================= показательные =================
const ex = (w, b) => (w > 0 ? xa(b) : fix(b) === 0 ? "-x" : `${T(b)}-x`); // показатель x+b или b−x
// (Ux+V)·e^{w·x+b}
function expLin(U, V, w, b) {
  const E = `e^{${ex(w, b)}}`, lin = U > 0 ? sum([[U, "x"], [V, ""]]) : sum([[V, ""], [U, "x"]]), k0 = w * V + U, x0 = fix(-k0 / (w * U));
  const B = w * U > 0 ? sum([[w * U, "x"], [k0, ""]]) : sum([[k0, ""], [w * U, "x"]]), kind = w * U > 0 ? "min" : "max";
  return { E, lin, x0, B, kind, k0, str: `(${lin})${E}`, f: (x) => (U * x + V) * Math.exp(w * x + b),
    der: `$y'=${sum([[U, E]])}${w > 0 ? "+" : "-"}(${lin})${E}=(${B})${E}$.`,
    zero: `Так как $${E}>0$, знак производной совпадает со знаком выражения $${B}$; $y'=0$ при $x=${T(x0)}$.` };
}
// 12
function expLinPoint(R) {
  const u = R.pick([1, 1, -1]), w = R.pick([1, -1]), V = u > 0 ? R.int(-20, 20) : R.int(1, 20), b = R.int(-20, 20); if (!V) return null;
  const D = expLin(u, V, w, b), { x0, kind } = D; if (!D.k0) return null;
  return mk(12, "Точка экстремума: (x+a)·e^x", `Найдите точку ${PT[kind]} функции $y=${D.str}$.`, x0, [
    D.der, D.zero,
    `При $x<${T(x0)}$ производная ${kind === "min" ? "отрицательна" : "положительна"}, при $x>${T(x0)}$ — ${kind === "min" ? "положительна" : "отрицательна"}.`,
    `В точке $x=${T(x0)}$ производная меняет знак ${CHG[kind]} — это точка ${PT[kind]}.`,
  ], { f: D.f, lo: x0 - 30, hi: x0 + 30, kind: "arg" + kind, open: true });
}
// 13
function expSqPoint(R) {
  const a = R.int(-15, 15), w = R.pick([1, -1]), b = R.int(-15, 15), kind = R.pick(["max", "min"]); if (!a || a === 2 * w || a === -2 * w) return null;
  const E = `e^{${ex(w, b)}}`, r2 = w > 0 ? -a - 2 : 2 - a, lo = Math.min(-a, r2), hi = Math.max(-a, r2), ans = kind === "min" ? -a : r2;
  const B2 = w > 0 ? xa(a + 2) : sum([[2 - a, ""], [-1, "x"]]);
  return mk(13, "Точка экстремума: (x+a)²·e^x", `Найдите точку ${PT[kind]} функции $y=(${xa(a)})^2${E}$.`, ans, [
    `$y'=2(${xa(a)})${E}${w > 0 ? "+" : "-"}(${xa(a)})^2${E}=(${xa(a)})(${B2})${E}$.`,
    `Так как $${E}>0$, $y'=0$ при $x=${lo}$ и $x=${hi}$.`,
    `При $x<${lo}$ и при $x>${hi}$ производная ${w > 0 ? "положительна" : "отрицательна"}, при $${lo}<x<${hi}$ — ${w > 0 ? "отрицательна" : "положительна"}.`,
    `В точке $x=${ans}$ производная меняет знак ${CHG[kind]} — это точка ${PT[kind]}.`,
  ], { f: (x) => (x + a) ** 2 * Math.exp(w * x + b), lo: lo - 30, hi: hi + 30, kind: "arg" + kind, open: true });
}
// (Ax²+Bx+C)·e^{w(x)+b}: y' = ±A(x−p)(x−q)·e^{…}
function expQuad(A, p, q, w, b) {
  const B = w > 0 ? -A * (p + q + 2) : A * (2 - p - q), C = w > 0 ? A * (p * q + p + q + 2) : B + A * p * q, E = `e^{${ex(w, b)}}`;
  const sqr = B * B === 4 * A * C, rt = -B / (2 * A), Q = sqr ? `${co(A)}(${xa(-rt)})^2` : `(${sum([[A, "x^2"], [B, "x"], [C, ""]])})`;
  const Dq = w > 0 ? [[A, "x^2"], [2 * A + B, "x"], [B + C, ""]] : [[-A, "x^2"], [2 * A - B, "x"], [B - C, ""]];
  const dq = sqr ? `${co(2 * A)}(${xa(-rt)})` : `(${sum([[2 * A, "x"], [B, ""]])})`;
  return { B, C, E, Q, sqr, rt, str: Q + E, qv: (x) => A * x * x + B * x + C, f: (x) => (A * x * x + B * x + C) * Math.exp(w * x + b),
    der: `$y'=${dq}${E}${w > 0 ? "+" : "-"}${Q}${E}=(${sum(Dq)})${E}=${co(w * A)}${q === 0 ? fac(q) + fac(p) : fac(p) + fac(q)}${E}$.`,
    maxPt: w > 0 ? p : q, minPt: w > 0 ? q : p };
}
// 14
function expQuadPoint(R) {
  const A = R.pick([1, 1, 1, 2, 3]), p = R.int(-10, 9), q = p + R.pick([1, 3, 4, 5, 6, 7, 8, 9, 10]), w = R.pick([1, -1]), b = R.int(-12, 12), kind = R.pick(["max", "min"]);
  const D = expQuad(A, p, q, w, b); if (Math.abs(D.B) > 60 || Math.abs(D.C) > 90 || (p === 0 && q === 0)) return null; const ans = kind === "max" ? D.maxPt : D.minPt;
  return mk(14, "Точка экстремума: (ax²+bx+c)·e^x", `Найдите точку ${PT[kind]} функции $y=${D.str}$.`, ans, [
    D.der,
    `Так как $${D.E}>0$, $y'=0$ при $x=${p}$ и $x=${q}$.`,
    `При $x<${p}$ и при $x>${q}$ производная ${w > 0 ? "положительна" : "отрицательна"}, при $${p}<x<${q}$ — ${w > 0 ? "отрицательна" : "положительна"}.`,
    `В точке $x=${ans}$ производная меняет знак ${CHG[kind]} — это точка ${PT[kind]}.`,
  ], { f: D.f, lo: p - 30, hi: q + 30, kind: "arg" + kind, open: true });
}
// 15
function expLinSeg(R) {
  const k = R.pick([1, 1, 1, 1, 2, 3, 4, 5]), u = R.pick([1, 1, -1]), U = u * k, w = R.pick([1, -1]), x0 = R.int(-15, 30); if (!x0) return null;
  const V = -U * (x0 + w); if (!V || (U < 0 && V < 0) || Math.abs(V) > 60) return null;
  const D = expLin(U, V, w, -w * x0), { kind } = D, l = x0 - R.int(1, 4), r = x0 + R.pick([1, 1, 2, 2, 3, 4, 6, 10]), S = seg(l, r), ans = U * x0 + V;
  ok(D.x0 === x0, "expLinSeg: критическая точка");
  return mk(15, "Наибольшее и наименьшее значение на отрезке: (x+a)·e^x", `Найдите ${WORD[kind]} значение функции $y=${D.str}$ на отрезке $${S}$.`, ans, [
    D.der, D.zero,
    `На отрезке $${S}$ при $x<${x0}$ производная ${kind === "min" ? "отрицательна" : "положительна"}, при $x>${x0}$ — ${kind === "min" ? "положительна" : "отрицательна"}, поэтому ${WORD[kind]} значение достигается в точке $x=${x0}$.`,
    `$y(${x0})=${eq(`(${vals([U * x0, V])})\\cdot e^{0}`, T(ans))}$.`,
  ], { f: D.f, lo: l, hi: r, kind });
}
// 16
function expQuadSeg(R) {
  const A = R.pick([1, 1, 1, 2, 3]), p = R.int(-10, 9), q = p + R.int(2, 9), w = R.pick([1, -1]), atP = R.chance(0.5), t = atP ? p : q;
  const D = expQuad(A, p, q, w, -w * t); if (Math.abs(D.B) > 60 || Math.abs(D.C) > 90) return null;
  const kind = t === D.maxPt ? "max" : "min", gap = q - p - 1, l = atP ? p - R.int(1, 4) : q - R.int(1, gap), r = atP ? p + R.int(1, gap) : q + R.int(1, 4), S = seg(l, r), ans = D.qv(t);
  const pos = w > 0 ? "положительна" : "отрицательна", neg = w > 0 ? "отрицательна" : "положительна";
  return mk(16, "Наибольшее и наименьшее значение на отрезке: (ax²+bx+c)·e^x", `Найдите ${WORD[kind]} значение функции $y=${D.str}$ на отрезке $${S}$.`, ans, [
    D.der,
    `Так как $${D.E}>0$, $y'=0$ при $x=${p}$ и $x=${q}$; отрезку $${S}$ принадлежит только $x=${t}$.`,
    `На отрезке при $x<${t}$ производная ${atP ? pos : neg}, при $x>${t}$ — ${atP ? neg : pos}, поэтому ${WORD[kind]} значение достигается в точке $x=${t}$.`,
    `$y(${t})=${eq(D.sqr ? `${co(A) && co(A) + "\\cdot"}${br(t - D.rt)}^2\\cdot e^{0}` : `(${vals([A * t * t, D.B * t, D.C])})\\cdot e^{0}`, T(ans))}$.`,
  ], { f: D.f, lo: l, hi: r, kind });
}
// показатель / аргумент логарифма: t = x²+bx+c (минимум m) или t = c+bx−x² (максимум m)
function quadT(up, h, m) {
  const b = up ? -2 * h : 2 * h, c = up ? m + h * h : m - h * h;
  return { b, c, str: up ? sum([[1, "x^2"], [b, "x"], [c, ""]]) : sum([[c, ""], [b, "x"], [-1, "x^2"]]), q: (x) => (up ? x * x + b * x + c : c + b * x - x * x),
    der: up ? sum([[2, "x"], [b, ""]]) : sum([[b, ""], [-2, "x"]]) };
}
// 17
function powVal(R) {
  const k = R.pick([2, 2, 3, 3, 4, 5, 6, 7, 10]), m = R.pick(k === 2 ? [-2, -1, 1, 2, 3, 4, 5, 6] : k === 3 ? [1, 2, 3, 4] : k <= 5 ? [-1, 1, 2, 3] : [1, 2]), up = R.chance(0.5), h = R.int(-9, 9); if (!h) return null;
  const Q = quadT(up, h, m); if (Math.abs(Q.c) > 99) return null; const kind = up ? "min" : "max", ans = fix(k ** m);
  return mk(17, "Наибольшее и наименьшее значение: показательная функция с квадратным показателем", `Найдите ${WORD[kind]} значение функции $y=${k}^{${Q.str}}$.`, ans, [
    `Рассмотрим показатель степени $t=${Q.str}$: $t'=${Q.der}$, $t'=0$ при $x=${h}$.`,
    `При $x<${h}$ $t'${up ? "<" : ">"}0$, при $x>${h}$ $t'${up ? ">" : "<"}0$, значит, $x=${h}$ — точка ${PT[kind]} показателя и $t(${h})=${m}$ — его ${WORD[kind]} значение.`,
    `Основание $${k}>1$, функция $${k}^t$ возрастает, поэтому ${WORD[kind]} значение $y$ равно $${k}^{${m}}=${T(ans)}$.`,
  ], { f: (x) => k ** Q.q(x), lo: h - 6, hi: h + 6, kind, open: true });
}
// 18
function logVal(R) {
  const k = R.pick([2, 2, 3, 3, 4, 5, 6, 7]), m = R.pick(k === 2 ? [0, 1, 2, 3, 4, 5] : k === 3 ? [0, 1, 2, 3] : [0, 1, 2]), up = R.chance(0.5), h = R.int(-9, 9), inv = R.chance(0.25), d = R.int(-12, 12); if (!h) return null;
  const tm = k ** m, Q = quadT(up, h, tm); if (Math.abs(Q.c) > 120) return null;
  const tk = up ? "min" : "max", kind = inv ? other(tk) : tk, base = inv ? L`\frac{1}{${k}}` : String(k), lv = inv ? -m : m, ans = lv + d;
  const w = Math.sqrt(tm), chk = up ? { lo: h - 30, hi: h + 30 } : { lo: h - w, hi: h + w };
  return mk(18, "Наибольшее и наименьшее значение: логарифм квадратного трёхчлена", `Найдите ${WORD[kind]} значение функции $y=\\log_{${base}}(${Q.str})${pm(d)}$.`, ans, [
    `Рассмотрим $t=${Q.str}$: $t'=${Q.der}$, $t'=0$ при $x=${h}$.`,
    `При $x<${h}$ $t'${up ? "<" : ">"}0$, при $x>${h}$ $t'${up ? ">" : "<"}0$, значит, $t(${h})=${tm}$ — ${WORD[tk]} значение $t$${up ? "; $t>0$ при всех $x$" : "; функция определена там, где $t>0$, и точка $x=" + h + "$ входит в область определения"}.`,
    `Основание $${inv ? L`\dfrac{1}{${k}}<1` : `${k}>1`}$, функция $\\log_{${base}}t$ ${inv ? "убывает" : "возрастает"}, поэтому ${WORD[kind]} значение $y$ достигается при ${tk === "min" ? "наименьшем" : "наибольшем"} $t$: $${eq(`\\log_{${base}}${tm}${pm(d)}`, vals([lv, d]), T(ans))}$.`,
  ], { f: (x) => (inv ? -1 : 1) * (Math.log(Q.q(x)) / Math.log(k)) + d, ...chk, kind, open: true });
}

// ================= логарифмы =================
// y = σ(k·ln(x+a) − m·x) + c
function lnData(R, k, m, a, sg, c, pw) {
  const X = `(${xa(a)})`, lnT = pw ? [sg, L`\ln${X}^{${k}}`] : [sg * k, L`\ln${X}`], xT = [-sg * m, "x"], str = sum(sg > 0 ? [lnT, xT, [c, ""]] : [xT, lnT, [c, ""]]);
  const x0 = fix(k / m - a), kind = sg > 0 ? "max" : "min", fr = L`\dfrac{${k}}{${xa(a)}}`;
  return { str, x0, kind, f: (x) => sg * (k * Math.log(x + a) - m * x) + c,
    dom: pw ? L`Область определения: $${X}^{${k}}>0$, то есть $x>${T(-a)}$. На ней $\ln${X}^{${k}}=${k}\ln${X}$.` : `Область определения: $x>${T(-a)}$.`,
    der: `$y'=${sg > 0 ? `${fr}-${m}` : `${m}-${fr}`}$; $y'=0$ при $${xa(a)}=${T(k / m)}$, то есть при $x=${T(x0)}$.`,
    sign: (pre) => `${pre}ри $${T(-a)}<x<${T(x0)}$ производная ${sg > 0 ? "положительна" : "отрицательна"}, при $x>${T(x0)}$ — ${sg > 0 ? "отрицательна" : "положительна"}` };
}
// 19
function lnPoint(R) {
  const m = R.int(1, 9), rho = R.pick([1, 1, 1, 2, 3, 4, 0.5, 1.5]), k = m * rho, a = R.int(-12, 12), sg = R.pick([1, -1]), c = R.int(-15, 15); if (!Number.isInteger(k) || !a || k > 20) return null;
  const pw = k % 2 === 1 && k >= 3 && R.chance(0.6), D = lnData(R, k, m, a, sg, c, pw), { x0, kind } = D;
  return mk(19, "Точка экстремума: логарифм и линейная функция", `Найдите точку ${PT[kind]} функции $y=${D.str}$.`, x0, [
    D.dom, D.der, D.sign("П") + ".",
    `В точке $x=${T(x0)}$ производная меняет знак ${CHG[kind]} — это точка ${PT[kind]}.`,
  ], { f: D.f, lo: -a, hi: -a + 4 * (x0 + a) + 40, kind: "arg" + kind, open: true });
}
// 20
function lnSeg(R) {
  const k = R.int(2, 12), a = R.int(-12, 12), sg = R.pick([1, -1]), c = R.int(-15, 15); if (!a) return null;
  const pw = k % 2 === 1 && R.chance(0.6), D = lnData(R, k, k, a, sg, c, pw), { x0, kind } = D, l = fix(-a + R.pick([0.5, 0.5, 0.5, 0.2, 0.1])), r = x0 + R.int(1, 5), S = seg(T(l), T(r));
  const ans = -sg * k * x0 + c;
  return mk(20, "Наибольшее и наименьшее значение на отрезке: k·ln(x+a) − kx", `Найдите ${WORD[kind]} значение функции $y=${D.str}$ на отрезке $${S}$.`, ans, [
    D.dom + ` Отрезок $${S}$ входит в область определения.`, D.der,
    `На отрезке при $x<${T(x0)}$ производная ${sg > 0 ? "положительна" : "отрицательна"}, при $x>${T(x0)}$ — ${sg > 0 ? "отрицательна" : "положительна"}` + `, поэтому ${WORD[kind]} значение достигается в точке $x=${T(x0)}$.`,
    `$y(${T(x0)})=${eq(sg > 0 ? `${k}\\ln1-${k}\\cdot${br(x0)}${pm(c)}` : `${k}\\cdot${br(x0)}-${k}\\ln1${pm(c)}`, vals([-sg * k * x0, c]), T(ans))}$.`,
  ], { f: D.f, lo: l, hi: r, kind });
}
// 21: y = σ(ln(kx+a) − kx) + c
function lnLinSeg(R) {
  const k = R.int(1, 12), a = k === 1 ? R.int(-12, 12) : 0, sg = R.chance(0.7) ? 1 : -1, c = R.int(-15, 15), j = k === 1 ? R.int(1, 5) : R.pick([1, 3, 3, 5]); if (k === 1 && !a) return null;
  const arg = sum([[k, "x"], [a, ""]]), lnS = L`\ln(${arg})`, str = sum(sg > 0 ? [[1, lnS], [-k, "x"], [c, ""]] : [[k, "x"], [-1, lnS], [c, ""]]);
  const pn = 2 * (1 - a), q = 2 * k, x0 = (1 - a) / k, l = (pn - 1) / q, r = (pn + j) / q, kind = sg > 0 ? "max" : "min"; // концы: x0 − 1/(2k), x0 + j/(2k)
  const fs = (p) => (k === 1 ? T(p / q) : frac(p, q)), S = k === 1 ? seg(fs(pn - 1), fs(pn + j)) : segB(fs(pn - 1), fs(pn + j)), ans = sg * (a - 1) + c, fr = L`\dfrac{${k}}{${arg}}`;
  const X0 = fs(pn), domL = fs(-2 * a);
  return mk(21, "Наибольшее и наименьшее значение на отрезке: ln(kx+a) − kx", `Найдите ${WORD[kind]} значение функции $y=${str}$ на отрезке $${S}$.`, ans, [
    `Область определения: $${arg}>0$, то есть $x>${domL}$; отрезок $${S}$ входит в неё.`,
    `$y'=${sg > 0 ? `${fr}-${k}` : `${k}-${fr}`}$; $y'=0$ при $${arg}=1$, то есть при $x=${X0}$.`,
    `Эта точка принадлежит отрезку. При $x<${X0}$ производная ${sg > 0 ? "положительна" : "отрицательна"}, при $x>${X0}$ — ${sg > 0 ? "отрицательна" : "положительна"}, поэтому в ней функция принимает ${WORD[kind]} значение на отрезке.`,
    `При $x=${X0}$ имеем $${arg}=1$${a && k !== 1 ? ` и $${k}x=${T(1 - a)}$` : ""}, поэтому $y=${eq(sg > 0 ? `\\ln1-${br(1 - a)}${pm(c)}` : `${T(1 - a)}-\\ln1${pm(c)}`, T(ans))}$.`,
  ], { f: (x) => sg * (Math.log(k * x + a) - k * x) + c, lo: l, hi: r, kind });
}
// 22: y = A·x² − 2A(p+q)·x + 2A·p·q·ln x + d
function lnQuadPoint(R) {
  const A = R.pick([0.5, 1, 1, 2, 2]), P = [0.5, 1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 9, 10, 12], p = R.pick(A === 2 ? [0.25, 0.75, ...P] : P), q = R.pick(A === 2 ? [0.25, 0.75, ...P] : P), d = R.int(-15, 15), kind = R.pick(["max", "min"]);
  if (p >= q) return null; const lin = fix(-2 * A * (p + q)), lc = fix(2 * A * p * q); if (!Number.isInteger(lin) || !Number.isInteger(lc) || Math.abs(lin) > 60 || lc > 200) return null;
  const str = sum([[A, "x^2"], [lin, "x"], [lc, "\\ln x"], [d, ""]]), nm = sum([[2 * A, "x^2"], [lin, "x"], [lc, ""]]), ans = kind === "max" ? p : q;
  return mk(22, "Точка экстремума: квадратный трёхчлен и ln x", `Найдите точку ${PT[kind]} функции $y=${str}$.`, ans, [
    `Область определения: $x>0$.`,
    L`$y'=${sum([[2 * A, "x"], [lin, ""]])}+\dfrac{${lc}}{x}=\dfrac{${nm}}{x}$.`,
    `$y'=0$, если $${nm}=0$: $x=${T(p)}$ или $x=${T(q)}$ (обе точки входят в область определения).`,
    `При $0<x<${T(p)}$ и при $x>${T(q)}$ производная положительна, при $${T(p)}<x<${T(q)}$ — отрицательна.`,
    `В точке $x=${T(ans)}$ производная меняет знак ${CHG[kind]} — это точка ${PT[kind]}.`,
  ], { f: (x) => A * x * x + lin * x + lc * Math.log(x) + d, lo: 0, hi: 4 * q + 20, kind: "arg" + kind, open: true });
}

// ================= тригонометрия =================
const PSEG = [[-3, 2], [-3, 2], [-2, 3], [-1, 2], [-1, 1]]; // левый конец p·π/q
function piSeg(R) { const [p, q] = R.pick(PSEG), left = R.chance(0.5); return left ? { lo: (p * Math.PI) / q, hi: 0, S: segB(piS(p, q), "0"), zeroRight: true } : { lo: 0, hi: (-p * Math.PI) / q, S: segB("0", piS(-p, q)), zeroRight: false }; }
// 23
function cosMono(R) {
  const k = R.int(2, 15), a = (k + R.int(1, 8)) * R.pick([1, -1]), b = R.int(-15, 15), G = piSeg(R), inc = a > 0, kind = inc === G.zeroRight ? "max" : "min", ans = k + b;
  const str = sum([[k, "\\cos x"], [a, "x"], [b, ""]]);
  return mk(23, "Наибольшее и наименьшее значение на отрезке: k·cos x + ax + b", `Найдите ${WORD[kind]} значение функции $y=${str}$ на отрезке $${G.S}$.`, ans, [
    `$y'=${sum([[-k, "\\sin x"], [a, ""]])}$.`,
    `Так как $|${k}\\sin x|\\le${k}<${Math.abs(a)}$, производная ${inc ? "положительна" : "отрицательна"} при всех $x$: функция ${inc ? "возрастает" : "убывает"}.`,
    `Значит, ${WORD[kind]} значение на отрезке достигается в его ${G.zeroRight ? "правом" : "левом"} конце, при $x=0$.`,
    `$y(0)=${eq(`${k}\\cos0${pm(b)}`, vals([k, b]), T(ans))}$.`,
  ], { f: (x) => k * Math.cos(x) + a * x + b, lo: G.lo, hi: G.hi, kind });
}
// 24
function sinMono(R) {
  const k = R.int(2, 15) * R.pick([1, -1]), a = (Math.abs(k) + R.int(1, 8)) * R.pick([1, -1]), b = R.int(-20, 20), G = piSeg(R), inc = a > 0, kind = inc === G.zeroRight ? "max" : "min"; if (!b) return null;
  const str = sum(a > 0 ? [[a, "x"], [k, "\\sin x"], [b, ""]] : [[k, "\\sin x"], [a, "x"], [b, ""]]);
  return mk(24, "Наибольшее и наименьшее значение на отрезке: k·sin x + ax + b", `Найдите ${WORD[kind]} значение функции $y=${str}$ на отрезке $${G.S}$.`, b, [
    `$y'=${sum(a > 0 ? [[a, ""], [k, "\\cos x"]] : [[k, "\\cos x"], [a, ""]])}$.`,
    `Так как $|${Math.abs(k)}\\cos x|\\le${Math.abs(k)}<${Math.abs(a)}$, производная ${inc ? "положительна" : "отрицательна"} при всех $x$: функция ${inc ? "возрастает" : "убывает"}.`,
    `Значит, ${WORD[kind]} значение на отрезке достигается в его ${G.zeroRight ? "правом" : "левом"} конце, при $x=0$.`,
    `$y(0)=${eq(`${sum([[k, "\\sin0"]])}${pm(b)}`, T(b))}$.`,
  ], { f: (x) => k * Math.sin(x) + a * x + b, lo: G.lo, hi: G.hi, kind });
}
// 25: T(x) имеет на [0; π/2] максимум k в точке x0; y = n·T(m·x) + c
function trigSqrt(R) {
  const form = R.pick(["c3", "c2", "s3", "s2"]), k = R.int(1, 12), c = R.int(-15, 15), m = R.chance(0.3) ? -1 : 1, n = R.chance(0.3) ? -1 : 1;
  const F = { c3: { tr: "cos", tc: 2 * k, tv: "", xc: k, xv: L`\sqrt{3}`, xn: k * Math.sqrt(3), pp: -k, pq: 3, pv: L`\sqrt{3}`, x0: [1, 3], tval: L`\dfrac{1}{2}`, dz: L`\sin x=\dfrac{\sqrt{3}}{2}` },
    c2: { tr: "cos", tc: k, tv: L`\sqrt{2}`, xc: k, xv: "", xn: k, pp: -k, pq: 4, pv: "", x0: [1, 4], tval: L`\dfrac{\sqrt{2}}{2}`, dz: L`\sin x=\dfrac{\sqrt{2}}{2}` },
    s3: { tr: "sin", tc: 2 * k, tv: "", xc: -k, xv: L`\sqrt{3}`, xn: -k * Math.sqrt(3), pp: k, pq: 6, pv: L`\sqrt{3}`, x0: [1, 6], tval: L`\dfrac{1}{2}`, dz: L`\cos x=\dfrac{\sqrt{3}}{2}` },
    s2: { tr: "sin", tc: k, tv: L`\sqrt{2}`, xc: -k, xv: "", xn: -k, pp: k, pq: 4, pv: "", x0: [1, 4], tval: L`\dfrac{\sqrt{2}}{2}`, dz: L`\cos x=\dfrac{\sqrt{2}}{2}` } }[form];
  const isCos = F.tr === "cos", tn = F.tv ? F.tc * Math.SQRT2 : F.tc, pn = ((F.pp * Math.PI) / F.pq) * (F.pv ? Math.sqrt(3) : 1);
  const Tf = (x) => tn * (isCos ? Math.cos(x) : Math.sin(x)) + F.xn * x + pn, f = (x) => n * Tf(m * x) + c;
  // слагаемые y: тригонометрическое, линейное, с π, свободное
  const tC = n * F.tc * (isCos ? 1 : m), xC = n * m * F.xc, g = gcd(Math.abs(F.pp), F.pq), pa = Math.abs(F.pp) / g, pb = F.pq / g, pBody = pb === 1 ? `${co(pa)}${F.pv}\\pi` : L`\dfrac{${co(pa)}${F.pv}\pi}{${pb}}`;
  const pSign = Math.sign(n * F.pp), str = sum([[tC, `${F.tv}\\${F.tr} x`], [xC, `${F.xv}x`], [pSign, pBody], [c, ""]]);
  const S = m > 0 ? segB("0", piS(1, 2)) : segB(piS(-1, 2), "0"), X0 = piS(m * F.x0[0], F.x0[1]), kind = n > 0 ? "max" : "min", ans = n * k + c;
  const der = sum([[-tC * (isCos ? 1 : -1), `${F.tv}\\${isCos ? "sin" : "cos"} x`], [xC, F.xv]]);
  const dz = isCos && m < 0 ? F.dz.replace("=", "=-") : F.dz, before = n > 0 ? "положительна" : "отрицательна", after = n > 0 ? "отрицательна" : "положительна";
  // значение тригонометрического слагаемого в точке: n·k; линейное слагаемое сокращается со слагаемым с π
  const linAt = L`${xC * m > 0 ? "" : "-"}${pBody}`; // xC·x0 = n·m·xc·m·π/q
  return mk(25, "Наибольшее и наименьшее значение на отрезке: синус и косинус, точка внутри отрезка", `Найдите ${WORD[kind]} значение функции $y=${str}$ на отрезке $${S}$.`, ans, [
    `$y'=${der}$.`,
    `$y'=0$ при $${dz}$; на отрезке $${S}$ это точка $x=${X0}$.`,
    `На отрезке при $x<${X0}$ производная ${before}, при $x>${X0}$ — ${after}, поэтому в точке $x=${X0}$ функция принимает ${WORD[kind]} значение на отрезке.`,
    `$y\\left(${X0}\\right)=${sum([[tC, `${F.tv}\\cdot${isCos || m > 0 ? F.tval : L`\left(-${F.tval}\right)`}`]])}${linAt.startsWith("-") ? linAt : "+" + linAt}${pSign > 0 ? "+" : "-"}${pBody}${pm(c)}=${eq(vals([n * k, c]), T(ans))}$.`,
  ], { f, lo: m > 0 ? 0 : -Math.PI / 2, hi: m > 0 ? Math.PI / 2 : 0, kind });
}
const TG = L`\operatorname{tg}`;
// подстановка x = e·π/4: слагаемые в том же порядке, что и в условии
const endVal = (s, k, e, pB, pc) => { const tg = [s, k === 1 ? (e > 0 ? "1" : "(-1)") : `${k}\\cdot${e > 0 ? "1" : "(-1)"}`], xt = [-s * e, pB]; return sum(s > 0 ? [tg, xt, [pc, pB]] : [xt, tg, [pc, pB]]); };
// 26–27: y = s·(a·tg x − b·x) + (слагаемое с π) + c
function tgGen(R, s, ty, tyName) {
  const v = R.pick(["zero", "zero", "zero", "pi", "pi", "ab", "mid"]), k = R.int(1, 15), c = R.int(-15, 15), q4 = Math.PI / 4;
  const tgT = (a) => [s * a, `${TG}x`], xT = (b) => [-s * b, "x"], order = (a, b, extra) => sum(s > 0 ? [tgT(a), xT(b), ...extra, [c, ""]] : [xT(b), tgT(a), ...extra, [c, ""]]);
  const mono = s > 0 ? "возрастает" : "убывает";
  if (v === "zero" || v === "ab") {
    const a = k, b = v === "zero" ? k : k - R.int(1, Math.max(1, k - 1)); if (b < 1 || (v === "ab" && b >= a)) return null; if (!c) return null;
    const left = R.chance(0.5), S = left ? segB(piS(-1, 4), "0") : segB("0", piS(1, 4)), kind = (s > 0) === left ? "max" : "min", f = (x) => s * (a * Math.tan(x) - b * x) + c;
    const der = v === "zero" ? L`$y'=${s > 0 ? "" : "-"}\dfrac{${a}}{\cos^2x}${s > 0 ? "-" : "+"}${a}=${s > 0 ? "" : "-"}\dfrac{${a === 1 ? "" : a}${a === 1 ? "1-\\cos^2x" : "(1-\\cos^2x)"}}{\cos^2x}=${co(s * a)}${TG}^2x$.` : L`$y'=${s > 0 ? "" : "-"}\dfrac{${a}}{\cos^2x}${s > 0 ? "-" : "+"}${b}$.`;
    const why = v === "zero" ? `Производная ${s > 0 ? "неотрицательна" : "неположительна"} и обращается в нуль на отрезке только при $x=0$, поэтому функция на отрезке ${mono}.` : L`Так как $0<\cos^2x\le1$, то $\dfrac{${a}}{\cos^2x}\ge${a}>${b}$, поэтому производная ${s > 0 ? "положительна" : "отрицательна"}: функция на отрезке ${mono}.`;
    return mk(ty, tyName, `Найдите ${WORD[kind]} значение функции $y=${order(a, b, [])}$ на отрезке $${S}$.`, c, [
      der, why, `${kind === "max" ? "Наибольшее" : "Наименьшее"} значение достигается в ${left ? "правом" : "левом"} конце отрезка, при $x=0$.`,
      `$y(0)=${eq(`${sum([[s * a, `${TG}0`]])}${pm(c)}`, T(c))}$.`,
    ], { f, lo: left ? -q4 : 0, hi: left ? 0 : q4, kind });
  }
  if (v === "pi") { // на [−π/4; π/4], слагаемое ±kπ/4 сокращает π в нужном конце
    const atRight = R.chance(0.5), e = atRight ? 1 : -1, kind = (s > 0) === atRight ? "max" : "min", pc = s * e, pB = piAbs(k, 4); // y(e·π/4) = s(k·e − k·e·π/4) + pc·kπ/4 + c
    const f = (x) => s * (k * Math.tan(x) - k * x) + (pc * k * Math.PI) / 4 + c, ans = s * e * k + c, S = segB(piS(-1, 4), piS(1, 4)), X = piS(e, 4);
    return mk(ty, tyName, `Найдите ${WORD[kind]} значение функции $y=${order(k, k, [[pc, pB]])}$ на отрезке $${S}$.`, ans, [
      L`$y'=${s > 0 ? "" : "-"}\dfrac{${k}}{\cos^2x}${s > 0 ? "-" : "+"}${k}=${s > 0 ? "" : "-"}\dfrac{${k === 1 ? "1-\\cos^2x" : k + "(1-\\cos^2x)"}}{\cos^2x}=${co(s * k)}${TG}^2x$.`,
      `Производная ${s > 0 ? "неотрицательна" : "неположительна"} и обращается в нуль на отрезке только при $x=0$, поэтому функция на отрезке ${mono}.`,
      `${kind === "max" ? "Наибольшее" : "Наименьшее"} значение достигается в ${atRight ? "правом" : "левом"} конце отрезка, при $x=${X}$.`,
      `$y\\left(${X}\\right)=${endVal(s, k, e, pB, pc)}${pm(c)}=${eq(vals([s * e * k, c]), T(ans))}$.`,
    ], { f, lo: -q4, hi: q4, kind });
  }
  // «mid»: y = s·(k·tg x − 2k·x) + pc·kπ/2 + c, критическая точка ±π/4 внутри [0; π/3] или [−π/3; 0]
  const right = R.chance(0.5), e = right ? 1 : -1, pc = s * e, pB = piAbs(k, 2), f = (x) => s * (k * Math.tan(x) - 2 * k * x) + (pc * k * Math.PI) / 2 + c;
  // s>0: y' = k/cos²x − 2k: на [0; π/3] «−», затем «+» → минимум в π/4; на [−π/3; 0] «+», затем «−» → максимум в −π/4
  const kind = (s > 0) === right ? "min" : "max", ans = s * e * k + c, S = right ? segB("0", piS(1, 3)) : segB(piS(-1, 3), "0"), X = piS(e, 4);
  return mk(ty, tyName, `Найдите ${WORD[kind]} значение функции $y=${order(k, 2 * k, [[pc, pB]])}$ на отрезке $${S}$.`, ans, [
    L`$y'=${s > 0 ? "" : "-"}\dfrac{${k}}{\cos^2x}${s > 0 ? "-" : "+"}${2 * k}$.`,
    L`$y'=0$ при $\cos^2x=\dfrac{1}{2}$; на отрезке $${S}$ это точка $x=${X}$.`,
    `На отрезке при $x<${X}$ производная ${kind === "min" ? "отрицательна" : "положительна"}, при $x>${X}$ — ${kind === "min" ? "положительна" : "отрицательна"}, поэтому в точке $x=${X}$ функция принимает ${WORD[kind]} значение на отрезке.`,
    `$y\\left(${X}\\right)=${endVal(s, k, e, pB, pc)}${pm(c)}=${eq(vals([s * e * k, c]), T(ans))}$.`,
  ], { f, lo: right ? 0 : -Math.PI / 3, hi: right ? Math.PI / 3 : 0, kind });
}
const tgMinusX = (R) => tgGen(R, 1, 26, "Наибольшее и наименьшее значение на отрезке: k·tg x − kx + c");
const xMinusTg = (R) => tgGen(R, -1, 27, "Наибольшее и наименьшее значение на отрезке: kx − k·tg x + c");
// 28
function trigPoint(R) {
  const a = R.int(1, 9), iv = R.pick(["q1", "q1", "q2", "h"]), [lo, hi, IS, note] = iv === "q1" ? [0, Math.PI / 2, L`\left(0;\dfrac{\pi}{2}\right)`, L`\dfrac{\pi}{2}\approx1{,}57`]
    : iv === "q2" ? [Math.PI / 2, Math.PI, L`\left(\dfrac{\pi}{2};\pi\right)`, L`\dfrac{\pi}{2}\approx1{,}57$, $\pi\approx3{,}14`] : [0, Math.PI, L`(0;\pi)`, L`\pi\approx3{,}14`];
  const b = R.int(1, 28), x0 = fix(b / a), neg = R.chance(0.4), c = R.int(-12, 12); if (!fin(x0, 2) || x0 < lo + 0.2 || x0 > hi - 0.07) return null;
  const kind = neg ? "min" : "max", str = neg ? L`(${sum([[b, ""], [-a, "x"]])})\cos x+${co(a)}\sin x${pm(c)}` : L`(${sum([[a, "x"], [-b, ""]])})\cos x-${co(a)}\sin x${pm(c)}`;
  const lin = sum([[a, "x"], [-b, ""]]), f = (x) => (neg ? -1 : 1) * ((a * x - b) * Math.cos(x) - a * Math.sin(x)) + c;
  const der = neg ? L`$y'=-${co(a)}\cos x-(${sum([[b, ""], [-a, "x"]])})\sin x+${co(a)}\cos x=(${lin})\sin x$.` : L`$y'=${co(a)}\cos x-(${lin})\sin x-${co(a)}\cos x=-(${lin})\sin x$.`;
  return mk(28, "Точка экстремума на интервале: (ax−b)·cos x − a·sin x", `Найдите точку ${PT[kind]} функции $y=${str}$, принадлежащую промежутку $${IS}$.`, x0, [
    der,
    `На промежутке $${IS}$ $\\sin x>0$, поэтому $y'=0$ только при $${lin}=0$, то есть при $x=${T(x0)}$ (эта точка принадлежит промежутку: $${note}$).`,
    `При $x<${T(x0)}$ производная ${neg ? "отрицательна" : "положительна"}, при $x>${T(x0)}$ — ${neg ? "положительна" : "отрицательна"}.`,
    `В точке $x=${T(x0)}$ производная меняет знак ${CHG[kind]} — это точка ${PT[kind]}.`,
  ], { f, lo, hi, kind: "arg" + kind, open: true });
}

export const G12 = [cubicPoint, cubicSeg, sqPoint, sqSeg, fracPoint, fracSeg, ratPoint, rootPoint, rootSeg, sqrtPoint, sqrtVal, expLinPoint, expSqPoint, expQuadPoint,
  expLinSeg, expQuadSeg, powVal, logVal, lnPoint, lnSeg, lnLinSeg, lnQuadPoint, cosMono, sinMono, trigSqrt, tgMinusX, xMinusTg, trigPoint];
