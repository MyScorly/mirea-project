// v145: ЕГЭ №18 (КИМ 2027 — планиметрия: а) доказательство, б) вычисление). Свои конфигурации и числа.
// Чертёж ({type:"plane"}) строится по настоящим координатам; ответ пункта б) пересчитывается по координатам чертежа
// (расстояния, площади), а утверждение пункта а) проверяется на нём численно (функции same/ok).
import { fix, gcd, same, ok, P, spread } from "../v141/lib.mjs";

const { add, sub, mul, mid, len, dot, foot, area, angle, circum, incircle, unit, rot } = P;
// ---------- числа в LaTeX ----------
const sqfree = (n) => { let k = 1, m = n; for (let p = 2; p * p <= m; p++) while (m % (p * p) === 0) { m /= p * p; k *= p; } return [k, m]; };
/** c·√n / d в упрощённом виде (c, n, d — натуральные) */
export function surd(c, n, d = 1) { const [k, m] = sqfree(n); let s = c * k, q = d; const g = gcd(s, q); s /= g; q /= g; const top = m === 1 ? String(s) : `${s === 1 ? "" : s}\\sqrt{${m}}`; return q === 1 ? top : `\\dfrac{${top}}{${q}}`; }
export function rat(p, q = 1) { if (q < 0) { p = -p; q = -q; } const g = gcd(p, q) || 1; p /= g; q /= g; return q === 1 ? String(p) : `${p < 0 ? "-" : ""}\\dfrac{${Math.abs(p)}}{${q}}`; }
const ratv = (p, q) => p / q;
const mk = (ty, tyName, text, answer, steps, fig) => ({ ty, tyName, text, answer: `$${answer}$`, solution: [...steps, `Ответ: $${answer}$`].join("\n"), fig });
// ---------- чертёж ----------
function F(pts, o = {}) { const q = {}; for (const k in pts) q[k] = [fix(+pts[k][0].toFixed(4)), fix(+pts[k][1].toFixed(4))]; const f = { type: "plane", pts: q, polys: o.polys || [], segs: o.segs || [], dashed: o.dashed || [], circles: (o.circles || []).map((c) => ({ ...c, r: +c.r.toFixed(4) })), angles: o.angles || [], ticks: o.ticks || [], hide: o.hide || [] };
  for (const v of Object.values(q)) ok(Number.isFinite(v[0]) && Number.isFinite(v[1]), "координаты чертежа"); return f; }
const rt = (at, from, to) => ({ at, from, to, right: true });
const near = (a, b, e = 1e-6) => Math.abs(a - b) <= e * Math.max(1, Math.abs(a), Math.abs(b));
const PYT = [[3, 4, 5], [5, 12, 13], [8, 15, 17], [7, 24, 25], [20, 21, 29], [12, 35, 37], [9, 40, 41]];

// 1. Две окружности касаются внешним образом, общая внешняя касательная AB: ∠AKB = 90°
export function tangentCircles(R) {
  const [R1, r] = R.pick([[9, 4], [16, 9], [25, 16], [9, 1], [16, 1], [4, 1], [25, 9], [36, 25], [18, 8], [27, 12], [12, 3], [20, 5], [32, 18], [49, 9], [50, 8]]);
  const AB = 2 * Math.sqrt(R1 * r), A = [0, 0], B = [AB, 0], O1 = [0, R1], O2 = [AB, r], K = add(O1, mul(sub(O2, O1), R1 / (R1 + r)));
  ok(near(angle(A, K, B), 90), "∠AKB = 90°"); ok(near(len(O1, K), R1) && near(len(O2, K), r), "K на окружностях");
  const ask = R.pick(["S", "h"]), sq = Math.round(Math.sqrt(R1 * r)); ok(sq * sq === R1 * r, "√(Rr) целый");
  const S = area([A, K, B]), h = K[1];
  if (ask === "S") same(S, (2 * sq * R1 * r) / (R1 + r), "площадь AKB"); else same(h, (2 * R1 * r) / (R1 + r), "расстояние от K до AB");
  const text = `Окружности с центрами $O_1$ и $O_2$ и радиусами $${R1}$ и $${r}$ касаются внешним образом в точке $K$. Прямая касается первой окружности в точке $A$, а второй — в точке $B$ (точки $A$ и $B$ различны).\nа) Докажите, что угол $AKB$ прямой.\nб) Найдите ${ask === "S" ? "площадь треугольника $AKB$" : "расстояние от точки $K$ до прямой $AB$"}.`;
  const ans = ask === "S" ? rat(2 * sq * R1 * r, R1 + r) : rat(2 * R1 * r, R1 + r);
  return mk(201, "Касающиеся окружности и общая касательная", text, ans, [
    `а) Проведём через $K$ общую касательную к окружностям; пусть она пересекает прямую $AB$ в точке $M$. Отрезки касательных, проведённых к окружности из одной точки, равны: $MA=MK$ (первая окружность) и $MB=MK$ (вторая). Значит, $M$ — середина $AB$ и $KM=\\dfrac12AB$.`,
    `В треугольнике $AKB$ медиана $KM$ равна половине стороны $AB$, поэтому точка $K$ лежит на окружности с диаметром $AB$ и $\\angle AKB=90^\\circ$.`,
    `б) $O_1A\\perp AB$ и $O_2B\\perp AB$, поэтому $O_1ABO_2$ — прямоугольная трапеция, $O_1O_2=${R1}+${r}=${R1 + r}$. Опустим из $O_2$ перпендикуляр на $O_1A$: $AB^2=O_1O_2^2-(${R1}-${r})^2=${(R1 + r) ** 2}-${(R1 - r) ** 2}=${4 * R1 * r}$, $AB=${2 * sq}$.`,
    `Точка $K$ лежит на отрезке $O_1O_2$ и делит его в отношении $O_1K:KO_2=${R1}:${r}$. Расстояния от $O_1$ и $O_2$ до прямой $AB$ равны $${R1}$ и $${r}$, поэтому расстояние от $K$ до $AB$ равно $\\dfrac{${r}\\cdot${R1}+${R1}\\cdot${r}}{${R1 + r}}=${rat(2 * R1 * r, R1 + r)}$.`,
    ...(ask === "S" ? [`$S_{AKB}=\\dfrac12\\cdot AB\\cdot${rat(2 * R1 * r, R1 + r)}=\\dfrac12\\cdot${2 * sq}\\cdot${rat(2 * R1 * r, R1 + r)}=${ans}$.`] : []),
  ], F({ O_1: O1, O_2: O2, A, B, K }, { segs: [["A", "B"], ["A", "K"], ["K", "B"], ["O_1", "O_2"]], dashed: [["O_1", "A"], ["O_2", "B"]], circles: [{ c: "O_1", r: R1 }, { c: "O_2", r }], angles: [rt("K", "A", "B"), rt("A", "O_1", "B"), rt("B", "A", "O_2")] }));
}

