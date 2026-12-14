// №13 — НЕ (НИ) со словами: пять предложений, в каких НЕ со словом пишется СЛИТНО / РАЗДЕЛЬНО.
import { many, task, digits, leastUsed } from "./lib.mjs";
import { S, R } from "./data13.mjs";

const word = (s, together) => { const m = s.match(/\((НЕ|НИ)\)([А-ЯЁ-]+(?: [А-ЯЁ]+(?![а-яё]))?)/); return (together ? m[1] + m[2] : m[1] + " " + m[2]).toLowerCase(); };
export function gen(N) {
  const I = [...S.map((x) => ({ x, t: true })), ...R.map((x) => ({ x, t: false }))].map((o) => { const [s, why] = o.x.split("|"); return { s, why, t: o.t }; });
  return many(N, "rege13-v1", (r, i, ov) => {
    const askT = i % 2 === 0, k = 2 + r.int(3);
    const yes = leastUsed(r, I.filter((o) => o.t === askT), k, ov, (o) => o.s), no = leastUsed(r, I.filter((o) => o.t !== askT), 5 - k, ov, (o) => o.s);
    const L = r.shuffle([...yes, ...no]);
    const ans = digits(L.map((o, j) => (o.t === askT ? j + 1 : 0)).filter(Boolean));
    const text = `Укажите варианты ответов, в которых ${L.some((o) => o.s.includes("(НИ)")) ? "НЕ (НИ)" : "НЕ"} со словом пишется ${askT ? "СЛИТНО" : "РАЗДЕЛЬНО"}. Запишите номера ответов.\n` + L.map((o, j) => `${j + 1}) ${o.s}`).join("\n");
    const sol = L.map((o, j) => `${j + 1}) «${word(o.s, o.t)}» — ${o.t ? "слитно" : "раздельно"}: ${o.why}.`);
    return { task: task(13, askT ? "НЕ (НИ) со словом пишется слитно" : "НЕ (НИ) со словом пишется раздельно", text, ans, sol), keys: L.map((o) => o.s) };
  }, 2);
}
