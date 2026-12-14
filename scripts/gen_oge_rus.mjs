#!/usr/bin/env node
// v138: генератор банка ОГЭ по русскому (roge) из собственных размеченных коллекций content/rus/gen_oge/*.mjs.
// Формат заданий — по демоверсии, спецификации и кодификатору ОГЭ-2026 (ФИПИ); задания не копируются из открытого банка ФИПИ.
// Ответ каждого задания вычисляется кодом из разметки, разбор — по вариантам со ссылкой на правило.
// Вывод: content/rus/tasks/roge_gen_*.json (имена сортируются ПОСЛЕ прежних файлов — коды RO..-NNNN старых заданий не сдвигаются).
// Важно: новые элементы коллекций дописывать В КОНЕЦ массивов — варианты считаются от сида элемента, а не от общего счётчика.
// Запуск: node scripts/gen_oge_rus.mjs  (затем node scripts/check_rus_tasks.mjs content/rus/tasks/*.json и node scripts/build_rus.mjs)
import fs from "node:fs";
import path from "node:path";
const ROOT = path.resolve(new URL(".", import.meta.url).pathname, "..");
const G = path.join(ROOT, "content/rus/gen_oge");
const OUT = process.env.ROGE_OUT || path.join(ROOT, "content/rus/tasks");
const SRC = "own; формат — демоверсия и спецификация ОГЭ-2026 по русскому языку (ФИПИ, doc.fipi.ru)";
const die = (m) => { console.error("✗ " + m); process.exit(1); };
// v148.2: ROGE_MULT=2 — больше вариантов на элемент; первые варианты те же (счётчики попыток те же), новые отбирает scripts/gen_oge_rus_v149.mjs
const MULT = +(process.env.ROGE_MULT || 1);
let warn = 0; const W = (m) => { warn++; console.warn("! " + m); };