// 2. Равнобедренная трапеция с вписанной окружностью: h² = AD·BC
export function trapIncircle(R) {
  const [x, y] = R.pick([[3, 2], [2, 1], [3, 1], [4, 1], [4, 3], [5, 2], [5, 3], [5, 4], [3, 2], [4, 1]]), k = R.pick([1, 2, 3]) * R.pick([1, 2]);
  const a = k * x * x * 2, b = k * y * y * 2, h = 2 * k * x * y; // a·b = h²
  const A = [0, 0], D = [a, 0], B = [(a - b) / 2, h], C = [(a + b) / 2, h], O = [a / 2, h / 2];
  ok(near(len(A, B) + len(C, D), a + b), "описанная трапеция"); ok(near(P.dist(O, A, B), h / 2), "окружность касается AB");
  const ask = R.pick(["S", "AC", "S"]);
  const S = ((a + b) / 2) * h, AC2 = h * h + ((a + b) / 2) ** 2; same(S, area([A, B, C, D]), "площадь"); same(Math.sqrt(AC2), len(A, C), "диагональ");
  const text = `В равнобедренную трапецию $ABCD$ с основаниями $AD=${a}$ и $BC=${b}$ вписана окружность.\nа) Докажите, что высота трапеции равна $\\sqrt{AD\\cdot BC}$.\nб) Найдите ${ask === "S" ? "площадь трапеции" : "диагональ трапеции"}.`;
  const ans = ask === "S" ? String(fix(S)) : surd(1, AC2);
  return mk(202, "Трапеция с вписанной окружностью", text, ans, [
    `а) В четырёхугольник можно вписать окружность, только если суммы противоположных сторон равны: $AB+CD=AD+BC$. Трапеция равнобедренная, поэтому $AB=CD=\\dfrac{AD+BC}{2}$.`,
    `Пусть $BH$ — высота трапеции. В равнобедренной трапеции $AH=\\dfrac{AD-BC}{2}$. По теореме Пифагора $BH^2=AB^2-AH^2=\\left(\\dfrac{AD+BC}{2}\\right)^2-\\left(\\dfrac{AD-BC}{2}\\right)^2=AD\\cdot BC$, что и требовалось.`,
    `б) $BH=\\sqrt{${a}\\cdot${b}}=${h}$, $AB=\\dfrac{${a}+${b}}{2}=${fix((a + b) / 2)}$.`,
    ask === "S" ? `$S=\\dfrac{AD+BC}{2}\\cdot BH=${fix((a + b) / 2)}\\cdot${h}=${ans}$.` : `Пусть $CK$ — высота, тогда $AK=AD-\\dfrac{AD-BC}{2}=\\dfrac{AD+BC}{2}=${fix((a + b) / 2)}$, $AC=\\sqrt{AK^2+CK^2}=\\sqrt{${fix(((a + b) / 2) ** 2)}+${h * h}}=${ans}$.`,
  ], F({ A, B, C, D, O, H: [B[0], 0] }, { polys: [["A", "B", "C", "D"]], segs: ask === "AC" ? [["A", "C"]] : [], dashed: [["B", "H"]], circles: [{ c: "O", r: h / 2 }], angles: [rt("H", "B", "D")], hide: ["O"] }));
}

