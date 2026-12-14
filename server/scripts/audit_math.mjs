// v135: аудит математического каталога (ЕГЭ профиль, база, ОГЭ):
//   1) каждая формула ($…$, $$…$$) в условии, решении, ответе и подписях рисунков рендерится KaTeX без ошибок;
//   2) числовые цепочки равенств в решениях («$3\cdot 6=18$») верны;
//   3) «Решите уравнение / Найдите корень» — ответ подставляется в уравнение;
//   4) «Найдите значение выражения» (в т. ч. «при $a=…$») — выражение вычисляется и совпадает с ответом;
//   5) клетчатая бумага (одна фигура): площадь по формуле шнурования, длина отрезка — по теореме Пифагора;
//   6) вероятность лежит в [0; 1]; ответ части 1 засчитывается проверкой ДЗ (sameAnswer) в обоих написаниях (0,5 и 0.5).
// Запуск: cd server && NODE_PATH=…/node_modules node --disable-warning=ExperimentalWarning scripts/audit_math.mjs [--json=файл]
// KaTeX берётся из NODE_PATH (или /opt/npm-tools/node_modules); без него проверка 1 пропускается.
import os from "node:os"; import path from "node:path"; import fs from "node:fs"; import { createRequire } from "node:module";
process.env.DATA_DIR = fs.mkdtempSync(path.join(os.tmpdir(), "audit-")); // проверка не трогает рабочую базу
const { sameAnswer } = await import("../src/hw.js");
const { PART1 } = await import("../src/exams.js");
const req = createRequire(import.meta.url);
let katex = null; for (const p of ["katex", "/opt/npm-tools/node_modules/katex"]) { try { katex = req(p); break; } catch {} }
const CAT = JSON.parse(fs.readFileSync(new URL("../src/bank/catalog.json", import.meta.url), "utf8"));
const MATH = new Set(["ege", "oge", "base"]);
const issues = []; const stat = { tex: 0, chains: 0, eqs: 0, exprs: 0, cells: 0, ans: 0 };
const add = (id, kind, msg, s = "") => issues.push({ id, kind, msg, s: String(s).slice(0, 220) });

// ---------- формулы: разбиение как в auto-render ----------
function mathParts(s) {
  const out = []; s = String(s || ""); let i = 0;
  while (i < s.length) {
    if (s[i] === "\\" ) { i += 2; continue; }
    if (s[i] !== "$") { i++; continue; }
    const dd = s[i + 1] === "$", L = dd ? 2 : 1; let j = i + L;
    for (; j < s.length; j++) { if (s[j] === "\\") { j++; continue; } if (s[j] === "$" && (!dd || s[j + 1] === "$")) break; }
    if (j >= s.length) break; out.push({ tex: s.slice(i + L, j), display: dd }); i = j + L;
  }
  return out;
}
function texCheck(id, field, s) {
  if (!katex) return;
  for (const p of mathParts(s)) { stat.tex++;
    try { katex.renderToString(p.tex, { throwOnError: true, displayMode: p.display, strict: "ignore" }); }
    catch (e) { add(id, "katex", `${field}: ${e.message.replace(/^KaTeX parse error: /, "").slice(0, 90)}`, p.tex); } }
}
const strings = (o, acc = []) => { if (typeof o === "string") acc.push(o); else if (Array.isArray(o)) o.forEach((x) => strings(x, acc)); else if (o && typeof o === "object") Object.values(o).forEach((x) => strings(x, acc)); return acc; };

