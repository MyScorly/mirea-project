// Общие помощники генераторов ЕГЭ по русскому (scripts/rege_gen): детерминированный ГПСЧ, перемешивание,
// отбор наборов без почти-повторов, оформление задания в формате банка (exam/n/ty/tyName/text/answer/solution/src).
import fs from "node:fs";
import path from "node:path";
export const ROOT = path.resolve(new URL(".", import.meta.url).pathname, "../..");

// mulberry32 — один и тот же seed даёт одни и те же задания (коды заданий позиционные, порядок должен быть стабильным)
export function rng(seed) {
  let a = typeof seed === "string" ? [...seed].reduce((h, c) => (Math.imul(h ^ c.charCodeAt(0), 2654435761) >>> 0), 1779033703) : seed >>> 0;
  const r = () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  r.int = (n) => Math.floor(r() * n);
  r.pick = (arr) => arr[Math.floor(r() * arr.length)];
  r.shuffle = (arr) => { const b = arr.slice(); for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };
  r.sample = (arr, k) => r.shuffle(arr).slice(0, k);
  return r;
}

// Учёт «почти-повторов»: два задания одного номера не должны делить больше maxShared элементов (слов, предложений)
export class Overlap {
  constructor(maxShared) { this.max = maxShared; this.sets = []; this.use = new Map(); }
  ok(keys) { const s = new Set(keys); for (const t of this.sets) { let c = 0; for (const k of t) if (s.has(k) && ++c > this.max) return false; } return true; }
  add(keys) { this.sets.push(new Set(keys)); for (const k of keys) this.use.set(k, (this.use.get(k) || 0) + 1); }
  used(k) { return this.use.get(k) || 0; }
}

// k элементов с наименьшим числом использований (равномерное покрытие списка), при равенстве — случайно
export function leastUsed(r, pool, k, ov, keyOf = (x) => x) {
  const sh = r.shuffle(pool).map((x, i) => [x, ov.used(keyOf(x)) + r() * 0.9]);
  sh.sort((a, b) => a[1] - b[1]);
  return sh.slice(0, k).map((x) => x[0]);
}

export const norm = (s) => String(s).replace(/\s+/g, " ").trim();
export const SRC = "own · по формату КИМ ЕГЭ-2026 (ФИПИ: демоверсия, спецификация, кодификатор; doc.fipi.ru)";

// тексты существующих заданий (для отсева повторов с уже имеющимся банком)
export function existingTexts() {
  const dir = path.join(ROOT, "content/rus/tasks"); const out = new Set();
  for (const f of fs.readdirSync(dir)) { if (!f.endsWith(".json") || f.startsWith("rege_gen_")) continue; for (const t of JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"))) out.add(t.exam + t.n + norm(t.text)); }
  return out;
}

export function task(n, tyName, text, answer, solutionLines, extra = {}) {
  const sol = (Array.isArray(solutionLines) ? solutionLines.join("\n") : solutionLines).trim() + "\n\nОтвет: " + answer;
  return { exam: "rege", n, ty: extra.ty || 1, tyName, text: text.trim(), answer: String(answer), ordered: !!extra.ordered, solution: sol, src: extra.src || SRC };
}

// сколько верных вариантов из 5: 2–4 (как в КИМ — «укажите варианты ответов»)
export const nCorrect = (r) => 2 + r.int(3);
export const digits = (arr) => arr.slice().sort((a, b) => a - b).join("");
export const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
export const VOW = "аеёиоуыэюяАЕЁИОУЫЭЮЯ";

// Генерация N заданий с повторными попытками: make(r, i) → { task, keys } | null
// prior — уже выданные задания этого номера (вторая волна генерации не повторяет первую)
export function many(N, seed, make, maxShared, tries = 400, prior = []) {
  // v148.2: «третья волна» — run.mjs задаёт суффикс зерна и уже готовые задания номера (globalThis.__V149)
  const V = globalThis.__V149; if (V) { seed += V.salt; prior = prior.concat(V.prior || []); }
  const r = rng(seed), ov = new Overlap(maxShared), ex = existingTexts(), out = [], seen = new Set(prior.map((t) => "rege" + t.n + norm(t.text)));
  for (let i = 0; out.length < N && i < N * tries; i++) {
    const res = make(r, out.length, ov); if (!res) continue;
    const k = "rege" + res.task.n + norm(res.task.text); if (ex.has(k) || seen.has(k)) continue;
    if (res.keys && !ov.ok(res.keys)) continue;
    if (res.keys) ov.add(res.keys); seen.add(k); out.push(res.task);
  }
  if (out.length < N) console.warn(`! seed ${seed}: получилось ${out.length} из ${N}`);
  return out;
}
