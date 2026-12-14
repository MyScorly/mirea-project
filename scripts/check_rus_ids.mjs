#!/usr/bin/env node
// v138: проверка стабильности кодов банка по русскому — ни одно уже выданное задание не сменило код.
// Сравнивает server/src/bank/rus-catalog.json с версией из git (по умолчанию HEAD) или с файлом-снимком.
// Запуск: node scripts/check_rus_ids.mjs [git-ревизия | путь к старому rus-catalog.json]
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
const ROOT = path.resolve(new URL(".", import.meta.url).pathname, "..");
const ref = process.argv[2] || "HEAD";
const old = JSON.parse(fs.existsSync(ref) ? fs.readFileSync(ref, "utf8") : execFileSync("git", ["-C", ROOT, "show", `${ref}:server/src/bank/rus-catalog.json`], { encoding: "utf8", maxBuffer: 1 << 28 }));
const cur = new Map(JSON.parse(fs.readFileSync(path.join(ROOT, "server/src/bank/rus-catalog.json"), "utf8")).map((t) => [t.id, t]));
let moved = 0;
for (const t of old) { const c = cur.get(t.id); if (!c || c.text !== t.text || c.answer !== t.answer) { moved++; if (moved <= 10) console.log(`✗ ${t.id}: ${c ? "другое задание" : "пропало"}`); } }
console.log(`старых заданий: ${old.length}, сменили код или пропали: ${moved}; сейчас в банке: ${cur.size}`);
process.exit(moved ? 1 : 0);
