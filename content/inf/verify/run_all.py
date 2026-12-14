"""Проверка всего контента по информатике: ЕГЭ (vNN.py), ОГЭ (oge_vNN.py, spec_oge.json, theory/oge.json) и карточки (cards.py).

Запуск из корня проекта:
    python3 -I content/inf/verify/run_all.py            # проверить
    python3 -I content/inf/verify/run_all.py --write    # пересобрать tasks/*.json из модулей и проверить
"""
import importlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402


def check_spec_theory():
    errs = []
    spec = json.load(open(os.path.join(common.INF, "spec.json"), encoding="utf8"))
    tasks = spec["tasks"]
    if [t["n"] for t in tasks] != list(range(1, 28)):
        errs.append("spec.json: номера не 1..27")
    kinds = {"число", "два числа", "слово", "последовательность"}
    for t in tasks:
        if t["answer"] not in kinds:
            errs.append(f"spec №{t['n']}: answer {t['answer']}")
        for k in ("s", "t"):
            if not t.get(k):
                errs.append(f"spec №{t['n']}: пусто {k}")
    total = sum(t["max"] for t in tasks)
    if total != spec["maxPrimary"] or total != 29:
        errs.append(f"spec: сумма баллов {total}, maxPrimary {spec['maxPrimary']}")
    files = {t["n"] for t in tasks if t["file"]}
    if files != common.FILE_NUMS:
        errs.append(f"spec: номера с файлами {sorted(files)} ≠ {sorted(common.FILE_NUMS)}")
    th = json.load(open(os.path.join(common.INF, "theory", "ege.json"), encoding="utf8"))["inf"]
    if sorted(th, key=int) != [str(i) for i in range(1, 28)]:
        errs.append("theory: номера не 1..27")
    for n, v in th.items():
        if not isinstance(v.get("rule"), str) or len(v["rule"]) < 200:
            errs.append(f"theory №{n}: короткое rule")
        for k in ("algo", "traps", "memo"):
            if not isinstance(v.get(k), list) or not v[k] or not all(isinstance(x, str) and x for x in v[k]):
                errs.append(f"theory №{n}: {k} должен быть непустым массивом строк")
        if v["rule"].count("```") % 2:
            errs.append(f"theory №{n}: незакрытый блок кода")
        # фрагменты кода из справочника (кроме читающих файлы) должны выполняться без ошибок
        for code in re.findall(r"```python\n(.*?)```", v["rule"], re.S):
            if "open(" in code:
                continue
            try:
                common.run_code(code)
            except Exception as e:  # noqa: BLE001
                errs.append(f"theory №{n}: фрагмент кода падает ({type(e).__name__}: {e})")
    print(f"spec.json: 27 номеров, сумма баллов {total}; theory: {len(th)} номеров —", "OK" if not errs else "ОШИБКИ")
    for e in errs:
        print("   ✗", e)
    return errs


def check_oge_spec_theory():
    errs = []
    spec = json.load(open(os.path.join(common.INF, "spec_oge.json"), encoding="utf8"))
    tasks = spec["tasks"]
    if [t["n"] for t in tasks] != list(range(1, 17)):
        errs.append("spec_oge.json: номера не 1..16")
    total = sum(t["max"] for t in tasks)
    if total != spec["maxPrimary"] or total != 21:
        errs.append(f"spec_oge: сумма баллов {total}, maxPrimary {spec['maxPrimary']}")
    if [t["n"] for t in tasks if t["part"] == 1] != list(range(1, 13)):
        errs.append("spec_oge: часть 1 должна быть №1–12")
    for t in tasks:
        for k in ("s", "t", "answer", "level"):
            if not t.get(k):
                errs.append(f"spec_oge №{t['n']}: пусто {k}")
    th = json.load(open(os.path.join(common.INF, "theory", "oge.json"), encoding="utf8"))["inf"]
    if sorted(th, key=int) != [str(i) for i in range(1, 17)]:
        errs.append("theory/oge: номера не 1..16")
    for n, v in th.items():
        if not isinstance(v.get("rule"), str) or len(v["rule"]) < 200:
            errs.append(f"theory/oge №{n}: короткое rule")
        for k in ("algo", "traps", "memo"):
            if not isinstance(v.get(k), list) or not v[k] or not all(isinstance(x, str) and x for x in v[k]):
                errs.append(f"theory/oge №{n}: {k} должен быть непустым массивом строк")
        if v["rule"].count("```") % 2:
            errs.append(f"theory/oge №{n}: незакрытый блок кода")
        for code in re.findall(r"```python\n(.*?)```", v["rule"], re.S):
            try:
                common.run_code(code)
            except Exception as e:  # noqa: BLE001
                errs.append(f"theory/oge №{n}: фрагмент кода падает ({type(e).__name__}: {e})")
    print(f"spec_oge.json: 16 номеров, сумма баллов {total}; theory/oge: {len(th)} номеров —", "OK" if not errs else "ОШИБКИ")
    for e in errs:
        print("   ✗", e)
    return errs


def main():
    total, bad = 0, []
    for n in range(1, 28):
        name = f"v{n:02d}"
        if not os.path.exists(os.path.join(common.HERE, name + ".py")):
            bad.append(f"нет модуля {name}.py")
            print(f"№{n:2d}: нет модуля")
            continue
        mod = importlib.import_module(name)
        if "--write" in sys.argv:
            arr = common.build(mod)
            with open(common.path_for(n), "w", encoding="utf8") as f:
                json.dump(arr, f, ensure_ascii=False, indent=1)
                f.write("\n")
        cnt, errs = common.verify(mod)
        total += cnt
        bad += errs
    bad += check_spec_theory()
    # ОГЭ: oge_v01 … oge_v16
    oge = 0
    for n in range(1, 17):
        name = f"oge_v{n:02d}"
        if not os.path.exists(os.path.join(common.HERE, name + ".py")):
            bad.append(f"нет модуля {name}.py")
            print(f"ОГЭ №{n:2d}: нет модуля")
            continue
        mod = importlib.import_module(name)
        if "--write" in sys.argv:
            arr = common.build(mod)
            with open(common.path_for(n, "oge"), "w", encoding="utf8") as f:
                json.dump(arr, f, ensure_ascii=False, indent=1)
                f.write("\n")
        cnt, errs = common.verify(mod)
        oge += cnt
        bad += errs
    bad += check_oge_spec_theory()
    import cards  # noqa: E402
    bad += cards.main()
    # v139: задания с файлами «как на экзамене» (tasks/*_f.json): файлы читаются заново и решаются независимо
    import files  # noqa: E402
    nf, ef = files.main()
    bad += ef
    print(f"\nИтого заданий: ЕГЭ {total}, ОГЭ {oge}, с файлами {nf}; ошибок: {len(bad)}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
