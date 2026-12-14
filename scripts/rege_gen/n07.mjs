// №7 — морфологические нормы: пять выделенных слов, в одном ошибка в образовании формы; ответ — верная форма.
import { many, task } from "./lib.mjs";
import { IT } from "./data07.mjs";

export function items() {
  return IT.map(([p, rule]) => { const m = p.match(/\{([^|}]+)\|([^}]+)\}/); if (!m) throw new Error("нет {…|…}: " + p);
    return { p, ok: m[1], bad: m[2], rule, show: (f) => p.replace(m[0], f.toUpperCase()), key: rule.replace(/:.*$/, ""), cat: /родительном падеже множ/.test(rule) ? "gp" : /именительном падеже множ/.test(rule) ? "np" : /числительн|обоих|обе/.test(rule) ? "num" : /степен/.test(rule) ? "deg" : /-ну-/.test(rule) ? "nu" : "x" }; });
}
export function gen(N) {
  const I = items(); const order = [];
  return many(N, "rege7-v1", (r) => {
    if (!order.length) order.push(...r.shuffle(I));
    const e = order.pop(); const pick = [];
    for (const x of r.shuffle(I)) { if (pick.length === 4) break; if (x !== e && x.key !== e.key && pick.every((y) => y.key !== x.key) && [e, ...pick].filter((y) => y.cat === x.cat).length < 2) pick.push(x); }
    const L = r.shuffle([e, ...pick]);
    const text = "В одном из выделенных ниже слов допущена ошибка в образовании формы слова. Исправьте ошибку и запишите слово правильно.\n" + L.map((x) => x.show(x === e ? x.bad : x.ok)).join("\n");
    const sol = L.map((x) => x === e ? `- ${x.show(x.bad)} — ошибка: ${x.rule}. Правильно: ${x.ok}.` : `- ${x.show(x.ok)} — верно: ${x.rule}.`);
    return { task: task(7, "Грамматические нормы: форма слова", text, e.ok.toLowerCase(), sol), keys: L.map((x) => x.p) };
  }, 2);
}
