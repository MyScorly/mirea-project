// v151: самопроверка генераторов ЕГЭ №12 (scripts/v151/ege12.mjs). Ничего не пишет в банк.
// Запуск: cd server && node --disable-warning=ExperimentalWarning scripts/v151/check12.mjs
import { RNG, DupFilter } from "../v141/lib.mjs";
import { G12 } from "./ege12.mjs";

// необязательные аргументы (для прогонов на других зёрнах): node … check12.mjs [зерно] [сколько заданий]
const SEED = +process.argv[2] || 151012, COUNT = +process.argv[3] || 600;
const fails = []; const bad = (m) => { fails.push(m); };

// ---------- 1) генерация: тот же цикл, что в add_math_v145.mjs ----------
const R = RNG(SEED), dup = DupFilter([], 0.999), exact = new Set(), out = [];
let tries = 0, gi = 0, threw = 0, dups = 0;
while (out.length < COUNT && tries++ < 40000) {
  const g = G12[gi % G12.length]; let r = null;
  try { for (let t = 0; t < 60 && !r; t++) r = g(R); } catch (e) { threw++; if (threw <= 10) bad(`генератор ${g.name} бросил ошибку: ${e.message}`); gi++; continue; }
  if (!r) { gi++; continue; }
  if (exact.has(r.text) || !dup.test(r.text)) { dups++; continue; }
  exact.add(r.text); dup.add(r.text);
  out.push({ exam: "ege", n: 12, text: r.text, answer: String(r.answer), solution: r.solution, ty: r.ty, tyName: r.tyName, _chk: r._chk, _enum: Object.keys(r).includes("_chk") });
  gi++;
}

// ---------- 2) свой пересчёт ответа по _chk (перебор с последовательным сгущением сетки) ----------
function zoom(g, a, b, incl) { // максимум g на [a; b]
  let bx = NaN, bv = -Infinity;
  for (let round = 0; round < 60; round++) {
    const M = round === 0 ? 30011 : 64; let cx = bx, cv = bv;
    for (let i = incl || round ? 0 : 1; i <= (incl || round ? M : M - 1); i++) { const x = i === M ? b : a + ((b - a) * i) / M, v = g(x); if (!(v === v) || Math.abs(v) === Infinity) throw new Error("функция не определена в точке " + x); if (v > cv) { cv = v; cx = x; } }
    bx = cx; bv = cv; const h = (b - a) / M; const na = Math.max(a, bx - h), nb = Math.min(b, bx + h); if (nb - na < 1e-13) break; a = na; b = nb;
  }
  return { x: bx, v: bv };
}
function recompute(c) {
  const sg = /max$/.test(c.kind) ? 1 : -1, g = (x) => sg * c.f(x), parts = c.parts || [[c.lo, c.hi]];
  if (c.kind === "max" || c.kind === "min") {
    if (parts.length !== 1) throw new Error("значение: нужен один промежуток");
    const o = zoom(g, c.lo, c.hi, !c.open);
    if (c.open && (o.x - c.lo < (c.hi - c.lo) * 1e-3 || c.hi - o.x < (c.hi - c.lo) * 1e-3)) throw new Error("экстремум на краю открытого промежутка");
    return sg * o.v;
  }
  // точка экстремума: считаем смены знака приращений на густой сетке внутри каждого промежутка
  const pts = [];
  for (const [lo, hi] of parts) {
    const M = 40009, h = (hi - lo) / M; let prev = g(lo + h), cur = g(lo + 2 * h);
    for (let i = 3; i < M; i++) {
      const nx = g(lo + i * h); if (!(nx === nx) || Math.abs(nx) === Infinity) throw new Error("функция не определена внутри промежутка");
      if (cur - prev > 0 && nx - cur <= 0) pts.push(zoom(g, lo + (i - 2) * h, lo + i * h, true).x);
      prev = cur; cur = nx;
    }
  }
  if (pts.length !== 1) throw new Error(`точек экстремума нужного вида: ${pts.length}`);
  return pts[0];
}