// 3. Прямоугольный треугольник, высота CH и вписанные окружности треугольников ACH и BCH: r₁² + r₂² = r²
export function altIncircles(R) {
  const [p, q, s] = R.pick(PYT.slice(0, 5)), j = R.int(1, 3), sw = R.chance(0.5);
  const [u, v] = sw ? [q, p] : [p, q]; // AC : BC = u : v; радиусы r₁ = u·j, r₂ = v·j, r = s·j
  const m = (2 * s * j) / (u + v - s), AC = u * m, BC = v * m, AB = s * m; if (!fin2(AC) || !fin2(BC)) return null;
  const C = [0, 0], A = [AC, 0], B = [0, BC], H = foot(C, A, B), r = (AC + BC - AB) / 2;
  const I1 = incircle(A, C, H), I2 = incircle(B, C, H); const r1 = I1.r, r2 = I2.r;
  ok(near(r1 * r1 + r2 * r2, r * r), "r1²+r2²=r²"); ok(fin2(r1) && fin2(r2), "радиусы конечные дроби");
  const S = (AC * BC) / 2; same(S, area([A, B, C]), "площадь");
  const ask = R.pick(["S", "AB"]);
  const r1t = numT(r1), r2t = numT(r2), rT = numT(r);
  const text = `В прямоугольном треугольнике $ABC$ с прямым углом $C$ проведена высота $CH$. Радиусы окружностей, вписанных в треугольники $ACH$ и $BCH$, равны $${r1t}$ и $${r2t}$ соответственно.\nа) Докажите, что радиус $r$ окружности, вписанной в треугольник $ABC$, удовлетворяет равенству $r^2=${r1t}^2+${r2t}^2$.\nб) Найдите ${ask === "S" ? "площадь треугольника $ABC$" : ask === "r" ? "радиус окружности, вписанной в треугольник $ABC$" : "гипотенузу $AB$"}.`;
  const ans = ask === "S" ? numT(S) : ask === "r" ? rT : numT(AB);
  return mk(203, "Высота прямоугольного треугольника и вписанные окружности", text, ans, [
    `а) Прямоугольные треугольники $ACH$ и $ABC$ подобны (угол $A$ общий), коэффициент подобия $\\dfrac{AC}{AB}$; треугольники $CBH$ и $ABC$ подобны (угол $B$ общий) с коэффициентом $\\dfrac{BC}{AB}$. Радиусы вписанных окружностей подобных треугольников относятся как коэффициент подобия: $r_1=r\\cdot\\dfrac{AC}{AB}$, $r_2=r\\cdot\\dfrac{BC}{AB}$.`,
    `Тогда $r_1^2+r_2^2=r^2\\cdot\\dfrac{AC^2+BC^2}{AB^2}=r^2$ по теореме Пифагора, то есть $r^2=${r1t}^2+${r2t}^2$.`,
    `б) $r=\\sqrt{${numT(r1 * r1)}+${numT(r2 * r2)}}=${rT}$. Из пункта а) $AC:BC:AB=r_1:r_2:r=${r1t}:${r2t}:${rT}$, то есть $AC=${r1t}t$, $BC=${r2t}t$, $AB=${rT}t$.`,
    `Радиус окружности, вписанной в прямоугольный треугольник: $r=\\dfrac{AC+BC-AB}{2}$, то есть $${rT}=\\dfrac{${numT(r1 + r2 - r)}t}{2}$, откуда $t=${rq(2 * s, u + v - s)}$; $AC=${numT(AC)}$, $BC=${numT(BC)}$, $AB=${numT(AB)}$.`,
    ...(ask === "S" ? [`$S=\\dfrac12\\cdot AC\\cdot BC=\\dfrac12\\cdot${numT(AC)}\\cdot${numT(BC)}=${ans}$.`] : []),
  ], F({ A, B, C, H, O_1: I1.c, O_2: I2.c }, { polys: [["A", "B", "C"]], segs: [["C", "H"]], circles: [{ c: "O_1", r: r1 }, { c: "O_2", r: r2 }], angles: [rt("C", "A", "B"), rt("H", "C", "A")], hide: ["O_1", "O_2"] }));
}
const fin2 = (x) => Math.abs(x * 100 - Math.round(x * 100)) < 1e-6;
/** p/q: конечная десятичная дробь (до 3 знаков) — запятой, иначе обыкновенной дробью */
const rq = (p, q) => { const g = gcd(p, q); p /= g; q /= g; let t = q; while (t % 2 === 0) t /= 2; while (t % 5 === 0) t /= 5; return t === 1 && q <= 1000 ? numT(p / q) : rat(p, q); };
const numT = (x) => String(fix(x)).replace(".", "{,}");

// 4. Параллелограмм: биссектрисы углов A и D пересекаются на стороне BC
export function bisParallelogram(R) {
  const [p, q, c] = R.pick([[4, 3, 5], [12, 5, 13], [15, 8, 17], [24, 7, 25], [8, 6, 10], [21, 20, 29], [6, 2, null], [5, 3, null], [7, 4, null], [9, 4, null], [8, 3, null]]), k = R.pick([1, 2, 3]);
  const AM = p * k, DM = q * k, half = Math.atan2(q, p), s = Math.hypot(AM, DM) / 2, al = 2 * half;
  const A = [0, 0], D = [2 * s, 0], B = [s * Math.cos(al), s * Math.sin(al)], C = add(B, [2 * s, 0]), M = add(B, [s, 0]);
  ok(near(len(A, M), AM) && near(len(D, M), DM), "AM, DM"); ok(near(angle(B, A, M), angle(M, A, D)) && near(angle(A, D, M), angle(M, D, C)), "биссектрисы");
  const ask = c ? R.pick(["S", "Per"]) : "S", S = AM * DM; same(S, area([A, B, C, D]), "площадь"); const Per = 6 * s;
  const text = `Биссектрисы углов $A$ и $D$ параллелограмма $ABCD$ пересекаются в точке $M$, лежащей на стороне $BC$.\nа) Докажите, что $M$ — середина стороны $BC$.\nб) Найдите ${ask === "S" ? "площадь" : "периметр"} параллелограмма, если $AM=${AM}$, $DM=${DM}$.`;
  const ans = ask === "S" ? String(S) : String(fix(Per));
  return mk(204, "Биссектрисы углов параллелограмма", text, ans, [
    `а) $\\angle BMA=\\angle MAD$ как накрест лежащие при $BC\\parallel AD$ и секущей $AM$, а $\\angle MAD=\\angle BAM$, так как $AM$ — биссектриса. Значит, $\\angle BMA=\\angle BAM$, треугольник $ABM$ равнобедренный: $BM=AB$.`,
    `Аналогично $\\angle CMD=\\angle MDA=\\angle CDM$, поэтому $CM=CD$. Так как $AB=CD$, получаем $BM=CM$: $M$ — середина $BC$.`,
    `б) $\\angle A+\\angle D=180^\\circ$ (односторонние углы), поэтому $\\angle MAD+\\angle MDA=\\dfrac12(\\angle A+\\angle D)=90^\\circ$ и $\\angle AMD=90^\\circ$.`,
    ask === "S" ? `Треугольник $AMD$ и параллелограмм имеют общее основание $AD$ и одну и ту же высоту (расстояние между прямыми $AD$ и $BC$), поэтому $S_{ABCD}=2S_{AMD}=AM\\cdot DM=${AM}\\cdot${DM}=${ans}$.`
      : `$AD=\\sqrt{AM^2+DM^2}=\\sqrt{${AM * AM}+${DM * DM}}=${fix(2 * s)}$. По пункту а) $AB=BM=\\dfrac12BC=\\dfrac12AD=${fix(s)}$, периметр $2(AB+AD)=2(${fix(s)}+${fix(2 * s)})=${ans}$.`,
  ], F({ A, B, C, D, M }, { polys: [["A", "B", "C", "D"]], segs: [["A", "M"], ["D", "M"]], angles: [rt("M", "A", "D")], ticks: [["B", "M", 1], ["M", "C", 1]] }));
}

