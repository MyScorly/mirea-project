// Общий генератор №10–12: ряды слов с пропуском; ответ — ряды, где во всех словах пропущена одна и та же буква.
// Буква и правило каждого слова — из разметки; ответ вычисляется кодом.
import { many, task, digits, leastUsed } from "./lib.mjs";
import { parseW } from "./n09.mjs";

export function sameLetter({ n, list, len, seed, head, tyName, N, near }) {
  const W = list.map((s) => parseW(s, ""));
  const byL = {}; for (const x of W) (byL[x.l] = byL[x.l] || []).push(x);
  const Ls = Object.keys(byL).filter((l) => byL[l].length >= len);
  return many(N, seed, (r, i, ov) => {
    const k = 2 + r.int(2) + (r() < 0.15 ? 1 : 0), yes = new Set(r.sample([0, 1, 2, 3, 4], k)), rows = [], used = new Set();
    const take = (pool, c) => { const t = leastUsed(r, pool.filter((x) => !used.has(x.w)), c, ov, (x) => x.w); t.forEach((x) => used.add(x.w)); return t; };
    for (let j = 0; j < 5; j++) {
      if (yes.has(j)) { const L = r.pick(Ls); rows.push(take(byL[L], len)); }
      else { // ряд-ловушка: буквы из «соседней» пары (е/и, о/е, а/я…), не все одинаковые
        const L1 = r.pick(Ls), L2 = r.pick((near[L1] || Object.keys(byL)).filter((l) => l !== L1 && byL[l]));
        const a = take(byL[L1], len - 1), b = take(byL[L2], 1); rows.push(r.shuffle([...a, ...b])); }
    }
    for (const row of rows) { if (row.length !== len) return null; const same = row.every((x) => x.l === row[0].l); if (same !== yes.has(rows.indexOf(row))) return null; }
    const ans = digits([...yes].map((j) => j + 1));
    const text = head + "\n" + rows.map((row, j) => `${j + 1}) ${row.map((x) => x.w).join(", ")}`).join("\n");
    const sol = ["Восстанавливаем каждое слово и определяем пропущенную букву по правилу.", ""].concat(rows.map((row, j) => {
      const same = row.every((x) => x.l === row[0].l);
      return `${j + 1}) ${row.map((x) => `${x.full} (${x.note})`).join("; ")} — ${same ? `везде ${row[0].l.toUpperCase()}. Подходит.` : `буквы разные (${row.map((x) => x.l.toUpperCase()).join(", ")}). Не подходит.`}`;
    }));
    return { task: task(n, tyName, text, ans, sol), keys: rows.flat().map((x) => x.w) };
  }, len === 3 ? 4 : 3);
}
