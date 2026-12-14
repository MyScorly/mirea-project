// v139: выгрузка файлов всех заданий «как на экзамене» на диск — для независимой проверки на Python (content/inf/verify/files.py)
// и для ручного просмотра. Файлы строит тот же генератор, что и сервер (server/src/inf-files), по ключу fg из tasks/*_f.json.
// Запуск: node scripts/inf_files.mjs <папка> [ege_17 …]   → <папка>/ege_17_0001/17.txt, …; копии таблиц для Excel — <папка>/_xlsx/ege_03_0001/3.xlsx
import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
import { filesWithAlts } from "../server/src/inf-files/index.js";
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = process.argv[2]; if (!out) { console.error("Укажите папку"); process.exit(1); }
const only = process.argv.slice(3);
const T = path.join(ROOT, "content", "inf", "tasks"); let n = 0, bytes = 0;
for (const f of fs.readdirSync(T).filter((x) => x.endsWith("_f.json")).sort()) {
  const base = f.replace(/_f\.json$/, ""); if (only.length && !only.includes(base)) continue;
  JSON.parse(fs.readFileSync(path.join(T, f), "utf8")).forEach((t, i) => {
    const dir = path.join(out, `${base}_${String(i + 1).padStart(4, "0")}`); fs.mkdirSync(dir, { recursive: true });
    // v141: копии *.xlsx (для Excel) — в отдельной папке <папка>/_xlsx/<задание>/, рядом с заданием только файлы из JSON
    for (const x of filesWithAlts(t.fg)) {
      const d = x.alt ? path.join(out, "_xlsx", path.basename(dir)) : dir; fs.mkdirSync(d, { recursive: true });
      fs.writeFileSync(path.join(d, x.name), x.buf); n++; bytes += x.buf.length;
    }
  });
}
console.log(`файлов: ${n}, ${(bytes / 1048576).toFixed(1)} МБ → ${out}`);
