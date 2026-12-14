// №16 — где нужна ОДНА запятая: однородные члены с разными союзами и ССП. Число запятых считается по готовой строке.
import fs from "node:fs";
import { many, task, digits, cap } from "./lib.mjs";
import { HOM, SSP } from "./data16.mjs";

// способы соединить однородные члены: [сколько членов, сборка, пояснение]
const JOIN = [
  [2, (a) => `${a[0]} и ${a[1]}`, "однородные члены соединены одиночным союзом «и» — запятая не нужна"],
  [2, (a) => `${a[0]} или ${a[1]}`, "однородные члены соединены одиночным союзом «или» — запятая не нужна"],
  [3, (a) => `${a[0]}, ${a[1]} и ${a[2]}`, "три однородных члена: между первыми двумя бессоюзная связь (запятая), перед последним одиночный «и» — одна запятая"],
  [3, (a) => `${a[0]}, ${a[1]}, ${a[2]}`, "однородные члены без союзов — запятые между всеми, две запятые"],
  [2, (a) => `и ${a[0]}, и ${a[1]}`, "повторяющийся союз «и… и» — одна запятая перед вторым «и»"],
  [3, (a) => `и ${a[0]}, и ${a[1]}, и ${a[2]}`, "повторяющийся союз «и… и… и» — запятые перед вторым и третьим «и», две запятые"],
  [2, (a) => `как ${a[0]}, так и ${a[1]}`, "двойной союз «как… так и» — одна запятая перед «так и»"],
  [2, (a) => `не только ${a[0]}, но и ${a[1]}`, "двойной союз «не только… но и» — одна запятая перед «но и»"],
  [2, (a) => `или ${a[0]}, или ${a[1]}`, "повторяющийся союз «или… или» — одна запятая"],
  [4, (a) => `${a[0]} и ${a[1]}, ${a[2]} и ${a[3]}`, "однородные члены попарно соединены союзом «и», между парами — одна запятая"],
  [2, (a) => `не ${a[0]}, а ${a[1]}`, "противительный союз «а» — одна запятая"],
  [3, (a) => `${a[0]}, ${a[1]}, а также ${a[2]}`, "запятая между первыми членами и перед «а также» — две запятые"],
];
export function items() {
  const out = [];
  for (const h of HOM) for (const [n, f, why] of JOIN) {
    // все сочетания по порядку списка, но не больше трёх на рамку и способ
    for (let s = 0; s + n <= h.w.length && s < 2; s++) {
      const w = h.w.slice(s, s + n); const full = cap(h.f.replace("{X}", f(w)).replace(/^([А-ЯЁа-яё]+ )?/, (m) => m));
      out.push({ full, why, key: h.f + "|" + w.join("|") });
    }
  }
  for (const [c, a, b] of SSP) {
    if (c) out.push({ full: `${c} ${a} и ${b}.`, why: `сложносочинённое предложение с общим второстепенным членом «${c.toLowerCase()}» — запятая перед «и» не ставится`, key: "ssp" + a });
    else out.push({ full: `${a}, и ${b}.`, why: "сложносочинённое предложение: две грамматические основы соединены союзом «и», общего второстепенного члена нет — запятая перед «и»", key: "ssp" + a });
  }
  for (const o of out) { o.commas = (o.full.match(/,/g) || []).length; o.shown = o.full.replace(/,/g, ""); }
  return out;
}
// v141: вторая волна — естественные предложения из data16b.txt («предложение ## пояснение»), дописываются в конец
export function items2() {
  const out = [];
  for (const line of fs.readFileSync(new URL("./data16b.txt", import.meta.url), "utf8").split("\n")) {
    if (!line.trim() || line.startsWith("#")) continue; const [full, why] = line.split(" ## ").map((x) => x.trim());
    if (!full || !why || !/[.!?]$/.test(full)) throw new Error("data16b: плохая строка " + line);
    const commas = (full.match(/,/g) || []).length; const said = /одна запятая|всего одна/.test(why) ? 1 : /запят(ая|ые) не|запятых нет|не ставится|не нужна/.test(why) ? 0 : /две запятые/.test(why) ? 2 : /три запятые/.test(why) ? 3 : -1;
    if (said !== commas) throw new Error(`data16b: в пояснении ${said}, в строке ${commas} запятых: ${full}`);
    out.push({ full, why, key: "b:" + full, commas, shown: full.replace(/,/g, "") });
  }
  return out;
}
export function gen(N, N2 = 0) {
  const v1 = wave(N, items(), "rege16-v1", 1);
  if (!N2) return v1;
  const I2 = items2(); return v1.concat(wave(N2, I2, "rege16-v2", 1, v1, true));
}
function wave(N, I, seed, maxShared, prior = [], two = false) {
  return many(N, seed, (r) => {
    const k = 2 + r.int(2); const one = r.sample(I.filter((o) => o.commas === 1), k), oth = r.sample(I.filter((o) => o.commas !== 1), 5 - k);
    const L = r.shuffle([...one, ...oth]); const keys = L.map((o) => o.key);
    if (!two && new Set(L.map((o) => o.key.split("|")[0])).size < 5) return null; // одна рамка — не больше одного раза
    const ans = digits(L.map((o, j) => (o.commas === 1 ? j + 1 : 0)).filter(Boolean));
    const text = "Расставьте знаки препинания. Укажите предложения, в которых нужно поставить ОДНУ запятую. Запишите номера этих предложений.\n" + L.map((o, j) => `${j + 1}) ${o.shown}`).join("\n");
    const sol = L.map((o, j) => `${j + 1}) «${o.full}» — ${o.why}.`);
    return { task: task(16, "Одна запятая: однородные члены и ССП", text, ans, sol), keys };
  }, maxShared, 400, prior);
}