// ---------- 2б) третья проверка: формула из текста условия (LaTeX) разбирается в функцию и сравнивается с _chk.f ----------
// Так ловится расхождение между напечатанной формулой и функцией, по которой считался ответ.
function parseTex(src) {
  let i = 0; const s = src.replace(/\\left|\\right|\\,|\s+/g, "");
  const peek = (t) => s.startsWith(t, i), eat = (t) => { if (!peek(t)) throw new Error(`разбор: ждали «${t}» в позиции ${i}: ${s}`); i += t.length; };
  const group = () => { if (peek("{")) { eat("{"); const e = expr(); eat("}"); return e; } const ch = s[i]; if (/\d/.test(ch)) { i++; const v = +ch; return () => v; } if (ch === "x") { i++; return (x) => x; } throw new Error("разбор: группа в позиции " + i + ": " + s); };
  const startsFactor = () => i < s.length && (/[\dxe(]/.test(s[i]) || (s[i] === "\\" && !peek("\\cdot")));
  function base() {
    if (peek("(")) { eat("("); const e = expr(); eat(")"); return e; }
    if (/\d/.test(s[i])) { const m = /^\d+(\{,\}\d+)?/.exec(s.slice(i)); i += m[0].length; const v = parseFloat(m[0].replace("{,}", ".")); return () => v; }
    if (peek("x")) { i++; return (x) => x; }
    if (peek("e")) { i++; return () => Math.E; }
    if (peek("\\pi")) { i += 3; return () => Math.PI; }
    if (peek("\\dfrac") || peek("\\frac")) { i += peek("\\dfrac") ? 6 : 5; const a = group(), b = group(); return (x) => a(x) / b(x); }
    if (peek("\\sqrt")) { i += 5; const a = group(); return (x) => Math.sqrt(a(x)); }
    for (const [name, fn] of [["\\ln", Math.log], ["\\cos", Math.cos], ["\\sin", Math.sin], ["\\operatorname{tg}", Math.tan]]) if (peek(name)) { i += name.length; const a = factor(); return (x) => fn(a(x)); }
    if (peek("\\log_")) { i += 5; const b = group(), a = factor(); return (x) => Math.log(a(x)) / Math.log(b(x)); }
    throw new Error("разбор: неизвестный символ в позиции " + i + ": " + s);
  }
  function factor() { const b = base(); if (peek("^")) { i++; const p = group(); return (x) => b(x) ** p(x); } return b; }
  function term() { let f = factor(); for (;;) { if (peek("\\cdot")) { i += 5; const g = factor(), h = f; f = (x) => h(x) * g(x); } else if (startsFactor()) { const g = factor(), h = f; f = (x) => h(x) * g(x); } else return f; } }
  function expr() { let neg = false; if (peek("-")) { i++; neg = true; } let t = term(), f = neg ? ((u) => (x) => -u(x))(t) : t; while (peek("+") || peek("-")) { const op = s[i++], g = term(), h = f; f = op === "+" ? (x) => h(x) + g(x) : (x) => h(x) - g(x); } return f; }
  const f = expr(); if (i !== s.length) throw new Error(`разбор: остаток «${s.slice(i)}» в ${s}`); return f;
}
function textMatches(x) {
  const m = x.text.match(/^[^$]*\$y=([^$]+)\$/); if (!m) throw new Error("нет формулы в условии");
  const ft = parseTex(m[1]), c = x._chk; let n = 0;
  for (const [lo, hi] of c.parts || [[c.lo, c.hi]]) for (let k = 1; k < 60; k++) {
    const t = lo + ((hi - lo) * (k - 0.37)) / 60, a = ft(t), b = c.f(t);
    if (!(Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b)))) throw new Error(`формула условия в точке x=${t} даёт ${a}, а функция проверки — ${b}`); n++;
  }
  return n;
}

