// №6 — лексические нормы: плеоназм (исключить лишнее слово) и нарушение лексической сочетаемости (заменить слово).
import { many, task } from "./lib.mjs";
import { PL, RP } from "./data06.mjs";

const clean = (s) => s.replace(/\s+/g, " ").replace(/\s+([.,!?:;])/g, "$1").replace(/^\s+/, "").replace(/^./, (c) => c.toUpperCase());
export function items() {
  const out = [];
  for (const p of PL) for (const s of p.s) {
    const m = s.match(/\[([^\]]+)\]/); if (!m) throw new Error("нет [слова]: " + s);
    const shown = s.replace(/\[([^\]]+)\]/, "$1"), fixed = clean(s.replace(/\[[^\]]+\]/, ""));
    out.push({ kind: "pl", shown, ans: m[1].toLowerCase(), sol: [`Лишнее слово — «${m[1].toLowerCase()}»: ${p.why}. Это плеоназм — речевая избыточность.`, "", `Исправленный вариант: «${fixed}»`] });
  }
  for (const p of RP) {
    const m = p.s.match(/\{([^→}]+)→([^}]+)\}/); if (!m) throw new Error("нет {…→…}: " + p.s);
    const alts = m[2].split("|"), shown = p.s.replace(m[0], m[1]);
    const isUp = /^[А-ЯЁ]/.test(m[1]); const fixed = p.s.replace(m[0], alts[0]);
    out.push({ kind: "rp", shown, ans: alts.map((a) => a.toLowerCase()).join(" или "), sol: [`Неверно употреблено слово «${m[1].toLowerCase()}»: ${p.why}.`, "", `Исправленный вариант: «${fixed}»` + (alts.length > 1 ? `\nЗасчитывается и другое верное исправление: ${alts.slice(1).join(", ")}.` : "")] });
  }
  return out;
}
export function gen(N) {
  const I = items(); let k = 0; const order = [];
  return many(N, "rege6-v1", (r) => {
    if (!order.length) { if (k++) return null; order.push(...r.shuffle(I)); }
    const x = order.pop();
    const text = x.kind === "pl"
      ? "Отредактируйте предложение: исправьте лексическую ошибку, исключив лишнее слово. Выпишите это слово.\n" + x.shown
      : "Отредактируйте предложение: исправьте лексическую ошибку, заменив неверно употреблённое слово. Запишите подобранное слово, соблюдая нормы современного русского литературного языка.\n" + x.shown;
    return { task: task(6, x.kind === "pl" ? "Лексические нормы: исключить лишнее слово" : "Лексическая сочетаемость: заменить слово", text, x.ans, x.sol) };
  }, 99, 2);
}