// 5. Перпендикулярные медианы: AC² + BC² = 5AB²
export function perpMedians(R) {
  const u = R.int(1, 6), v = R.int(1, 6); if (u === v) return null; const z = R.pick([1, 1, 2]);
  const G = [0, 0], A = [2 * u * z, 0], B = [0, 2 * v * z], C = [-2 * u * z, -2 * v * z], A1 = mid(B, C), B1 = mid(A, C);
  ok(near(dot(sub(A1, A), sub(B1, B)), 0), "медианы перпендикулярны");
  const AC2 = 4 * z * z * (4 * u * u + v * v), BC2 = 4 * z * z * (u * u + 4 * v * v), AB2 = 4 * z * z * (u * u + v * v); same(AC2 + BC2, 5 * AB2, "AC²+BC²=5AB²");
  const S = 6 * u * v * z * z; same(S, area([A, B, C]), "площадь");
  const ask = R.pick(["S", "AB"]);
  const ACt = surd(1, AC2), BCt = surd(1, BC2), X = 4 * u * u * z * z, Y = 4 * v * v * z * z; // AG², BG²
  const text = `Медианы $AA_1$ и $BB_1$ треугольника $ABC$ перпендикулярны.\nа) Докажите, что $AC^2+BC^2=5AB^2$.\nб) Найдите ${ask === "S" ? "площадь треугольника $ABC$" : "$AB$"}, если $AC=${ACt}$, $BC=${BCt}$.`;
  const ans = ask === "S" ? String(S) : surd(1, AB2);
  return mk(205, "Перпендикулярные медианы", text, ans, [
    `а) Пусть $G$ — точка пересечения медиан; $AG=\\dfrac23AA_1$, $GA_1=\\dfrac13AA_1=\\dfrac12AG$, аналогично $GB_1=\\dfrac12BG$. Обозначим $AG=x$, $BG=y$. Треугольники $AGB$, $AGB_1$, $BGA_1$ прямоугольные с прямым углом $G$.`,
    `$AB^2=x^2+y^2$; $AB_1^2=x^2+\\dfrac{y^2}{4}$, и так как $AB_1=\\dfrac{AC}{2}$, то $AC^2=4x^2+y^2$; аналогично $BC^2=4BA_1^2=4y^2+x^2$.`,
    `Складывая, получаем $AC^2+BC^2=5(x^2+y^2)=5AB^2$, что и требовалось.`,
    `б) $4x^2+y^2=${AC2}$ и $x^2+4y^2=${BC2}$, откуда $x^2+y^2=\\dfrac{${AC2}+${BC2}}{5}=${AB2}$` + (ask === "AB" ? `, $AB=${ans}$.` : ` и $3x^2-3y^2=${AC2 - BC2}$, $x^2=${X}$, $y^2=${Y}$, $x=${2 * u * z}$, $y=${2 * v * z}$.`),
    ...(ask === "S" ? [`$S_{AGB}=\\dfrac12xy=${2 * u * v * z * z}$. Медианы делят треугольник на шесть равновеликих частей, а треугольник $AGB$ состоит из двух из них, поэтому $S_{ABC}=3S_{AGB}=${S}$.`] : []),
  ], F({ A, B, C, A_1: A1, B_1: B1, G }, { polys: [["A", "B", "C"]], segs: [["A", "A_1"], ["B", "B_1"]], angles: [rt("G", "A", "B")] }));
}