// ---------- 3) проверки ----------
if (threw) bad(`генераторы бросили ошибку ${threw} раз(а)`);
if (out.length < 500) bad(`уникальных заданий только ${out.length} (нужно не меньше 500)`);
const byTy = new Map(); for (const x of out) { if (!byTy.has(x.ty)) byTy.set(x.ty, []); byTy.get(x.ty).push(x); }
const names = new Map(); for (const x of out) { if (names.has(x.ty) && names.get(x.ty) !== x.tyName) bad(`тип ${x.ty}: два названия`); names.set(x.ty, x.tyName); }
if (new Set(names.values()).size !== names.size) bad("у разных типов одинаковые названия");
if (byTy.size < 22) bad(`типов только ${byTy.size}`);
for (const [ty, L] of byTy) if (L.length < 12) bad(`тип ${ty}: заданий только ${L.length}`);
if (byTy.size !== G12.length) bad(`генераторов ${G12.length}, а типов в выдаче ${byTy.size}`);

const BAD = [["undefined", /undefined/], ["NaN", /NaN/], ["Infinity", /Infinity/], ["+-", /\+-/], ["--", /--/], ["+ -", /\+ -/], ["1x", /(?<![\d}])1x/], ["пустая формула", /\$\$/], ["null", /null/], ["[object", /\[object/], ["-+", /-\+/], ["++", /\+\+/], ["=+", /=\+/], ["(+", /\(\+/], ["0x", /(?<![\d},])0x/], ["{}", /\{\}/]];
let recheck = 0, texOk = 0; const maxErr = { v: 0 };
out.forEach((x, i) => {
  const tag = `#${i + 1} (тип ${x.ty}) «${x.text.slice(0, 70)}…»`;
  if (!/^-?\d+(,\d{1,4})?$/.test(x.answer)) bad(`${tag}: ответ «${x.answer}» не число`);
  if (x.answer === "-0") bad(`${tag}: ответ -0`);
  for (const [name, re] of BAD) { if (re.test(x.text)) bad(`${tag}: в условии «${name}»`); if (re.test(x.solution)) bad(`${tag}: в решении «${name}»: ${x.solution}`); }
  for (const [w, s] of [["условии", x.text], ["решении", x.solution]]) {
    if ((s.match(/\$/g) || []).length % 2) bad(`${tag}: нечётное число $ в ${w}`);
    let d = 0; for (const ch of s) { if (ch === "{") d++; else if (ch === "}") d--; if (d < 0) break; } if (d !== 0) bad(`${tag}: несбалансированные фигурные скобки в ${w}`);
    for (const f of s.split("$").filter((_, j) => j % 2)) { let p = 0; for (const ch of f.replace(/\\left|\\right/g, "")) { if (ch === "(") p++; else if (ch === ")") p--; if (p < 0) break; } if (p !== 0 && !/^[\[(][^$]*;[^$]*[\])]$/.test(f) && !/\\left[\[(].*\\right[\])]/.test(f)) bad(`${tag}: несбалансированные круглые скобки в ${w}: ${f}`); }
  }
  if (!x.solution.endsWith("\nОтвет: " + x.answer)) bad(`${tag}: решение не заканчивается строкой «Ответ: ${x.answer}»`);
  const lines = x.solution.split("\n").length - 1; if (lines < 3 || lines > 7) bad(`${tag}: в решении ${lines} строк`);
  if (!/^Найдите (точку (максимума|минимума)|(наибольшее|наименьшее) значение) функции \$y=/.test(x.text)) bad(`${tag}: непривычная формулировка`);
  if (x._enum) bad(`${tag}: поле _chk перечислимо`);
  const c = x._chk; if (!c || typeof c.f !== "function" || !["max", "min", "argmax", "argmin"].includes(c.kind) || !(c.lo < c.hi)) { bad(`${tag}: нет описания _chk`); return; }
  const isPt = /точку/.test(x.text), wantMax = /максимума|наибольшее/.test(x.text);
  if (isPt !== c.kind.startsWith("arg") || wantMax !== c.kind.endsWith("max")) bad(`${tag}: вопрос не соответствует _chk.kind=${c.kind}`);
  // отрезок из условия должен совпадать с _chk
  const m = x.text.match(/на отрезке \$(.+)\$\.$/);
  if (m) {
    const val = (s) => { s = s.replace(/\\left|\\right|[\[\]]/g, ""); const neg = s.startsWith("-"); s = s.replace(/^-/, ""); let v; const fr = s.match(/^\\dfrac\{(.+)\}\{(\d+)\}$/); const one = (t) => (t === "\\pi" ? Math.PI : /\\pi$/.test(t) ? parseFloat(t) * Math.PI : parseFloat(t.replace("{,}", "."))); v = fr ? one(fr[1]) / +fr[2] : one(s); return neg ? -v : v; };
    const [a, b] = m[1].split(";").map(val); if (!(Math.abs(a - c.lo) < 1e-9 && Math.abs(b - c.hi) < 1e-9) || c.open) bad(`${tag}: отрезок в условии [${a}; ${b}] не совпадает с _chk [${c.lo}; ${c.hi}]`);
  } else if (!c.open) bad(`${tag}: в условии нет отрезка, а _chk — замкнутый отрезок`);
  try { textMatches(x); texOk++; } catch (e) { bad(`${tag}: ${e.message}`); }
  const iv = x.text.match(/принадлежащую промежутку \$(.+)\$\.$/);
  if (iv) { const want = { "\\left(0;\\dfrac{\\pi}{2}\\right)": [0, Math.PI / 2], "\\left(\\dfrac{\\pi}{2};\\pi\\right)": [Math.PI / 2, Math.PI], "(0;\\pi)": [0, Math.PI] }[iv[1]]; if (!want || Math.abs(want[0] - c.lo) > 1e-12 || Math.abs(want[1] - c.hi) > 1e-12) bad(`${tag}: промежуток в условии не совпадает с _chk`); }
  else if (isPt && !c.open) bad(`${tag}: точка экстремума должна искаться на открытом промежутке`);
  try {
    const v = recompute(c), a = parseFloat(x.answer.replace(",", ".")), err = Math.abs(v - a); recheck++; maxErr.v = Math.max(maxErr.v, err);
    if (!(err <= (isPt ? 2e-5 : 1e-6) * Math.max(1, Math.abs(a)))) bad(`${tag}: пересчёт дал ${v}, в ключе ${x.answer}`);
  } catch (e) { bad(`${tag}: пересчёт не удался — ${e.message}`); }
});

