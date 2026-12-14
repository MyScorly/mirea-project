// v141: ОГЭ №25 — свои геометрические задачи повышенной сложности. Числа подобраны так, чтобы ответ был «хорошим»;
// ответ считается по формуле из решения и независимо — измерением на построенном по координатам чертеже.
import { P, fix, num, tx, fin, same, ok, spread } from "./lib.mjs";

const D = (u) => (u * Math.PI) / 180;
const TRIPLES = [[3, 4, 5], [5, 12, 13], [8, 15, 17], [7, 24, 25], [20, 21, 29], [9, 40, 41], [12, 35, 37]];
const HERON = [[13, 14, 15, 84], [5, 5, 6, 12], [5, 5, 8, 12], [10, 13, 13, 60], [9, 10, 17, 36], [7, 15, 20, 42], [11, 13, 20, 66], [13, 20, 21, 126], [10, 17, 21, 84], [17, 25, 28, 210], [12, 17, 25, 90], [15, 34, 35, 252], [25, 29, 36, 360], [4, 13, 15, 24]];
const sq = (x) => x * x;
const isSq = (n) => Number.isInteger(Math.sqrt(n));
// корень в ответе: k√m
function surd(v2) { // v2 — квадрат ответа (целое)
  let k = 1, m = v2; for (let d = 2; d * d <= m; d++) while (m % (d * d) === 0) { m /= d * d; k *= d; }
  return m === 1 ? { a: String(k), t: tx(k) } : { a: `$${k === 1 ? "" : k}\\sqrt{${m}}$`, t: `${k === 1 ? "" : k}\\sqrt{${m}}` };
}
const ans = (x) => ({ a: num(fix(x)), t: tx(fix(x)) });
const tri = (o) => ({ type: "plane", ...o });
const r4 = (pts) => { const q = {}; for (const k in pts) q[k] = [+pts[k][0].toFixed(4), +pts[k][1].toFixed(4)]; return q; };

