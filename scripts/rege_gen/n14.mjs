// №14 — слитное / раздельное / дефисное написание: в каких предложениях ОБА выделенных слова пишутся СЛИТНО (РАЗДЕЛЬНО, ЧЕРЕЗ ДЕФИС).
import { many, task, digits, leastUsed } from "./lib.mjs";
import { T14 } from "./data14.mjs";

const NAME = { S: "СЛИТНО", R: "РАЗДЕЛЬНО", D: "ЧЕРЕЗ ДЕФИС" }, LOW = { S: "слитно", R: "раздельно", D: "через дефис" };
export function items() {
  return T14.map((s) => {
    const W = [...s.matchAll(/\{([^|}]+)\|([SRD])\|([^}]+)\}/g)].map((m) => ({ w: m[1], c: m[2], why: m[3] }));
    if (W.length !== 2) throw new Error("нужно два выделенных слова: " + s);
    return { s, shown: s.replace(/\{([^|}]+)\|[SRD]\|[^}]+\}/g, "$1"), W, both: W[0].c === W[1].c ? W[0].c : null };
  });
}
export function gen(N) {
  const I = items();
  return many(N, "rege14-v1", (r, i, ov) => {
    const ask = ["S", "S", "R", "S", "R", "D"][i % 6], pool = I.filter((o) => o.both === ask), k = Math.min(2 + r.int(2), pool.length);
    const yes = leastUsed(r, pool, k, ov, (o) => o.s), no = leastUsed(r, I.filter((o) => o.both !== ask && o.W.some((w) => w.c === ask)), 5 - k, ov, (o) => o.s);
    if (no.length < 5 - k) return null;
    const L = r.shuffle([...yes, ...no]);
    const ans = digits(L.map((o, j) => (o.both === ask ? j + 1 : 0)).filter(Boolean));
    const text = `Укажите варианты ответов, в которых оба выделенных слова пишутся ${NAME[ask]}. Запишите номера ответов.\n` + L.map((o, j) => `${j + 1}) ${o.shown}`).join("\n");
    const sol = L.map((o, j) => `${j + 1}) ${o.W.map((w) => `${w.why.split(" — ")[0]} — ${LOW[w.c]} (${w.why.split(" — ").slice(1).join(" — ") || "по правилу"})`).join("; ")}. ${o.both === ask ? "Подходит." : "Не подходит."}`);
    return { task: task(14, `Оба слова пишутся ${LOW[ask]}`, text, ans, sol), keys: L.map((o) => o.s) };
  }, 3);
}