// ---------- LaTeX → JS (числа, x, дроби, корни, степени, логарифмы) ----------
function grp(s, i) { // s[i] === "{" → [содержимое, индекс после }]
  let d = 0; for (let j = i; j < s.length; j++) { if (s[j] === "{") d++; else if (s[j] === "}" && --d === 0) return [s.slice(i + 1, j), j + 1]; }
  throw 0;
}
function arg(s, i) { while (s[i] === " ") i++; if (s[i] === "{") return grp(s, i); if (s[i] === "\\") { const m = /^\\[a-zA-Z]+/.exec(s.slice(i)); return [m[0], i + m[0].length]; } return [s[i], i + 1]; }
function toJS(t, vars = "x") {
  let s = String(t).replace(/\\(left|right|displaystyle|,|;|!|:| )/g, " ").replace(/\{,\}/g, ".").replace(/(\d),(\d)/g, "$1.$2")
    .replace(/−/g, "-").replace(/\\cdot|\\times/g, "*").replace(/\\operatorname\{([a-z]+)\}/g, "\\$1").replace(/\\tfrac|\\dfrac/g, "\\frac").replace(/\\lg/g, "\\log_{10}").replace(/\\pi/g, "(PI)");
  let o = "", i = 0;
  while (i < s.length) {
    const c = s[i];
    if (c === "\\") {
      const m = /^\\([a-zA-Z]+)/.exec(s.slice(i)); if (!m) throw 0; const cmd = m[1]; i += m[0].length;
      if (cmd === "frac") { const [a, i1] = arg(s, i); const [b, i2] = arg(s, i1); i = i2; const f = `((${toJS(a, vars)})/(${toJS(b, vars)}))`;
        if (/\d\s*$/.test(o) && !/\*\*\(?\s*\d+\s*$/.test(o)) { const m2 = /(\d+(?:\.\d+)?)\s*$/.exec(o); o = o.slice(0, m2.index) + `(${m2[1]}+${f})`; } else o += f; continue; } // 2\frac13 — смешанное число
      if (cmd === "sqrt") { while (s[i] === " ") i++; let n = "2"; if (s[i] === "[") { const k = s.indexOf("]", i); n = s.slice(i + 1, k); i = k + 1; } const [a, i1] = arg(s, i); i = i1; o += `ROOT(${toJS(a, vars)},${n})`; continue; }
      if (cmd === "log") { while (s[i] === " ") i++; if (s[i] !== "_") throw 0; const [b, i1] = arg(s, i + 1); i = i1; const [a, i2] = (() => { while (s[i] === " ") i++; if (s[i] === "(") { let d = 0; for (let j = i; j < s.length; j++) { if (s[j] === "(") d++; else if (s[j] === ")" && --d === 0) return [s.slice(i + 1, j), j + 1]; } throw 0; } const [p0, j0] = arg(s, i); let j = j0; while (s[j] === " ") j++; if (s[j] === "^") { const [e, j1] = arg(s, j + 1); return [`${p0}^{${e}}`, j1]; } return [p0, j0]; })(); i = i2; o += `LOG(${toJS(b, vars)},${toJS(a, vars)})`; continue; }
      if (cmd === "ln") { o += "LN"; continue; }
      if (["sin", "cos", "tg", "ctg"].includes(cmd)) { // аргумент — скобка или «атомы» до знака операции: \sin^2\dfrac{\pi}{8}, \cos 2x, \tg20^\circ
        let pw = ""; while (s[i] === " ") i++; if (s[i] === "^") { const [e, i1] = arg(s, i + 1); pw = e; i = i1; }
        while (s[i] === " ") i++; let a0 = i;
        if (s[i] === "(" && !s.startsWith("(PI)", i)) { let d = 0; for (let j = i; j < s.length; j++) { if (s[j] === "(") d++; else if (s[j] === ")" && --d === 0) { i = j + 1; break; } } }
        else for (;;) { while (s[i] === " ") i++;
          if (s.startsWith("(PI)", i)) { i += 4; continue; } if (/[0-9.a-z]/.test(s[i] || "")) { i++; continue; }
          if (s.startsWith("\\frac", i)) { const [, i1] = arg(s, i + 5); const [, i2] = arg(s, i1); i = i2; continue; }
          if (s[i] === "^") { const [, i1] = arg(s, i + 1); i = i1; continue; } break; }
        if (i === a0) throw 0; o += `(${cmd.toUpperCase()}(${toJS(s.slice(a0, i), vars)}))` + (pw ? `**(${toJS(pw, vars)})` : ""); continue; }
      throw 0;
    }
    if (c === "^") { const [a, i1] = arg(s, i + 1); if (/circ/.test(a)) { o += "*(PI/180)"; i = i1; continue; } o += `**(${toJS(a, vars)})`; i = i1; continue; }
    if (c === "{" ) { const [a, i1] = grp(s, i); o += `(${toJS(a, vars)})`; i = i1; continue; }
    if (c === ":") { o += "/"; i++; continue; }
    if (/[0-9.+\-*/() ]/.test(c)) { o += c; i++; continue; }
    if (vars.includes(c)) { o += ` ${c} `; i++; continue; }
    throw 0;
  }
  // неявное умножение: 2x, 2(…), )(, x(, )x, 2ROOT
  o = o.replace(/(\d|\))\s*(?=\(|ROOT|LOG|LN|SIN|COS|TG|CTG|[a-z])/g, "$1*").replace(/([a-z])\s+(?=\(|\d)/g, "$1*").replace(/([a-z])\s+(?=[a-z])/g, "$1*");
  return o;
}
const F = { ROOT: (a, n) => (n % 2 && a < 0 ? -Math.pow(-a, 1 / n) : Math.pow(a, 1 / n)), LOG: (b, a) => Math.log(a) / Math.log(b), LN: Math.log, SIN: Math.sin, COS: Math.cos, TG: Math.tan, CTG: (x) => 1 / Math.tan(x), PI: Math.PI };
const FN = new Map();
function evalJS(js, env = {}) { const ks = Object.keys(F).concat(Object.keys(env)), k = ks.join() + "|" + js; let f = FN.get(k); if (!f) { f = new Function(...ks, `"use strict";return (${js});`); FN.set(k, f); } return f(...Object.values(F), ...Object.values(env)); }
const num = (a) => { const s = String(a).replace(/\$/g, "").replace(/−/g, "-").replace(/\s/g, "").replace(",", "."); return /^-?\d+(\.\d+)?$/.test(s) ? +s : NaN; };
const close = (a, b, rel = 1e-6) => Math.abs(a - b) <= rel * Math.max(1, Math.abs(a), Math.abs(b));

// ---------- 2) цепочки равенств в решении ----------
function chains(id, sol) {
  for (const p of mathParts(sol)) {
    const t = p.tex; if (/\\(approx|pm|mp|in|cup|cap|infty|circ|angle|vec|overline|overrightarrow|text|begin|%|sin|cos|operatorname|log|ln|lg)|%|\\[lg]e|<|>|°|!/.test(t)) continue;
    for (const piece of t.split(/\\Rightarrow|\\Leftrightarrow|\\quad|;|\\iff/)) {
      const sides = piece.split("="); if (sides.length < 2) continue;
      const vals = sides.map((x) => { if (!/\d/.test(x)) return null; try { const js = toJS(x, ""); if (/[a-z]/i.test(js.replace(/ROOT|PI/g, ""))) return null; const v = evalJS(js); return Number.isFinite(v) ? v : null; } catch { return null; } });
      const bare = (x) => /^\s*-?\d+(\{,\}\d+)?\s*$/.test(x); // «$0=-30$» — противоречие, а не вычисление
      for (let k = 0; k + 1 < vals.length; k++) { if (vals[k] == null || vals[k + 1] == null || (bare(sides[k]) && bare(sides[k + 1]))) continue; stat.chains++;
        // округлённая запись: «=0,33» после точного значения — допускаем, если правая часть — короткая десятичная дробь и совпадает с округлением
        const r = sides[k + 1].trim(); const dec = /^-?\d+(\{,\}|[.,])(\d+)$/.exec(r);
        if (!close(vals[k], vals[k + 1]) && !(dec && Math.abs(vals[k] - vals[k + 1]) <= 0.5 * 10 ** -dec[2].length + 1e-12)) add(id, "chain", `${sides[k].trim()} = ${r}: ${+vals[k].toPrecision(10)} ≠ ${+vals[k + 1].toPrecision(10)}`, t); }
    }
  }
}

// ---------- 3) уравнения ----------
function equation(id, text, ans) {
  const m = /(?:Решите уравнение|Найдите корень уравнения|Найдите корни уравнения)\s*\$([^$]+)\$/.exec(text); if (!m) return;
  const eq = m[1].replace(/\.\s*$/, ""); const sides = eq.split("="); if (sides.length !== 2) return;
  let L, R; try { L = toJS(sides[0]); R = toJS(sides[1]); } catch { return; }
  const roots = String(ans).split(/\s*(?:;|или)\s*/).map(num); if (roots.some(isNaN)) return; stat.eqs++;
  for (const x of roots) { let a, b; try { a = evalJS(L, { x }); b = evalJS(R, { x }); } catch { return; }
    if (!(Number.isFinite(a) && Number.isFinite(b) && close(a, b, 1e-7))) add(id, "equation", `x=${x}: левая часть ${+a.toPrecision(8)}, правая ${+b.toPrecision(8)}`, eq); }
  // «укажите меньший/больший» — ищем остальные корни перебором и сверяем выбор
  const want = /меньш/.test(text) ? "min" : /больш/.test(text) ? "max" : ""; if (!want || roots.length !== 1) return;
  const g = (x) => { try { return evalJS(L, { x }) - evalJS(R, { x }); } catch { return NaN; } }; const found = [];
  for (let x = -60; x < 60; x += 0.01) { const a = g(x), b = g(x + 0.01); if (Number.isFinite(a) && Number.isFinite(b) && (a === 0 || a * b < 0) && Math.abs(a - b) < 1) found.push(x); }
  const r = roots[0]; if (found.some((x) => (want === "min" ? x < r - 0.02 : x > r + 0.02))) add(id, "equation", `есть корень ${want === "min" ? "меньше" : "больше"} ответа ${r}`, eq);
}

// ---------- 4) значение выражения ----------
function expression(id, text, ans) {
  const m = /Найдите значение выражения\s*\$([^$]+)\$/.exec(text); if (!m) return; const a = num(ans); if (isNaN(a)) return;
  const env = {}; const pm = /при\s*((?:\$[^$]+\$(?:\s*(?:и|,)\s*)?)+)/.exec(text.slice(m.index + m[0].length));
  if (pm) for (const part of pm[1].match(/\$[^$]+\$/g)) for (const asg of part.slice(1, -1).split(/,\s*(?=[a-z]\s*=)/)) { const q = /^\s*([a-z])\s*=\s*(.+)$/.exec(asg); if (!q) return; try { env[q[1]] = evalJS(toJS(q[2], "")); } catch { return; } }
  let js; try { js = toJS(m[1].replace(/\.\s*$/, ""), Object.keys(env).join("")); } catch { return; }
  let v; try { v = evalJS(js, env); } catch { return; } if (!Number.isFinite(v)) return; stat.exprs++;
  if (!close(v, a, 1e-6)) add(id, "expression", `вычислено ${+v.toPrecision(10)}, в ответе ${ans}`, m[1]);
}

// ---------- 5) клетчатая бумага ----------
function cells(id, text, ans, fig) {
  if (!fig || fig.type !== "cells" || (fig.polys || []).length !== 1 || (fig.fills || []).length || (fig.segs || []).length || (fig.circles || []).length) return;
  if (!/клетк[а-я]* \$?1\s*\\times\s*1|размером клетки \$1\\times1\$|квадрат \$1\$ м \$\\times 1\$ м/.test(text)) return;
  const P = fig.polys[0], a = num(ans); if (isNaN(a)) return;
  if (P.length >= 3 && /Найдите (его|её) площадь|Найдите площадь (участка|фигуры|треугольника|четырёхугольника|трапеции|параллелограмма|ромба)/.test(text)) { stat.cells++;
    let S = 0; for (let i = 0; i < P.length; i++) { const [x1, y1] = P[i], [x2, y2] = P[(i + 1) % P.length]; S += x1 * y2 - x2 * y1; } S = Math.abs(S) / 2;
    if (!close(S, a)) add(id, "cells", `площадь по клеткам ${S}, в ответе ${ans}`, text); }
  if (P.length === 2 && /длину отрезка/.test(text)) { stat.cells++; const d = Math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1]); if (!close(d, a)) add(id, "cells", `длина по клеткам ${d}, в ответе ${ans}`, text); }
}

