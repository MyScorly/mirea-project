// №17 — обособленные определения и обстоятельства. Порядок частей задаётся шаблоном, запятые на местах (N) — по правилам.
import { many, task, digits, cap } from "./lib.mjs";
import { B17, FIX } from "./data17.mjs";

// часть: [текст, тип]; тип: s — подлежащее, p — причастный оборот, v — сказуемое, d — деепричастный оборот, f — фразеологизм
function build(parts) {
  // запятая на стыке i|i+1 нужна, если с одной стороны обособляемый оборот (p после s, d), и не нужна иначе
  const isSep = (k) => { const [, t] = parts[k]; if (t === "d") return true; if (t === "p") return k > 0 && parts[k - 1][1] === "s"; return false; };
  let txt = cap(parts[0][0]), full = txt; const pos = [];
  for (let k = 1; k < parts.length; k++) {
    const comma = isSep(k) || isSep(k - 1);
    pos.push({ k: pos.length + 1, comma, left: parts[k - 1], right: parts[k] });
    txt += ` (${pos.length}) ` + parts[k][0]; full += (comma ? ", " : " ") + parts[k][0];
  }
  return { txt: txt + ".", full: full + ".", pos };
}
const why = (p, P) => {
  const [l, lt] = p.left, [r, rt] = p.right;
  if (lt === "p" || rt === "p") { const pp = lt === "p" ? l : r; const after = P.findIndex((x) => x[0] === pp) > 0 && P[P.findIndex((x) => x[0] === pp) - 1][1] === "s";
    if (after) return `граница причастного оборота «${pp}», стоящего после определяемого слова — обособляется, запятая`;
    if (lt === "d" || rt === "d") return `граница деепричастного оборота «${lt === "d" ? l : r}» — запятая; причастный оборот «${pp}» перед определяемым словом не обособляется`;
    return `причастный оборот «${pp}» стоит перед определяемым словом — не обособляется, запятой нет`; }
  if (lt === "d" || rt === "d") return `граница деепричастного оборота «${lt === "d" ? l : r}» — обособляется, запятая`;
  if (rt === "f") return `«${r}» — фразеологизм в роли обстоятельства образа действия, не обособляется, запятой нет`;
  return "между подлежащим и сказуемым запятая не ставится";
};
export function variants() {
  const out = [];
  for (const [s, p, v, d] of B17) {
    out.push({ key: s + "A", P: [[p, "p"], [s, "s"], [v, "v"], [d, "d"]] });
    out.push({ key: s + "B", P: [[s, "s"], [p, "p"], [v, "v"], [d, "d"]] });
    out.push({ key: s + "C", P: [[d, "d"], [p, "p"], [s, "s"], [v, "v"]] });
    out.push({ key: s + "E", P: [[p, "p"], [s, "s"], [d, "d"], [v, "v"]] });
  }
  for (const [s, v, f, d] of FIX) {
    out.push({ key: s + v + "F1", P: [[d, "d"], [s, "s"], [v, "v"], [f, "f"]] });
    out.push({ key: s + v + "F2", P: [[s, "s"], [d, "d"], [v, "v"], [f, "f"]] });
  }
  return out;
}
export function gen(N) {
  const V = variants(); const order = []; const used = new Map();
  return many(N, "rege17-v1", (r) => {
    if (!order.length) order.push(...r.shuffle(V));
    const x = order.pop(); const base = x.key.slice(0, -1); if ((used.get(base) || 0) >= 3) return null;
    const b = build(x.P); const hit = b.pos.filter((p) => p.comma); if (!hit.length) return null;
    used.set(base, (used.get(base) || 0) + 1);
    const text = "Расставьте знаки препинания: укажите цифру(-ы), на месте которой(-ых) в предложении должна(-ы) стоять запятая(-ые).\n" + b.txt;
    const sol = [`«${b.full}»`, ""].concat(b.pos.map((p) => `${p.k} — ${why(p, x.P)}.`));
    return { task: task(17, "Обособленные члены предложения (цифры)", text, digits(hit.map((p) => p.k)), sol), keys: [x.key] };
  }, 0);
}