// 6. Квадрат на гипотенузе: CO — биссектриса прямого угла, CO = (a + b)/√2
export function squareHyp(R) {
  const a = R.int(2, 15), b = R.int(1, 15); if (a === b) return null; // CB = a, CA = b
  const C = [0, 0], A = [b, 0], B = [0, a], dir = sub(B, A), nrm = [dir[1], -dir[0]]; // наружу (от C)
  const n = dot(nrm, sub(C, A)) > 0 ? mul(nrm, -1) : nrm, D = add(B, n), E = add(A, n), O = mid(A, D);
  ok(near(angle(A, C, O), 45) && near(angle(B, C, O), 45), "CO — биссектриса");
  const CO2 = ((a + b) ** 2) / 2; same(len(C, O) ** 2, CO2, "CO");
  const ask = R.pick(["CO", "S"]); const S = area([A, C, O]) + area([B, C, O]); same(S, ((a + b) ** 2) / 4, "площадь ACBO");
  const text = `На гипотенузе $AB$ прямоугольного треугольника $ABC$ во внешнюю сторону построен квадрат $ABDE$ с центром $O$.\nа) Докажите, что $CO$ — биссектриса угла $ACB$.\nб) Найдите ${ask === "CO" ? "$CO$" : "площадь четырёхугольника $ACBO$"}, если $AC=${b}$, $BC=${a}$.`;
  const ans = ask === "CO" ? surd(a + b, 2, 2) : rat((a + b) ** 2, 4); const big = Math.max(a, b), sm = Math.min(a, b);
  return mk(206, "Квадрат на гипотенузе", text, ans, [
    `а) Диагонали квадрата перпендикулярны и равны, поэтому $\\angle AOB=90^\\circ$ и $OA=OB$. Углы $ACB$ и $AOB$ прямые и опираются на $AB$, значит, точки $C$ и $O$ лежат на окружности с диаметром $AB$ (по разные стороны от $AB$).`,
    `Вписанные углы $ACO$ и $BCO$ опираются на равные хорды $OA$ и $OB$, поэтому $\\angle ACO=\\angle BCO=45^\\circ$: $CO$ — биссектриса угла $C$.`,
    `б) Опустим из $O$ перпендикуляры $OK$ и $OL$ на прямые $CA$ и $CB$. Точка $O$ лежит на биссектрисе угла $C$, поэтому $OK=OL$ и $CKOL$ — квадрат. Прямоугольные треугольники $OKA$ и $OLB$ равны по гипотенузе и катету ($OA=OB$, $OK=OL$), поэтому $AK=BL$.`,
    `Одна из точек $K$, $L$ лежит на продолжении меньшего катета, а другая — на большем катете, поэтому $CK+CL=AC+BC=${a + b}$ и $CK=CL=${rat(a + b, 2)}$.`,
    ask === "CO" ? `$CO$ — диагональ квадрата $CKOL$: $CO=CK\\sqrt2=${ans}$.` : `Четырёхугольник $ACBO$ равновелик квадрату $CKOL$ (от квадрата отрезан треугольник ${a < b ? "$OLB$" : "$OKA$"} и добавлен равный ему треугольник ${a < b ? "$OKA$" : "$OLB$"}), поэтому $S_{ACBO}=CK^2=${ans}$.`,
  ], F({ A, B, C, D, E, O }, { polys: [["A", "B", "C"], ["A", "B", "D", "E"]], segs: [["C", "O"]], dashed: [["A", "D"], ["B", "E"]], angles: [rt("C", "A", "B")] }));
}

// 7. Касательная и секущая: треугольники PAB и PCA подобны
export function tanSecant(R) {
  for (let t = 0; t < 40; t++) {
    const x = R.int(1, 4), y = R.int(x + 1, 6), m = R.pick([1, 2, 3]), PB = m * x * x, PC = m * y * y, PA = m * x * y; if (gcd(x, y) !== 1) continue;
    const AB = R.int(Math.floor(PA - PB) + 1, PA + PB - 1); if (AB <= Math.abs(PA - PB) || AB >= PA + PB) continue;
    const AC = (AB * y) / x; if (!fin2(AC)) continue;
    const Pp = [0, 0], B = [PB, 0], C = [PC, 0], cx = (PA * PA + PB * PB - AB * AB) / (2 * PB), A = [cx, Math.sqrt(PA * PA - cx * cx)];
    const O = circum(A, B, C); ok(near(dot(sub(A, O.c), sub(A, Pp)), 0, 1e-6), "PA — касательная"); same(len(A, C), AC, "AC");
    const BC = PC - PB, ask = R.pick(["AC", "ratio"]);
    const text = `Через точку $P$, лежащую вне окружности, проведены касательная $PA$ ($A$ — точка касания) и секущая, пересекающая окружность в точках $B$ и $C$ ($B$ лежит между $P$ и $C$).\nа) Докажите, что треугольники $PAB$ и $PCA$ подобны.\nб) Найдите ${ask === "AC" ? `$AC$, если $AB=${AB}$` : "отношение $AB:AC$"}, если $PB=${PB}$, $BC=${BC}$.`.replace(", если $PB", ask === "AC" ? ", $PB" : ", если $PB");
    const ans = ask === "AC" ? numT(AC) : rat(x, y);
    return mk(207, "Касательная и секущая", text, ans, [
      `а) Угол между касательной $PA$ и хордой $AB$ равен половине дуги $AB$, заключённой внутри этого угла, — столько же, сколько вписанный угол $ACB$, опирающийся на ту же дугу: $\\angle PAB=\\angle ACB=\\angle PCA$. Угол $P$ у треугольников $PAB$ и $PCA$ общий, значит, они подобны по двум углам.`,
      `б) Из подобия $\\dfrac{PA}{PC}=\\dfrac{PB}{PA}=\\dfrac{AB}{CA}$, откуда $PA^2=PB\\cdot PC=${PB}\\cdot${PC}=${PA * PA}$, $PA=${PA}$.`,
      ask === "AC" ? `$AC=AB\\cdot\\dfrac{PA}{PB}=${AB}\\cdot\\dfrac{${PA}}{${PB}}=${ans}$.` : `$\\dfrac{AB}{AC}=\\dfrac{PB}{PA}=\\dfrac{${PB}}{${PA}}=${ans}$.`,
    ], F({ P: Pp, A, B, C, O: O.c }, { segs: [["P", "A"], ["P", "C"], ["A", "B"], ["A", "C"]], circles: [{ c: "O", r: O.r }], hide: ["O"] }));
  }
  return null;
}