// ---------- 4) отчёт ----------
const tys = [...byTy.keys()].sort((a, b) => a - b), S = RNG(SEED + 1);
console.log("=== По 2 случайных задания каждого типа ===");
for (const ty of tys) {
  const Lst = byTy.get(ty); console.log(`\n--- тип ${ty}: ${names.get(ty)} (${Lst.length}) ---`);
  for (const x of S.shuffle(Lst).slice(0, 2)) console.log(`${x.text}\n[ответ: ${x.answer}]\n${x.solution}\n`);
}
console.log("=== Количество по типам ===");
for (const ty of tys) console.log(String(ty).padStart(3), String(byTy.get(ty).length).padStart(4), " ", names.get(ty));
const alen = {}; for (const x of out) { const k = (x.answer.split(",")[1] || "").length; alen[k] = (alen[k] || 0) + 1; }
console.log(`\nВсего заданий: ${out.length} из ${COUNT}; типов: ${byTy.size}; попыток цикла: ${tries}; отброшено повторов: ${dups}; ошибок генераторов: ${threw}`);
console.log(`Ответы: целых ${alen[0] || 0}, с 1 знаком ${alen[1] || 0}, с 2 знаками ${alen[2] || 0}, с 3–4 знаками ${(alen[3] || 0) + (alen[4] || 0)}`);
console.log(`Формула условия (разбор LaTeX) совпала с функцией проверки: ${texOk} из ${out.length}`);
console.log(`Независимый пересчёт по _chk: ${recheck} из ${out.length}, наибольшее расхождение ${maxErr.v.toExponential(2)}`);
if (fails.length) { console.log(`\nПРОВЕРКА НЕ ПРОЙДЕНА: замечаний ${fails.length}`); for (const f of fails.slice(0, 60)) console.log(" - " + f); process.exit(1); }
console.log("\nПРОВЕРКА ПРОЙДЕНА: все утверждения выполнены");
