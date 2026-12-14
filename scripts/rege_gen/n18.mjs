// №18 — вводные слова и обращения. Слово в рамке выбирается из вводных или «ложновводных»; запятые — по типу слова.
import { many, task, digits, cap } from "./lib.mjs";
import { IN, NOT, FR, AP } from "./data18.mjs";

const W = [...IN.map(([w, m, t]) => ({ w, intro: true, why: `«${w}» — вводное слово (${m}), выделяется запятыми`, t })), ...NOT.map(([w, m, t]) => ({ w, intro: false, why: `«${w}» — не вводное слово (${m}), запятыми не выделяется`, t }))];
// собирает предложение из кусков; слот — объект { w, intro } ; возвращает текст с (N), полную строку и пояснения
function build(chunks) {
  let txt = "", full = "", n = 0; const pos = [], notes = [];
  const add = (s, comma, note) => { if (comma === null) { txt += s; full += s; return; } n++; txt += ` (${n}) ` + s; full += (comma ? ", " : " ") + s; pos.push({ n, comma }); if (note) notes.push(note(n)); };
  chunks.forEach((c, i) => {
    if (i === 0) { add(c.s, null); return; }
    add(c.s, c.comma, c.note);
  });
  return { txt: cap(txt.trim()), full: cap(full.trim()), pos, notes };
}
export function gen(N) {
  return many(N, "rege18-v1", (r, i) => {
    const kind = i % 4; let ch, notes = [];
    const pick = (t, pref) => { const pool = W.filter((x) => x.t.includes(t) && (pref === undefined || x.intro === pref)); return r.pick(pool); };
    if (kind === 0 || kind === 1) { // подлежащее W сказуемое (и W2 сказуемое2)
      const [s, pp, pf] = r.pick(FR), w1 = pick("p"), two = kind === 1, w2 = two ? pick("f", w1.intro ? undefined : true) : null;
      ch = [{ s }, { s: w1.w, comma: w1.intro, note: (n) => `${n}, ${n + 1} — ${w1.why}` }, { s: pp, comma: w1.intro }];
      if (two) ch.push({ s: "и", comma: false, note: (n) => `${n} — перед «и», соединяющим однородные сказуемые, запятая не ставится${w2.intro ? " (вводное слово после союза выделяется отдельно)" : ""}` }, { s: w2.w, comma: w2.intro, note: (n) => `${n}, ${n + 1} — ${w2.why}` }, { s: pf, comma: w2.intro });
      if (!w1.intro && !(w2 && w2.intro)) return null;
    } else if (kind === 2) { // W в начале предложения
      const [s, pp, pf] = r.pick(FR), fut = r() < 0.5, w1 = pick(fut ? "f" : "p", true); let w2; do { w2 = pick(fut ? "f" : "p"); } while (w2.intro && (r() < 0.6 || w2.why.split("(")[1] === w1.why.split("(")[1]));
      ch = [{ s: w1.w }, { s, comma: true, note: (n) => `${n} — ${w1.why} (в начале предложения — одна запятая после него)` }, { s: w2.w, comma: w2.intro, note: (n) => `${n}, ${n + 1} — ${w2.why}` }, { s: fut ? pf : pp, comma: w2.intro }];
    } else { // обращение
      const [a, ap, b] = r.pick(AP), w1 = pick("p");
      ch = [{ s: a }, { s: ap, comma: true, note: (n) => `${n}, ${n + 1} — «${ap}» — обращение, выделяется запятыми` }, { s: w1.w, comma: true }, { s: b, comma: w1.intro, note: (n) => `${n} — ${w1.why}` }];
    }
    const b = build(ch); const hit = b.pos.filter((p) => p.comma);
    const full = b.full.replace(/\.?$/, (m) => (/[?!]$/.test(b.full) ? "" : "."));
    const text = "Расставьте знаки препинания: укажите цифру(-ы), на месте которой(-ых) в предложении должна(-ы) стоять запятая(-ые).\n" + b.txt.replace(/([^?!.])$/, "$1.");
    return { task: task(18, "Вводные слова и обращения (цифры)", text, digits(hit.map((p) => p.n)), [`«${full}»`, ""].concat(b.notes.map((x) => x + "."))) };
  }, 99);
}