// ---------- сид и случайность ----------
const hash = (s) => { let h = 2166136261; for (const c of String(s)) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
function rng(seed) { let a = hash(seed); return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const shuffle = (a, r) => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const pickN = (a, n, r) => shuffle(a, r).slice(0, n);
const words = (s) => String(s).replace(/[«»"—–\-.,:;!?()]/g, " ").split(/\s+/).filter(Boolean).length;
const numText = (S) => S.map((s, i) => `(${i + 1})${s}`).join(" ");
const task = (n, tyName, text, answer, solution, extra = {}) => ({ exam: "roge", n, ty: 1, tyName, text, answer: String(answer), ordered: !!extra.ordered, solution: solution.trim() + "\n\nОтвет: " + answer, src: extra.src || SRC });
const lc = (s) => String(s).toLowerCase().replace(/ё/g, "е");

const OUTF = {}; const put = (file, t) => { (OUTF[file] = OUTF[file] || []).push(t); };
const load = async (f) => { const p = path.join(G, f); if (!fs.existsSync(p)) return null; return (await import(p)).default; };

// ---------- №2 и №3: микротекст из пяти предложений ----------
// m = { id, s: [5 предложений], b: [[номер, "основа", 1|0, "почему"]], st: [["утверждение", 1|0, "почему"]] }
function gen23(M) {
  for (const m of M) {
    if (m.s.length !== 5) die(`№2/3 ${m.id}: нужно 5 предложений`);
    for (const [k, b, ok] of m.b) { const s = lc(m.s[k - 1]); for (const w of lc(b).replace(/[,.]/g, "").split(/\s+/)) if (!new RegExp("(^|[^а-я])" + w + "([^а-я]|$)").test(s)) die(`№2 ${m.id}: слова «${w}» нет в предложении ${k}`); if (ok !== 0 && ok !== 1) die(`№2 ${m.id}: флаг`); }
    const okB = m.b.filter((x) => x[2]), noB = m.b.filter((x) => !x[2]);
    if (okB.length < 3 || noB.length < 3) die(`№2 ${m.id}: мало верных/неверных основ (${okB.length}/${noB.length})`);
    const T = numText(m.s), seen = new Set();
    for (let v = 0, tries = 0; v < (m.v2 || 3) * MULT && tries < 60 * MULT; tries++) {
      const r = rng(m.id + "#2#" + tries), nOk = 2 + Math.floor(r() * 3);
      if (nOk > okB.length || 5 - nOk > noB.length) continue;
      const opts = [...pickN(okB, nOk, r), ...pickN(noB, 5 - nOk, r)].sort((a, b) => a[0] - b[0] || (r() - 0.5));
      if (new Set(opts.map((o) => o[1] + o[0])).size < 5) continue;
      const key = opts.map((o) => o[0] + o[1]).sort().join("|"); if (seen.has(key)) continue; seen.add(key); v++;
      const ord = shuffle(opts, r);
      const ans = ord.map((o, i) => (o[2] ? i + 1 : "")).join("");
      const text = `Синтаксический анализ. Прочитайте текст.\n${T}\nУкажите варианты ответов, в которых верно выделена грамматическая основа в одном из предложений или в одной из частей сложного предложения текста. Запишите номера ответов.\n` + ord.map((o, i) => `${i + 1}) ${o[1]} (предложение ${o[0]})`).join("\n");
      const sol = ord.map((o, i) => `${i + 1}) ${o[3]} ${o[2] ? "Верно." : "Неверно."}`).join("\n\n");
      put("roge_gen_2_3.json", task(2, "Грамматическая основа (выбор верных вариантов)", text, ans, sol));
    }
    if (m.st.length < 6) die(`№3 ${m.id}: мало утверждений`);
    const okS = m.st.filter((x) => x[1]), noS = m.st.filter((x) => !x[1]); if (okS.length < 2 || noS.length < 2) die(`№3 ${m.id}: нужно ≥2 верных и ≥2 неверных`);
    const seen3 = new Set();
    for (let v = 0, tries = 0; v < (m.v3 || 3) * MULT && tries < 60 * MULT; tries++) {
      const r = rng(m.id + "#3#" + tries), nOk = 2 + Math.floor(r() * 3);
      if (nOk > okS.length || 5 - nOk > noS.length) continue;
      const opts = shuffle([...pickN(okS, nOk, r), ...pickN(noS, 5 - nOk, r)], r);
      const key = opts.map((o) => o[0]).sort().join("|"); if (seen3.has(key)) continue; seen3.add(key); v++;
      const ans = opts.map((o, i) => (o[1] ? i + 1 : "")).join("");
      const text = `Синтаксический анализ. Прочитайте текст.\n${T}\nУкажите варианты ответов, в которых дано верное утверждение. Запишите номера ответов.\n` + opts.map((o, i) => `${i + 1}) ${o[0]}`).join("\n");
      const sol = opts.map((o, i) => `${i + 1}) ${o[2]} ${o[1] ? "Верно." : "Неверно."}`).join("\n\n");
      put("roge_gen_2_3.json", task(3, "Синтаксические характеристики предложений текста", text, ans, sol));
    }
  }
}

// ---------- №4: соответствие правил и предложений ----------
// D = { rules: { код: "формулировка" }, why: { код: "как применяется" }, s: [["предложение", "код1 код2", "пояснение (необязательно)"]] }
function gen4(D, count) {
  const S = D.s.map(([t, codes, note], i) => ({ i, t, c: codes.split(/\s+/).filter(Boolean), note }));
  for (const s of S) for (const c of s.c) if (!D.rules[c]) die(`№4: нет правила ${c} («${s.t}»)`);
  const codes = Object.keys(D.rules), seen = new Set(); let made = 0;
  count *= MULT;
  for (let tries = 0; made < count && tries < count * 40; tries++) {
    const r = rng("n4#" + tries), R3 = pickN(codes, 3, r);
    const pick = R3.map((c) => shuffle(S.filter((s) => s.c.includes(c) && s.c.every((x) => x === c || !R3.includes(x))), r)[0]);
    if (pick.some((x) => !x)) continue;
    const extra = pickN(S.filter((s) => !s.c.some((x) => R3.includes(x)) && !pick.includes(s)), 2, r); if (extra.length < 2) continue;
    const key = R3.join() + "|" + pick.map((p) => p.i).join(); if (seen.has(key)) continue;
    const used = new Set(pick.map((p) => p.i)); if ([...seen].some((k) => k.split("|")[1].split(",").filter((x) => used.has(+x)).length >= 3)) continue;
    seen.add(key); made++;
    const five = shuffle([...pick, ...extra], r), ans = pick.map((p) => five.indexOf(p) + 1).join("");
    const text = `Пунктуационный анализ. Установите соответствие между пунктуационными правилами и предложениями, в которых они применяются: к каждой позиции первого столбца подберите соответствующую позицию из второго столбца.\n\nПУНКТУАЦИОННЫЕ ПРАВИЛА\n` + R3.map((c, k) => `${"АБВ"[k]}) ${D.rules[c]}`).join("\n") + `\n\nПРЕДЛОЖЕНИЯ\n` + five.map((s, k) => `${k + 1}) ${s.t}`).join("\n") + `\n\nЗапишите в ответ цифры, расположив их в порядке, соответствующем буквам.`;
    const sol = R3.map((c, k) => `${"АБВ"[k]}) ${D.why[c] || D.rules[c]} — предложение ${five.indexOf(pick[k]) + 1}${pick[k].c.length === 1 && pick[k].note ? ": " + pick[k].note : pick[k].c.length > 1 ? ` (в нём есть и другой случай: ${pick[k].c.filter((x) => x !== c).map((x) => D.short[x]).join(", ")})` : ""}.`).join("\n\n") + "\n\nЛишние: " + extra.map((s) => `${five.indexOf(s) + 1} — ${s.c.map((c) => (D.short[c] || D.rules[c]).replace(/\.$/, "")).join("; ") || "знаки препинания не нужны"}`).join("; ") + ".";
    put("roge_gen_4_5.json", task(4, "Соответствие правил и предложений", text, ans, sol, { ordered: true }));
  }
  return made;
}

// ---------- №5: расстановка запятых ----------
// D = { why: { код: "пояснение" }, themes: [[ "предложение с [+код] и [-код]", … ], …] } — «+» запятая нужна, «-» не нужна
function parse5(s) { const gaps = []; const t = s.replace(/\s*\[([+-])([^\]]+)\]\s*/g, (m, sign, code) => { gaps.push({ ok: sign === "+", code: code.trim() }); return ` (@) `; }); return { t: t.replace(/ \(@\) ([,.!?;:—])/g, " (@)$1").trim(), gaps }; }
function gen5(D, count) {
  const seen = new Set(); let made = 0;
  D.themes.forEach((th, ti) => th.forEach((s) => { for (const g of parse5(s).gaps) if (!D.why[g.code]) die(`№5: нет кода ${g.code} в «${s}»`); }));
  const per = Math.ceil(count / D.themes.length) * MULT;
  D.themes.forEach((th, ti) => {
    for (let v = 0, tries = 0; v < per && tries < 200 * MULT; tries++) {
      const r = rng("n5#" + ti + "#" + tries), k = 2 + Math.floor(r() * 2);
      const idx = pickN(th.map((_, i) => i), Math.min(k, th.length), r).sort((a, b) => a - b);
      const P = idx.map((i) => parse5(th[i])); const ng = P.reduce((s, p) => s + p.gaps.length, 0);
      if (ng < 5 || ng > 9) continue;
      const key = idx.join(); if (seen.has(ti + ":" + key)) continue;
      let no = 0; const lines = []; const out = P.map((p) => p.t.replace(/\(@\)/g, () => `(${++no})`)).join(" ");
      const flat = P.flatMap((p) => p.gaps); const ans = flat.map((g, i) => (g.ok ? i + 1 : "")).join("");
      if (ans.length < 2 || ans.length === flat.length) continue;
      seen.add(ti + ":" + key); v++; made++;
      // пояснения: соседние позиции с одним кодом и знаком — вместе
      for (let i = 0; i < flat.length; ) { let j = i; while (j + 1 < flat.length && flat[j + 1].code === flat[i].code && flat[j + 1].ok === flat[i].ok && flat[i].ok) j++; const nums = []; for (let q = i; q <= j; q++) nums.push(`(${q + 1})`); lines.push(`${nums.join(", ")} — ${flat[i].ok ? "запятая нужна" : "запятая не нужна"}: ${D.why[flat[i].code]}.`); i = j + 1; }
      put("roge_gen_4_5.json", task(5, "Расставить знаки: запятые", `Пунктуационный анализ. Расставьте знаки препинания. Укажите цифры, на месте которых должны стоять запятые.\n\n${out}`, ans, lines.join("\n\n")));
    }
  });
  return made;
}

// ---------- №6: верное объяснение написания ----------
// D = [["СЛОВО", "верное объяснение", "неверное объяснение", "почему неверно (правильное объяснение)"]]
function gen6(D, count) {
  const seen = new Set(); let made = 0;
  for (const w of D) if (w.length < 4 || !/^[А-ЯЁ\- ]+$/.test(w[0])) die(`№6: формат «${w[0]}»`);
  count *= MULT;
  for (let tries = 0; made < count && tries < count * 30; tries++) {
    const r = rng("n6#" + tries), five = pickN(D, 5, r), nOk = 2 + Math.floor(r() * 3);
    const flags = shuffle([1, 1, 1, 1, 0].map((x, i) => (i < nOk ? 1 : 0)), r);
    const key = five.map((w, i) => w[0] + flags[i]).sort().join(); if (seen.has(key)) continue;
    if ([...seen].some((k) => k.split(",").filter((x) => five.some((w) => x.startsWith(w[0]))).length >= 3)) continue;
    seen.add(key); made++;
    const ans = flags.map((f, i) => (f ? i + 1 : "")).join("");
    const text = `Орфографический анализ. Укажите варианты ответов, в которых дано верное объяснение написания выделенного слова. Запишите номера ответов.\n` + five.map((w, i) => `${i + 1}) ${w[0]} — ${flags[i] ? w[1] : w[2]}`).join("\n");
    const sol = five.map((w, i) => `${i + 1}) ${flags[i] ? w[1].replace(/^./, (c) => c.toUpperCase()) + ". Верно." : w[3] + " Неверно."}`).join("\n\n");
    put("roge_gen_6_7.json", task(6, "Верное объяснение написания", text, ans, sol));
  }
  return made;
}

// ---------- №7: пропущенные буквы в тексте ----------
// D = { notes: { "слово": "почему такая буква" }, texts: ["Текст с с[о]бой…"] } — пропуск отмечен [буква] внутри слова
function gen7(D, perText) {
  let made = 0;
  // ключи — без учёта ё; «=слово» — проверяемая гласная, «#код» — общее пояснение из D.rules
  const N0 = D.notes; D.notes = {}; for (const [k, v] of Object.entries(N0)) D.notes[lc(k)] = v.startsWith("=") ? `безударная гласная в корне проверяется ударением (${v.slice(1)})` : v.startsWith("#") ? (D.rules[v.slice(1)] || die(`№7: нет правила ${v}`)) : v;
  D.texts.forEach((txt, ti) => {
    const marks = []; txt.replace(/([А-Яа-яЁё-]*)\[([А-Яа-яЁё])\]([А-Яа-яЁё-]*)/g, (m, a, l, b) => { marks.push({ w: (a + l + b), l: l.toUpperCase() }); return m; });
    for (const m of marks) if (!D.notes[lc(m.w)]) die(`№7: нет пояснения для «${m.w}»`);
    const letters = {}; for (const m of marks) letters[m.l] = (letters[m.l] || 0) + 1;
    const cand = Object.keys(letters).filter((l) => letters[l] >= 2);
    const seen = new Set();
    for (let v = 0, tries = 0; v < perText * MULT && tries < 80 * MULT; tries++) {
      const r = rng("n7#" + ti + "#" + tries), L = cand[Math.floor(r() * cand.length)]; if (!L) break;
      const want = marks.map((m, i) => i).filter((i) => marks[i].l === L), other = marks.map((m, i) => i).filter((i) => marks[i].l !== L);
      const nY = Math.min(want.length, 2 + Math.floor(r() * 3)), nT = Math.min(9, nY + other.length);
      const chosen = new Set([...pickN(want, nY, r), ...pickN(other, nT - nY, r)]); if (chosen.size < 6) continue;
      const key = L + [...chosen].sort((a, b) => a - b).join(); if (seen.has(key)) continue; seen.add(key); v++; made++;
      let k = -1, no = 0; const gaps = [];
      const out = txt.replace(/([А-Яа-яЁё-]*)\[([А-Яа-яЁё])\]([А-Яа-яЁё-]*)/g, (m, a, l, b) => { k++; if (!chosen.has(k)) return a + l + b; no++; gaps.push({ no, w: a + l + b, l: l.toUpperCase() }); return `${a}..(${no})${b}`; });
      const ans = gaps.filter((g) => g.l === L).map((g) => g.no).join("");
      const sol = gaps.map((g) => `(${g.no}) ${g.w} — пишется ${g.l}: ${D.notes[lc(g.w)]}.`).join("\n\n") + `\n\nБуква ${L} пишется на местах: ${ans.split("").join(", ")}.`;
      put("roge_gen_6_7.json", task(7, "Пропущенные буквы в тексте", `Орфографический анализ. Вставьте пропущенные буквы. Укажите все цифры, на месте которых пишется буква ${L}.\n\n${out}`, ans, sol));
    }
  });
  return made;
}

// ---------- №8: форма слова в скобках ----------
// D = [["Предложение с (словом) в скобках.", "ответ или вариант", "правило"]]
function gen8(D) { for (const [s, a, why] of D) { if (!/\([^)]+\)/.test(s)) die(`№8: нет скобок в «${s}»`); put("roge_gen_8_9.json", task(8, "Форма слова в скобках", `Грамматические нормы (морфологические нормы). Поставьте слово, данное в скобках, в нужную форму в соответствии с нормами современного русского литературного языка. Запишите это слово.\n\n${s}`, a, why)); } return D.length; }

// ---------- №9: замена словосочетания ----------
// D = [["словосочетание", "тип: УС|СУ|УП|ПУ|СП", "ответ", "пояснение"]]  У — управление, С — согласование, П — примыкание
const LINK = { У: ["управления", "управление"], С: ["согласования", "согласование"], П: ["примыкания", "примыкание"] };
function gen9(D) {
  const seen = new Set();
  for (let [p, ty, a, head, why] of D) {
    const [from, to] = ty.split(""); if (!LINK[from] || !LINK[to]) die(`№9: тип ${ty}`);
    if (seen.has(p)) die(`№9: повтор «${p}»`); seen.add(p);
    if (!lc(p).split(" ").includes(lc(head))) die(`№9: главного слова «${head}» нет в «${p}»`);
    if (!lc(a).split(" ").includes(lc(head))) die(`№9: главного слова «${head}» нет в ответе «${a}»`);
    const parts = a.split(/\s+/); if (parts.length < 2 || parts.length > 3) die(`№9: ответ «${a}»`);
    const dep = p.split(" ").filter((w) => lc(w) !== lc(head)).join(" ");
    why = why || {
      УС: `Главное слово — «${head}», зависимое «${dep}» связано с ним управлением. При согласовании зависимое слово — прилагательное, которое ставится в тех же роде, числе и падеже, что и главное: «${a}».`,
      СУ: `В словосочетании «${p}» зависимое прилагательное «${dep}» согласуется с главным словом «${head}». При управлении зависимое слово — существительное в косвенном падеже (с предлогом или без): «${a}».`,
      УП: `Главное слово — глагол «${head}», зависимое «${dep}» — существительное с предлогом (управление). При примыкании зависимое слово неизменяемое — наречие: «${a}».`,
      ПУ: `Главное слово — глагол «${head}», зависимое «${dep}» — наречие (примыкание). При управлении зависимое слово — существительное в косвенном падеже: «${a}».`,
    }[ty] || die(`№9: нет пояснения для ${ty}`);
    const ans = `${a} или ${parts.length === 2 ? parts[1] + " " + parts[0] : [...parts.slice(1), parts[0]].join(" ")}`;
    put("roge_gen_8_9.json", task(9, `Замена словосочетания (${LINK[from][1]} → ${LINK[to][1]})`, `Синтаксический анализ. Замените словосочетание «${p}», построенное на основе ${LINK[from][0]}, синонимичным словосочетанием со связью ${LINK[to][1]}. Напишите получившееся словосочетание.`, ans, why + ` Порядок слов в ответе может быть любым.`));
  }
  return D.length;
}

// ---------- №10–13: тексты ----------
// X = { id, s: [предложения], t10: [["высказывание", 1|0, "почему (с номерами предложений)"]], t11: [["тип", [k], "фрагмент", "почему"]],
//       t12: [["вопрос", "ответ", "пояснение"]], e: [["13.1"|"13.2"|"13.3", "формулировка", "разбор/план"]] , src? }
const DEV = { метафора: "метафора", эпитет: "эпитет", сравнение: "сравнение", олицетворение: "олицетворение", фразеологизм: "фразеологизм", гипербола: "гипербола", антитеза: "антитеза (противопоставление)", "разговорная лексика": "разговорная лексика", "риторический вопрос": "риторический вопрос", "лексический повтор": "лексический повтор", "ряд однородных членов": "ряды однородных членов предложения", "восклицательное предложение": "восклицательное предложение", "вопросно-ответная форма": "вопросно-ответная форма изложения", "просторечие": "просторечное слово" };
// №11: какие «чужие» средства можно ставить в неверные варианты (чтобы неверный вариант заведомо не содержал искомого средства)
const DISTR = {
  метафора: ["сравнение", "нет"], олицетворение: ["сравнение", "нет", "фразеологизм"], эпитет: ["нет", "фразеологизм"],
  сравнение: ["метафора", "эпитет", "олицетворение", "фразеологизм", "нет"], фразеологизм: ["метафора", "эпитет", "сравнение", "олицетворение", "нет"],
  гипербола: ["сравнение", "нет", "эпитет"], антитеза: ["сравнение", "нет", "эпитет", "фразеологизм"],
};
function genText(X) {
  if (X.txt && !X.s) { const parts = X.txt.split(/\((\d+)\)/).slice(1); X.s = []; for (let i = 0; i < parts.length; i += 2) { if (+parts[i] !== X.s.length + 1) die(`${X.id}: нумерация предложений сбита на (${parts[i]})`); X.s.push(parts[i + 1].trim()); } }
  const T = numText(X.s), N = X.s.length, cite = X.src ? `\n(${X.src})` : "";
  const srcTag = X.srcTag || SRC;
  // №10
  const okS = X.t10.filter((x) => x[1]), noS = X.t10.filter((x) => !x[1]); if (okS.length < 3 || noS.length < 3) die(`№10 ${X.id}: нужно ≥3 верных и ≥3 неверных`);
  const s10 = new Set();
  for (let v = 0, tries = 0; v < 3 * MULT && tries < 60 * MULT; tries++) {
    const r = rng(X.id + "#10#" + tries), nOk = 2 + Math.floor(r() * 2), opts = shuffle([...pickN(okS, nOk, r), ...pickN(noS, 5 - nOk, r)], r);
    const key = opts.map((o) => o[0]).sort().join("|"); if (s10.has(key)) continue; s10.add(key); v++;
    put("roge_gen_text.json", task(10, "Высказывания, соответствующие содержанию текста", `Анализ содержания текста. Прочитайте текст.\n${T}${cite}\nКакие из высказываний соответствуют содержанию текста? Укажите номера ответов.\n` + opts.map((o, i) => `${i + 1}) ${o[0]}`).join("\n"), opts.map((o, i) => (o[1] ? i + 1 : "")).join(""), opts.map((o, i) => `${i + 1}) ${o[2]} ${o[1] ? "Соответствует." : "Не соответствует."}`).join("\n\n"), { src: srcTag }));
  }
  // №11
  for (const d of X.t11) { if (!DEV[d[0]] && d[0] !== "нет") die(`№11 ${X.id}: тип ${d[0]}`); for (const k of d[1]) if (!(k >= 1 && k <= N)) die(`№11 ${X.id}: предложение ${k}`); const inS = d[1].map((k) => X.s[k - 1]).join(" "); if (!lc(inS).includes(lc(d[2]).split("…")[0].trim().slice(0, 12))) die(`№11 ${X.id}: фрагмента «${d[2]}» нет в предложениях ${d[1]}`); }
  const types = [...new Set(X.t11.map((d) => d[0]))].filter((ty) => DISTR[ty] && X.t11.filter((d) => d[0] === ty).length >= 2);
  const s11 = new Set(); let v11 = 0;
  for (let tries = 0; v11 < 3 * MULT && tries < 80 * MULT; tries++) {
    const r = rng(X.id + "#11#" + tries), ty = types[tries % types.length]; if (!ty) break;
    const yes = X.t11.filter((d) => d[0] === ty), no = X.t11.filter((d) => d[0] !== ty && DISTR[ty].includes(d[0]) && !(d[4] || []).includes(ty) && !(d[4] || []).some((o) => !DISTR[ty].includes(o)) && !d[1].some((k) => yes.some((y) => y[1].includes(k))));
    const nY = Math.min(yes.length, 2 + Math.floor(r() * 2)); if (no.length < 5 - nY) continue;
    const opts = shuffle([...pickN(yes, nY, r), ...pickN(no, 5 - nY, r)], r);
    if (new Set(opts.map((o) => o[1].join())).size < 5) continue;
    const key = ty + opts.map((o) => o[2]).sort().join("|"); if (s11.has(key)) continue; s11.add(key); v11++;
    const ref = (o) => (o[1].length > 1 ? `(предложения ${o[1][0]}–${o[1][o[1].length - 1]})` : `(предложение ${o[1][0]})`);
    put("roge_gen_text.json", task(11, "Средство выразительности в предложениях текста", `Анализ средств выразительности. Прочитайте текст.\n${T}${cite}\nУкажите варианты ответов, в которых средством выразительности речи является ${ty === "ряд однородных членов" ? "ряд однородных членов предложения" : ty}. Запишите номера ответов.\n` + opts.map((o, i) => `${i + 1}) ${o[2]} ${ref(o)}`).join("\n"), opts.map((o, i) => (o[0] === ty ? i + 1 : "")).join(""), `Ищем: ${DEV[ty]}.\n\n` + opts.map((o, i) => `${i + 1}) ${o[3]} ${o[0] === ty ? "Подходит." : "Не подходит."}`).join("\n\n"), { src: srcTag }));
  }
  if (v11 < 2) W(`№11 ${X.id}: вариантов ${v11}`);
  // №12
  for (const [q, a, why] of X.t12) {
    const m = q.match(/предложени(?:и|ях) (\d+)(?:[–-](\d+))?/); if (!m) die(`№12 ${X.id}: нет номеров в «${q}»`);
    const a1 = +m[1], a2 = +(m[2] || m[1]); const rangeT = lc(X.s.slice(a1 - 1, a2).join(" "));
    for (const alt of a.split(/\s+или\s+/)) if (!rangeT.includes(lc(alt))) die(`№12 ${X.id}: ответа «${alt}» нет в предложениях ${a1}–${a2}`);
    put("roge_gen_text.json", task(12, /синоним/.test(q) ? "Найти в тексте синоним" : /антоним/.test(q) ? "Найти в тексте антоним" : /фразеологизм/.test(q) ? "Найти в тексте фразеологизм" : "Лексическое значение слова", `Лексический анализ. Прочитайте текст.\n${T}${cite}\n${q}`, a, why, { src: srcTag }));
  }
  // №13
  for (const [tp, q, plan] of X.e) {
    const name = { "13.1": "Сочинение 13.1: языковое явление в тексте", "13.2": "Сочинение 13.2: смысл фрагмента текста", "13.3": "Сочинение 13.3: вопрос о жизненной ценности" }[tp]; if (!name) die(`№13 ${X.id}: тип ${tp}`);
    put("roge_gen_text.json", { exam: "roge", n: 13, ty: 1, tyName: name, text: `Прочитайте текст.\n${T}${cite}\n\n${tp}. ${q} Напишите сочинение-рассуждение. Дайте ответ на вопрос, приведите из прочитанного текста два примера, подтверждающих Ваш ответ, и сделайте вывод. Объём сочинения должен составлять не менее 70 слов. Если сочинение представляет собой пересказанный или полностью переписанный исходный текст без каких бы то ни было комментариев, то такая работа оценивается нулём баллов. Сочинение пишите аккуратно, разборчивым почерком.`, answer: "сочинение", ordered: false, solution: plan.trim() + `\n\n**Проверьте себя по критериям.** СК1 — дан ответ на вопрос с опорой на текст; СК2 — два примера из текста с пояснением их роли; СК3 — нет логических ошибок, абзацы на месте; СК4 — есть вывод, связанный с ответом. Объём — не меньше 70 слов.\n\nОтвет: сочинение`, src: srcTag });
  }
}

// ---------- №1: изложение ----------
// I = { id, p: ["абзац 1", "абзац 2", "абзац 3"], mt: ["микротема 1", …], h: ["приём сжатия: пример"], sum: "образец сжатого изложения" }
function gen1(I) {
  for (const x of I) {
    const w = words(x.p.join(" ")); if (w < 150 || w > 185) W(`№1 ${x.id}: ${w} слов в тексте (нужно 150–180)`);
    const ws = words(x.sum); if (ws < 70) die(`№1 ${x.id}: образец ${ws} слов — меньше 70`);
    if (x.mt.length !== x.p.length) die(`№1 ${x.id}: микротем ${x.mt.length}, абзацев ${x.p.length}`);
    put("roge_gen_1.json", { exam: "roge", n: 1, ty: 1, tyName: "Сжатое изложение", text: `Прослушайте текст и напишите сжатое изложение. Учтите, что Вы должны передать главное содержание как каждой микротемы, так и всего текста в целом. Объём изложения — не менее 70 слов. Пишите изложение аккуратно, разборчивым почерком.\n\nТекст для прослушивания:\n${x.p.join("\n")}`, answer: "изложение", ordered: false, solution: `**Микротемы текста.**\n${x.mt.map((m, i) => `${i + 1}. ${m}`).join("\n")}\n\n**Приёмы сжатия:**\n${x.h.map((h) => "- " + h).join("\n")}\n\n**Пример сжатого изложения (${ws} слов):**\n${x.sum.trim()}\n\nОтвет: изложение`, src: SRC });
  }
}

// ---------- запуск ----------
const want = { 2: 0, 3: 0, 4: 90, 5: 90, 6: 90, 7: 3 };
const M23 = await load("n2_3.mjs"); if (M23) gen23(M23);
const D4 = await load("n4.mjs"); if (D4) gen4(D4, D4.count || want[4]);
const D5 = await load("n5.mjs"); if (D5) gen5(D5, D5.count || want[5]);
const D6 = await load("n6.mjs"); if (D6) gen6(D6.words, D6.count || want[6]);
const D7 = await load("n7.mjs"); if (D7) gen7(D7, D7.per || want[7]);
const D8 = await load("n8.mjs"); if (D8) gen8(D8);
const D9 = await load("n9.mjs"); if (D9) gen9(D9);
for (const f of fs.readdirSync(G).filter((f) => /^t\d+.*\.mjs$/.test(f)).sort()) { const X = await load(f); for (const x of [].concat(X)) genText(x); }
const I1 = await load("n1.mjs"); if (I1) gen1(I1);
for (const [f, arr] of Object.entries(OUTF)) fs.writeFileSync(path.join(OUT, f), JSON.stringify(arr, null, 1) + "\n");
const cnt = {}; for (const arr of Object.values(OUTF)) for (const t of arr) cnt[t.n] = (cnt[t.n] || 0) + 1;
console.log(`Сгенерировано: ${Object.entries(cnt).map(([n, c]) => "№" + n + ": " + c).join(", ")}${warn ? `; предупреждений — ${warn}` : ""}`);
