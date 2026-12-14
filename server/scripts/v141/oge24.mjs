// v141: ОГЭ №24 — свои задачи на доказательство с полными доказательствами и чертежами.
// Чертёж строится по данным (координаты удовлетворяют условию), а утверждение задачи перепроверяется численно на этих координатах.
import { P, close, ok, spread } from "./lib.mjs";

const D = (u) => (u * Math.PI) / 180;
const pt = (r, a) => [r * Math.cos(D(a)), r * Math.sin(D(a))];
const eq = (a, b, e = 1e-6) => close(a, b, e);
const par = (a, b, c, d) => Math.abs(P.cross(P.sub(b, a), P.sub(d, c))) / (P.len(a, b) * P.len(c, d)) < 1e-6;
const perp = (a, b, c, d) => Math.abs(P.dot(P.sub(b, a), P.sub(d, c))) / (P.len(a, b) * P.len(c, d)) < 1e-6;
const area = (...p) => P.area(p);
// параллелограмм: A в начале, AB по оси x, угол A, стороны a, b
const pgram = (a, b, ang) => { const A = [0, 0], B = [a, 0], Dd = pt(b, ang), C = P.add(B, Dd); return { A, B, C, D: Dd }; };
const trap = (ad, bc, h, sh) => ({ A: [0, 0], D: [ad, 0], B: [sh, h], C: [sh + bc, h] });
const convex = (Q) => { const s = Q.map((q, i) => Math.sign(P.cross(P.sub(Q[(i + 1) % Q.length], q), P.sub(Q[(i + 2) % Q.length], Q[(i + 1) % Q.length])))); return s.every((x) => x === s[0] && x !== 0); };
const acute = (a, b, c) => P.angle(b, a, c) < 85 && P.angle(a, b, c) < 85 && P.angle(a, c, b) < 85;
const PROOF_END = "\nЧто и требовалось доказать.";