export const T25 = [
  // 1. Трапеция: биссектрисы углов при боковой стороне
  { ty: 17, tyName: "Трапеции", make(R) {
    const [p, q, c] = R.pick(TRIPLES.slice(0, 4)), k = R.pick([1, 2, 3]); const af = p * k, bf = q * k, ab = c * k; const sw = R.chance(0.5); const AF = sw ? bf : af, BF = sw ? af : bf;
    const al = Math.atan2(BF, AF), A = [0, 0], B = [ab * Math.cos(2 * al), ab * Math.sin(2 * al)], F = [AF * Math.cos(al), AF * Math.sin(al)]; const Dd = [Math.max(B[0], 0) + ab * 1.3, 0], C = [B[0] + ab * 0.6, B[1]];
    same(P.len(B, F), BF, "BF"); same(P.angle(A, F, B), 90, "угол AFB"); same(P.len(A, B), ab, "AB");
    return { ans: ans(ab), text: `Биссектрисы углов $A$ и $B$ при боковой стороне $AB$ трапеции $ABCD$ пересекаются в точке $F$. Найдите $AB$, если $AF=${AF}$, $BF=${BF}$.`,
      sol: `Углы $A$ и $B$ трапеции — односторонние при параллельных прямых $AD$ и $BC$ и секущей $AB$, поэтому $\\angle A+\\angle B=180^\\circ$.\nБиссектрисы делят их пополам: $\\angle FAB+\\angle FBA=90^\\circ$, значит, $\\angle AFB=90^\\circ$.\nИз прямоугольного треугольника $AFB$ по теореме Пифагора: $AB=\\sqrt{AF^2+BF^2}=\\sqrt{${AF}^2+${BF}^2}=\\sqrt{${AF * AF + BF * BF}}=${ab}$.`,
      fig: tri({ pts: r4({ A, B, C, D: Dd, F }), polys: [["A", "B", "C", "D"]], segs: [["A", "F"], ["B", "F"]] }) }; } },
  // 2. Равнобедренная трапеция с перпендикулярными диагоналями
  { ty: 17, tyName: "Трапеции", make(R) {
    const b = R.int(2, 8), a = b + 2 * R.int(2, 6); const h = (a + b) / 2, S = h * h; const A = [0, 0], Dd = [a, 0], B = [(a - b) / 2, h], C = [(a + b) / 2, h], O = P.inter(A, C, B, Dd);
    same(P.angle(A, O, B), 90, "диагонали перпендикулярны"); same(P.area([A, B, C, Dd]), S, "площадь");
    return { ans: ans(S), text: `Диагонали равнобедренной трапеции перпендикулярны, а её основания равны $${a}$ и $${b}$. Найдите площадь трапеции.`,
      sol: `Пусть $ABCD$ — трапеция с основаниями $AD=${a}$ и $BC=${b}$, $O$ — точка пересечения диагоналей. Трапеция равнобедренная, поэтому $\\angle OAD=\\angle ODA$ и $\\angle OBC=\\angle OCB$, а так как $\\angle AOD=90^\\circ$, эти углы равны $45^\\circ$.\nПроведём через $O$ высоту $MN$ ($M\\in BC$, $N\\in AD$). Треугольники $AOD$ и $BOC$ — равнобедренные прямоугольные, их высоты равны половинам гипотенуз: $ON=\\dfrac{${a}}{2}$, $OM=\\dfrac{${b}}{2}$.\nВысота трапеции $h=\\dfrac{${a}+${b}}{2}=${tx(h)}$, площадь $S=\\dfrac{${a}+${b}}{2}\\cdot h=${tx(h)}\\cdot${tx(h)}=${tx(S)}$.`,
      fig: tri({ pts: r4({ A, B, C, D: Dd, O }), polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"]], angles: [{ at: "O", from: "C", to: "D", right: true }] }) }; } },
  // 3. Равнобедренная трапеция, описанная около окружности
  { ty: 17, tyName: "Трапеции", make(R) {
    let a, b; for (let t = 0; t < 50; t++) { b = R.int(2, 12); a = R.int(b + 2, 32); if (isSq(a * b) && (a + b) % 2 === 0) break; a = 0; } if (!a) return null;
    const r = Math.sqrt(a * b) / 2, h = 2 * r, S = ((a + b) / 2) * h, ask = R.pick(["r", "S"]); const A = [0, 0], Dd = [a, 0], B = [(a - b) / 2, h], C = [(a + b) / 2, h], O = [a / 2, r];
    same(P.dist(O, A, B), r, "касание боковой"); same(P.len(A, B), (a + b) / 2, "боковая");
    const res = ask === "r" ? ans(r) : ans(S);
    return { ans: res, text: `Равнобедренная трапеция с основаниями $${a}$ и $${b}$ описана около окружности. Найдите ${ask === "r" ? "радиус этой окружности" : "площадь трапеции"}.`,
      sol: `В четырёхугольник, описанный около окружности, суммы противоположных сторон равны: $2c=${a}+${b}$, где $c$ — боковая сторона, поэтому $c=${tx((a + b) / 2)}$.\nОпустим высоту $BH$ на большее основание: $AH=\\dfrac{${a}-${b}}{2}=${tx((a - b) / 2)}$. По теореме Пифагора $BH=\\sqrt{${tx((a + b) / 2)}^2-${tx((a - b) / 2)}^2}=\\sqrt{${tx(h * h)}}=${tx(h)}$.\n${ask === "r" ? `Высота трапеции равна диаметру вписанной окружности, поэтому $r=\\dfrac{${tx(h)}}{2}=${tx(r)}$.` : `Площадь: $S=\\dfrac{${a}+${b}}{2}\\cdot${tx(h)}=${tx(S)}$.`}`,
      fig: tri({ pts: r4({ A, B, C, D: Dd, O }), polys: [["A", "B", "C", "D"]], circles: [{ c: "O", r: +r.toFixed(4) }] }) }; } },
  // 4. Общая внешняя касательная двух касающихся окружностей
  { ty: 22, tyName: "Окружности", make(R) {
    let r1, r2; for (let t = 0; t < 60; t++) { r1 = R.int(2, 16); r2 = R.int(r1 + 1, 4 * r1); if (isSq(r1 * r2)) break; r1 = 0; } if (!r1) return null;
    const L = 2 * Math.sqrt(r1 * r2); const O1 = [0, r1], O2 = [L, r2], A = [0, 0], B = [L, 0]; same(P.len(O1, O2), r1 + r2, "касание");
    return { ans: ans(L), text: `Окружности радиусов $${r1}$ и $${r2}$ касаются внешним образом. Прямая касается первой окружности в точке $A$, а второй — в точке $B$. Найдите $AB$.`,
      sol: `Пусть $O_1$ и $O_2$ — центры окружностей. Радиусы в точки касания перпендикулярны касательной: $O_1A\\perp AB$, $O_2B\\perp AB$, значит, $O_1A\\parallel O_2B$, и $ABO_2O_1$ — прямоугольная трапеция.\nОкружности касаются внешним образом: $O_1O_2=${r1}+${r2}=${r1 + r2}$. Опустим из $O_1$ перпендикуляр $O_1H$ на $O_2B$: $O_2H=${r2}-${r1}=${r2 - r1}$, $O_1H=AB$.\nПо теореме Пифагора $AB=\\sqrt{${r1 + r2}^2-${r2 - r1}^2}=\\sqrt{${sq(r1 + r2) - sq(r2 - r1)}}=${tx(L)}$.`,
      fig: tri({ pts: r4({ "O₁": O1, "O₂": O2, A, B }), circles: [{ c: "O₁", r: r1 }, { c: "O₂", r: r2 }], segs: [["A", "B"], ["O₁", "O₂"]], dashed: [["O₁", "A"], ["O₂", "B"]] }) }; } },
  // 5. Общая внутренняя касательная
  { ty: 22, tyName: "Окружности", make(R) {
    const [p, q, c] = R.pick(TRIPLES.slice(0, 4)), k = R.pick([1, 2, 3]); const s = p * k, d = c * k, L = q * k; if (s < 3) return null; const r1 = R.int(1, s - 1), r2 = s - r1; if (r1 === r2) return null;
    // O1 = (0,0), O2 = (d,0); касательная пересекает O1O2 в точке M, делящей в отношении r1:r2
    const M = [(d * r1) / s, 0], ang = Math.asin(r1 / ((d * r1) / s)); const u = [Math.cos(ang), Math.sin(ang)]; const A = P.foot([0, 0], M, P.add(M, u)), B = P.foot([d, 0], M, P.add(M, u));
    same(P.len([0, 0], A), r1, "касание 1"); same(P.len([d, 0], B), r2, "касание 2"); same(P.len(A, B), L, "длина касательной");
    return { ans: ans(L), text: `Расстояние между центрами окружностей радиусов $${r1}$ и $${r2}$ равно $${d}$. Прямая касается обеих окружностей в точках $A$ и $B$ и пересекает отрезок, соединяющий их центры. Найдите $AB$.`,
      sol: `Пусть $O_1$, $O_2$ — центры, касательная пересекает $O_1O_2$ в точке $M$. Радиусы $O_1A$ и $O_2B$ перпендикулярны $AB$, поэтому $O_1A\\parallel O_2B$.\nПеренесём отрезок $AB$ параллельно на вектор $\\overrightarrow{AO_1}$: получим отрезок $O_1K$, $O_1K\\parallel AB$, $O_1K=AB$, а $K$ лежит на продолжении $O_2B$ за точку $B$, $O_2K=${r1}+${r2}=${s}$.\nТреугольник $O_1KO_2$ прямоугольный ($\\angle K=90^\\circ$): $AB=O_1K=\\sqrt{${d}^2-${s}^2}=\\sqrt{${d * d - s * s}}=${tx(L)}$.`,
      fig: tri({ pts: r4({ "O₁": [0, 0], "O₂": [d, 0], A, B, M }), circles: [{ c: "O₁", r: r1 }, { c: "O₂", r: r2 }], segs: [["A", "B"], ["O₁", "O₂"]], dashed: [["O₁", "A"], ["O₂", "B"]] }) }; } },
  // 6. Две параллельные хорды по разные стороны от центра
  { ty: 22, tyName: "Окружности", make(R) {
    const pairs = []; for (const [p, q, c] of TRIPLES.slice(0, 5)) for (const k of [1, 2, 3]) pairs.push([p * k, q * k, c * k]);
    const Rr = R.pick([5, 10, 13, 15, 17, 25, 26]); const legs = pairs.filter((t) => t[2] === Rr); if (legs.length < 1) return null; const [x1, a1] = R.shuffle(legs[0].slice(0, 2)); const t2 = R.pick(legs); const [x2, a2] = R.shuffle(t2.slice(0, 2)); if (a1 === a2) return null;
    const dist = x1 + x2; const O = [0, 0], A = [-a1, x1], B = [a1, x1], C = [-a2, -x2], Dd = [a2, -x2]; same(P.len(O, A), Rr, "радиус"); same(P.len(O, C), Rr, "радиус 2");
    return { ans: ans(Rr), text: `Хорды $AB$ и $CD$ окружности параллельны, центр окружности лежит между ними. Найдите радиус окружности, если $AB=${2 * a1}$, $CD=${2 * a2}$, а расстояние между хордами равно $${dist}$.`,
      sol: `Пусть $O$ — центр, $OK\\perp AB$, $OM\\perp CD$; точки $K$, $O$, $M$ лежат на одной прямой, $KM=${dist}$. Перпендикуляр из центра делит хорду пополам: $AK=${a1}$, $CM=${a2}$.\nПусть $OK=x$, тогда $OM=${dist}-x$. Из прямоугольных треугольников $OKA$ и $OMC$: $R^2=x^2+${a1}^2=(${dist}-x)^2+${a2}^2$.\n$x^2+${a1 * a1}=${dist * dist}-${2 * dist}x+x^2+${a2 * a2}$, откуда $${2 * dist}x=${dist * dist + a2 * a2 - a1 * a1}$, $x=${x1}$.\n$R=\\sqrt{${x1}^2+${a1}^2}=\\sqrt{${x1 * x1 + a1 * a1}}=${Rr}$.`,
      fig: tri({ pts: r4({ O, A, B, C, D: Dd }), circles: [{ c: "O", r: Rr }], segs: [["A", "B"], ["C", "D"]], dashed: [["O", "A"], ["O", "C"]] }) }; } },
  // 7. Прямоугольный треугольник: высота делит гипотенузу на отрезки
  { ty: 20, tyName: "Прямоугольные треугольники", make(R) {
    let p, q; for (let t = 0; t < 80; t++) { p = R.int(1, 16); q = R.int(p + 1, 36); if (isSq(p * q)) break; p = 0; } if (!p) return null;
    const h = Math.sqrt(p * q), c = p + q, S = (c * h) / 2, ask = R.pick(["S", "h", "leg"]); const A = [0, 0], B = [c, 0], H = [p, 0], C = [p, h]; same(P.angle(A, C, B), 90, "прямой угол");
    const leg2 = p * c; const res = ask === "S" ? ans(S) : ask === "h" ? ans(h) : surd(leg2);
    return { ans: res, text: `Высота $CH$ прямоугольного треугольника $ABC$, проведённая из вершины прямого угла, делит гипотенузу на отрезки $AH=${p}$ и $BH=${q}$. Найдите ${ask === "S" ? "площадь треугольника $ABC$" : ask === "h" ? "$CH$" : "катет $AC$"}.`,
      sol: `$\\angle ACH=90^\\circ-\\angle A=\\angle B$, поэтому прямоугольные треугольники $ACH$ и $CBH$ подобны, и $\\dfrac{AH}{CH}=\\dfrac{CH}{BH}$, $CH^2=AH\\cdot BH=${p}\\cdot${q}=${p * q}$, $CH=${tx(h)}$.\n${ask === "S" ? `$AB=${p}+${q}=${c}$, $S=\\dfrac12\\cdot AB\\cdot CH=\\dfrac12\\cdot${c}\\cdot${tx(h)}=${tx(S)}$.` : ask === "h" ? "" : `Из прямоугольного треугольника $ACH$: $AC=\\sqrt{AH^2+CH^2}=\\sqrt{${p * p}+${p * q}}=\\sqrt{${leg2}}=${res.t}$.`}`.replace(/\n$/, ""),
      fig: tri({ pts: r4({ A, B, C, H }), polys: [["A", "B", "C"]], segs: [["C", "H"]], angles: [{ at: "C", from: "A", to: "B", right: true }, { at: "H", from: "C", to: "B", right: true }] }) }; } },
  // 8. Треугольник по трём сторонам: радиусы, высота
  { ty: 19, tyName: "Треугольники", make(R) {
    const [a0, b0, c0, S0] = R.pick(HERON), k = R.pick([1, 1, 2]); const [a, b, c] = R.shuffle([a0 * k, b0 * k, c0 * k]), S = S0 * k * k, p = (a + b + c) / 2;
    const Rr = (a * b * c) / (4 * S), r = S / p, hc = (2 * S) / c; const ask = R.pick(["R", "r", "h"]); const v = ask === "R" ? Rr : ask === "r" ? r : hc; if (!fin(v, 3)) return null;
    // A, B на оси, C по сторонам: AB=c, BC=a, AC=b
    const x = (b * b + c * c - a * a) / (2 * c), A = [0, 0], B = [c, 0], C = [x, Math.sqrt(b * b - x * x)]; same(P.area([A, B, C]), S, "площадь по Герону"); same(P.len(B, C), a, "BC");
    if (ask === "R") same(P.circum(A, B, C).r, Rr, "R"); if (ask === "r") same(P.incircle(A, B, C).r, r, "r"); const Hh = P.foot(C, A, B);
    const her = `Полупериметр $p=\\dfrac{${a}+${b}+${c}}{2}=${tx(p)}$. По формуле Герона $S=\\sqrt{${tx(p)}\\cdot${tx(p - a)}\\cdot${tx(p - b)}\\cdot${tx(p - c)}}=\\sqrt{${tx(p * (p - a) * (p - b) * (p - c))}}=${S}$.`;
    return { ans: ans(v), text: `Стороны треугольника $ABC$ равны: $BC=${a}$, $AC=${b}$, $AB=${c}$. Найдите ${ask === "R" ? "радиус окружности, описанной около этого треугольника" : ask === "r" ? "радиус окружности, вписанной в этот треугольник" : "высоту $CH$"}.`,
      sol: `${her}\n${ask === "R" ? `$R=\\dfrac{abc}{4S}=\\dfrac{${a}\\cdot${b}\\cdot${c}}{4\\cdot${S}}=${tx(Rr)}$.` : ask === "r" ? `$r=\\dfrac{S}{p}=\\dfrac{${S}}{${tx(p)}}=${tx(r)}$.` : `$S=\\dfrac12\\cdot AB\\cdot CH$, поэтому $CH=\\dfrac{2S}{AB}=\\dfrac{2\\cdot${S}}{${c}}=${tx(hc)}$.`}`,
      fig: tri({ pts: r4({ A, B, C, ...(ask === "h" ? { H: Hh } : {}) }), polys: [["A", "B", "C"]], ...(ask === "h" ? { segs: [["C", "H"]], angles: [{ at: "H", from: "C", to: "B", right: true }] } : {}), ...(ask === "R" ? { circles: [{ c: P.r4(P.circum(A, B, C).c), r: +Rr.toFixed(4) }] } : ask === "r" ? { circles: [{ c: P.r4(P.incircle(A, B, C).c), r: +r.toFixed(4) }] } : {}) }) }; } },
  // 9. Перпендикулярные медианы
  { ty: 19, tyName: "Треугольники", make(R) {
    const [u, v, w] = R.pick(TRIPLES.slice(0, 4)), k = R.pick([1, 2]); const ma = 3 * u * k, mb = 3 * v * k, AB = 2 * w * k; const sw = R.chance(0.5);
    const G = [0, 0], A = [-2 * u * k, 0], B = [0, -2 * v * k]; const A1 = [u * k, 0], B1 = [0, v * k]; const C = P.sub(P.mul(A1, 2), B); // A1 — середина BC
    same(P.len(A, A1), ma, "медиана A"); same(P.len(B, B1), mb, "медиана B"); same(P.mid(A, C)[0], B1[0], "B1 середина"); same(P.len(A, B), AB, "AB");
    const [x, y] = sw ? [mb, ma] : [ma, mb];
    return { ans: ans(AB), text: `Медианы $AA_1$ и $BB_1$ треугольника $ABC$ перпендикулярны. Найдите сторону $AB$, если $AA_1=${ma}$, $BB_1=${mb}$.`,
      sol: `Медианы пересекаются в точке $G$ и делятся ею в отношении $2:1$, считая от вершины: $AG=\\dfrac23\\cdot${ma}=${2 * u * k}$, $BG=\\dfrac23\\cdot${mb}=${2 * v * k}$.\nТреугольник $AGB$ прямоугольный ($\\angle AGB=90^\\circ$): $AB=\\sqrt{${2 * u * k}^2+${2 * v * k}^2}=\\sqrt{${sq(2 * u * k) + sq(2 * v * k)}}=${AB}$.`,
      fig: tri({ pts: r4({ A, B, C, G, "A₁": A1, "B₁": B1 }), polys: [["A", "B", "C"]], segs: [["A", "A₁"], ["B", "B₁"]], angles: [{ at: "G", from: "A₁", to: "B₁", right: true }] }) }; } },
  // 10. Биссектриса делит сторону
  { ty: 19, tyName: "Треугольники", make(R) {
    const a = R.int(5, 24), b = R.int(4, 20), c = R.int(4, 20); if (b === c || a >= b + c || b >= a + c || c >= a + b) return null; // BC=a, AC=b, AB=c
    const BD = (a * c) / (b + c), DC = a - BD, AD2 = b * c - BD * DC; if (!fin(BD, 2) || !fin(AD2, 4)) return null; const ask = isSq(Math.round(AD2 * 10000)) && Math.sqrt(AD2) % 1 === 0 ? R.pick(["BD", "AD"]) : "BD";
    const x = (b * b + c * c - a * a) / (2 * c), A = [0, 0], B = [c, 0], C = [x, Math.sqrt(b * b - x * x)]; const Dd = P.lerp(B, C, BD / a); same(P.angle(B, A, Dd), P.angle(Dd, A, C), "биссектриса");
    if (ask === "AD") same(P.len(A, Dd), Math.sqrt(AD2), "AD");
    return { ans: ask === "BD" ? ans(BD) : ans(Math.sqrt(AD2)), text: `В треугольнике $ABC$ известны стороны $AB=${c}$, $AC=${b}$, $BC=${a}$. Биссектриса угла $A$ пересекает сторону $BC$ в точке $D$. Найдите ${ask === "BD" ? "$BD$" : "длину биссектрисы $AD$"}.`,
      sol: `По свойству биссектрисы $\\dfrac{BD}{DC}=\\dfrac{AB}{AC}=\\dfrac{${c}}{${b}}$, поэтому $BD=\\dfrac{${c}}{${c}+${b}}\\cdot${a}=${tx(BD)}$${ask === "AD" ? `, $DC=${a}-${tx(BD)}=${tx(DC)}$` : ""}.${ask === "AD" ? `\nДлина биссектрисы: $AD^2=AB\\cdot AC-BD\\cdot DC=${c}\\cdot${b}-${tx(BD)}\\cdot${tx(DC)}=${tx(AD2)}$, $AD=${tx(Math.sqrt(AD2))}$.\n(Формула следует из подобия треугольников $ABD$ и $AEC$, где $E$ — вторая точка пересечения прямой $AD$ с описанной окружностью: $AB\\cdot AC=AD\\cdot AE=AD^2+AD\\cdot DE=AD^2+BD\\cdot DC$.)` : ""}`,
      fig: tri({ pts: r4({ A, B, C, D: Dd }), polys: [["A", "B", "C"]], segs: [["A", "D"]], angles: [{ at: "A", from: "B", to: "D", marks: 1 }, { at: "A", from: "D", to: "C", marks: 1 }] }) }; } },
  // 11. Теорема косинусов: угол 120° или 60°
  { ty: 19, tyName: "Треугольники", make(R) {
    const T120 = [[3, 5, 7], [7, 8, 13], [5, 16, 19], [11, 24, 31], [7, 33, 37], [13, 35, 43]], T60 = [[5, 8, 7], [3, 8, 7], [5, 21, 19], [8, 15, 13], [7, 40, 37]]; const big = R.chance(0.5); const [a0, b0, c0] = R.pick(big ? T120 : T60), k = R.pick([1, 2, 3]);
    const a = a0 * k, b = b0 * k, c = c0 * k, ang = big ? 120 : 60; const B = [0, 0], A = [a, 0], C = [b * Math.cos(D(ang)), b * Math.sin(D(ang))]; same(P.len(A, C), c, "теорема косинусов");
    return { ans: ans(c), text: `В треугольнике $ABC$ угол $B$ равен $${ang}^\\circ$, $AB=${a}$, $BC=${b}$. Найдите $AC$.`,
      sol: `По теореме косинусов $AC^2=AB^2+BC^2-2\\cdot AB\\cdot BC\\cdot\\cos ${ang}^\\circ$.\n$\\cos ${ang}^\\circ=${big ? "-" : ""}\\dfrac12$, поэтому $AC^2=${a * a}+${b * b}${big ? "+" : "-"}${a * b}=${c * c}$, $AC=${c}$.`,
      fig: tri({ pts: r4({ A, B, C }), polys: [["A", "B", "C"]], angles: [{ at: "B", from: "A", to: "C", label: ang + "°" }] }) }; } },
  // 12. Окружность с центром на гипотенузе касается катетов
  { ty: 22, tyName: "Окружности", make(R) {
    const a = R.int(3, 30), b = R.int(3, 30), r = (a * b) / (a + b); if (a === b || !fin(r, 2)) return null;
    const C = [0, 0], A = [0, b], B = [a, 0], O = [r, r]; same(P.dist(O, A, B), 0, "центр на гипотенузе");
    return { ans: ans(r), text: `Катеты прямоугольного треугольника $ABC$ равны $AC=${b}$ и $BC=${a}$. Окружность с центром на гипотенузе $AB$ касается обоих катетов. Найдите радиус окружности.`,
      sol: `Пусть $O$ — центр окружности, $r$ — радиус. Радиусы в точки касания перпендикулярны катетам, поэтому расстояния от $O$ до $AC$ и до $BC$ равны $r$.\nТреугольник $ABC$ разбивается отрезком $OC$ на треугольники $AOC$ и $BOC$: $S_{ABC}=\\dfrac12\\cdot AC\\cdot r+\\dfrac12\\cdot BC\\cdot r$.\n$\\dfrac12\\cdot${b}\\cdot${a}=\\dfrac12\\cdot(${b}+${a})\\cdot r$, откуда $r=\\dfrac{${a * b}}{${a + b}}=${tx(r)}$.`,
      fig: tri({ pts: r4({ A, B, C, O }), polys: [["A", "B", "C"]], circles: [{ c: "O", r: +r.toFixed(4) }], angles: [{ at: "C", from: "B", to: "A", right: true }] }) }; } },
  // 13. Квадрат, вписанный в треугольник
  { ty: 19, tyName: "Треугольники", make(R) {
    const a = R.pick([6, 8, 9, 10, 12, 14, 15, 18, 20, 21, 24, 28, 30]), h = R.pick([3, 4, 5, 6, 7, 8, 10, 12, 15, 21]); const x = (a * h) / (a + h); if (!fin(x, 2) || a === h) return null;
    const sh = R.pick([0.3, 0.4, 0.6]) * a; const A = [0, 0], C = [a, 0], B = [sh, h]; const M = P.lerp(A, B, (h - x) / h * 0 + x / h), N = P.lerp(C, B, x / h); const K = [M[0], 0], L = [N[0], 0];
    same(P.len(M, N), x, "сторона квадрата"); same(M[1], x, "высота квадрата");
    return { ans: ans(x), text: `В треугольник $ABC$ вписан квадрат $KLNM$ так, что вершины $K$ и $L$ лежат на стороне $AC$, а вершины $M$ и $N$ — на сторонах $AB$ и $BC$. Найдите сторону квадрата, если $AC=${a}$, а высота треугольника, проведённая к стороне $AC$, равна $${h}$.`,
      sol: `Пусть $x$ — сторона квадрата. $MN\\parallel AC$, поэтому треугольник $MBN$ подобен треугольнику $ABC$ (угол $B$ общий, $\\angle BMN=\\angle BAC$ как соответственные).\nВысота треугольника $MBN$ равна $${h}-x$. Отношение высот равно коэффициенту подобия: $\\dfrac{MN}{AC}=\\dfrac{${h}-x}{${h}}$, то есть $\\dfrac{x}{${a}}=\\dfrac{${h}-x}{${h}}$.\n$${h}x=${a}(${h}-x)$, $${a + h}x=${a * h}$, $x=${tx(x)}$.`,
      fig: tri({ pts: r4({ A, B, C, K, L, M, N }), polys: [["A", "B", "C"], ["K", "L", "N", "M"]] }) }; } },
  // 14. Касательная и секущая
  { ty: 22, tyName: "Окружности", make(R) {
    let t, pb, pc; for (let i = 0; i < 60; i++) { pb = R.int(2, 12); t = R.int(pb + 1, 24); pc = (t * t) / pb; if (Number.isInteger(pc) && pc - pb >= 3 && pc < 80) break; pb = 0; } if (!pb) return null;
    // окружность через B, C, касающаяся прямой PA: строим численно — P=(0,0), секущая по оси x, B=(pb,0), C=(pc,0); центр (m, y0), m=(pb+pc)/2, касательная из P длины t
    const m = (pb + pc) / 2, yc = R.pick([0.6, 0.9, 1.2]) * (pc - pb) / 2, rr = Math.hypot(m - pb, yc); const d = Math.hypot(m, yc); same(Math.sqrt(d * d - rr * rr), t, "длина касательной");
    const ang = Math.atan2(yc, m) + Math.asin(rr / d), A = [t * Math.cos(ang), t * Math.sin(ang)];
    same(P.len(A, [m, yc]), rr, "касание");
    const ask = R.pick(["BC", "PC"]); const v = ask === "BC" ? pc - pb : pc;
    return { ans: ans(v), text: `Из точки $P$ проведены касательная $PA$ к окружности ($A$ — точка касания) и секущая, пересекающая окружность в точках $B$ и $C$ ($B$ лежит между $P$ и $C$). Найдите ${ask === "BC" ? "$BC$" : "$PC$"}, если $PA=${t}$, $PB=${pb}$.`,
      sol: `Угол между касательной $PA$ и хордой $AB$ равен вписанному углу $ACB$, опирающемуся на дугу $AB$; угол $P$ — общий, поэтому треугольники $PAB$ и $PCA$ подобны, и $\\dfrac{PA}{PC}=\\dfrac{PB}{PA}$.\nЗначит, $PA^2=PB\\cdot PC$, $PC=\\dfrac{${t}^2}{${pb}}=\\dfrac{${t * t}}{${pb}}=${pc}$.${ask === "BC" ? `\n$BC=PC-PB=${pc}-${pb}=${pc - pb}$.` : ""}`,
      fig: tri({ pts: r4({ P: [0, 0], A, B: [pb, 0], C: [pc, 0], O: [m, yc] }), hide: ["O"], circles: [{ c: "O", r: +rr.toFixed(4) }], segs: [["P", "A"], ["P", "C"]] }) }; } },
  // 15. Пересекающиеся хорды
  { ty: 22, tyName: "Окружности", make(R) {
    let ae, eb, ce, ed; for (let i = 0; i < 80; i++) { ae = R.int(2, 15); eb = R.int(2, 15); ce = R.int(2, 15); ed = (ae * eb) / ce; if (Number.isInteger(ed) && ce !== ae && ce !== eb && ed !== ce) break; ae = 0; } if (!ae) return null;
    // A=(−ae,0), B=(eb,0), прямая CD под углом
    const th = D(R.int(50, 75)), C = [ce * Math.cos(th), ce * Math.sin(th)], Dd = [-ed * Math.cos(th), -ed * Math.sin(th)], A = [-ae, 0], B = [eb, 0]; const circ = P.circum(A, B, C); same(P.len(circ.c, Dd), circ.r, "D на окружности");
    const ask = R.pick(["ED", "CD"]); const v = ask === "ED" ? ed : ce + ed;
    return { ans: ans(v), text: `Хорды $AB$ и $CD$ окружности пересекаются в точке $E$. Найдите ${ask === "ED" ? "$ED$" : "длину хорды $CD$"}, если $AE=${ae}$, $BE=${eb}$, $CE=${ce}$.`,
      sol: `Вписанные углы $CAB$ и $CDB$ опираются на одну дугу $CB$ и равны; $\\angle AEC=\\angle DEB$ как вертикальные. Поэтому треугольники $AEC$ и $DEB$ подобны, и $\\dfrac{AE}{DE}=\\dfrac{CE}{BE}$.\nЗначит, $AE\\cdot BE=CE\\cdot DE$: $DE=\\dfrac{${ae}\\cdot${eb}}{${ce}}=${ed}$.${ask === "CD" ? `\n$CD=CE+ED=${ce}+${ed}=${ce + ed}$.` : ""}`,
      fig: tri({ pts: r4({ A, B, C, D: Dd, E: [0, 0], O: circ.c }), hide: ["O"], circles: [{ c: "O", r: +circ.r.toFixed(4) }], segs: [["A", "B"], ["C", "D"], ["A", "C"], ["B", "D"]] }) }; } },
  // 16. Трапеция: диагонали и средняя линия (диагонали перпендикулярны)
  { ty: 17, tyName: "Трапеции", make(R) {
    const [p, q, c] = R.pick(TRIPLES.slice(0, 4)), k = R.pick([1, 2, 3]); const d1 = p * k, d2 = q * k, m = (c * k) / 2, S = (d1 * d2) / 2;
    // строим: A=(0,0), C на расстоянии d1; диагонали перпендикулярны; основания AD и BC в сумме = 2m
    const ab = R.pick([0.25, 0.3, 0.35]) * 2 * m, ad = 2 * m - ab; // BC=ab, AD=ad
    // точка O пересечения делит диагонали в отношении ad:ab; координаты: O=(0,0), A=(-x1,-y1)... решаем через AC вдоль направления u, BD вдоль v ⟂ u
    const kA = ad / (ad + ab); const u = P.unit([1, 0.6]), v = [-u[1], u[0]]; const A = P.mul(u, -d1 * kA), C = P.mul(u, d1 * (1 - kA)), Dd = P.mul(v, -d2 * kA), B = P.mul(v, d2 * (1 - kA));
    // повернём так, чтобы AD было горизонтально
    const rot = -Math.atan2(Dd[1] - A[1], Dd[0] - A[0]); const RT = (pp) => P.rot(pp, rot); const [A2, B2, C2, D2] = [A, B, C, Dd].map(RT);
    same(P.len(A2, D2) + P.len(B2, C2), 2 * m, "сумма оснований"); same(P.area([A2, B2, C2, D2]), S, "площадь");
    return { ans: ans(S), text: `Диагонали трапеции равны $${d1}$ и $${d2}$, а её средняя линия равна $${tx(m)}$. Найдите площадь трапеции.`,
      sol: `Пусть $ABCD$ — трапеция с основаниями $AD$ и $BC$, $AC=${d1}$, $BD=${d2}$. Проведём через $C$ прямую, параллельную $BD$; она пересечёт прямую $AD$ в точке $E$. $BCED$ — параллелограмм, поэтому $CE=BD=${d2}$, $DE=BC$, $AE=AD+BC=2\\cdot${tx(m)}=${c * k}$.\nВ треугольнике $ACE$: $${d1}^2+${d2}^2=${d1 * d1 + d2 * d2}=${c * k}^2$, по теореме, обратной теореме Пифагора, $\\angle ACE=90^\\circ$, и площадь треугольника $ACE$ равна $\\dfrac12\\cdot${d1}\\cdot${d2}=${tx(S)}$.\nТреугольники $ACE$ и трапеция $ABCD$ равновелики: $S_{ACE}=\\dfrac12\\cdot AE\\cdot h=\\dfrac{AD+BC}{2}\\cdot h=S_{ABCD}$. Значит, $S_{ABCD}=${tx(S)}$.`,
      fig: tri({ pts: r4({ A: A2, B: B2, C: C2, D: D2 }), polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"]] }) }; } },
  // 17. Вписанный угол 30° / 150° и радиус
  { ty: 22, tyName: "Окружности", make(R) {
    const c = R.int(5, 40), big = R.chance(0.4), ang = big ? 150 : 30; const O = [0, 0], Rr = c; const A = [-c / 2, Math.sqrt(Rr * Rr - (c * c) / 4)], B = [c / 2, A[1]]; const Cc = big ? [c * 0.2, Math.sqrt(Rr * Rr - 0.04 * c * c)] : [c * 0.3, -Math.sqrt(Rr * Rr - 0.09 * c * c)];
    same(P.angle(A, Cc, B), ang, "вписанный угол"); same(P.len(O, A), Rr, "радиус");
    return { ans: ans(Rr), text: `В треугольнике $ABC$ сторона $AB=${c}$, а угол $C$ равен $${ang}^\\circ$. Найдите радиус окружности, описанной около этого треугольника.`,
      sol: `По теореме синусов $\\dfrac{AB}{\\sin C}=2R$.\n$\\sin ${ang}^\\circ=\\dfrac12$, поэтому $2R=\\dfrac{${c}}{\\frac12}=${2 * c}$, $R=${c}$.`,
      fig: tri({ pts: r4({ A, B, C: Cc, O }), polys: [["A", "B", "C"]], circles: [{ c: "O", r: Rr }], angles: [{ at: "C", from: "A", to: "B", label: ang + "°" }] }) }; } },
  // 18. Ромб: высота по диагоналям
  { ty: 17, tyName: "Трапеции", tyNameOverride: "Параллелограммы и ромбы", make(R) {
    const [p, q, c] = R.pick(TRIPLES.slice(0, 4)), k = R.pick([1, 2, 3, 4]); const d1 = 2 * p * k, d2 = 2 * q * k, a = c * k, h = (d1 * d2) / (2 * a); if (!fin(h, 2)) return null;
    const A = [-p * k, 0], C = [p * k, 0], B = [0, q * k], Dd = [0, -q * k]; const H = P.foot(B, A, Dd); same(P.len(B, H), h, "высота ромба"); same(P.len(A, B), a, "сторона");
    return { ans: ans(h), text: `Диагонали ромба равны $${d1}$ и $${d2}$. Найдите высоту ромба.`,
      sol: `Диагонали ромба перпендикулярны и делятся точкой пересечения пополам, поэтому сторона ромба — гипотенуза прямоугольного треугольника с катетами $${p * k}$ и $${q * k}$: $a=\\sqrt{${p * k}^2+${q * k}^2}=${a}$.\nПлощадь ромба: $S=\\dfrac12\\cdot${d1}\\cdot${d2}=${(d1 * d2) / 2}$. С другой стороны, $S=a\\cdot h$, поэтому $h=\\dfrac{${(d1 * d2) / 2}}{${a}}=${tx(h)}$.`,
      fig: tri({ pts: r4({ A, B, C, D: Dd, H }), polys: [["A", "B", "C", "D"]], segs: [["B", "H"]], dashed: [["A", "C"], ["B", "D"]], angles: [{ at: "H", from: "B", to: "D", right: true }] }) }; } },
  // 19. Отрезок через точку пересечения диагоналей трапеции, параллельный основаниям
  { ty: 17, tyName: "Трапеции", make(R) {
    let a, b, L; for (let i = 0; i < 60; i++) { b = R.int(2, 12); a = R.int(b + 2, 30); L = (2 * a * b) / (a + b); if (fin(L, 2)) break; a = 0; } if (!a) return null;
    const h = R.int(4, 8), sh = R.int(1, 3); const A = [0, 0], Dd = [a, 0], B = [sh, h], C = [sh + b, h], O = P.inter(A, C, B, Dd); const M = P.inter(O, P.add(O, [1, 0]), A, B), N = P.inter(O, P.add(O, [1, 0]), C, Dd);
    same(P.len(M, N), L, "отрезок через O");
    return { ans: ans(L), text: `Основания трапеции равны $${a}$ и $${b}$. Через точку пересечения диагоналей проведена прямая, параллельная основаниям. Найдите длину отрезка этой прямой, заключённого между боковыми сторонами трапеции.`,
      sol: `Пусть $ABCD$ — трапеция, $AD=${a}$, $BC=${b}$, $O$ — точка пересечения диагоналей, $MN$ — данный отрезок ($M\\in AB$, $N\\in CD$).\nТреугольники $AOD$ и $COB$ подобны (вертикальные углы и накрест лежащие при $AD\\parallel BC$), поэтому $\\dfrac{AO}{OC}=\\dfrac{${a}}{${b}}$, и $\\dfrac{AO}{AC}=\\dfrac{${a}}{${a + b}}$.\nВ треугольнике $ABC$ $MO\\parallel BC$, значит, $\\dfrac{MO}{BC}=\\dfrac{AO}{AC}$: $MO=\\dfrac{${a}\\cdot${b}}{${a + b}}$. Аналогично из треугольника $DBC$... в треугольнике $BCD$ получаем $ON=\\dfrac{${a}\\cdot${b}}{${a + b}}$.\n$MN=\\dfrac{2\\cdot${a}\\cdot${b}}{${a + b}}=${tx(L)}$.`.replace("Аналогично из треугольника $DBC$... в треугольнике $BCD$ получаем", "Аналогично из треугольника $BCD$ получаем"),
      fig: tri({ pts: r4({ A, B, C, D: Dd, O, M, N }), polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"], ["M", "N"]] }) }; } },
  // 20. Трапеция по четырём сторонам (через треугольник Герона)
  { ty: 17, tyName: "Трапеции", make(R) {
    const [x, y, z, S0] = R.pick(HERON.filter((h) => h[0] !== h[1])); // боковые x, y, разность оснований z
    const b = R.int(2, 12), a = b + z, hh = (2 * S0) / z; if (!fin(hh, 2)) return null; const S = ((a + b) / 2) * hh;
    const u = (x * x - y * y + z * z) / (2 * z); const A = [0, 0], Dd = [a, 0], B = [u, hh], C = [u + b, hh]; same(P.len(A, B), x, "боковая AB"); same(P.len(C, Dd), y, "боковая CD"); if (u < 0 || u + b > a) return null;
    return { ans: ans(S), text: `Основания трапеции равны $${a}$ и $${b}$, а боковые стороны — $${x}$ и $${y}$. Найдите площадь трапеции.`,
      sol: `Пусть $ABCD$ — трапеция, $AD=${a}$, $BC=${b}$, $AB=${x}$, $CD=${y}$. Проведём через $C$ прямую, параллельную $AB$; она пересечёт $AD$ в точке $E$. $ABCE$ — параллелограмм: $CE=${x}$, $AE=${b}$, $ED=${a}-${b}=${z}$.\nВысота трапеции равна высоте треугольника $CED$ со сторонами $${x}$, $${y}$, $${z}$. Его полупериметр $p=${tx((x + y + z) / 2)}$, площадь по формуле Герона $\\sqrt{${tx((x + y + z) / 2)}\\cdot${tx((x + y + z) / 2 - x)}\\cdot${tx((x + y + z) / 2 - y)}\\cdot${tx((x + y + z) / 2 - z)}}=${S0}$.\nВысота: $h=\\dfrac{2\\cdot${S0}}{${z}}=${tx(hh)}$, площадь трапеции $S=\\dfrac{${a}+${b}}{2}\\cdot${tx(hh)}=${tx(S)}$.`,
      fig: tri({ pts: r4({ A, B, C, D: Dd }), polys: [["A", "B", "C", "D"]] }) }; } },
  // 21. Отношение площадей: точки на сторонах
  { ty: 21, tyName: "Площади", make(R) {
    const m = R.int(1, 4), n = R.int(1, 4), p = R.int(1, 4), q = R.int(1, 4); if (m === n && p === q) return null; const S = (m + n) * (p + q) * R.int(1, 4); const s = (S * m * p) / ((m + n) * (p + q));
    const A = [0, 0], B = [R.int(2, 4), R.int(4, 6)], C = [R.int(8, 10), 0]; const M = P.lerp(A, B, m / (m + n)), N = P.lerp(A, C, p / (p + q)); same(P.area([A, M, N]) / P.area([A, B, C]), s / S, "отношение площадей");
    return { ans: ans(s), text: `На сторонах $AB$ и $AC$ треугольника $ABC$ отмечены точки $M$ и $N$ так, что $AM:MB=${m}:${n}$, $AN:NC=${p}:${q}$. Площадь треугольника $ABC$ равна $${S}$. Найдите площадь треугольника $AMN$.`,
      sol: `$S_{AMN}=\\dfrac12\\cdot AM\\cdot AN\\cdot\\sin A$, $S_{ABC}=\\dfrac12\\cdot AB\\cdot AC\\cdot\\sin A$, поэтому $\\dfrac{S_{AMN}}{S_{ABC}}=\\dfrac{AM}{AB}\\cdot\\dfrac{AN}{AC}$.\n$\\dfrac{AM}{AB}=\\dfrac{${m}}{${m + n}}$, $\\dfrac{AN}{AC}=\\dfrac{${p}}{${p + q}}$, значит, $S_{AMN}=${S}\\cdot\\dfrac{${m}}{${m + n}}\\cdot\\dfrac{${p}}{${p + q}}=${tx(s)}$.`,
      fig: tri({ pts: r4({ A, B, C, M, N }), polys: [["A", "B", "C"]], segs: [["M", "N"]] }) }; } },
  // 22. Прямоугольник: биссектриса и отрезки стороны
  { ty: 21, tyName: "Площади", make(R) {
    const pp = R.int(3, 14), qq = R.int(2, 12); const ask = R.pick(["S", "P"]); const A = [0, 0], B = [0, pp], C = [pp + qq, pp], Dd = [pp + qq, 0], E = [pp, pp];
    same(P.angle(B, A, E), 45, "биссектриса"); const v = ask === "S" ? pp * (pp + qq) : 2 * (pp + pp + qq);
    return { ans: ans(v), text: `Биссектриса угла $A$ прямоугольника $ABCD$ пересекает сторону $BC$ в точке $E$, причём $BE=${pp}$, $EC=${qq}$. Найдите ${ask === "S" ? "площадь" : "периметр"} прямоугольника.`,
      sol: `$\\angle BAE=45^\\circ$ (половина прямого угла), поэтому в прямоугольном треугольнике $ABE$ $\\angle AEB=45^\\circ$, треугольник равнобедренный: $AB=BE=${pp}$.\n$BC=BE+EC=${pp}+${qq}=${pp + qq}$.\n${ask === "S" ? `$S=AB\\cdot BC=${pp}\\cdot${pp + qq}=${v}$.` : `$P=2(AB+BC)=2\\cdot(${pp}+${pp + qq})=${v}$.`}`,
      fig: tri({ pts: r4({ A, B, C, D: Dd, E }), polys: [["A", "B", "C", "D"]], segs: [["A", "E"]], angles: [{ at: "A", from: "D", to: "E", marks: 1 }, { at: "A", from: "E", to: "B", marks: 1 }] }) }; } },
  // 23. Расстояние от центра вписанной окружности до вершины прямого угла
  { ty: 20, tyName: "Прямоугольные треугольники", make(R) {
    const [p, q, c] = R.pick(TRIPLES.slice(0, 5)), k = R.pick([1, 2, 3]); const a = p * k, b = q * k, hyp = c * k, r = (a + b - hyp) / 2; const C = [0, 0], A = [0, b], B = [a, 0], I = [r, r]; same(P.incircle(A, B, C).r, r, "r");
    const v2 = 2 * r * r; if (!Number.isInteger(v2)) return null; const res = surd(v2);
    return { ans: res, text: `Катеты прямоугольного треугольника равны $${a}$ и $${b}$. Найдите расстояние от центра вписанной в него окружности до вершины прямого угла.`,
      sol: `Гипотенуза: $\\sqrt{${a}^2+${b}^2}=${hyp}$. Радиус вписанной окружности прямоугольного треугольника $r=\\dfrac{a+b-c}{2}=\\dfrac{${a}+${b}-${hyp}}{2}=${tx(r)}$ (отрезки касательных из вершины прямого угла равны $r$).\nЦентр $I$ и точки касания с катетами вместе с вершиной $C$ образуют квадрат со стороной $r$, а $CI$ — его диагональ: $CI=r\\sqrt2=${tx(r) === "1" ? "" : tx(r)}\\sqrt{2}$.`,
      fig: tri({ pts: r4({ A, B, C, I }), polys: [["A", "B", "C"]], circles: [{ c: "I", r }], segs: [["C", "I"]], angles: [{ at: "C", from: "B", to: "A", right: true }] }) }; } },
  // 24. Медиана и высота к гипотенузе
  { ty: 20, tyName: "Прямоугольные треугольники", make(R) {
    const [p, q, c] = R.pick(TRIPLES.slice(0, 4)), k = R.pick([2, 4, 6]); // катеты p k, q k; c k гипотенуза
    const a = p * k, b = q * k, hyp = c * k, h = (a * b) / hyp, m = hyp / 2; if (!fin(h, 2)) return null; const S = m * h;
    const C = [0, 0], A = [0, b], B = [a, 0], M = P.mid(A, B), H = P.foot(C, A, B); same(P.len(C, H), h, "высота"); same(P.len(C, M), m, "медиана");
    return { ans: ans(S), text: `В прямоугольном треугольнике медиана, проведённая к гипотенузе, равна $${tx(m)}$, а высота, проведённая к гипотенузе, равна $${tx(h)}$. Найдите площадь треугольника.`,
      sol: `Медиана, проведённая к гипотенузе, равна её половине, поэтому гипотенуза равна $2\\cdot${tx(m)}=${tx(hyp)}$.\nПлощадь: $S=\\dfrac12\\cdot${tx(hyp)}\\cdot${tx(h)}=${tx(S)}$.`,
      fig: tri({ pts: r4({ A, B, C, M, H }), polys: [["A", "B", "C"]], segs: [["C", "M"], ["C", "H"]], angles: [{ at: "C", from: "B", to: "A", right: true }, { at: "H", from: "C", to: "B", right: true }] }) }; } },
  // 25. Параллелограмм: биссектрисы углов при большей стороне пересекаются на противоположной стороне
  { ty: 21, tyName: "Площади", tyNameOverride: "Параллелограммы и ромбы", make(R) {
    const b = R.int(3, 12), ang = R.pick([30, 45, 60, 90, 120]); const a = 2 * b; const g = { A: [0, 0], D: [a, 0], B: [b * Math.cos(D(ang)), b * Math.sin(D(ang))] }; g.C = P.add(g.B, [a, 0]); const K = P.inter(g.A, P.add(g.A, P.bis(g.D, g.A, g.B)), g.B, g.C);
    same(P.len(g.B, K), b, "BK=AB"); same(K[0] - g.B[0], b, "K середина"); const ask = ang === 90 ? "P" : R.pick(["P", "S"]); const sin = { 30: "\\dfrac12", 150: "\\dfrac12", 45: "\\dfrac{\\sqrt2}{2}", 135: "\\dfrac{\\sqrt2}{2}", 60: "\\dfrac{\\sqrt3}{2}", 120: "\\dfrac{\\sqrt3}{2}" }[ang];
    if (ask === "S" && ![30, 150].includes(ang)) return null; const v = ask === "P" ? 2 * (a + b) : a * b * 0.5;
    return { ans: ans(v), text: `Биссектрисы углов $A$ и $D$ параллелограмма $ABCD$ пересекаются в точке $K$, лежащей на стороне $BC$. Найдите ${ask === "P" ? "периметр параллелограмма" : "площадь параллелограмма"}, если $AB=${b}$${ask === "S" ? `, а $\\angle A=${ang}^\\circ$` : ""}.`,
      sol: `$\\angle BKA=\\angle KAD$ как накрест лежащие при $BC\\parallel AD$ и секущей $AK$, а $\\angle KAD=\\angle BAK$ ($AK$ — биссектриса). Значит, треугольник $ABK$ равнобедренный: $BK=AB=${b}$.\nАналогично треугольник $DCK$ равнобедренный: $CK=CD=AB=${b}$.\n$BC=BK+KC=${b}+${b}=${a}$.\n${ask === "P" ? `$P=2(AB+BC)=2\\cdot(${b}+${a})=${v}$.` : `$S=AB\\cdot AD\\cdot\\sin A=${b}\\cdot${a}\\cdot${sin}=${tx(v)}$.`}`,
      fig: tri({ pts: r4({ ...g, K }), polys: [["A", "B", "C", "D"]], segs: [["A", "K"], ["D", "K"]] }) }; } },
];

const TY25 = { "Трапеции": 17, "Окружности": 18, "Треугольники": 19, "Прямоугольные треугольники": 20, "Площади": 21, "Параллелограммы и ромбы": 22 };
export function oge25(R, ti) {
  const T = T25[ti]; const t = T.make(R); if (!t) return null;
  const a = t.ans.a; ok(a && !/NaN|undefined/.test(a + t.text + t.sol), "№25 шаблон " + ti);
  if (!spread(t.fig, 0.06)) return null;
  const name = T.tyNameOverride || T.tyName;
  return { ty: TY25[name], tyName: name, text: t.text, answer: a, solution: t.sol + "\nОтвет: " + a, fig: t.fig };
}