// 8. Равнобедренная трапеция с перпендикулярными диагоналями: высота равна средней линии
export function trapPerpDiag(R) {
  const a = R.int(4, 30), b = R.int(2, a - 1); if ((a + b) % 2 && R.chance(0.6)) return null;
  const h = (a + b) / 2, A = [0, 0], D = [a, 0], B = [(a - b) / 2, h], C = [(a + b) / 2, h], O = P.inter(A, C, B, D);
  ok(near(dot(sub(C, A), sub(D, B)), 0), "диагонали перпендикулярны");
  const ask = R.pick(["S", "AC", "S"]), S = h * h; same(S, area([A, B, C, D]), "площадь");
  const text = `Диагонали равнобедренной трапеции $ABCD$ с основаниями $AD=${a}$ и $BC=${b}$ перпендикулярны.\nа) Докажите, что высота трапеции равна её средней линии.\nб) Найдите ${ask === "S" ? "площадь трапеции" : "диагональ трапеции"}.`;
  const ans = ask === "S" ? rat((a + b) ** 2, 4) : surd(a + b, 2, 2); same(len(A, C), ((a + b) * Math.SQRT2) / 2, "диагональ");
  return mk(208, "Трапеция с перпендикулярными диагоналями", text, ans, [
    `а) Пусть $O$ — точка пересечения диагоналей. Трапеция равнобедренная, поэтому $AC=BD$, а из подобия треугольников $BOC$ и $DOA$ получаем $OB=OC$ и $OA=OD$. Треугольники $AOD$ и $BOC$ — равнобедренные прямоугольные.`,
    `Высота прямоугольного равнобедренного треугольника, проведённая к гипотенузе, равна её половине: расстояние от $O$ до $AD$ равно $\\dfrac{AD}{2}$, до $BC$ — $\\dfrac{BC}{2}$. Прямая через $O$, перпендикулярная основаниям, даёт высоту $h=\\dfrac{AD+BC}{2}$ — это длина средней линии.`,
    `б) $h=\\dfrac{${a}+${b}}{2}=${numT(h)}$.`,
    ask === "S" ? `$S=\\dfrac{AD+BC}{2}\\cdot h=h^2=${ans}$.` : `$AC=AO+OC=\\dfrac{AD}{\\sqrt2}+\\dfrac{BC}{\\sqrt2}=\\dfrac{${a + b}}{\\sqrt2}=${ans}$.`,
  ], F({ A, B, C, D, O }, { polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"]], angles: [rt("O", "A", "D")] }));
}

// 9. Окружность, вписанная в ромб: точки касания — вершины прямоугольника
export function rhombusTouch(R) {
  const [p0, q0] = R.pick([[3, 4], [4, 3], [5, 12], [12, 5], [8, 15], [15, 8], [1, 2], [2, 1], [1, 3], [3, 1], [2, 3], [3, 2], [1, 4], [4, 1]]), z = R.int(1, 3), p = p0 * z, q = q0 * z;
  const A = [p, 0], B = [0, q], C = [-p, 0], D = [0, -q], O = [0, 0], K = foot(O, A, B), L = foot(O, B, C), M = foot(O, C, D), N = foot(O, D, A);
  ok(near(dot(sub(L, K), sub(N, K)), 0), "KLMN — прямоугольник");
  const s2 = p * p + q * q, ask = R.pick(["KL", "Per"]), KL = (2 * p * q * q) / s2, KN = (2 * p * p * q) / s2; same(KL, len(K, L), "KL"); same(KN, len(K, N), "KN");
  const text = `Окружность, вписанная в ромб $ABCD$, касается сторон $AB$, $BC$, $CD$ и $DA$ в точках $K$, $L$, $M$ и $N$ соответственно.\nа) Докажите, что $KLMN$ — прямоугольник.\nб) Найдите ${ask === "KL" ? "длину отрезка $KL$" : "периметр четырёхугольника $KLMN$"}, если диагонали ромба равны $AC=${2 * p}$ и $BD=${2 * q}$.`;
  const ans = ask === "KL" ? rq(2 * p * q * q, s2) : rq(4 * p * q * (p + q), s2);
  return mk(209, "Точки касания окружности, вписанной в ромб", text, ans, [
    `а) Центр $O$ вписанной окружности — точка пересечения диагоналей ромба, она является центром симметрии ромба. При симметрии относительно $O$ сторона $AB$ переходит в $CD$, а вписанная окружность — в себя, поэтому точка касания $K$ переходит в точку касания $M$: $O$ — середина $KM$. Аналогично $O$ — середина $LN$.`,
    `Точки $K$, $L$, $M$, $N$ лежат на окружности с центром $O$, и $KM$, $LN$ — её диаметры. Четырёхугольник, диагонали которого равны и делятся точкой пересечения пополам, — прямоугольник.`,
    `б) $OA=${p}$, $OB=${q}$, $AB^2=${p * p}+${q * q}=${s2}$. $OK$ — высота прямоугольного треугольника $AOB$, проведённая к гипотенузе, поэтому $AK=\\dfrac{OA^2}{AB}$, $BK=\\dfrac{OB^2}{AB}$ и $AK:KB=${p * p}:${q * q}$.`,
    `Введём координаты: $O(0;0)$, $A(${p};0)$, $B(0;${q})$. Тогда $K=\\dfrac{${q * q}A+${p * p}B}{${s2}}$, то есть $K\\left(${rat(p * q * q, s2)};\\ ${rat(p * p * q, s2)}\\right)$. Ромб симметричен относительно своих диагоналей, поэтому $L\\left(-${rat(p * q * q, s2)};\\ ${rat(p * p * q, s2)}\\right)$ и $N\\left(${rat(p * q * q, s2)};\\ -${rat(p * p * q, s2)}\\right)$.`,
    ask === "KL" ? `$KL=2\\cdot${rat(p * q * q, s2)}=${ans}$.` : `Стороны прямоугольника $KL=${rat(2 * p * q * q, s2)}$ и $KN=${rat(2 * p * p * q, s2)}$, периметр $2(KL+KN)=${ans}$.`,
  ], F({ A, B, C, D, K, L, M, N, O }, { polys: [["A", "B", "C", "D"], ["K", "L", "M", "N"]], circles: [{ c: "O", r: len(O, K) }], dashed: [["A", "C"], ["B", "D"]], hide: ["O"] }));
}

// 10. Высота и медиана прямоугольного треугольника: ∠ACH = ∠BCM
export function altMedian(R) {
  const [p, q, s] = R.pick(PYT), k = R.pick([1, 2, 3, 4, 5, 10]), sw = R.chance(0.5), AC = (sw ? p : q) * k, BC = (sw ? q : p) * k, AB = s * k;
  const C = [0, 0], A = [AC, 0], B = [0, BC], H = foot(C, A, B), M = mid(A, B);
  ok(near(angle(A, C, H), angle(B, C, M)), "∠ACH = ∠BCM");
  const d2 = Math.abs(AC * AC - BC * BC), HM = d2 / (2 * AB); same(len(H, M), HM, "HM");
  const ask = R.pick(["HM", "S"]), S = area([C, H, M]); same(S, (d2 * AC * BC) / (4 * AB * AB), "площадь CHM");
  const text = `В прямоугольном треугольнике $ABC$ с прямым углом $C$ проведены высота $CH$ и медиана $CM$.\nа) Докажите, что $\\angle ACH=\\angle BCM$.\nб) Найдите ${ask === "HM" ? "$HM$" : "площадь треугольника $CHM$"}, если $AC=${AC}$, $BC=${BC}$.`;
  const ans = ask === "HM" ? rq(d2, 2 * AB) : rq(d2 * AC * BC, 4 * AB * AB);
  const numT = (x) => { for (const q of [1, 2, 4, 5, 8, 10, 20, 25, 40, 50, 100, 125, 200, 250, 500, 1000, AB, AB * AB, 2 * AB, 4 * AB * AB]) { const p = Math.round(x * q); if (Math.abs(p - x * q) < 1e-7) return rq(p, q); } return String(fix(x)); };
  const CH = (AC * BC) / AB, AH = (AC * AC) / AB;
  return mk(210, "Высота и медиана прямоугольного треугольника", text, ans, [
    `а) Медиана, проведённая к гипотенузе, равна её половине: $CM=AM=BM$. Треугольник $BMC$ равнобедренный, $\\angle BCM=\\angle B$.`,
    `В прямоугольном треугольнике $ACH$: $\\angle ACH=90^\\circ-\\angle A=\\angle B$. Значит, $\\angle ACH=\\angle BCM$.`,
    `б) $AB=\\sqrt{${AC * AC}+${BC * BC}}=${AB}$, $AM=\\dfrac{AB}{2}=${numT(AB / 2)}$. Из подобия треугольников $ACH$ и $ABC$: $AH=\\dfrac{AC^2}{AB}=\\dfrac{${AC * AC}}{${AB}}=${numT(AH)}$.`,
    `$HM=|AM-AH|=|${numT(AB / 2)}-${numT(AH)}|=${numT(HM)}$.`,
    ...(ask === "S" ? [`$CH=\\dfrac{AC\\cdot BC}{AB}=${numT(CH)}$, $S_{CHM}=\\dfrac12\\cdot HM\\cdot CH=\\dfrac12\\cdot${numT(HM)}\\cdot${numT(CH)}=${ans}$.`] : []),
  ], F({ A, B, C, H, M }, { polys: [["A", "B", "C"]], segs: [["C", "H"], ["C", "M"]], angles: [rt("C", "A", "B"), rt("H", "C", "B")], ticks: [["A", "M", 1], ["M", "B", 1]] }));
}

// 11. Высоты AA₁ и BB₁: треугольник A₁B₁C подобен ABC с коэффициентом cos C
export function altSimilar(R) {
  const [p, q, s] = R.pick([[3, 4, 5], [4, 3, 5], [5, 12, 13], [12, 5, 13], [8, 15, 17], [15, 8, 17], [7, 24, 25], [20, 21, 29], [21, 20, 29]]); // cos C = p/s
  const Cd = (Math.acos(p / s) * 180) / Math.PI; const Ad = R.int(Math.ceil(90 - Cd) + 6, 84), Bd = 180 - Ad - Cd; if (Bd <= 5 || Bd >= 85) return null;
  const c = R.int(2, 12) * s, ask = R.pick(["A1B1", "S"]);
  const A = [0, 0], B = [c, 0], b = (c * Math.sin((Bd * Math.PI) / 180)) / Math.sin((Cd * Math.PI) / 180), C = [b * Math.cos((Ad * Math.PI) / 180), b * Math.sin((Ad * Math.PI) / 180)];
  const A1 = foot(A, B, C), B1 = foot(B, A, C); same(len(A1, B1), (c * p) / s, "A1B1 = AB·cos C");
  const Sabc = R.pick([60, 75, 100, 120, 150, 200, 225, 250, 300, 400, 450]) * 1, S1 = (Sabc * p * p) / (s * s); if (ask === "S" && !fin2(S1)) return null;
  const cosT = rat(p, s);
  const text = `В остроугольном треугольнике $ABC$ проведены высоты $AA_1$ и $BB_1$.\nа) Докажите, что треугольник $A_1B_1C$ подобен треугольнику $ABC$.\nб) Найдите ${ask === "A1B1" ? `$A_1B_1$, если $AB=${c}$` : `площадь треугольника $A_1B_1C$, если площадь треугольника $ABC$ равна $${Sabc}$`}, а $\\cos\\angle ACB=${cosT}$.`;
  const ans = ask === "A1B1" ? rat(c * p, s) : numT(S1);
  return mk(211, "Высоты и подобный треугольник", text, ans, [
    `а) Из прямоугольного треугольника $AA_1C$: $CA_1=AC\\cos C$; из прямоугольного треугольника $BB_1C$: $CB_1=BC\\cos C$ (угол $C$ острый, поэтому $A_1$ и $B_1$ лежат на сторонах).`,
    `Значит, $\\dfrac{CA_1}{CA}=\\dfrac{CB_1}{CB}=\\cos C$, а угол $C$ у треугольников $A_1CB_1$ и $ACB$ общий. Треугольники подобны по двум пропорциональным сторонам и углу между ними (вершине $A_1$ соответствует $A$, вершине $B_1$ — $B$), коэффициент подобия $\\cos C$.`,
    ask === "A1B1" ? `б) $A_1B_1=AB\\cdot\\cos C=${c}\\cdot${cosT}=${ans}$.` : `б) Площади подобных треугольников относятся как квадрат коэффициента подобия: $S_{A_1B_1C}=S_{ABC}\\cdot\\cos^2C=${Sabc}\\cdot${rat(p * p, s * s)}=${ans}$.`,
  ], F({ A, B, C, A_1: A1, B_1: B1 }, { polys: [["A", "B", "C"]], segs: [["A", "A_1"], ["B", "B_1"], ["A_1", "B_1"]], angles: [rt("A_1", "A", "C"), rt("B_1", "B", "C")] }));
}

// 12. Лемма о трезубце: биссектриса угла A пересекает описанную окружность в W, WB = WC = WI
export function trident(R) {
  const Ad = R.pick([60, 90, 120]), a = R.int(2, 15) * (Ad === 120 ? 1 : Ad === 90 ? 1 : 1), Bd = R.int(12, 180 - Ad - 12), Cd = 180 - Ad - Bd; if (Math.abs(Bd - Cd) < 6) return null;
  const B = [0, 0], C = [a, 0], c = (a * Math.sin((Cd * Math.PI) / 180)) / Math.sin((Ad * Math.PI) / 180), A = [c * Math.cos((Bd * Math.PI) / 180), c * Math.sin((Bd * Math.PI) / 180)];
  const O = circum(A, B, C), I = incircle(A, B, C).c, dir = unit(sub(I, A)), f = sub(A, O.c), tt = -2 * dot(f, dir), W = add(A, mul(dir, tt));
  ok(near(len(W, O.c), O.r), "W на окружности"); ok(near(len(W, B), len(W, C)) && near(len(W, B), len(W, I)), "WB = WC = WI");
  const WB = a / (2 * Math.cos((Ad * Math.PI) / 360)); same(len(W, I), WB, "WI");
  const ans = Ad === 120 ? String(a) : Ad === 60 ? surd(a, 3, 3) : surd(a, 2, 2);
  const cosT = Ad === 120 ? "\\dfrac12" : Ad === 60 ? "\\dfrac{\\sqrt3}{2}" : "\\dfrac{\\sqrt2}{2}";
  const text = `Биссектриса угла $A$ треугольника $ABC$ пересекает описанную около него окружность в точке $W$, $I$ — центр окружности, вписанной в треугольник $ABC$.\nа) Докажите, что $WB=WC=WI$.\nб) Найдите $WI$, если $BC=${a}$, а $\\angle BAC=${Ad}^\\circ$.`;
  return mk(212, "Биссектриса и описанная окружность (лемма о трезубце)", text, ans, [
    `а) Вписанные углы $WBC$ и $WAC$ опираются на одну дугу, поэтому $\\angle WBC=\\angle WAC=\\dfrac{\\angle A}{2}$; аналогично $\\angle WCB=\\angle WAB=\\dfrac{\\angle A}{2}$. Значит, треугольник $WBC$ равнобедренный: $WB=WC$.`,
    `Точка $I$ лежит на биссектрисах $AW$ и $BI$. $\\angle WBI=\\angle WBC+\\angle CBI=\\dfrac{\\angle A}{2}+\\dfrac{\\angle B}{2}$. Угол $WIB$ — внешний угол треугольника $ABI$: $\\angle WIB=\\angle IAB+\\angle IBA=\\dfrac{\\angle A}{2}+\\dfrac{\\angle B}{2}$. Углы равны, треугольник $WBI$ равнобедренный: $WB=WI$.`,
    `б) В равнобедренном треугольнике $WBC$ углы при основании равны $\\dfrac{${Ad}^\\circ}{2}=${Ad / 2}^\\circ$, поэтому $BC=2\\cdot WB\\cdot\\cos${Ad / 2}^\\circ$ и $WI=WB=\\dfrac{BC}{2\\cos${Ad / 2}^\\circ}=\\dfrac{${a}}{2\\cdot${cosT}}=${ans}$.`,
  ], F({ A, B, C, W, I, O: O.c }, { polys: [["A", "B", "C"]], segs: [["A", "W"], ["B", "W"], ["C", "W"], ["B", "I"]], circles: [{ c: "O", r: O.r }], hide: ["O"] }));
}

export const G18 = [tangentCircles, trapIncircle, altIncircles, bisParallelogram, perpMedians, squareHyp, tanSecant, trapPerpDiag, rhombusTouch, altMedian, altSimilar, trident];
export const spreadOk = (fig) => spread(fig, 0.045);