// Каждый шаблон: ty, tyName, letters (буквы, которые можно переименовать), make(R) → { pts, fig, text, sol, check }
export const T24 = [
  // ---------- параллелограммы ----------
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const g = pgram(R.int(6, 8), R.int(3, 5), R.int(55, 75)), t = R.pick([0.25, 0.3, 0.35]); const K = P.lerp(g.A, g.B, t), M = P.lerp(g.C, g.D, t);
    return { pts: { ...g, K, M }, fig: { polys: [["A", "B", "C", "D"]], segs: [["D", "K"], ["B", "M"]], ticks: [["A", "K", 1], ["C", "M", 1]] },
      text: "На сторонах $AB$ и $CD$ параллелограмма $ABCD$ отмечены точки $K$ и $M$ соответственно, причём $AK=CM$. Докажите, что $DK=BM$.",
      sol: "Противоположные стороны параллелограмма равны: $AB=CD$. Тогда $KB=AB-AK=CD-CM=MD$.\nКроме того, $KB\\parallel MD$, так как $AB\\parallel CD$.\nВ четырёхугольнике $KBMD$ две противоположные стороны $KB$ и $MD$ равны и параллельны, значит, $KBMD$ — параллелограмм.\nПротивоположные стороны параллелограмма равны, поэтому $DK=BM$." + PROOF_END,
      check: (p) => eq(P.len(p.D, p.K), P.len(p.B, p.M)) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const g = pgram(R.int(6, 9), R.int(3, 5), R.int(50, 70)); const H = P.foot(g.B, g.A, g.C), F = P.foot(g.D, g.A, g.C);
    return { pts: { ...g, H, F }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "H"], ["D", "F"]], angles: [{ at: "H", from: "B", to: "A", right: true }, { at: "F", from: "D", to: "C", right: true }] },
      text: "Из вершин $B$ и $D$ параллелограмма $ABCD$ на диагональ $AC$ опущены перпендикуляры $BH$ и $DF$. Докажите, что $BH=DF$.",
      sol: "Рассмотрим прямоугольные треугольники $ABH$ и $CDF$ (углы при $H$ и $F$ прямые).\nГипотенузы равны: $AB=CD$ как противоположные стороны параллелограмма.\n$\\angle BAH=\\angle DCF$ как накрест лежащие углы при параллельных прямых $AB$ и $CD$ и секущей $AC$.\nЗначит, треугольники $ABH$ и $CDF$ равны по гипотенузе и острому углу, откуда $BH=DF$." + PROOF_END,
      check: (p) => eq(P.len(p.B, p.H), P.len(p.D, p.F)) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const g = pgram(R.int(6, 9), R.int(3, 5), R.int(55, 75)); const O = P.mid(g.A, g.C), M = P.lerp(g.A, g.B, R.pick([0.25, 0.3, 0.4])), N = P.inter(M, O, g.C, g.D);
    return { pts: { ...g, O, M, N }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"], ["M", "N"]] },
      text: "Через точку $O$ пересечения диагоналей параллелограмма $ABCD$ проведена прямая, которая пересекает стороны $AB$ и $CD$ в точках $M$ и $N$ соответственно. Докажите, что $OM=ON$.",
      sol: "Диагонали параллелограмма точкой пересечения делятся пополам, поэтому $AO=OC$.\n$\\angle AOM=\\angle CON$ как вертикальные; $\\angle OAM=\\angle OCN$ как накрест лежащие при параллельных прямых $AB$ и $CD$ и секущей $AC$.\nЗначит, треугольники $AOM$ и $CON$ равны по стороне и двум прилежащим к ней углам, откуда $OM=ON$." + PROOF_END,
      check: (p) => eq(P.len(p.O, p.M), P.len(p.O, p.N)) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const g = pgram(R.int(7, 9), R.int(3, 4), R.int(55, 70)); const u = P.bis(g.B, g.A, g.D), w = P.bis(g.A, g.B, g.C); const K = P.inter(g.A, P.add(g.A, u), g.B, P.add(g.B, w));
    return { pts: { ...g, K }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "K"], ["B", "K"]], angles: [{ at: "A", from: "B", to: "K", marks: 1 }, { at: "A", from: "K", to: "D", marks: 1 }, { at: "B", from: "K", to: "A", marks: 2 }, { at: "B", from: "C", to: "K", marks: 2 }] },
      text: "Биссектрисы углов $A$ и $B$ параллелограмма $ABCD$ пересекаются в точке $K$. Докажите, что $\\angle AKB=90^\\circ$.",
      sol: "Углы $A$ и $B$ параллелограмма прилежат к одной стороне, поэтому $\\angle A+\\angle B=180^\\circ$ (односторонние углы при $AD\\parallel BC$ и секущей $AB$).\nБиссектрисы делят эти углы пополам: $\\angle KAB+\\angle KBA=\\dfrac{\\angle A+\\angle B}{2}=90^\\circ$.\nИз треугольника $AKB$: $\\angle AKB=180^\\circ-(\\angle KAB+\\angle KBA)=180^\\circ-90^\\circ=90^\\circ$." + PROOF_END,
      check: (p) => eq(P.angle(p.A, p.K, p.B), 90) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const g = pgram(R.int(3, 4), R.int(6, 8), R.int(55, 70)); const K = P.inter(g.A, P.add(g.A, P.bis(g.B, g.A, g.D)), g.B, g.C), M = P.inter(g.C, P.add(g.C, P.bis(g.B, g.C, g.D)), g.A, g.D);
    return { pts: { ...g, K, M }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "K"], ["C", "M"]], angles: [{ at: "A", from: "B", to: "K", marks: 1 }, { at: "A", from: "K", to: "D", marks: 1 }, { at: "C", from: "D", to: "M", marks: 1 }, { at: "C", from: "M", to: "B", marks: 1 }] },
      text: "В параллелограмме $ABCD$ биссектриса угла $A$ пересекает сторону $BC$ в точке $K$, а биссектриса угла $C$ пересекает сторону $AD$ в точке $M$. Докажите, что $AK\\parallel CM$.",
      sol: "Противоположные углы параллелограмма равны: $\\angle A=\\angle C$, поэтому $\\angle KAM=\\dfrac{\\angle A}{2}=\\dfrac{\\angle C}{2}=\\angle KCM$.\n$\\angle AKB=\\angle KAM$ как накрест лежащие при $BC\\parallel AD$ и секущей $AK$.\n$\\angle KCM=\\angle CMD$ как накрест лежащие при $BC\\parallel AD$ и секущей $CM$. Значит, $\\angle CMD=\\angle KAM$.\nУглы $CMD$ и $KAM$ — соответственные при прямых $AK$ и $CM$ и секущей $AD$, они равны, поэтому $AK\\parallel CM$." + PROOF_END,
      check: (p) => par(p.A, p.K, p.C, p.M) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const g = pgram(R.int(6, 9), R.int(3, 5), R.int(55, 75)); const M = P.mid(g.B, g.C), N = P.mid(g.A, g.D);
    return { pts: { ...g, M, N }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "M"], ["C", "N"]], ticks: [["B", "M", 1], ["M", "C", 1], ["A", "N", 2], ["N", "D", 2]] },
      text: "Точки $M$ и $N$ — середины сторон $BC$ и $AD$ параллелограмма $ABCD$. Докажите, что четырёхугольник $AMCN$ — параллелограмм.",
      sol: "Противоположные стороны параллелограмма равны: $BC=AD$, поэтому $MC=\\dfrac{BC}{2}=\\dfrac{AD}{2}=AN$.\nОтрезки $MC$ и $AN$ лежат на параллельных прямых $BC$ и $AD$, то есть $MC\\parallel AN$.\nВ четырёхугольнике $AMCN$ стороны $MC$ и $AN$ равны и параллельны, значит, $AMCN$ — параллелограмм." + PROOF_END,
      check: (p) => par(p.A, p.M, p.N, p.C) && eq(P.len(p.A, p.M), P.len(p.N, p.C)) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const g = pgram(R.int(8, 10), R.int(4, 5), R.int(55, 70)); const E = P.mid(g.A, g.B), F = P.mid(g.C, g.D); const Pp = P.inter(g.D, E, g.A, g.C), Q = P.inter(g.B, F, g.A, g.C);
    return { pts: { ...g, E, F, P: Pp, Q }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["D", "E"], ["B", "F"]], ticks: [["A", "E", 1], ["E", "B", 1], ["C", "F", 1], ["F", "D", 1]] },
      text: "Точки $E$ и $F$ — середины сторон $AB$ и $CD$ параллелограмма $ABCD$. Отрезки $DE$ и $BF$ пересекают диагональ $AC$ в точках $P$ и $Q$ соответственно. Докажите, что $AP=PQ=QC$.",
      sol: "$EB=\\dfrac{AB}{2}=\\dfrac{CD}{2}=DF$ и $EB\\parallel DF$, поэтому $EBFD$ — параллелограмм и $DE\\parallel BF$.\nВ треугольнике $ABQ$ точка $E$ — середина $AB$, а $EP\\parallel BQ$. По теореме Фалеса прямая $EP$ делит сторону $AQ$ пополам: $AP=PQ$.\nАналогично в треугольнике $CDP$ точка $F$ — середина $CD$ и $FQ\\parallel DP$, поэтому $CQ=QP$.\nЗначит, $AP=PQ=QC$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.P), P.len(p.P, p.Q)) && eq(P.len(p.Q, p.C), P.len(p.P, p.Q)) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const a = R.int(6, 9), b = R.int(3, 5); const A = [0, 0], B = [a, 0], C = [a, b], Dd = [0, b], M = P.mid(B, C);
    return { pts: { A, B, C, D: Dd, M }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "M"], ["D", "M"]], ticks: [["B", "M", 1], ["M", "C", 1]], angles: [{ at: "B", from: "A", to: "C", right: true }] },
      text: "Точка $M$ — середина стороны $BC$ прямоугольника $ABCD$. Докажите, что $AM=DM$.",
      sol: "Рассмотрим треугольники $ABM$ и $DCM$. Они прямоугольные: $\\angle B=\\angle C=90^\\circ$ (углы прямоугольника).\n$AB=DC$ как противоположные стороны прямоугольника, $BM=CM$, так как $M$ — середина $BC$.\nЗначит, треугольники $ABM$ и $DCM$ равны по двум катетам, откуда $AM=DM$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.M), P.len(p.D, p.M)) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const s = R.int(5, 6), ang = R.int(55, 70), g = pgram(s, s, ang); const O = P.mid(g.A, g.C), K = P.foot(O, g.A, g.B), M = P.foot(O, g.A, g.D);
    return { pts: { ...g, O, K, M }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"], ["O", "K"], ["O", "M"]], angles: [{ at: "K", from: "O", to: "B", right: true }, { at: "M", from: "O", to: "D", right: true }] },
      text: "Диагонали ромба $ABCD$ пересекаются в точке $O$. Из точки $O$ на стороны $AB$ и $AD$ опущены перпендикуляры $OK$ и $OM$. Докажите, что $OK=OM$.",
      sol: "Диагональ ромба является биссектрисой его углов, поэтому $\\angle KAO=\\angle MAO$.\nПрямоугольные треугольники $AKO$ и $AMO$ имеют общую гипотенузу $AO$ и равные острые углы при вершине $A$.\nЗначит, они равны по гипотенузе и острому углу, откуда $OK=OM$." + PROOF_END,
      check: (p) => eq(P.len(p.O, p.K), P.len(p.O, p.M)) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const s = R.int(5, 7), g = pgram(s, s, R.int(55, 75)); const t = R.pick([0.3, 0.35, 0.4]); const K = P.lerp(g.B, g.A, t), M = P.lerp(g.D, g.A, t);
    return { pts: { ...g, K, M }, fig: { polys: [["A", "B", "C", "D"]], segs: [["C", "K"], ["C", "M"]], ticks: [["B", "K", 1], ["D", "M", 1]] },
      text: "На сторонах $AB$ и $AD$ ромба $ABCD$ отмечены точки $K$ и $M$ так, что $BK=DM$. Докажите, что $CK=CM$.",
      sol: "Рассмотрим треугольники $CBK$ и $CDM$.\n$CB=CD$ как стороны ромба, $BK=DM$ по условию, $\\angle CBK=\\angle CDM$, так как противоположные углы ромба $B$ и $D$ равны.\nЗначит, треугольники $CBK$ и $CDM$ равны по двум сторонам и углу между ними, откуда $CK=CM$." + PROOF_END,
      check: (p) => eq(P.len(p.C, p.K), P.len(p.C, p.M)) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const s = R.int(5, 7), t = R.pick([0.25, 0.35, 0.4, 0.6]); const A = [0, 0], B = [s, 0], C = [s, s], Dd = [0, s], K = [s * t, 0], M = [s, s * t]; const X = P.inter(A, M, Dd, K);
    return { pts: { A, B, C, D: Dd, K, M, X }, hide: ["X"], fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "M"], ["D", "K"]], ticks: [["A", "K", 1], ["B", "M", 1]] },
      text: "На сторонах $AB$ и $BC$ квадрата $ABCD$ отмечены точки $K$ и $M$ так, что $AK=BM$. Докажите, что прямые $AM$ и $DK$ перпендикулярны.",
      sol: "Рассмотрим прямоугольные треугольники $DAK$ и $ABM$: $DA=AB$ как стороны квадрата, $AK=BM$ по условию, $\\angle DAK=\\angle ABM=90^\\circ$. Значит, они равны по двум катетам, и $\\angle ADK=\\angle BAM$.\nПусть $X$ — точка пересечения $AM$ и $DK$. В треугольнике $AXD$: $\\angle XAD=90^\\circ-\\angle BAM=90^\\circ-\\angle ADK$, поэтому $\\angle XAD+\\angle ADX=90^\\circ$.\nСледовательно, $\\angle AXD=180^\\circ-90^\\circ=90^\\circ$, то есть $AM\\perp DK$." + PROOF_END,
      check: (p) => perp(p.A, p.M, p.D, p.K) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const s = R.int(5, 7), g = pgram(s, s, R.int(55, 75));
    return { pts: g, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "C"]], angles: [{ at: "A", from: "B", to: "C", marks: 1 }, { at: "A", from: "C", to: "D", marks: 1 }] },
      text: "Диагональ $AC$ параллелограмма $ABCD$ является биссектрисой его угла $A$. Докажите, что $ABCD$ — ромб.",
      sol: "$\\angle BCA=\\angle CAD$ как накрест лежащие при параллельных прямых $BC$ и $AD$ и секущей $AC$.\nПо условию $\\angle CAD=\\angle BAC$, значит, $\\angle BCA=\\angle BAC$, и треугольник $ABC$ равнобедренный: $AB=BC$.\nУ параллелограмма противоположные стороны равны, поэтому $AB=BC=CD=DA$ — все стороны равны, и $ABCD$ — ромб." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.B), P.len(p.B, p.C)) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const a = R.int(6, 9), b = R.int(3, 5); const g = { A: [0, 0], B: [a, 0], C: [a, b], D: [0, b] };
    return { pts: g, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"]], ticks: [["A", "C", 1], ["B", "D", 1]] },
      text: "Диагонали параллелограмма $ABCD$ равны. Докажите, что этот параллелограмм — прямоугольник.",
      sol: "Рассмотрим треугольники $ABD$ и $DCA$: $AB=DC$ как противоположные стороны параллелограмма, $AD$ — общая сторона, $BD=CA$ по условию.\nЗначит, треугольники равны по трём сторонам, и $\\angle BAD=\\angle CDA$.\nУглы $A$ и $D$ параллелограмма — односторонние при $AB\\parallel CD$ и секущей $AD$, поэтому $\\angle BAD+\\angle CDA=180^\\circ$.\nОтсюда $\\angle BAD=\\angle CDA=90^\\circ$. Параллелограмм с прямым углом — прямоугольник." + PROOF_END,
      check: (p) => eq(P.angle(p.B, p.A, p.D), 90) }; } },
  { ty: 16, tyName: "Свойства параллелограмма", make(R) {
    const g = pgram(R.int(6, 8), R.int(3, 5), R.int(55, 75));
    return { pts: g, fig: { polys: [["A", "B", "C", "D"]], segs: [["B", "D"]], ticks: [["A", "B", 1], ["C", "D", 1], ["B", "C", 2], ["A", "D", 2]] },
      text: "В четырёхугольнике $ABCD$ противоположные стороны попарно равны: $AB=CD$ и $BC=AD$. Докажите, что $ABCD$ — параллелограмм.",
      sol: "Проведём диагональ $BD$. Треугольники $ABD$ и $CDB$ равны по трём сторонам: $AB=CD$, $AD=CB$, $BD$ — общая.\nИз равенства треугольников $\\angle ABD=\\angle CDB$ и $\\angle ADB=\\angle CBD$.\nПервое равенство — равенство накрест лежащих углов при прямых $AB$ и $CD$ и секущей $BD$, поэтому $AB\\parallel CD$; второе — при прямых $AD$ и $BC$, поэтому $AD\\parallel BC$.\nПротивоположные стороны попарно параллельны, значит, $ABCD$ — параллелограмм." + PROOF_END,
      check: (p) => par(p.A, p.B, p.D, p.C) && par(p.A, p.D, p.B, p.C) }; } },
  // ---------- трапеция ----------
  { ty: 17, tyName: "Трапеция", make(R) {
    const ad = R.int(8, 10), bc = R.int(3, 5), h = R.int(3, 4); const g = trap(ad, bc, h, (ad - bc) / 2); const Hh = P.foot(g.B, g.A, g.D), F = P.foot(g.C, g.A, g.D);
    return { pts: { ...g, H: Hh, F }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"]], dashed: [["B", "H"], ["C", "F"]], ticks: [["A", "C", 1], ["B", "D", 1]] },
      text: "Диагонали $AC$ и $BD$ трапеции $ABCD$ с основаниями $AD$ и $BC$ равны. Докажите, что трапеция $ABCD$ равнобедренная.",
      sol: "Опустим высоты $BH$ и $CF$ на основание $AD$; $BH=CF$ как расстояния между параллельными прямыми $AD$ и $BC$.\nПрямоугольные треугольники $BHD$ и $CFA$ равны по гипотенузе ($BD=CA$) и катету ($BH=CF$), поэтому $\\angle BDA=\\angle CAD$.\nТреугольники $ABD$ и $DCA$ равны по двум сторонам и углу между ними: $AD$ — общая, $BD=CA$, $\\angle BDA=\\angle CAD$.\nЗначит, $AB=DC$, и трапеция равнобедренная." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.B), P.len(p.C, p.D)) }; } },
  { ty: 17, tyName: "Трапеция", make(R) {
    const ad = R.int(8, 10), bc = R.int(3, 5), h = R.int(3, 4); const g = trap(ad, bc, h, (ad - bc) / 2), M = P.mid(g.A, g.D);
    return { pts: { ...g, M }, fig: { polys: [["A", "B", "C", "D"]], segs: [["B", "M"], ["C", "M"]], ticks: [["A", "M", 1], ["M", "D", 1], ["A", "B", 2], ["C", "D", 2]] },
      text: "Точка $M$ — середина большего основания $AD$ равнобедренной трапеции $ABCD$. Докажите, что $MB=MC$.",
      sol: "Рассмотрим треугольники $ABM$ и $DCM$.\n$AB=DC$ как боковые стороны равнобедренной трапеции, $AM=DM$, так как $M$ — середина $AD$, $\\angle BAM=\\angle CDM$ как углы при основании равнобедренной трапеции.\nЗначит, треугольники равны по двум сторонам и углу между ними, откуда $MB=MC$." + PROOF_END,
      check: (p) => eq(P.len(p.M, p.B), P.len(p.M, p.C)) }; } },
  { ty: 17, tyName: "Трапеция", make(R) {
    const ad = R.int(9, 11), bc = R.int(3, 5), h = R.int(3, 4), sh = R.int(1, 3); const g = trap(ad, bc, h, sh); const Pp = P.inter(g.B, P.add(g.B, P.bis(g.A, g.B, g.C)), g.A, g.D); if (Pp[0] <= 0.3 || Pp[0] >= ad - 0.3) return null;
    return { pts: { ...g, P: Pp }, fig: { polys: [["A", "B", "C", "D"]], segs: [["B", "P"]], angles: [{ at: "B", from: "P", to: "A", marks: 1 }, { at: "B", from: "C", to: "P", marks: 1 }] },
      text: "Биссектриса угла $B$ трапеции $ABCD$ с основаниями $AD$ и $BC$ пересекает основание $AD$ в точке $P$. Докажите, что треугольник $ABP$ равнобедренный.",
      sol: "$\\angle APB=\\angle PBC$ как накрест лежащие при параллельных прямых $AD$ и $BC$ и секущей $BP$.\n$\\angle PBC=\\angle ABP$, так как $BP$ — биссектриса угла $B$.\nЗначит, $\\angle APB=\\angle ABP$, и треугольник $ABP$ равнобедренный с основанием $BP$: $AB=AP$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.B), P.len(p.A, p.P)) }; } },
  { ty: 17, tyName: "Трапеция", make(R) {
    const ad = R.int(7, 9), bc = R.int(3, 5), h = R.int(3, 4), sh = R.int(1, 2); const g = trap(ad, bc, h, sh), E = P.mid(g.C, g.D), F = P.inter(g.B, E, g.A, g.D);
    return { pts: { ...g, E, F }, fig: { polys: [["A", "B", "C", "D"]], segs: [["B", "F"], ["D", "F"]], ticks: [["C", "E", 1], ["E", "D", 1]] },
      text: "Точка $E$ — середина боковой стороны $CD$ трапеции $ABCD$ с основаниями $AD$ и $BC$. Прямая $BE$ пересекает прямую $AD$ в точке $F$. Докажите, что $BE=EF$.",
      sol: "Рассмотрим треугольники $BCE$ и $FDE$.\n$CE=DE$, так как $E$ — середина $CD$; $\\angle BEC=\\angle FED$ как вертикальные; $\\angle BCE=\\angle FDE$ как накрест лежащие при параллельных прямых $BC$ и $AF$ и секущей $CD$.\nЗначит, треугольники равны по стороне и двум прилежащим к ней углам, откуда $BE=EF$." + PROOF_END,
      check: (p) => eq(P.len(p.B, p.E), P.len(p.E, p.F)) }; } },
  { ty: 17, tyName: "Трапеция", make(R) {
    const ad = R.int(8, 11), bc = R.int(3, 5), h = R.int(3, 5), sh = R.int(1, 3); const g = trap(ad, bc, h, sh), O = P.inter(g.A, g.C, g.B, g.D);
    return { pts: { ...g, O }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"]] },
      text: "Диагонали трапеции $ABCD$ с основаниями $AD$ и $BC$ пересекаются в точке $O$. Докажите, что $AO\\cdot OB=CO\\cdot OD$.",
      sol: "Рассмотрим треугольники $AOD$ и $COB$.\n$\\angle AOD=\\angle COB$ как вертикальные; $\\angle OAD=\\angle OCB$ как накрест лежащие при параллельных прямых $AD$ и $BC$ и секущей $AC$.\nЗначит, треугольники $AOD$ и $COB$ подобны по двум углам, и $\\dfrac{AO}{CO}=\\dfrac{OD}{OB}$.\nПо свойству пропорции $AO\\cdot OB=CO\\cdot OD$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.O) * P.len(p.O, p.B), P.len(p.C, p.O) * P.len(p.O, p.D)) }; } },
  { ty: 17, tyName: "Трапеция", make(R) {
    const ad = R.int(9, 12), bc = R.int(3, 5), h = R.int(3, 5), sh = R.int(1, 3); const g = trap(ad, bc, h, sh); const M = P.mid(g.A, g.B), N = P.mid(g.C, g.D), K = P.mid(g.A, g.C), L = P.mid(g.B, g.D);
    return { pts: { ...g, M, N, K, L }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"], ["M", "N"]], ticks: [["A", "M", 1], ["M", "B", 1], ["C", "N", 2], ["N", "D", 2]] },
      text: "Точки $M$ и $N$ — середины боковых сторон $AB$ и $CD$ трапеции $ABCD$ с основаниями $AD$ и $BC$, точки $K$ и $L$ — середины её диагоналей $AC$ и $BD$. Докажите, что точки $K$ и $L$ лежат на отрезке $MN$.",
      sol: "В треугольнике $ABC$ отрезок $MK$ — средняя линия, поэтому $MK\\parallel BC$. В треугольнике $ABD$ отрезок $ML$ — средняя линия, поэтому $ML\\parallel AD$.\nСредняя линия трапеции $MN$ параллельна основаниям. Через точку $M$ проходит только одна прямая, параллельная $AD$ (а значит, и $BC$), поэтому точки $K$ и $L$ лежат на прямой $MN$.\nКроме того, $K$ и $L$ лежат внутри трапеции между её боковыми сторонами, значит, они лежат на отрезке $MN$." + PROOF_END,
      check: (p) => Math.abs(p.K[1] - p.M[1]) < 1e-9 && Math.abs(p.L[1] - p.M[1]) < 1e-9 }; } },
  { ty: 17, tyName: "Трапеция", make(R) {
    const ad = R.int(9, 11), bc = R.int(3, 5), h = R.int(3, 4), sh = R.int(1, 3); const g = trap(ad, bc, h, sh); const K = P.inter(g.A, P.add(g.A, P.bis(g.B, g.A, g.D)), g.B, P.add(g.B, P.bis(g.A, g.B, g.C)));
    return { pts: { ...g, K }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "K"], ["B", "K"]], angles: [{ at: "A", from: "K", to: "D", marks: 1 }, { at: "A", from: "B", to: "K", marks: 1 }, { at: "B", from: "A", to: "K", marks: 2 }, { at: "B", from: "K", to: "C", marks: 2 }] },
      text: "Биссектрисы углов $A$ и $B$ при боковой стороне $AB$ трапеции $ABCD$ (основания $AD$ и $BC$) пересекаются в точке $K$. Докажите, что треугольник $AKB$ прямоугольный.",
      sol: "Углы $A$ и $B$ — односторонние при параллельных прямых $AD$ и $BC$ и секущей $AB$, поэтому $\\angle A+\\angle B=180^\\circ$.\n$\\angle KAB+\\angle KBA=\\dfrac{\\angle A}{2}+\\dfrac{\\angle B}{2}=90^\\circ$, так как $AK$ и $BK$ — биссектрисы.\nТогда $\\angle AKB=180^\\circ-90^\\circ=90^\\circ$, и треугольник $AKB$ прямоугольный." + PROOF_END,
      check: (p) => eq(P.angle(p.A, p.K, p.B), 90) }; } },
  // ---------- равнобедренный треугольник ----------
  { ty: 18, tyName: "Равнобедренный треугольник и равенство", make(R) {
    const b = R.int(3, 4), h = R.int(5, 7); const A = [-b, 0], C = [b, 0], B = [0, h], M = P.mid(B, C), N = P.mid(A, B);
    return { pts: { A, B, C, M, N }, fig: { polys: [["A", "B", "C"]], segs: [["A", "M"], ["C", "N"]], ticks: [["A", "B", 1], ["B", "C", 1]] },
      text: "В равнобедренном треугольнике $ABC$ с основанием $AC$ проведены медианы $AM$ и $CN$. Докажите, что $AM=CN$.",
      sol: "$AN=\\dfrac{AB}{2}=\\dfrac{BC}{2}=CM$, так как $AB=BC$.\nВ треугольниках $ANC$ и $CMA$: $AN=CM$, $AC$ — общая сторона, $\\angle NAC=\\angle MCA$ как углы при основании равнобедренного треугольника.\nЗначит, треугольники $ANC$ и $CMA$ равны по двум сторонам и углу между ними, откуда $CN=AM$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.M), P.len(p.C, p.N)) }; } },
  { ty: 18, tyName: "Равнобедренный треугольник и равенство", make(R) {
    const b = R.int(3, 4), h = R.int(5, 7); const A = [-b, 0], C = [b, 0], B = [0, h]; const K = P.inter(A, P.add(A, P.bis(B, A, C)), B, C), L = P.inter(C, P.add(C, P.bis(B, C, A)), A, B);
    return { pts: { A, B, C, K, L }, fig: { polys: [["A", "B", "C"]], segs: [["A", "K"], ["C", "L"]], angles: [{ at: "A", from: "C", to: "K", marks: 1 }, { at: "A", from: "K", to: "B", marks: 1 }, { at: "C", from: "L", to: "A", marks: 1 }, { at: "C", from: "B", to: "L", marks: 1 }] },
      text: "В равнобедренном треугольнике $ABC$ с основанием $AC$ проведены биссектрисы $AK$ и $CL$. Докажите, что $AK=CL$.",
      sol: "Углы при основании равны: $\\angle BAC=\\angle BCA$, поэтому их половины тоже равны: $\\angle KAC=\\angle LCA$.\nВ треугольниках $AKC$ и $CLA$: $AC$ — общая сторона, $\\angle KCA=\\angle LAC$ (углы при основании), $\\angle KAC=\\angle LCA$.\nЗначит, треугольники равны по стороне и двум прилежащим к ней углам, откуда $AK=CL$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.K), P.len(p.C, p.L)) }; } },
  { ty: 18, tyName: "Равнобедренный треугольник и равенство", make(R) {
    const b = R.int(3, 4), h = R.int(5, 7); const A = [-b, 0], C = [b, 0], B = [0, h]; const K = P.foot(A, B, C), L = P.foot(C, A, B);
    return { pts: { A, B, C, K, L }, fig: { polys: [["A", "B", "C"]], segs: [["A", "K"], ["C", "L"]], angles: [{ at: "K", from: "A", to: "C", right: true }, { at: "L", from: "C", to: "A", right: true }] },
      text: "В равнобедренном треугольнике $ABC$ с основанием $AC$ проведены высоты $AK$ и $CL$ к боковым сторонам. Докажите, что $AK=CL$.",
      sol: "Рассмотрим прямоугольные треугольники $AKC$ и $CLA$ (углы при $K$ и $L$ прямые).\nУ них общая гипотенуза $AC$, а острые углы $\\angle KCA$ и $\\angle LAC$ равны как углы при основании равнобедренного треугольника.\nЗначит, треугольники равны по гипотенузе и острому углу, откуда $AK=CL$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.K), P.len(p.C, p.L)) }; } },
  { ty: 18, tyName: "Равнобедренный треугольник и равенство", make(R) {
    const b = R.int(3, 4), h = R.int(5, 7), t = R.pick([0.4, 0.5, 0.6]); const A = [-b, 0], C = [b, 0], B = [0, h], K = P.lerp(B, A, t), M = P.lerp(B, C, t);
    return { pts: { A, B, C, K, M }, fig: { polys: [["A", "B", "C"]], segs: [["A", "M"], ["C", "K"]], ticks: [["B", "K", 1], ["B", "M", 1]] },
      text: "На боковых сторонах $AB$ и $BC$ равнобедренного треугольника $ABC$ отмечены точки $K$ и $M$ так, что $BK=BM$. Докажите, что $AM=CK$.",
      sol: "Рассмотрим треугольники $ABM$ и $CBK$.\n$AB=CB$ как боковые стороны, $BM=BK$ по условию, угол $B$ — общий.\nЗначит, треугольники $ABM$ и $CBK$ равны по двум сторонам и углу между ними, откуда $AM=CK$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.M), P.len(p.C, p.K)) }; } },
  { ty: 18, tyName: "Равнобедренный треугольник и равенство", make(R) {
    const b = R.int(3, 5), h = R.int(4, 6); const A = [-b, 0], C = [b, 0], B = [0, h], M = [0, 0], K = P.foot(M, A, B), N = P.foot(M, C, B);
    return { pts: { A, B, C, M, K, N }, fig: { polys: [["A", "B", "C"]], segs: [["M", "K"], ["M", "N"]], ticks: [["A", "M", 1], ["M", "C", 1]], angles: [{ at: "K", from: "M", to: "B", right: true }, { at: "N", from: "M", to: "B", right: true }] },
      text: "Из середины $M$ основания $AC$ равнобедренного треугольника $ABC$ опущены перпендикуляры $MK$ и $MN$ на боковые стороны $AB$ и $BC$. Докажите, что $MK=MN$.",
      sol: "Рассмотрим прямоугольные треугольники $AKM$ и $CNM$ (углы при $K$ и $N$ прямые).\nГипотенузы равны: $AM=CM$, так как $M$ — середина $AC$; острые углы равны: $\\angle KAM=\\angle NCM$ как углы при основании равнобедренного треугольника.\nЗначит, треугольники равны по гипотенузе и острому углу, откуда $MK=MN$." + PROOF_END,
      check: (p) => eq(P.len(p.M, p.K), P.len(p.M, p.N)) }; } },
  { ty: 18, tyName: "Равнобедренный треугольник и равенство", make(R) {
    const b = R.int(3, 4), h = R.int(5, 7); const A = [-b, 0], C = [b, 0], B = [0, h]; const ext = P.add(B, P.sub(B, A)); const E = P.add(B, [3, 0]);
    return { pts: { A, B, C, D: ext, E }, fig: { polys: [["A", "B", "C"]], segs: [["B", "D"], ["B", "E"]], angles: [{ at: "B", from: "D", to: "E", marks: 1 }, { at: "B", from: "E", to: "C", marks: 1 }] },
      text: "Треугольник $ABC$ равнобедренный с основанием $AC$. На продолжении стороны $AB$ за точку $B$ отмечена точка $D$, а $BE$ — биссектриса угла $CBD$. Докажите, что $BE\\parallel AC$.",
      sol: "Угол $CBD$ — внешний угол треугольника $ABC$ при вершине $B$, он равен сумме двух углов, не смежных с ним: $\\angle CBD=\\angle A+\\angle C=2\\angle A$ (углы при основании равны).\nБиссектриса делит его пополам: $\\angle DBE=\\dfrac{\\angle CBD}{2}=\\angle A$, то есть $\\angle DBE=\\angle BAC$.\nЭти углы — соответственные при прямых $BE$ и $AC$ и секущей $AD$, они равны, поэтому $BE\\parallel AC$." + PROOF_END,
      check: (p) => par(p.B, p.E, p.A, p.C) && eq(P.angle(p.D, p.B, p.E), P.angle(p.E, p.B, p.C)) }; } },
  { ty: 18, tyName: "Равнобедренный треугольник и равенство", make(R) {
    const b = R.int(3, 4), h = R.int(5, 6), t = R.pick([0.35, 0.4, 0.6]); const A = [-b, 0], C = [b, 0], B = [0, h], M = P.lerp(A, C, t), K = P.inter(M, P.add(M, P.sub(C, B)), A, B), N = P.inter(M, P.add(M, P.sub(A, B)), C, B);
    return { pts: { A, B, C, M, K, N }, fig: { polys: [["A", "B", "C"]], segs: [["M", "K"], ["M", "N"]] },
      text: "Через точку $M$ основания $AC$ равнобедренного треугольника $ABC$ проведены прямые, параллельные боковым сторонам; они пересекают $AB$ и $BC$ в точках $K$ и $N$. Докажите, что периметр четырёхугольника $BKMN$ равен $AB+BC$.",
      sol: "$MK\\parallel BC$, поэтому $\\angle KMA=\\angle BCA$ как соответственные. Углы при основании равны: $\\angle BCA=\\angle BAC$, значит, $\\angle KMA=\\angle KAM$, и $KM=AK$.\nАналогично $MN\\parallel AB$ даёт $\\angle NMC=\\angle BAC=\\angle BCA$, поэтому $MN=NC$.\nПериметр $BKMN$: $BK+KM+MN+NB=BK+AK+NC+NB=AB+BC$." + PROOF_END,
      check: (p) => eq(P.len(p.B, p.K) + P.len(p.K, p.M) + P.len(p.M, p.N) + P.len(p.N, p.B), P.len(p.A, p.B) + P.len(p.B, p.C)) }; } },
  { ty: 18, tyName: "Равнобедренный треугольник и равенство", make(R) {
    const A = [0, 0], C = [R.int(9, 11), 0], B = [R.int(3, 5), R.int(4, 6)]; const I = P.incircle(A, B, C).c; const M = P.inter(I, P.add(I, [1, 0]), A, B), N = P.inter(I, P.add(I, [1, 0]), C, B);
    return { pts: { A, B, C, I, M, N }, fig: { polys: [["A", "B", "C"]], segs: [["A", "I"], ["C", "I"], ["M", "N"]], angles: [{ at: "A", from: "C", to: "I", marks: 1 }, { at: "A", from: "I", to: "B", marks: 1 }, { at: "C", from: "I", to: "A", marks: 2 }, { at: "C", from: "B", to: "I", marks: 2 }] },
      text: "Биссектрисы углов $A$ и $C$ треугольника $ABC$ пересекаются в точке $I$. Через точку $I$ проведена прямая, параллельная $AC$, она пересекает стороны $AB$ и $BC$ в точках $M$ и $N$. Докажите, что $MN=AM+CN$.",
      sol: "$\\angle MIA=\\angle IAC$ как накрест лежащие при $MN\\parallel AC$ и секущей $AI$, а $\\angle IAC=\\angle MAI$, так как $AI$ — биссектриса. Значит, $\\angle MIA=\\angle MAI$, треугольник $AMI$ равнобедренный и $MI=AM$.\nАналогично $\\angle NIC=\\angle ICA=\\angle NCI$, поэтому $NI=CN$.\nТочка $I$ лежит на отрезке $MN$, поэтому $MN=MI+IN=AM+CN$." + PROOF_END,
      check: (p) => eq(P.len(p.M, p.N), P.len(p.A, p.M) + P.len(p.C, p.N)) }; } },
  // ---------- треугольники: медианы, высоты, прямой угол ----------
  { ty: 19, tyName: "Медианы, высоты, средние линии", make(R) {
    const r = R.int(4, 5), a1 = R.int(110, 150), a2 = R.int(20, 60); const A = [-r, 0], C = [r, 0], B = pt(r, R.chance(0.5) ? a1 : a2), M = [0, 0];
    return { pts: { A, B, C, M }, fig: { polys: [["A", "B", "C"]], segs: [["B", "M"]], ticks: [["A", "M", 1], ["M", "C", 1], ["B", "M", 1]] },
      text: "В треугольнике $ABC$ медиана $BM$ равна половине стороны $AC$. Докажите, что угол $ABC$ прямой.",
      sol: "$M$ — середина $AC$ и $BM=\\dfrac{AC}{2}$, поэтому $MA=MB=MC$.\nТреугольник $AMB$ равнобедренный: $\\angle MAB=\\angle MBA=\\alpha$; треугольник $CMB$ равнобедренный: $\\angle MCB=\\angle MBC=\\gamma$.\nСумма углов треугольника $ABC$: $\\alpha+(\\alpha+\\gamma)+\\gamma=180^\\circ$, откуда $\\alpha+\\gamma=90^\\circ$.\nНо $\\angle ABC=\\alpha+\\gamma=90^\\circ$." + PROOF_END,
      check: (p) => eq(P.angle(p.A, p.B, p.C), 90) }; } },
  { ty: 19, tyName: "Медианы, высоты, средние линии", make(R) {
    const a = R.int(5, 8), b = R.int(3, 5); const C = [0, 0], A = [0, b], B = [a, 0], M = P.mid(A, B), Dd = [a, b];
    return { pts: { A, B, C, M, D: Dd }, fig: { polys: [["A", "B", "C"]], segs: [["C", "M"]], dashed: [["A", "D"], ["B", "D"], ["M", "D"]], angles: [{ at: "C", from: "B", to: "A", right: true }] },
      text: "В прямоугольном треугольнике $ABC$ с прямым углом $C$ проведена медиана $CM$. Докажите, что $CM=\\dfrac{AB}{2}$.",
      sol: "Отложим на продолжении медианы $CM$ за точку $M$ отрезок $MD=CM$. В четырёхугольнике $ACBD$ диагонали $AB$ и $CD$ точкой пересечения $M$ делятся пополам, значит, $ACBD$ — параллелограмм.\nПараллелограмм с прямым углом $C$ — прямоугольник, а диагонали прямоугольника равны: $CD=AB$.\nТогда $CM=\\dfrac{CD}{2}=\\dfrac{AB}{2}$." + PROOF_END,
      check: (p) => eq(P.len(p.C, p.M), P.len(p.A, p.B) / 2) }; } },
  { ty: 19, tyName: "Медианы, высоты, средние линии", make(R) {
    const A = [0, 0], B = [R.int(2, 4), R.int(5, 7)], C = [R.int(8, 10), 0]; const Dd = P.inter(A, P.add(A, P.bis(B, A, C)), B, C), K = P.foot(Dd, A, B), M = P.foot(Dd, A, C);
    return { pts: { A, B, C, D: Dd, K, M }, fig: { polys: [["A", "B", "C"]], segs: [["A", "D"], ["D", "K"], ["D", "M"]], angles: [{ at: "K", from: "D", to: "A", right: true }, { at: "M", from: "D", to: "C", right: true }, { at: "A", from: "M", to: "D", marks: 1 }, { at: "A", from: "D", to: "K", marks: 1 }] },
      text: "Биссектриса угла $A$ треугольника $ABC$ пересекает сторону $BC$ в точке $D$. Из точки $D$ опущены перпендикуляры $DK$ и $DM$ на прямые $AB$ и $AC$. Докажите, что $AK=AM$.",
      sol: "Рассмотрим прямоугольные треугольники $AKD$ и $AMD$ (углы при $K$ и $M$ прямые).\nУ них общая гипотенуза $AD$, а $\\angle KAD=\\angle MAD$, так как $AD$ — биссектриса.\nЗначит, треугольники равны по гипотенузе и острому углу, откуда $AK=AM$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.K), P.len(p.A, p.M)) }; } },
  { ty: 19, tyName: "Медианы, высоты, средние линии", make(R) {
    const O = [0, 0], A = pt(R.int(3, 4), R.int(150, 170)), C = pt(R.int(3, 5), R.int(100, 125)); const B = P.mul(A, -1), Dd = P.mul(C, -1);
    return { pts: { O, A, B, C, D: Dd }, fig: { segs: [["A", "B"], ["C", "D"], ["A", "C"], ["B", "D"]], ticks: [["A", "O", 1], ["O", "B", 1], ["C", "O", 2], ["O", "D", 2]] },
      text: "Отрезки $AB$ и $CD$ пересекаются в точке $O$, которая является серединой каждого из них. Докажите, что $AC\\parallel BD$.",
      sol: "Рассмотрим треугольники $AOC$ и $BOD$: $AO=BO$ и $CO=DO$ по условию, $\\angle AOC=\\angle BOD$ как вертикальные.\nЗначит, треугольники равны по двум сторонам и углу между ними, и $\\angle OAC=\\angle OBD$.\nЭти углы — накрест лежащие при прямых $AC$ и $BD$ и секущей $AB$; они равны, поэтому $AC\\parallel BD$." + PROOF_END,
      check: (p) => par(p.A, p.C, p.B, p.D) }; } },
  { ty: 19, tyName: "Медианы, высоты, средние линии", make(R) {
    const A = [0, 0], B = [R.int(1, 3), R.int(4, 6)], C = [R.int(7, 9), R.int(4, 7)], Dd = [R.int(8, 10), R.int(-1, 1)]; if (!convex([A, B, C, Dd])) return null;
    const K = P.mid(A, B), L = P.mid(B, C), M = P.mid(C, Dd), N = P.mid(Dd, A);
    return { pts: { A, B, C, D: Dd, K, L, M, N }, fig: { polys: [["A", "B", "C", "D"], ["K", "L", "M", "N"]], dashed: [["A", "C"]] },
      text: "Точки $K$, $L$, $M$ и $N$ — середины сторон $AB$, $BC$, $CD$ и $DA$ выпуклого четырёхугольника $ABCD$. Докажите, что $KLMN$ — параллелограмм.",
      sol: "Проведём диагональ $AC$. В треугольнике $ABC$ отрезок $KL$ — средняя линия, поэтому $KL\\parallel AC$ и $KL=\\dfrac{AC}{2}$.\nВ треугольнике $ADC$ отрезок $NM$ — средняя линия: $NM\\parallel AC$ и $NM=\\dfrac{AC}{2}$.\nЗначит, $KL\\parallel NM$ и $KL=NM$: две противоположные стороны четырёхугольника $KLMN$ равны и параллельны, и $KLMN$ — параллелограмм." + PROOF_END,
      check: (p) => par(p.K, p.L, p.N, p.M) && eq(P.len(p.K, p.L), P.len(p.N, p.M)) }; } },
  { ty: 19, tyName: "Медианы, высоты, средние линии", make(R) {
    // равные диагонали → середины сторон образуют ромб
    const A = [0, 0], C = [R.int(8, 10), R.int(1, 3)], dl = P.len(A, C); const ang = R.int(55, 80), mid = P.lerp(A, C, R.pick([0.4, 0.5, 0.6])), u = P.rot(P.unit(P.sub(C, A)), D(ang)); const s = R.pick([0.35, 0.45, 0.55]); const B = P.add(mid, P.mul(u, dl * s)), Dd = P.add(mid, P.mul(u, -dl * (1 - s)));
    const K = P.mid(A, B), L = P.mid(B, C), M = P.mid(C, Dd), N = P.mid(Dd, A);
    return { pts: { A, B, C, D: Dd, K, L, M, N }, fig: { polys: [["A", "B", "C", "D"], ["K", "L", "M", "N"]], dashed: [["A", "C"], ["B", "D"]], ticks: [["A", "C", 1], ["B", "D", 1]] },
      text: "Диагонали выпуклого четырёхугольника $ABCD$ равны. Точки $K$, $L$, $M$ и $N$ — середины сторон $AB$, $BC$, $CD$ и $DA$. Докажите, что $KLMN$ — ромб.",
      sol: "$KL$ и $NM$ — средние линии треугольников $ABC$ и $ADC$, поэтому $KL\\parallel NM\\parallel AC$ и $KL=NM=\\dfrac{AC}{2}$; значит, $KLMN$ — параллелограмм.\n$LM$ — средняя линия треугольника $BCD$, поэтому $LM=\\dfrac{BD}{2}$.\nТак как $AC=BD$, то $KL=\\dfrac{AC}{2}=\\dfrac{BD}{2}=LM$. Параллелограмм с равными соседними сторонами — ромб." + PROOF_END,
      check: (p) => eq(P.len(p.K, p.L), P.len(p.L, p.M)) && eq(P.len(p.L, p.M), P.len(p.M, p.N)) }; } },
  { ty: 19, tyName: "Медианы, высоты, средние линии", make(R) {
    const O = [0, 0], A = [-R.int(3, 5), 0], C = [R.int(4, 6), 0], B = [0, R.int(3, 5)], Dd = [0, -R.int(2, 4)]; const K = P.mid(A, B), L = P.mid(B, C), M = P.mid(C, Dd), N = P.mid(Dd, A);
    return { pts: { A, B, C, D: Dd, K, L, M, N }, fig: { polys: [["A", "B", "C", "D"], ["K", "L", "M", "N"]], dashed: [["A", "C"], ["B", "D"]] },
      text: "Диагонали выпуклого четырёхугольника $ABCD$ перпендикулярны. Точки $K$, $L$, $M$ и $N$ — середины сторон $AB$, $BC$, $CD$ и $DA$. Докажите, что $KLMN$ — прямоугольник.",
      sol: "$KL$ и $NM$ — средние линии треугольников $ABC$ и $ADC$: $KL\\parallel NM\\parallel AC$ и $KL=NM$, поэтому $KLMN$ — параллелограмм.\n$LM$ — средняя линия треугольника $BCD$, поэтому $LM\\parallel BD$.\nТак как $AC\\perp BD$, а $KL\\parallel AC$ и $LM\\parallel BD$, то $KL\\perp LM$. Параллелограмм с прямым углом — прямоугольник." + PROOF_END,
      check: (p) => perp(p.K, p.L, p.L, p.M) }; } },
  { ty: 19, tyName: "Медианы, высоты, средние линии", make(R) {
    const A = [0, 0], C = [R.int(9, 11), 0], B = [R.int(3, 6), R.int(5, 7)]; if (!acute(A, B, C)) return null; const A1 = P.foot(A, B, C), C1 = P.foot(C, A, B);
    return { pts: { A, B, C, "A₁": A1, "C₁": C1 }, fig: { polys: [["A", "B", "C"]], segs: [["A", "A₁"], ["C", "C₁"], ["A₁", "C₁"]], angles: [{ at: "A₁", from: "A", to: "C", right: true }, { at: "C₁", from: "C", to: "A", right: true }] },
      text: "В остроугольном треугольнике $ABC$ проведены высоты $AA_1$ и $CC_1$. Докажите, что треугольники $A_1BC_1$ и $ABC$ подобны.",
      sol: "Прямоугольные треугольники $ABA_1$ и $CBC_1$ имеют общий острый угол $B$, поэтому они подобны, и $\\dfrac{BA_1}{BC_1}=\\dfrac{BA}{BC}$, то есть $\\dfrac{BA_1}{BA}=\\dfrac{BC_1}{BC}$.\nВ треугольниках $A_1BC_1$ и $ABC$ угол $B$ общий, а стороны, его заключающие, пропорциональны: $\\dfrac{BA_1}{BA}=\\dfrac{BC_1}{BC}$.\nЗначит, треугольники $A_1BC_1$ и $ABC$ подобны по двум пропорциональным сторонам и углу между ними." + PROOF_END,
      check: (p) => eq(P.len(p.B, p["A₁"]) / P.len(p.B, p.A), P.len(p.B, p["C₁"]) / P.len(p.B, p.C)) && P.angle(p.A, p.B, p.C) < 90 && P.angle(p.B, p.A, p.C) < 90 && P.angle(p.B, p.C, p.A) < 90 }; } },
  { ty: 19, tyName: "Медианы, высоты, средние линии", make(R) {
    const A = [0, 0], C = [R.int(9, 11), 0], B = [R.int(3, 6), R.int(5, 7)]; if (!acute(A, B, C)) return null; const A1 = P.foot(A, B, C), B1 = P.foot(B, A, C), H = P.inter(A, A1, B, B1);
    return { pts: { A, B, C, H, "A₁": A1, "B₁": B1 }, fig: { polys: [["A", "B", "C"]], segs: [["A", "A₁"], ["B", "B₁"]], angles: [{ at: "A₁", from: "A", to: "C", right: true }, { at: "B₁", from: "B", to: "C", right: true }] },
      text: "Высоты $AA_1$ и $BB_1$ остроугольного треугольника $ABC$ пересекаются в точке $H$. Докажите, что $AH\\cdot HA_1=BH\\cdot HB_1$.",
      sol: "Рассмотрим прямоугольные треугольники $AHB_1$ и $BHA_1$ (углы при $B_1$ и $A_1$ прямые).\n$\\angle AHB_1=\\angle BHA_1$ как вертикальные, поэтому треугольники подобны по двум углам.\nИз подобия $\\dfrac{AH}{BH}=\\dfrac{HB_1}{HA_1}$, откуда $AH\\cdot HA_1=BH\\cdot HB_1$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.H) * P.len(p.H, p["A₁"]), P.len(p.B, p.H) * P.len(p.H, p["B₁"])) }; } },
  { ty: 20, tyName: "Подобие треугольников", make(R) {
    const a = R.int(6, 9), b = R.int(3, 6); const C = [0, 0], A = [0, b], B = [a, 0], H = P.foot(C, A, B);
    return { pts: { A, B, C, H }, fig: { polys: [["A", "B", "C"]], segs: [["C", "H"]], angles: [{ at: "C", from: "B", to: "A", right: true }, { at: "H", from: "C", to: "B", right: true }] },
      text: "В прямоугольном треугольнике $ABC$ с прямым углом $C$ проведена высота $CH$. Докажите, что $CH^2=AH\\cdot HB$.",
      sol: "$\\angle ACH=90^\\circ-\\angle A$ (из треугольника $ACH$) и $\\angle B=90^\\circ-\\angle A$ (из треугольника $ABC$), поэтому $\\angle ACH=\\angle B$.\nПрямоугольные треугольники $ACH$ и $CBH$ подобны по острому углу: $\\angle ACH=\\angle CBH$.\nИз подобия $\\dfrac{AH}{CH}=\\dfrac{CH}{HB}$, откуда $CH^2=AH\\cdot HB$." + PROOF_END,
      check: (p) => eq(P.len(p.C, p.H) ** 2, P.len(p.A, p.H) * P.len(p.H, p.B)) }; } },
  { ty: 20, tyName: "Подобие треугольников", make(R) {
    const a = R.int(6, 9), b = R.int(3, 6); const C = [0, 0], A = [0, b], B = [a, 0], H = P.foot(C, A, B);
    return { pts: { A, B, C, H }, fig: { polys: [["A", "B", "C"]], segs: [["C", "H"]], angles: [{ at: "C", from: "B", to: "A", right: true }, { at: "H", from: "C", to: "B", right: true }] },
      text: "В прямоугольном треугольнике $ABC$ с прямым углом $C$ проведена высота $CH$. Докажите, что $AC^2=AH\\cdot AB$.",
      sol: "Прямоугольные треугольники $ACH$ (прямой угол $H$) и $ABC$ (прямой угол $C$) имеют общий острый угол $A$, поэтому они подобны.\nСоответственные стороны пропорциональны (в каждом треугольнике берём отношение катета, прилежащего к углу $A$, к гипотенузе): $\\dfrac{AH}{AC}=\\dfrac{AC}{AB}$.\nОтсюда $AC^2=AH\\cdot AB$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.C) ** 2, P.len(p.A, p.H) * P.len(p.A, p.B)) }; } },
  { ty: 20, tyName: "Подобие треугольников", make(R) {
    const A = [0, 0], C = [R.int(9, 11), 0], B = [R.int(3, 6), R.int(5, 7)], t = R.pick([0.35, 0.4, 0.55, 0.6]); const M = P.lerp(B, A, t), N = P.lerp(B, C, t);
    return { pts: { A, B, C, M, N }, fig: { polys: [["A", "B", "C"]], segs: [["M", "N"]] },
      text: "Прямая, параллельная стороне $AC$ треугольника $ABC$, пересекает стороны $AB$ и $BC$ в точках $M$ и $N$. Докажите, что $BM\\cdot BC=BN\\cdot BA$.",
      sol: "$\\angle BMN=\\angle BAC$ как соответственные при $MN\\parallel AC$ и секущей $AB$; угол $B$ — общий для треугольников $MBN$ и $ABC$.\nЗначит, треугольники $MBN$ и $ABC$ подобны по двум углам, и $\\dfrac{BM}{BA}=\\dfrac{BN}{BC}$.\nПо свойству пропорции $BM\\cdot BC=BN\\cdot BA$." + PROOF_END,
      check: (p) => eq(P.len(p.B, p.M) * P.len(p.B, p.C), P.len(p.B, p.N) * P.len(p.B, p.A)) }; } },
  { ty: 20, tyName: "Подобие треугольников", make(R) {
    const A = [0, 0], C = [R.int(9, 11), 0], B = [R.int(2, 4), R.int(5, 7)]; // точка K на AC: угол ABK = углу C
    const cAng = P.angle(B, C, A), u = P.rot(P.unit(P.sub(A, B)), D(cAng)); const K = P.inter(B, P.add(B, u), A, C); if (!(K[0] > 0.5 && K[0] < C[0] - 0.5)) return null;
    return { pts: { A, B, C, K }, fig: { polys: [["A", "B", "C"]], segs: [["B", "K"]], angles: [{ at: "B", from: "A", to: "K", marks: 1 }, { at: "C", from: "B", to: "A", marks: 1 }] },
      text: "На стороне $AC$ треугольника $ABC$ отмечена точка $K$ так, что $\\angle ABK=\\angle ACB$. Докажите, что $AB^2=AK\\cdot AC$.",
      sol: "В треугольниках $ABK$ и $ACB$ угол $A$ общий, а $\\angle ABK=\\angle ACB$ по условию. Значит, треугольники подобны по двум углам.\nСоответственные стороны пропорциональны: $\\dfrac{AB}{AC}=\\dfrac{AK}{AB}$.\nОтсюда $AB^2=AK\\cdot AC$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.B) ** 2, P.len(p.A, p.K) * P.len(p.A, p.C)) }; } },
  { ty: 20, tyName: "Подобие треугольников", make(R) {
    const k = R.pick([0.4, 0.5, 0.6]); const A = [0, 0], B = [R.int(2, 3), R.int(5, 6)], C = [R.int(9, 10), 0], O = P.lerp(A, C, R.pick([0.4, 0.5])); // OC = k·OA, OD = k·OB (по разные стороны от O)
    const C2 = P.add(O, P.mul(P.sub(O, A), k)), D2 = P.add(O, P.mul(P.sub(O, B), k));
    return { pts: { A, B, C: C2, D: D2, O }, fig: { segs: [["A", "C"], ["B", "D"], ["A", "B"], ["C", "D"]] },
      text: "Отрезки $AC$ и $BD$ пересекаются в точке $O$, причём $\\dfrac{AO}{OC}=\\dfrac{BO}{OD}$. Докажите, что $AB\\parallel CD$.",
      sol: "В треугольниках $AOB$ и $COD$ углы $AOB$ и $COD$ равны как вертикальные, а стороны, их заключающие, пропорциональны: $\\dfrac{AO}{CO}=\\dfrac{BO}{DO}$.\nЗначит, треугольники $AOB$ и $COD$ подобны, и $\\angle OAB=\\angle OCD$.\nЭти углы — накрест лежащие при прямых $AB$ и $CD$ и секущей $AC$; они равны, поэтому $AB\\parallel CD$." + PROOF_END,
      check: (p) => par(p.A, p.B, p.C, p.D) }; } },
  // ---------- площади ----------
  { ty: 21, tyName: "Равновеликие фигуры", make(R) {
    const A = [0, 0], C = [R.int(8, 11), 0], B = [R.int(2, 7), R.int(4, 6)], M = P.mid(A, C), H = P.foot(B, A, C);
    return { pts: { A, B, C, M, H }, fig: { polys: [["A", "B", "C"]], segs: [["B", "M"]], dashed: [["B", "H"]], ticks: [["A", "M", 1], ["M", "C", 1]], angles: [{ at: "H", from: "B", to: "C", right: true }] },
      text: "Отрезок $BM$ — медиана треугольника $ABC$. Докажите, что площади треугольников $ABM$ и $CBM$ равны.",
      sol: "Проведём высоту $BH$ треугольника $ABC$; она же является высотой треугольников $ABM$ и $CBM$, проведённой к сторонам $AM$ и $CM$.\n$S_{ABM}=\\dfrac12\\cdot AM\\cdot BH$, $S_{CBM}=\\dfrac12\\cdot CM\\cdot BH$.\nТак как $AM=CM$, площади равны." + PROOF_END,
      check: (p) => eq(area(p.A, p.B, p.M), area(p.C, p.B, p.M)) }; } },
  { ty: 21, tyName: "Равновеликие фигуры", make(R) {
    const g = pgram(R.int(7, 9), R.int(3, 5), R.int(55, 75)), M = P.lerp(g.D, g.C, R.pick([0.3, 0.4, 0.6, 0.7]));
    return { pts: { ...g, M }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "M"], ["B", "M"]] },
      text: "Точка $M$ лежит на стороне $CD$ параллелограмма $ABCD$. Докажите, что площадь треугольника $ABM$ равна половине площади параллелограмма.",
      sol: "Пусть $h$ — расстояние между параллельными прямыми $AB$ и $CD$; это высота параллелограмма, проведённая к стороне $AB$.\nТочка $M$ лежит на прямой $CD$, поэтому высота треугольника $ABM$, проведённая к стороне $AB$, тоже равна $h$.\n$S_{ABM}=\\dfrac12\\cdot AB\\cdot h=\\dfrac12S_{ABCD}$." + PROOF_END,
      check: (p) => eq(area(p.A, p.B, p.M), area(p.A, p.B, p.C, p.D) / 2) }; } },
  { ty: 21, tyName: "Равновеликие фигуры", make(R) {
    const g = pgram(R.int(7, 9), R.int(3, 5), R.int(55, 75)), O = P.mid(g.A, g.C);
    return { pts: { ...g, O }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"]] },
      text: "Диагонали параллелограмма $ABCD$ пересекаются в точке $O$. Докажите, что площади треугольников $AOB$, $BOC$, $COD$ и $DOA$ равны.",
      sol: "Диагонали параллелограмма точкой пересечения делятся пополам: $AO=OC$, $BO=OD$.\nВ треугольнике $ABC$ отрезок $BO$ — медиана, поэтому $S_{AOB}=S_{BOC}$ (у них равные основания $AO$ и $OC$ и общая высота из вершины $B$).\nАналогично $CO$ — медиана треугольника $BCD$: $S_{BOC}=S_{COD}$, и $DO$ — медиана треугольника $CDA$: $S_{COD}=S_{DOA}$.\nЗначит, все четыре площади равны." + PROOF_END,
      check: (p) => eq(area(p.A, p.O, p.B), area(p.B, p.O, p.C)) && eq(area(p.C, p.O, p.D), area(p.D, p.O, p.A)) }; } },
  { ty: 21, tyName: "Равновеликие фигуры", make(R) {
    const A = [0, 0], C = [R.int(9, 11), 0], B = [R.int(3, 6), R.int(5, 7)], M = P.mid(B, C), N = P.mid(A, C), G = P.inter(A, M, B, N);
    return { pts: { A, B, C, M, N, G }, fig: { polys: [["A", "B", "C"]], segs: [["A", "M"], ["B", "N"], ["C", "G"]], ticks: [["B", "M", 1], ["M", "C", 1], ["A", "N", 2], ["N", "C", 2]] },
      text: "Медианы $AM$ и $BN$ треугольника $ABC$ пересекаются в точке $G$. Докажите, что площади треугольников $AGB$, $BGC$ и $CGA$ равны.",
      sol: "Медианы треугольника пересекаются в одной точке, поэтому прямая $CG$ — тоже медиана. Медиана делит треугольник на два равновеликих: в треугольнике $BGC$ отрезок $GM$ — медиана, $S_{BGM}=S_{CGM}$; в треугольнике $ABC$ медиана $AM$: $S_{ABM}=S_{ACM}$.\nВычитая, получаем $S_{AGB}=S_{ABM}-S_{BGM}=S_{ACM}-S_{CGM}=S_{AGC}$.\nАналогично, используя медиану $BN$, получаем $S_{AGB}=S_{BGC}$. Значит, все три площади равны." + PROOF_END,
      check: (p) => eq(area(p.A, p.G, p.B), area(p.B, p.G, p.C)) && eq(area(p.B, p.G, p.C), area(p.C, p.G, p.A)) }; } },
  { ty: 21, tyName: "Равновеликие фигуры", make(R) {
    const A = [0, 0], B = [R.int(1, 3), R.int(4, 6)], C = [R.int(7, 9), R.int(4, 7)], Dd = [R.int(8, 10), R.int(-1, 1)]; const O = P.inter(A, C, B, Dd);
    return { pts: { A, B, C, D: Dd, O }, fig: { polys: [["A", "B", "C", "D"]], segs: [["A", "C"], ["B", "D"]] },
      text: "Диагонали выпуклого четырёхугольника $ABCD$ пересекаются в точке $O$. Докажите, что $S_{AOB}\\cdot S_{COD}=S_{BOC}\\cdot S_{AOD}$.",
      sol: "Треугольники $AOB$ и $BOC$ имеют общую высоту из вершины $B$ на прямую $AC$, поэтому их площади относятся как основания: $\\dfrac{S_{AOB}}{S_{BOC}}=\\dfrac{AO}{OC}$.\nТреугольники $AOD$ и $COD$ имеют общую высоту из вершины $D$: $\\dfrac{S_{AOD}}{S_{COD}}=\\dfrac{AO}{OC}$.\nЗначит, $\\dfrac{S_{AOB}}{S_{BOC}}=\\dfrac{S_{AOD}}{S_{COD}}$, откуда $S_{AOB}\\cdot S_{COD}=S_{BOC}\\cdot S_{AOD}$." + PROOF_END,
      check: (p) => eq(area(p.A, p.O, p.B) * area(p.C, p.O, p.D), area(p.B, p.O, p.C) * area(p.A, p.O, p.D)) }; } },
  { ty: 21, tyName: "Равновеликие фигуры", make(R) {
    const ad = R.int(8, 11), bc = R.int(3, 5), h = R.int(3, 5), sh = R.int(1, 3); const g = trap(ad, bc, h, sh); const M = P.mid(g.B, g.C), N = P.mid(g.A, g.D);
    return { pts: { ...g, M, N }, fig: { polys: [["A", "B", "C", "D"]], segs: [["M", "N"]], ticks: [["B", "M", 1], ["M", "C", 1], ["A", "N", 2], ["N", "D", 2]] },
      text: "Точки $M$ и $N$ — середины оснований $BC$ и $AD$ трапеции $ABCD$. Докажите, что отрезок $MN$ делит трапецию на две равновеликие части.",
      sol: "Отрезок $MN$ делит трапецию на две трапеции $ABMN$ и $MCDN$; высоты у них одинаковы и равны высоте $h$ исходной трапеции.\n$S_{ABMN}=\\dfrac{BM+AN}{2}\\cdot h$, $S_{MCDN}=\\dfrac{MC+ND}{2}\\cdot h$.\nТак как $BM=MC$ и $AN=ND$, эти площади равны." + PROOF_END,
      check: (p) => eq(area(p.A, p.B, p.M, p.N), area(p.M, p.C, p.D, p.N)) }; } },
  // ---------- окружности ----------
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r = 4, O = [0, 0], a = R.int(10, 40), b = a + R.int(55, 75), c = R.int(200, 230), dlt = b - a; const A = pt(r, a), B = pt(r, b), C = pt(r, c), Dd = pt(r, c + dlt), K = P.mid(A, B), M = P.mid(C, Dd);
    return { pts: { O, A, B, C, D: Dd, K, M }, fig: { circles: [{ c: "O", r }], segs: [["A", "B"], ["C", "D"], ["O", "K"], ["O", "M"]], dashed: [["O", "A"], ["O", "B"], ["O", "C"], ["O", "D"]], ticks: [["A", "B", 1], ["C", "D", 1]], angles: [{ at: "K", from: "O", to: "B", right: true }, { at: "M", from: "O", to: "D", right: true }] },
      text: "Хорды $AB$ и $CD$ окружности с центром $O$ равны. Отрезки $OK$ и $OM$ — перпендикуляры к хордам $AB$ и $CD$. Докажите, что $OK=OM$.",
      sol: "Треугольники $AOB$ и $COD$ равны по трём сторонам: $OA=OB=OC=OD$ (радиусы) и $AB=CD$ по условию.\nВ равных треугольниках высоты, проведённые к соответственным сторонам $AB$ и $CD$, равны.\n$OK$ и $OM$ — именно эти высоты, поэтому $OK=OM$." + PROOF_END,
      check: (p) => eq(P.len(p.O, p.K), P.len(p.O, p.M)) }; } },
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r = R.int(2, 3), O = [0, 0], d = R.int(6, 8), Pp = [d, 0], al = Math.acos(r / d); const A = [r * Math.cos(al), r * Math.sin(al)], B = [r * Math.cos(al), -r * Math.sin(al)], H = P.inter(A, B, O, Pp);
    return { pts: { O, P: Pp, A, B, H }, fig: { circles: [{ c: "O", r }], segs: [["P", "A"], ["P", "B"], ["A", "B"], ["O", "P"], ["O", "A"], ["O", "B"]], angles: [{ at: "A", from: "O", to: "P", right: true }, { at: "B", from: "O", to: "P", right: true }] },
      text: "Из точки $P$, лежащей вне окружности с центром $O$, проведены две касательные, касающиеся окружности в точках $A$ и $B$. Докажите, что прямые $OP$ и $AB$ перпендикулярны.",
      sol: "Отрезки касательных, проведённых из одной точки, равны: $PA=PB$. Значит, точка $P$ равноудалена от концов отрезка $AB$ и лежит на серединном перпендикуляре к $AB$.\nТочка $O$ тоже равноудалена от $A$ и $B$ ($OA=OB$ — радиусы) и лежит на том же серединном перпендикуляре.\nЧерез две точки проходит единственная прямая, поэтому $OP$ — серединный перпендикуляр к $AB$, и $OP\\perp AB$." + PROOF_END,
      check: (p) => perp(p.O, p.P, p.A, p.B) }; } },
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r = 4, O = [0, 0], a = R.int(25, 65); const A = [-r, 0], B = [r, 0], C = pt(r, 180 - a), Dd = pt(r, a);
    return { pts: { O, A, B, C, D: Dd }, fig: { circles: [{ c: "O", r }], segs: [["A", "B"], ["C", "D"], ["A", "C"], ["B", "D"], ["B", "C"]] },
      text: "$AB$ — диаметр окружности, хорда $CD$ параллельна $AB$ (точка $C$ ближе к $A$, чем к $B$). Докажите, что $AC=BD$.",
      sol: "$\\angle ABC=\\angle BCD$ как накрест лежащие при параллельных прямых $AB$ и $CD$ и секущей $BC$.\nЭти углы вписанные: $\\angle ABC$ опирается на дугу $AC$, а $\\angle BCD$ — на дугу $BD$ (дуги, не содержащие других отмеченных точек). Равные вписанные углы опираются на равные дуги, поэтому дуги $AC$ и $BD$ равны.\nРавные дуги стягиваются равными хордами: $AC=BD$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.C), P.len(p.B, p.D)) }; } },
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r = 4, O = [0, 0]; const A = pt(r, R.int(140, 170)), B = pt(r, R.int(-40, -10)), C = pt(r, R.int(60, 100)), Dd = pt(r, R.int(-150, -120)); const E = P.inter(A, B, C, Dd);
    return { pts: { O, A, B, C, D: Dd, E }, hide: ["O"], fig: { circles: [{ c: "O", r }], segs: [["A", "B"], ["C", "D"], ["A", "C"], ["B", "D"]] },
      text: "Хорды $AB$ и $CD$ окружности пересекаются в точке $E$. Докажите, что $AE\\cdot EB=CE\\cdot ED$.",
      sol: "Рассмотрим треугольники $AEC$ и $DEB$.\n$\\angle CAB=\\angle CDB$ как вписанные углы, опирающиеся на одну и ту же дугу $CB$; $\\angle AEC=\\angle DEB$ как вертикальные.\nЗначит, треугольники $AEC$ и $DEB$ подобны по двум углам, и $\\dfrac{AE}{DE}=\\dfrac{CE}{BE}$.\nОтсюда $AE\\cdot EB=CE\\cdot ED$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.E) * P.len(p.E, p.B), P.len(p.C, p.E) * P.len(p.E, p.D)) }; } },
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r = 3, O = [0, 0], d = R.int(6, 8), Pp = [d, 0], al = Math.acos(r / d), A = [r * Math.cos(al), r * Math.sin(al)]; const ang = D(R.int(8, 16)); const dir = [-Math.cos(ang), -Math.sin(ang)];
    // прямая из P под углом пересекает окружность в B (ближе) и C (дальше)
    const bq = 2 * P.dot(Pp, dir), cq = d * d - r * r, disc = bq * bq - 4 * cq; if (disc <= 0) return null; const t1 = (-bq - Math.sqrt(disc)) / 2, t2 = (-bq + Math.sqrt(disc)) / 2; const B = P.add(Pp, P.mul(dir, t1)), C = P.add(Pp, P.mul(dir, t2));
    return { pts: { O, P: Pp, A, B, C }, fig: { circles: [{ c: "O", r }], segs: [["P", "A"], ["P", "C"], ["A", "B"], ["A", "C"]] },
      text: "Из точки $P$ к окружности проведены касательная $PA$ ($A$ — точка касания) и секущая, пересекающая окружность в точках $B$ и $C$ ($B$ лежит между $P$ и $C$). Докажите, что $PA^2=PB\\cdot PC$.",
      sol: "Угол между касательной $PA$ и хордой $AB$ равен половине дуги $AB$, заключённой внутри этого угла. Вписанный угол $ACB$ опирается на ту же дугу $AB$ и тоже равен её половине. Значит, $\\angle PAB=\\angle PCA$.\nВ треугольниках $PAB$ и $PCA$ угол $P$ общий и $\\angle PAB=\\angle PCA$, поэтому треугольники подобны по двум углам.\nИз подобия $\\dfrac{PA}{PC}=\\dfrac{PB}{PA}$, откуда $PA^2=PB\\cdot PC$." + PROOF_END,
      check: (p) => eq(P.len(p.P, p.A) ** 2, P.len(p.P, p.B) * P.len(p.P, p.C)) }; } },
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r1 = R.int(2, 3), r2 = R.int(3, 5); const O1 = [0, r1], O2 = [2 * Math.sqrt(r1 * r2), r2]; const A = [0, 0], B = [O2[0], 0]; const K = P.lerp(O1, O2, r1 / (r1 + r2)); const M = P.mid(A, B);
    return { pts: { "O₁": O1, "O₂": O2, A, B, K, M }, fig: { circles: [{ c: "O₁", r: r1 }, { c: "O₂", r: r2 }], segs: [["A", "B"], ["A", "K"], ["B", "K"]], dashed: [["M", "K"]], ticks: [["A", "M", 1], ["M", "B", 1], ["M", "K", 1]] },
      text: "Две окружности касаются внешним образом в точке $K$. Прямая касается первой окружности в точке $A$, а второй — в точке $B$. Докажите, что $\\angle AKB=90^\\circ$.",
      sol: "Проведём через точку $K$ общую касательную окружностей; пусть она пересекает $AB$ в точке $M$.\nОтрезки касательных, проведённых из одной точки, равны: $MA=MK$ (к первой окружности) и $MB=MK$ (ко второй). Значит, $MA=MK=MB$.\nВ треугольнике $AKB$ медиана $KM$ равна половине стороны $AB$. Треугольники $AMK$ и $BMK$ равнобедренные: $\\angle MAK=\\angle MKA$, $\\angle MBK=\\angle MKB$; из суммы углов треугольника $AKB$ получаем $2(\\angle MKA+\\angle MKB)=180^\\circ$.\nСледовательно, $\\angle AKB=\\angle MKA+\\angle MKB=90^\\circ$." + PROOF_END,
      check: (p) => eq(P.angle(p.A, p.K, p.B), 90) }; } },
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r = 3, I = [0, 0]; const angs = [R.int(80, 100), R.int(170, 200), R.int(250, 280), R.int(330, 360)]; // точки касания
    const T = angs.map((a) => pt(r, a)); const tl = (a) => [Math.cos(D(a)), Math.sin(D(a))]; const V = [0, 1, 2, 3].map((i) => { const a = angs[i], b = angs[(i + 1) % 4]; const n1 = tl(a), n2 = tl(b); return P.inter(P.mul(n1, r), P.add(P.mul(n1, r), [-n1[1], n1[0]]), P.mul(n2, r), P.add(P.mul(n2, r), [-n2[1], n2[0]])); });
    const [A, B, C, Dd] = [V[0], V[1], V[2], V[3]]; if (Math.max(...V.map((v) => Math.hypot(...v))) > 12) return null;
    return { pts: { O: I, A, B, C, D: Dd }, fig: { polys: [["A", "B", "C", "D"]], circles: [{ c: "O", r }] },
      text: "В четырёхугольник $ABCD$ вписана окружность. Докажите, что $AB+CD=BC+AD$.",
      sol: "Пусть окружность касается сторон $AB$, $BC$, $CD$, $DA$ в точках $K$, $L$, $M$, $N$. Отрезки касательных, проведённых из одной точки к окружности, равны:\n$AK=AN$, $BK=BL$, $CL=CM$, $DM=DN$.\nТогда $AB+CD=AK+KB+CM+MD=AN+BL+CL+DN=(BL+LC)+(AN+ND)=BC+AD$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.B) + P.len(p.C, p.D), P.len(p.B, p.C) + P.len(p.A, p.D)) }; } },
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r = 4, O = [0, 0]; const A = pt(r, R.int(190, 215)), B = pt(r, R.int(260, 290)), C = pt(r, R.int(330, 370)), Dd = pt(r, R.int(80, 120));
    return { pts: { O, A, B, C, D: Dd }, hide: ["O"], fig: { polys: [["A", "B", "C", "D"]], circles: [{ c: "O", r }], segs: [["A", "C"]] },
      text: "Четырёхугольник $ABCD$ вписан в окружность. Докажите, что $\\angle ABC+\\angle ADC=180^\\circ$.",
      sol: "Вписанный угол равен половине дуги, на которую он опирается.\n$\\angle ABC$ опирается на дугу $ADC$, а $\\angle ADC$ — на дугу $ABC$. Эти дуги вместе составляют всю окружность, то есть $360^\\circ$.\nПоэтому $\\angle ABC+\\angle ADC=\\dfrac{360^\\circ}{2}=180^\\circ$." + PROOF_END,
      check: (p) => eq(P.angle(p.A, p.B, p.C) + P.angle(p.A, p.D, p.C), 180) }; } },
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r1 = R.int(2, 3), r2 = r1 + R.int(2, 3), O = [0, 0], M = [0, r1]; const half = Math.sqrt(r2 * r2 - r1 * r1); const A = [-half, r1], B = [half, r1];
    return { pts: { O, A, B, M }, fig: { circles: [{ c: "O", r: r1 }, { c: "O", r: r2 }], segs: [["A", "B"], ["O", "M"]], dashed: [["O", "A"], ["O", "B"]], angles: [{ at: "M", from: "O", to: "B", right: true }] },
      text: "Две окружности имеют общий центр $O$. Хорда $AB$ большей окружности касается меньшей окружности в точке $M$. Докажите, что $AM=MB$.",
      sol: "Радиус $OM$ меньшей окружности, проведённый в точку касания, перпендикулярен касательной $AB$: $OM\\perp AB$.\nТреугольник $AOB$ равнобедренный ($OA=OB$ — радиусы большей окружности), а $OM$ — его высота к основанию $AB$.\nВысота равнобедренного треугольника, проведённая к основанию, является медианой, поэтому $AM=MB$." + PROOF_END,
      check: (p) => eq(P.len(p.A, p.M), P.len(p.M, p.B)) }; } },
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r = 4, O = [0, 0], A = [-r, 0], B = [r, 0]; const C = pt(r, R.int(55, 125)); const M = P.foot(C, A, B);
    return { pts: { O, A, B, C, H: M }, fig: { circles: [{ c: "O", r }], polys: [["A", "B", "C"]], segs: [["C", "H"]], angles: [{ at: "H", from: "C", to: "B", right: true }] },
      text: "Точка $C$ лежит на окружности с диаметром $AB$, $CH$ — перпендикуляр к $AB$. Докажите, что $CH^2=AH\\cdot HB$.",
      sol: "Вписанный угол $ACB$ опирается на диаметр, поэтому $\\angle ACB=90^\\circ$, и $CH$ — высота прямоугольного треугольника $ABC$, проведённая к гипотенузе.\n$\\angle ACH=90^\\circ-\\angle A=\\angle B$, поэтому прямоугольные треугольники $AHC$ и $CHB$ подобны по острому углу.\nИз подобия $\\dfrac{AH}{CH}=\\dfrac{CH}{HB}$, то есть $CH^2=AH\\cdot HB$." + PROOF_END,
      check: (p) => eq(P.len(p.C, p.H) ** 2, P.len(p.A, p.H) * P.len(p.H, p.B)) }; } },
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r = 4, O = [0, 0], A = [-r, 0], B = [r, 0]; const E = [-r, R.int(-5, -3)], F = [r, R.int(3, 5)];
    return { pts: { O, A, B, E, F }, fig: { circles: [{ c: "O", r }], segs: [["A", "B"], ["A", "E"], ["B", "F"]], angles: [{ at: "A", from: "E", to: "B", right: true }, { at: "B", from: "F", to: "A", right: true }] },
      text: "Через концы диаметра $AB$ окружности проведены касательные $AE$ и $BF$. Докажите, что $AE\\parallel BF$.",
      sol: "Касательная перпендикулярна радиусу, проведённому в точку касания. Поэтому $AE\\perp AB$ (радиус $OA$ лежит на $AB$) и $BF\\perp AB$.\nДве прямые, перпендикулярные одной и той же прямой, параллельны. Значит, $AE\\parallel BF$." + PROOF_END,
      check: (p) => par(p.A, p.E, p.B, p.F) }; } },
  { ty: 22, tyName: "Окружности и касательные", make(R) {
    const r = R.int(3, 4), O = [0, 0], al = R.int(30, 60); const A = pt(r, 90 + al), B = pt(r, 90 - al), M = pt(r, 90); const Pp = P.inter(A, P.add(A, [-A[1], A[0]]), B, P.add(B, [-B[1], B[0]]));
    return { pts: { O, A, B, M, P: Pp }, fig: { circles: [{ c: "O", r }], segs: [["P", "A"], ["P", "B"], ["A", "M"], ["B", "M"], ["A", "B"]], angles: [{ at: "A", from: "O", to: "P", right: true }] },
      text: "Касательные к окружности в точках $A$ и $B$ пересекаются в точке $P$. Точка $M$ — середина меньшей дуги $AB$. Докажите, что $AM$ — биссектриса угла $PAB$.",
      sol: "Угол между касательной $AP$ и хордой $AM$ равен половине дуги $AM$, лежащей внутри угла: $\\angle PAM=\\dfrac12\\smile AM$.\nВписанный угол $MAB$ опирается на дугу $MB$: $\\angle MAB=\\dfrac12\\smile MB$.\nТак как $M$ — середина дуги $AB$, дуги $AM$ и $MB$ равны, поэтому $\\angle PAM=\\angle MAB$, и $AM$ — биссектриса угла $PAB$." + PROOF_END,
      check: (p) => eq(P.angle(p.P, p.A, p.M), P.angle(p.M, p.A, p.B)) }; } },
  // ---------- углы ----------
  { ty: 23, tyName: "Углы и биссектрисы", make(R) {
    const O = [0, 0], A = [-5, 0], B = [5, 0], C = pt(4, R.int(55, 125)); const K = P.mul(P.bis(A, O, C), 4), L = P.mul(P.bis(C, O, B), 4);
    return { pts: { O, A, B, C, K, L }, fig: { segs: [["A", "B"], ["O", "C"], ["O", "K"], ["O", "L"]], angles: [{ at: "O", from: "C", to: "K", marks: 1 }, { at: "O", from: "K", to: "A", marks: 1 }, { at: "O", from: "B", to: "L", marks: 2 }, { at: "O", from: "L", to: "C", marks: 2 }] },
      text: "Точка $O$ лежит на прямой $AB$ между $A$ и $B$, луч $OC$ не лежит на этой прямой. Лучи $OK$ и $OL$ — биссектрисы углов $AOC$ и $COB$. Докажите, что $\\angle KOL=90^\\circ$.",
      sol: "Углы $AOC$ и $COB$ смежные, поэтому $\\angle AOC+\\angle COB=180^\\circ$.\n$\\angle KOC=\\dfrac12\\angle AOC$ и $\\angle COL=\\dfrac12\\angle COB$, так как $OK$ и $OL$ — биссектрисы.\nЛуч $OC$ лежит внутри угла $KOL$, поэтому $\\angle KOL=\\angle KOC+\\angle COL=\\dfrac12(\\angle AOC+\\angle COB)=90^\\circ$." + PROOF_END,
      check: (p) => eq(P.angle(p.K, p.O, p.L), 90) }; } },
  { ty: 23, tyName: "Углы и биссектрисы", make(R) {
    const a = R.int(6, 9), b = R.int(3, 6); if (a - b < 2) return null; const C = [0, 0], A = [0, b], B = [a, 0], H = P.foot(C, A, B), M = P.mid(A, B);
    return { pts: { A, B, C, H, M }, fig: { polys: [["A", "B", "C"]], segs: [["C", "H"], ["C", "M"]], angles: [{ at: "C", from: "B", to: "A", right: true }, { at: "H", from: "C", to: "B", right: true }] },
      text: "В прямоугольном треугольнике $ABC$ с прямым углом $C$ и $\\angle A>\\angle B$ проведены высота $CH$ и медиана $CM$. Докажите, что $\\angle HCM=\\angle A-\\angle B$.",
      sol: "Медиана, проведённая к гипотенузе, равна её половине: $CM=MB$, поэтому треугольник $CMB$ равнобедренный и $\\angle MCB=\\angle B$.\nИз прямоугольного треугольника $CHB$: $\\angle HCB=90^\\circ-\\angle B=\\angle A$.\nТак как $\\angle A>\\angle B$, луч $CM$ лежит внутри угла $HCB$, и $\\angle HCM=\\angle HCB-\\angle MCB=\\angle A-\\angle B$." + PROOF_END,
      check: (p) => { const A1 = P.angle(p.C, p.A, p.B), B1 = P.angle(p.C, p.B, p.A); return A1 > B1 + 1 && eq(P.angle(p.H, p.C, p.M), A1 - B1); } }; } },
  { ty: 23, tyName: "Углы и биссектрисы", make(R) {
    const A = [0, 0], C = [R.int(9, 11), 0], B = [R.int(3, 6), R.int(5, 7)]; const dir = P.rot(P.bis(A, B, C), Math.PI / 2); const E = P.add(B, P.mul(dir, 3)), F = P.add(B, P.mul(dir, -3));
    return { pts: { A, B, C, E, F }, fig: { polys: [["A", "B", "C"]], segs: [["E", "F"]], angles: [{ at: "B", from: "E", to: "A", marks: 1 }] },
      text: "Через вершину $B$ треугольника $ABC$ проведена прямая $EF$, перпендикулярная биссектрисе угла $ABC$ (точки $E$ и $F$ лежат по разные стороны от $B$). Докажите, что $EF$ — биссектриса внешнего угла треугольника при вершине $B$.",
      sol: "Пусть $BL$ — биссектриса угла $ABC$, $\\angle ABL=\\angle LBC=\\beta$, и пусть $E$ лежит по ту же сторону от прямой $BL$, что и $A$. Так как $EF\\perp BL$, $\\angle EBL=90^\\circ$, откуда $\\angle EBA=90^\\circ-\\beta$.\nПусть $D$ — точка на продолжении стороны $CB$ за точку $B$. Внешний угол $ABD=180^\\circ-2\\beta$. Луч $BE$ лежит внутри него, и $\\angle EBD=\\angle ABD-\\angle EBA=180^\\circ-2\\beta-(90^\\circ-\\beta)=90^\\circ-\\beta$.\nЗначит, $\\angle EBA=\\angle EBD$, и прямая $EF$ — биссектриса внешнего угла при вершине $B$." + PROOF_END,
      check: (p) => { const Dd = P.add(p.B, P.sub(p.B, p.C)); const e1 = P.angle(p.E, p.B, p.A), e2 = P.angle(p.E, p.B, Dd), f1 = P.angle(p.F, p.B, p.A), f2 = P.angle(p.F, p.B, Dd); return eq(e1, e2) || eq(f1, f2); } }; } },
];

// ---------- переименование точек (варианты одной задачи с другими буквами) ----------
const ALPH = { 3: [["A", "B", "C"], ["K", "L", "M"], ["M", "N", "P"], ["P", "Q", "R"], ["D", "E", "F"]], 4: [["A", "B", "C", "D"], ["K", "L", "M", "N"], ["M", "N", "P", "Q"], ["E", "F", "G", "H"], ["P", "Q", "R", "T"]] };
const EXTRA = ["K", "M", "N", "P", "E", "F", "H", "T", "L", "Q", "R", "D", "X", "Y", "Z", "G", "J", "U", "V", "W"];
function relabel(task, letters, base, alt) {
  const map = {}; base.forEach((b, i) => (map[b] = alt[i])); const used = new Set(alt);
  for (const l of letters) if (!(l in map)) { if (!used.has(l) && !base.includes(l)) { map[l] = l; used.add(l); } else { const n = EXTRA.find((x) => !used.has(x) && !letters.includes(x)) || EXTRA.find((x) => !used.has(x)); map[l] = n; used.add(n); } }
  const mapS = (s) => s.replace(/\$[^$]*\$/g, (m) => m.replace(/(\\[a-zA-Z]+)|([A-Z])/g, (x, cmd, L) => (cmd ? cmd : map[L] || L)));
  const mapK = (k) => (map[k[0]] ? map[k[0]] + k.slice(1) : k);
  const deep = (o) => (typeof o === "string" ? (/^[A-Z][₁₂0-9]?$/.test(o) ? mapK(o) : o) : Array.isArray(o) ? o.map(deep) : o && typeof o === "object" ? Object.fromEntries(Object.entries(o).map(([k, v]) => [k, deep(v)])) : o);
  const pts = {}; for (const k in task.pts) pts[mapK(k)] = task.pts[k];
  return { ...task, text: mapS(task.text), sol: mapS(task.sol), pts, fig: deep(task.fig), hide: (task.hide || []).map(mapK) };
}
export function oge24(R, ti, variant) {
  const T = T24[ti]; const t = T.make(R); if (!t) return null;
  ok(t.check(t.pts), "утверждение №24 на чертеже: шаблон " + ti);
  const inMath = (s) => (s.match(/\$[^$]*\$/g) || []).join(" ").replace(/\\[a-zA-Z]+/g, " ").match(/[A-Z]/g) || [];
  const letters = [...Object.keys(t.pts).map((k) => k[0]), ...inMath(t.text), ...inMath(t.sol)].filter((x) => x !== "O" && x !== "S" && x !== "I");
  const fig = { ...t.fig }; if (t.hide) fig.hide = t.hide;
  let task = { ...t, fig };
  if (variant) { const poly = (t.fig.polys || [])[0]; const k = poly ? poly.length : 0; const base = k === 3 || k === 4 ? poly : null; if (base && base.every((x) => x.length === 1)) { const alt = ALPH[k][variant % ALPH[k].length]; task = relabel(task, [...new Set(letters)], base, alt); } else return null; }
  const pts = {}; for (const k in task.pts) pts[k] = [+task.pts[k][0].toFixed(4), +task.pts[k][1].toFixed(4)];
  const fig2 = { type: "plane", pts, ...task.fig }; if (!spread(fig2)) return null;
  return { ty: T.ty, tyName: T.tyName, text: task.text, answer: "доказательство", solution: task.sol + "\nОтвет: доказательство", fig: fig2 };
}
