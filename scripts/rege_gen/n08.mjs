// №8 — соответствие: 5 типов грамматических ошибок (А–Д) и 9 предложений (5 с ошибками, 4 верных). Порядок цифр важен.
import { many, task, leastUsed } from "./lib.mjs";
import { CAT, ERR, OK } from "./data08.mjs";

const L = "АБВГД";
const head = (s) => s.toLowerCase().replace(/[^а-яё]/g, "").slice(0, 18);
export function gen(N) {
  const E = Object.entries(ERR).flatMap(([c, arr]) => arr.map((x) => { const [bad, fix] = x.split(" || "); if (!fix) throw new Error("нет исправления: " + x); return { c, bad, fix }; }));
  return many(N, "rege8-v1", (r, i, ov) => {
    const cats = r.sample(Object.keys(CAT), 5);
    const errs = cats.map((c) => leastUsed(r, E.filter((e) => e.c === c), 1, ov, (e) => e.bad)[0]);
    const bad = new Set(errs.flatMap((e) => [head(e.bad), head(e.fix)]));
    const oks = r.sample(OK.filter((s) => !bad.has(head(s))), 4);
    const S = r.shuffle([...errs.map((e) => ({ s: e.bad, e })), ...oks.map((s) => ({ s }))]);
    const num = (e) => S.findIndex((x) => x.e === e) + 1;
    const ans = errs.map(num).join("");
    const text = "Установите соответствие между грамматическими ошибками и предложениями, в которых они допущены: к каждой позиции первого столбца подберите соответствующую позицию из второго столбца. Запишите цифры в порядке, соответствующем буквам.\nГРАММАТИЧЕСКИЕ ОШИБКИ\n"
      + cats.map((c, k) => `${L[k]}) ${CAT[c].name}`).join("\n") + "\nПРЕДЛОЖЕНИЯ\n" + S.map((x, k) => `${k + 1}) ${x.s}`).join("\n");
    const sol = ["Ищем пять предложений с ошибками и определяем тип каждой.", ""]
      .concat(errs.map((e, k) => `${L[k]}) ${CAT[e.c].name[0].toUpperCase() + CAT[e.c].name.slice(1)} — предложение ${num(e)}: ${CAT[e.c].note}. Правильно: «${e.fix}»`))
      .concat(["", `Предложения ${S.map((x, k) => (x.e ? 0 : k + 1)).filter(Boolean).join(", ")} построены правильно.`]);
    return { task: task(8, "Соответствие ошибок и предложений", text, ans, sol, { ordered: true }), keys: errs.map((e) => e.bad) };
  }, 2);
}
