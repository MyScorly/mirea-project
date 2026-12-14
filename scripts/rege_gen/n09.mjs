// №9 — правописание корней: ряды по 3 слова, в каких рядах во всех словах пропущена безударная проверяемая /
// непроверяемая / чередующаяся гласная корня. Тип и буква каждого слова — из разметки (data09_12.mjs).
import { many, task, digits, leastUsed } from "./lib.mjs";
import { R9 } from "./data09_12.mjs";

export const parseW = (s, type) => { const [w, l, note = ""] = s.split("|"); return { w, l: l.toLowerCase(), note, type, full: w.replace("..", l.toUpperCase()) }; };
const NAME = { P: "проверяемая", N: "непроверяемая", A: "чередующаяся" };
const why = (x) => x.type === "P" ? `проверяемая, проверка: ${x.note}` : x.type === "N" ? "непроверяемая, словарное слово" : `чередующаяся: ${x.note}`;
export function gen(N) {
  const W = Object.entries(R9).flatMap(([t, arr]) => arr.map((s) => parseW(s, t)));
  return many(N, "rege9-v1", (r, i, ov) => {
    const T = ["P", "N", "A"][i % 3], k = 2 + r.int(2) + (r() < 0.15 ? 1 : 0);
    const yes = new Set(r.sample([0, 1, 2, 3, 4], k)); const rows = [];
    for (let j = 0; j < 5; j++) {
      if (yes.has(j)) rows.push(leastUsed(r, W.filter((x) => x.type === T && !rows.flat().includes(x)), 3, ov, (x) => x.w));
      else { const m = 1 + r.int(2); // 1–2 «чужих» слова в ряду-ловушке
        const own = leastUsed(r, W.filter((x) => x.type === T && !rows.flat().includes(x)), 3 - m, ov, (x) => x.w);
        const alien = leastUsed(r, W.filter((x) => x.type !== T && !rows.flat().includes(x)), m, ov, (x) => x.w);
        rows.push(r.shuffle([...own, ...alien])); }
    }
    const ans = digits([...yes].map((j) => j + 1));
    const text = `Укажите варианты ответов, в которых во всех словах одного ряда пропущена безударная ${NAME[T].toUpperCase()} гласная корня. Запишите номера ответов.\n` + rows.map((row, j) => `${j + 1}) ${row.map((x) => x.w).join(", ")}`).join("\n");
    const sol = [`Нужны ряды, где во всех трёх словах ${NAME[T]} безударная гласная корня.`, ""].concat(rows.map((row, j) => `${j + 1}) ${row.map((x) => `${x.full} — ${why(x)}`).join("; ")}. ${yes.has(j) ? "Подходит." : "Не подходит."}`));
    return { task: task(9, `Безударная ${NAME[T]} гласная корня`, text, ans, sol), keys: rows.flat().map((x) => x.w) };
  }, 4);
}
