#!/usr/bin/env node
// v122: проверка файлов заданий по русскому (content/rus/tasks/*.json или путь к файлу): формат ответа, варианты, «Ответ:», порядок цифр
import fs from "node:fs";
const files = process.argv.slice(2);
let bad = 0, total = 0; const seen = new Map();
for (const f of files) {
  let arr; try { arr = JSON.parse(fs.readFileSync(f, "utf8")); } catch (e) { console.log(`✗ ${f}: не JSON (${e.message.slice(0, 60)})`); bad++; continue; }
  arr.forEach((t, i) => {
    total++; const tag = `${f.split("/").pop()}[${i}] ${t.exam} №${t.n}`; const err = (m) => { bad++; console.log(`✗ ${tag}: ${m}`); };
    if (!["rege", "roge"].includes(t.exam) || !(t.n >= 1)) err("экзамен/номер");
    const ans = String(t.answer || "").trim(), text = String(t.text || ""), sol = String(t.solution || "");
    if (!ans) return err("пустой ответ");
    if (/\s/.test(ans) && !/\sили\s/.test(ans) && !["сочинение", "изложение"].includes(ans)) err(`пробел в ответе «${ans}»`);
    const last = (sol.trim().split("\n").filter((x) => x.trim()).pop() || "").replace(/^\**\s*ответ\s*:?\s*/i, "").replace(/\*+$/, "").trim().toLowerCase();
    if (!["сочинение", "изложение"].includes(ans) && last !== ans.toLowerCase()) err(`«Ответ:» в разборе (${last.slice(0, 30)}) ≠ answer (${ans})`);
    const opts = (text.match(/^\s*(\d)\)/gm) || []).map((x) => x.trim()[0]);
    if (/^\d+$/.test(ans)) {
      if (opts.length && !/\(\d\)/.test(text)) { if (opts.length !== 5 && !/соответствие/i.test(text)) err(`вариантов ${opts.length}, не 5`); for (const d of ans) if (!opts.includes(d) && !/соответствие/i.test(text)) err(`цифра ${d} не среди вариантов`); if (!/соответствие/i.test(text) && (ans.length < 2 || ans.length > 4) && !/выпишите цифру|одну цифру|номер этого/i.test(text) && !/(\d)\)/.test(text.split("\n")[0] || "")) { /* 1 верный допустим для «выпишите цифру» */ } }
      const pos = (text.match(/\((\d)\)/g) || []).map((x) => x[1]); if (pos.length && !opts.length) for (const d of ans) if (!pos.includes(d)) err(`позиции (${d}) нет в тексте`);
      if (new Set(ans).size !== ans.length && !/соответствие|номер\(-а\) этого|Напишите номер/i.test(text)) err(`повтор цифры в ответе ${ans}`);
    }
    // v152: ЕГЭ №26 — ответ номер предложения («13», «15»): без ordered засчитался бы «31», «51»
    const mustOrd = (t.exam === "rege" && (t.n === 8 || t.n === 22 || t.n === 26)) || (t.exam === "roge" && t.n === 4);
    if (mustOrd && !t.ordered) err("нужен ordered: true"); if (!mustOrd && t.ordered) err("лишний ordered");
    const key = t.exam + t.n + text.replace(/\s+/g, " ").trim(); if (seen.has(key)) err(`дубль с ${seen.get(key)}`); else seen.set(key, tag);
  });
}
console.log(`${total} заданий, ошибок: ${bad}`); process.exit(bad ? 1 : 0);