// ---------- 6) ответ ----------
function answerCheck(id, ex, n, text, ans) {
  if (/вероятност/i.test(text) && !/ожидани|дисперси|во сколько раз|на сколько|наименьшее (количество|число)|сколько (раз|патрон|выстрел)/i.test(text)) { const v = num(ans); if (!isNaN(v) && (v < 0 || v > 1)) add(id, "prob", `вероятность ${ans} вне [0; 1]`, text); }
  if (!PART1(ex, n)) return; stat.ans++;
  const variants = String(ans).split(/\s+или\s+/);
  for (const v of variants) for (const typed of new Set([v, v.replace(",", "."), v.replace(/\s/g, "")]))
    if (!sameAnswer(typed, ans, { exam: ex })) add(id, "answer", `ответ «${typed}» не засчитывается проверкой ДЗ`, ans);
}

for (const it of CAT) {
  if (!MATH.has(it.exam)) continue;
  const list = it.block ? it.block.tasks.map((t) => ({ ...t, n: t.n, fig: t.fig || it.block.fig })) : [it];
  if (it.block) { texCheck(it.id, "context", it.block.context); for (const s of strings(it.block.fig)) texCheck(it.id, "fig", s); }
  list.forEach((t, j) => { const id = it.block ? `${it.id}#${j + 1}` : it.id;
    texCheck(id, "text", t.text); texCheck(id, "solution", t.solution); texCheck(id, "answer", t.answer); if (!it.block) for (const s of strings(t.fig)) texCheck(id, "fig", s);
    try { chains(id, t.solution || ""); } catch (e) { add(id, "crash", "chains " + e); }
    try { equation(id, t.text, t.answer); } catch (e) { add(id, "crash", "eq " + e); }
    try { expression(id, t.text, t.answer); } catch (e) { add(id, "crash", "expr " + e); }
    try { cells(id, t.text, t.answer, t.fig); } catch (e) { add(id, "crash", "cells " + e); }
    answerCheck(id, it.exam, it.block ? t.n : it.n, t.text, t.answer);
  });
}
fs.rmSync(process.env.DATA_DIR, { recursive: true, force: true });
const by = {}; for (const x of issues) by[x.kind] = (by[x.kind] || 0) + 1;
const js = process.argv.find((a) => a.startsWith("--json=")); if (js) fs.writeFileSync(js.slice(7), JSON.stringify(issues, null, 1));
for (const x of issues.slice(0, +(process.env.SHOW || 60))) console.log(`✗ ${x.id} [${x.kind}] ${x.msg}\n    ${x.s.replace(/\n/g, " ⏎ ")}`);
console.log("Проверено:", JSON.stringify(stat), katex ? "" : "(KaTeX не найден — формулы не проверялись)");
console.log("Замечаний:", issues.length, JSON.stringify(by));
process.exit(issues.length ? 1 : 0);
