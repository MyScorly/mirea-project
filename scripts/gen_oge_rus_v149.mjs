#!/usr/bin/env node
// v148.2: дополнительные варианты ОГЭ по русскому из тех же коллекций content/rus/gen_oge.
// Прогон 1 — как раньше (ROGE_MULT=1), прогон 2 — ROGE_MULT=2. Новые задания = прогон 2 минус прогон 1;
// пишутся в content/rus/tasks/roge_gen_v149.json (имя сортируется после прежних — коды RO..-NNNN не сдвигаются).
// Запуск: node scripts/gen_oge_rus_v149.mjs
import fs from "node:fs"; import path from "node:path"; import os from "node:os"; import { execFileSync } from "node:child_process";
const ROOT = path.resolve(new URL(".", import.meta.url).pathname, "..");
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "roge-")), p1 = path.join(tmp, "p1"), p2 = path.join(tmp, "p2"); fs.mkdirSync(p1); fs.mkdirSync(p2);
const run = (out, mult) => execFileSync(process.execPath, [path.join(ROOT, "scripts/gen_oge_rus.mjs")], { env: { ...process.env, ROGE_OUT: out, ROGE_MULT: String(mult) }, stdio: ["ignore", "ignore", "inherit"] });
run(p1, 1); run(p2, 2);
const key = (t) => t.n + "|" + t.text.replace(/\s+/g, " ").trim();
const read = (d) => fs.readdirSync(d).filter((f) => f.endsWith(".json")).sort().flatMap((f) => JSON.parse(fs.readFileSync(path.join(d, f), "utf8")));
const A = read(p1), B = read(p2), have = new Set(A.map(key)), got = new Set(B.map(key));
const lost = A.filter((t) => !got.has(key(t))); if (lost.length) { console.error(`✗ прогон 2 не содержит ${lost.length} заданий прогона 1`); process.exit(1); }
const NEW = B.filter((t) => !have.has(key(t))).sort((a, b) => a.n - b.n);
fs.writeFileSync(path.join(ROOT, "content/rus/tasks/roge_gen_v149.json"), JSON.stringify(NEW, null, 1) + "\n");
const c = {}; for (const t of NEW) c[t.n] = (c[t.n] || 0) + 1; console.log("v149: новых заданий ОГЭ —", NEW.length, JSON.stringify(c));
fs.rmSync(tmp, { recursive: true, force: true });
