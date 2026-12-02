// 기말 발표 (5분, 9장) — Version A (실제 보행 자료) / Version B (반합성 잡음 주입)
// 실행: NODE_PATH=<pptxgenjs가 있는 node_modules> node build_final.js <A|B> <aspect.json>
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const V = process.argv[2] || "A";
const ASPECT = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const ROOT = path.join(__dirname, "..");
const IMG = (f) => path.join(ROOT, f.startsWith("figA") ? "results/A_real" : f.startsWith("figB") ? "results/B_semisynth" : "results/slides_final", f);
const OUT = path.join(__dirname, V === "A" ? "final_presentation_A_real.pptx" : "final_presentation_B_semisynth.pptx");

const F = "Malgun Gothic", M = "Courier New";
const NAVY = "16202E", BG = "F7F6F2", BG2 = "ECEFF3", WHITE = "FDFCFA", ACC = "D9572B", ACCD = "B4471D",
  BLUE = "1F5FAD", GREEN = "2E8B57", TXT = "3D4756", MUTE = "646D7A", LINE = "CDD3DA", CREAM = "F3F1EA", PEACH = "FFF6F1", ORL = "F08A5D";
const TOTAL = 9;
const VLAB = V === "A" ? "Version A · 실제 보행 자료" : "Version B · 반합성 잡음 분석";
const FOOT = `IMU 신호에 고정지연 필터를 적용한 저지연 보행 이벤트 검출 · 기말발표 · ${VLAB}`;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = `IMU 고정지연 필터 보행 이벤트 검출 — 기말발표 (${VLAB})`;
let n = 0;
const T = (s, text, o) => s.addText(text, Object.assign({ fontFace: F, fontSize: 16, color: TXT, margin: 0, valign: "top", isTextBox: true }, o));
const card = (s, x, y, w, h, o = {}) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: o.fill || WHITE }, line: { color: o.line || LINE, width: o.lw || 1 } });
const img = (s, f, x, y, w) => { const h = w / ASPECT[f]; s.addImage({ path: IMG(f), x, y, w, h }); return h; };
const imgH = (s, f, x, y, h) => { const w = h * ASPECT[f]; s.addImage({ path: IMG(f), x, y, w, h }); return w; };
const B = (items, o = {}) => items.map((t, i, a) => {
  const parts = Array.isArray(t) ? t : [[t, {}]];
  return parts.map(([tx, op], j) => ({ text: tx, options: Object.assign({ bullet: j === 0 ? { indent: 15 } : false, breakLine: j === parts.length - 1 && i < a.length - 1, paraSpaceAfter: 6 }, op) }));
}).flat();

function slide(bg, kicker, title, notes, foot, dark) {
  const s = pres.addSlide(); s.background = { color: bg }; n += 1; s.addNotes(notes);
  if (title) {
    T(s, kicker, { x: 0.6, y: 0.35, w: 11, h: 0.35, fontSize: 14, bold: true, color: dark ? ORL : ACCD });
    T(s, title, { x: 0.6, y: 0.68, w: 12.1, h: 0.8, fontSize: 27, bold: true, color: dark ? CREAM : NAVY });
  }
  T(s, foot || FOOT, { x: 0.6, y: 7.05, w: 10.6, h: 0.3, fontSize: 10, color: dark ? "AEB6C2" : MUTE });
  T(s, `${n} / ${TOTAL}`, { x: 11.7, y: 7.05, w: 1.03, h: 0.3, fontSize: 10, color: dark ? "AEB6C2" : MUTE, align: "right", fontFace: M });
  return s;
}

// ---------------------------------------------------------------- 1 제목과 저자
{
  const s = slide(NAVY, "", "", "[0:15] 안녕하세요. 정강이 IMU 신호에 고정지연 필터를 적용해, 늦지 않으면서 정확하게 보행 이벤트를 검출하는 연구의 결과를 발표하겠습니다.", " ", true);
  T(s, "IMU 신호에 고정지연 필터를 적용한\n저지연 보행 이벤트 검출", { x: 0.9, y: 1.7, w: 11.6, h: 1.9, fontSize: 38, bold: true, color: CREAM });
  T(s, "실시간 · 고정지연 · 사후 필터의 정확도–지연 비교", { x: 0.9, y: 3.75, w: 11.5, h: 0.5, fontSize: 22, color: ORL });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.9, y: 4.45, w: 4.6, h: 0.45, rectRadius: 0.22, fill: { color: "22304A" }, line: { color: ORL, width: 1 } });
  T(s, `기말발표 · ${VLAB}`, { x: 0.9, y: 4.45, w: 4.6, h: 0.45, fontSize: 14, bold: true, color: ORL, align: "center", valign: "middle" });
  T(s, "[이름] · [학번] · [소속 학과/연구실]\n센서 및 액추에이터 (2026-2) · 2026. 12. [ ]", { x: 0.9, y: 5.4, w: 11, h: 0.9, fontSize: 16, color: "C9D0DA" });
}

// ---------------------------------------------------------------- 2 연구 배경
{
  const s = slide(BG, "1. 연구 배경", "필터는 잡음을 줄이는 대신 늦어진다",
    "[0:30] 외골격 같은 보행 보조 장치는 뒤꿈치 닿기, HS 시점에 맞춰 힘을 줍니다. 정강이 IMU 각속도로 이를 검출하는데, 잡음을 줄이려 실시간 필터를 쓰면 그림처럼 신호가 늦어집니다. 실제로 측정한 실시간 Butterworth는 약 24 ms 늦었습니다. 사후 필터는 지연이 없지만 측정이 끝나야 쓸 수 있습니다. 그래서 얼마나 기다리면 충분한지가 문제입니다.",
    "HS = Heel Strike(뒤꿈치 닿기) · IMU = Inertial Measurement Unit · 출처: Aminian et al., J. Biomech. 2002");
  T(s, B([
    [["보행 보조(외골격)는 ", {}], ["HS 시점", { bold: true, color: NAVY }], ["에 맞춰 힘을 준다 → 정강이 IMU 각속도로 검출", {}]],
    [["실시간 필터: 잡음 ↓, 그러나 ", {}], ["지연 ↑", { bold: true, color: ACCD }], [" (실측 Butterworth ≈ 24 ms)", {}]],
    [["사후 필터: 지연 0, 그러나 ", {}], ["실시간 사용 불가", { bold: true, color: ACCD }]],
  ]), { x: 0.6, y: 1.75, w: 5.0, h: 3.2, fontSize: 17, color: TXT });
  card(s, 0.6, 5.2, 5.0, 0.85, { fill: "FFFFFF", line: ACC, lw: 1.5 });
  T(s, "문제: 얼마나 기다리면 충분한가?", { x: 0.8, y: 5.2, w: 4.7, h: 0.85, fontSize: 18, bold: true, color: NAVY, valign: "middle" });
  card(s, 5.9, 1.7, 6.85, 4.55);
  img(s, "figC1_stride.png", 6.0, 1.85, 6.65);
}

// ---------------------------------------------------------------- 3 연구 목적
{
  const s = slide(BG2, "2. 연구 목적", "센서에 필터를 세 시점으로 적용해, 필요한 최소 대기 d*를 찾는다",
    "[0:30] 센서는 Movella DOT IMU이고, 정강이 시상면 각속도 한 채널을 씁니다. 여기에 Butterworth, 1유로, 칼만 세 필터를 실시간, 고정지연, 사후 세 시점으로 적용합니다. 고정지연은 d만큼 기다렸다가 미래 샘플 몇 개를 함께 쓰는 방식입니다. 목표는 사후 필터 수준의 정확도에 도달하는 가장 짧은 대기 시간 d*를 찾는 것이고, 가설은 약 20 ms면 충분하다는 것입니다.",
    "1€ = One Euro Filter (Casiez et al., CHI 2012) · 고정지연 칼만 = fixed-lag smoother (Rauch et al., AIAA J. 1965)");
  const col = [["센서", "Movella DOT", "정강이 시상면 각속도\n120 Hz, 센서 안 기록", BLUE, WHITE],
    ["필터 3종 × 3시점", "Butterworth · 1€ · 칼만", "실시간 (d = 0)\n고정지연 (d ms 대기)\n사후 (전체 기록)", ACCD, PEACH],
    ["목표", "최소 대기 d*", "사후 수준 정확도에 닿는\n가장 짧은 실효 지연\n가설: d* ≈ 20 ms", CREAM, NAVY]];
  col.forEach(([k, h, b, c, fill], i) => {
    const x = 0.6 + i * 4.2;
    card(s, x, 1.85, 3.85, 3.0, { fill, line: i === 1 ? ACC : LINE, lw: i === 1 ? 2.5 : 1 });
    T(s, k, { x: x + 0.25, y: 2.0, w: 3.4, h: 0.3, fontSize: 13, bold: true, color: i === 2 ? ORL : c });
    T(s, h, { x: x + 0.25, y: 2.38, w: 3.5, h: 0.5, fontSize: 21, bold: true, color: i === 2 ? CREAM : NAVY });
    T(s, b, { x: x + 0.25, y: 3.05, w: 3.45, h: 1.7, fontSize: 15, color: i === 2 ? "D5D9DF" : TXT });
    if (i < 2) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 3.88, y: 3.15, w: 0.28, h: 0.32, fill: { color: ACC }, line: { color: ACC } });
  });
  card(s, 0.6, 5.15, 12.15, 1.05, { fill: WHITE });
  T(s, [{ text: "핵심 아이디어 · 고정지연 필터: ", options: { bold: true, color: NAVY } },
    { text: "d ms만 기다렸다가 미래 샘플 몇 개를 함께 써서, 실시간이면서도 사후에 가까운 정확도를 얻는다", options: {} }],
    { x: 0.85, y: 5.15, w: 11.7, h: 1.05, fontSize: 17, valign: "middle" });
}

// ---------------------------------------------------------------- 4 연구 방법
{
  const dstarDef = V === "A"
    ? "d* = '사후 수준'인 실시간 구성의 최소 실효 지연\n사후 수준 = 파형 오차 ≤ 원신호의 30 % 이고\nHS 흔들림 ≤ 사후 × 1.1 + 1 ms (실제 자료 그대로)"
    : "실제 파형을 참값으로 두고 잡음 + 착지 충격 주입\n(낮음 2/30 · 중간 5/80 · 높음 10/150 deg/s, 난수 3)\nd* = RMSE ≤ 사후 최선 × 1.1 인 최소 실효 지연";
  const s = slide(BG, "3. 연구 방법", "3명 · 14 신호 · 1,234 걸음, 참값은 발 IMU (영상으로 검증)",
    V === "A"
      ? "[0:40] 피험자 세 명이 트레드밀에서 시속 2, 3, 4 km로 걸었고, 8개 DOT 중 양쪽 정강이 14 신호, 1,234 걸음을 분석했습니다. HS 참값은 같은 시계를 쓰는 발 IMU에서 얻었고, 240 fps 영상과 비교해 17 ms 이내로 맞는 것을 확인했습니다. 지표는 사후 대비 실효 지연과 파형 오차이고, 사후 수준에 처음 도달하는 지연을 d*로 정의했습니다. 이 버전은 측정 자료를 그대로 썼습니다."
      : "[0:40] 피험자 세 명이 트레드밀에서 시속 2, 3, 4 km로 걸었고, 양쪽 정강이 14 신호, 1,234 걸음을 썼습니다. 참값 이벤트는 발 IMU이며 240 fps 영상과 17 ms 이내로 맞습니다. 상용 DOT 신호는 이미 깨끗해서, 이 버전에서는 실제 보행 파형을 참값으로 두고 백색 잡음과 착지 충격을 세 수준으로 더해 필터 차이를 비교했습니다. d*는 사후 최선 오차의 110 % 안에 드는 가장 짧은 지연입니다.",
    "DOT 8개(골반 · 등 · 허벅지 · 정강이 · 발), 같은 시계 동기 · 트레드밀 2 / 3 / 4 km/h · 영상: iPhone 240 fps 측면 (S03)");
  card(s, 0.6, 1.75, 5.9, 4.5);
  T(s, "실험", { x: 0.85, y: 1.9, w: 5, h: 0.35, fontSize: 15, bold: true, color: BLUE });
  T(s, B([
    "피험자 3명, 트레드밀 2 · 3 · 4 km/h, 2분 이상",
    "Movella DOT 8개 (센서 안 120 Hz, 끊김 0)",
    "분석: 양쪽 정강이 → 14 신호, 1,234 걸음",
    [["참값: 같은 다리 ", {}], ["발 IMU", { bold: true, color: NAVY }], [" HS\n(240 fps 영상과 차이 +17 ± 4 ms)", {}]],
  ]), { x: 0.85, y: 2.35, w: 5.5, h: 3.7, fontSize: 16 });
  card(s, 6.8, 1.75, 5.95, 4.5, { fill: PEACH, line: ACC, lw: 1.5 });
  T(s, "필터와 지표", { x: 7.05, y: 1.9, w: 5, h: 0.35, fontSize: 15, bold: true, color: ACCD });
  const rows = [["", "실시간", "고정지연", "사후"], ["Butterworth", "2차 IIR", "선형위상 FIR", "영위상"], ["1€", "1€", "1€ + 창 d", "앞·뒤 평균"], ["칼만", "칼만", "고정지연 스무더", "RTS"]];
  s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || j === 0, color: i === 0 ? "FFFFFF" : NAVY, fill: { color: i === 0 ? ACC : j === 0 ? "FBE3D7" : "FFFFFF" } } }))),
    { x: 7.05, y: 2.35, w: 5.45, colW: [1.35, 1.2, 1.6, 1.3], fontFace: F, fontSize: 12, border: { type: "solid", color: "E7C9B9", pt: 0.75 }, rowH: 0.36 });
  T(s, dstarDef, { x: 7.05, y: 4.05, w: 5.5, h: 2.0, fontSize: 14, color: TXT });
}

// ---------------------------------------------------------------- 5 결과① 지연–오차
if (V === "A") {
  const s = slide(BG, "4. 결과 ① 지연–오차", "고정지연 칼만은 17 ms만 기다리면 사후 수준에 닿는다",
    "[0:35] 가로축은 사후 대비 지연, 세로축은 사후 대비 파형 오차이고, 14 신호의 중앙값입니다. 빈 원은 실시간 필터인데, 칼만과 1유로는 빠르지만 오차가 크고, Butterworth는 24 ms 늦으면서도 오차가 남습니다. 네모는 고정지연입니다. 칼만은 두 샘플, 약 17 ms를 기다린 순간 점선 아래, 즉 사후 수준으로 들어갑니다. 같은 17 ms에서 칼만의 오차는 0.88로 Butterworth의 3분의 1 수준입니다.",
    "실효 지연 = HS 시점 중앙값의 사후(영위상 Butterworth) 대비 차이 · 오차 = 지연 보정 RMSE · 점선 = 원신호 오차의 30 %");
  img(s, "figA1_tradeoff.png", 0.6, 1.7, 7.6);
  card(s, 8.5, 1.75, 4.25, 4.5);
  T(s, B([
    [["실시간: ", { bold: true, color: NAVY }], ["칼만 7 ms · 1€ 9 ms 빠르지만 오차 큼, Butterworth 24 ms", {}]],
    [["고정지연 칼만 d = 2 (17 ms 대기): ", { bold: true, color: GREEN }], ["14 신호 중 13개가 사후 수준", {}]],
    [["같은 17 ms 대기에서 오차", { bold: true, color: NAVY }], ["\n칼만 0.88 · 1€ 2.02 · BW 2.39 deg/s", {}]],
  ]), { x: 8.7, y: 1.95, w: 3.9, h: 4.2, fontSize: 15 });
} else {
  const s = slide(BG, "4. 결과 ① 지연–오차", "잡음이 있으면 칼만은 9 ms, Butterworth는 12 ms면 충분하다",
    "[0:35] 중간 잡음을 넣었을 때 14 신호, 난수 세 번의 중앙값입니다. 세로축은 참값 대비 오차이고 점선이 사후 최선의 110 %입니다. 칼만 고정지연은 첫 단계인 약 9 ms부터 점선 아래에 있고, Butterworth는 12 ms쯤 들어옵니다. 1유로는 적응형이라 빠르지만 잡음을 덜 지워 점선 위에 머뭅니다.",
    "반합성: 실제 파형(참값) + 백색 5 deg/s + 착지 충격 80 deg/s (30 Hz 감쇠) · 실효 지연 D = 상호상관 · 각 계열 파라미터 격자 중 최선");
  img(s, "figB2_tradeoff_mid.png", 0.6, 1.7, 7.6);
  card(s, 8.5, 1.75, 4.25, 4.5);
  T(s, B([
    [["칼만 고정지연: ", { bold: true, color: GREEN }], ["약 9 ms부터 사후 수준", {}]],
    [["Butterworth: ", { bold: true, color: BLUE }], ["약 12 ms에서 사후 수준 (14/14 신호)", {}]],
    [["1€: ", { bold: true, color: ACCD }], ["빠르지만 잡음을 덜 지움 → 6/14 신호만 도달", {}]],
    [["같은 17 ms 대기 RMSE: ", { bold: true, color: NAVY }], ["칼만 3.71 < BW 4.02 (14/14 신호)", {}]],
  ]), { x: 8.7, y: 1.95, w: 3.9, h: 4.2, fontSize: 15 });
}

// ---------------------------------------------------------------- 6 결과② d*
if (V === "A") {
  const s = slide(BG2, "4. 결과 ② 최소 대기 d*", "칼만 d* = 19 ms, 비교 기준을 바꿔도 같다",
    "[0:35] 신호마다 구한 d*입니다. 왼쪽은 모든 필터를 영위상 Butterworth와 비교한 것이고, 오른쪽은 각 필터를 자기 사후 버전과 비교한 것입니다. 칼만은 두 기준 모두 19 ms로 같습니다. 1유로는 자기 사후 기준으로는 22 ms에 도달하므로, 나쁜 필터라기보다 Butterworth와 모양이 다른 필터입니다. Butterworth의 고정지연 구현인 FIR은 30 % 기준에서는 들지 못하고 40 %로 완화하면 35 ms가 필요합니다.",
    "자체 기준 = Butterworth: 영위상 · 1€: 앞뒤 평균 · 칼만: RTS · × = 100 ms 안에 도달 못 함");
  img(s, "figA2_dstar.png", 0.6, 1.65, 8.1);
  card(s, 8.95, 1.75, 3.8, 4.5);
  T(s, B([
    [["칼만: ", { bold: true, color: GREEN }], ["19 ms [18–19], 두 기준 같음 (13/14)", {}]],
    [["1€: ", { bold: true, color: ACCD }], ["공통 0/14 → 자체 22 ms (13/14)", {}]],
    [["Butterworth(FIR): ", { bold: true, color: BLUE }], ["0/14 (기준 40 %면 35 ms)", {}]],
    [["가설 ", { bold: true, color: NAVY }], ["d* ≈ 20 ms → 칼만으로 지지", {}]],
  ]), { x: 9.15, y: 1.95, w: 3.45, h: 4.2, fontSize: 15 });
} else {
  const s = slide(BG2, "4. 결과 ② 최소 대기 d*", "잡음이 클수록 더 기다려야 한다: 칼만 9 → 14 ms",
    "[0:35] 잡음 수준별 신호마다의 d*입니다. 칼만은 낮음과 중간에서 9 ms, 높음에서 14 ms로 가장 짧고, Butterworth는 10에서 16 ms입니다. 오른쪽처럼 각 필터를 자기 사후 버전과 비교하면 1유로가 4에서 11 ms로 가장 짧아 보이는데, 이는 1유로의 사후 버전 자체가 덜 정확하기 때문입니다. 즉 필요한 대기 시간은 센서와 환경 잡음에 달려 있습니다.",
    "신호별 d* = 난수 3개의 중앙값 · ×n = 도달 못 한 신호 수");
  img(s, "figB1_dstar_levels.png", 0.6, 1.65, 8.3);
  card(s, 9.1, 1.75, 3.65, 4.5);
  T(s, B([
    [["칼만: ", { bold: true, color: GREEN }], ["9 / 9 / 14 ms (14/14)", {}]],
    [["Butterworth: ", { bold: true, color: BLUE }], ["10 / 12 / 16 ms (14/14)", {}]],
    [["1€: ", { bold: true, color: ACCD }], ["공통 기준 0–12/14, 자체 기준 4–11 ms", {}]],
    [["가설 ", { bold: true, color: NAVY }], ["d* ≈ 20 ms 이내 → 지지 (칼만·BW)", {}]],
  ]), { x: 9.3, y: 1.95, w: 3.3, h: 4.2, fontSize: 15 });
}

// ---------------------------------------------------------------- 7 결과③ 강건성 · 통계
if (V === "A") {
  const s = slide(BG, "4. 결과 ③ 민감도 · 통계", "차단 주파수 · 기준 · 속도 · 피험자가 바뀌어도 칼만이 가장 짧다",
    "[0:30] 결과가 설정에 따라 달라지는지 확인했습니다. 차단 주파수를 6에서 12 Hz로 바꾸면 칼만 d*는 19에서 26 ms, 판정 기준을 20 %로 엄격히 하면 50 ms까지 늘지만 순서는 같습니다. 세 명, 14 신호를 묶은 통계에서 같은 17 ms 대기 오차는 칼만이 14개 모두에서 가장 작았고, Friedman 검정 p는 0.000002였습니다.",
    "통계 반복 단위 = 신호 14개 (3명 × 속도 × 좌우) · Wilcoxon은 Holm 보정 · 피험자 수준: S01 18.7, S02 18.0, S03 18.4 ms");
  img(s, "figA3_sensitivity.png", 0.6, 1.7, 7.9);
  card(s, 8.75, 1.75, 4.0, 4.5);
  T(s, B([
    [["fc 6–12 Hz: ", { bold: true, color: NAVY }], ["칼만 d* 19–26 ms", {}]],
    [["기준 20 / 30 / 40 %: ", { bold: true, color: NAVY }], ["칼만 50 / 19 / 19 ms", {}]],
    [["속도별 · 피험자별: ", { bold: true, color: NAVY }], ["칼만 18–19 ms", {}]],
    [["17 ms 대기 오차 (14 신호): ", { bold: true, color: NAVY }], ["Friedman p = 2×10⁻⁶,\n칼만 < BW · 1€ 14/14 (p < 0.001)", {}]],
  ]), { x: 8.95, y: 1.95, w: 3.65, h: 4.2, fontSize: 14 });
} else {
  const s = slide(BG, "4. 결과 ③ 민감도 · 통계", "허용 범위 ±10 % 이상에서 칼만 우위, 3명 모두 같은 경향",
    "[0:30] 허용 범위를 바꿔 보았습니다. 10 % 이상이면 칼만이 9 ms로 가장 짧지만, 5 %로 엄격히 하면 칼만 18, Butterworth 13 ms로 순서가 바뀝니다. 세 명, 14 신호 통계에서는 d*의 차이가 유의했고, 칼만이 Butterworth보다 짧은 신호가 13개였습니다. 피험자별로도 칼만 9 ms로 같았습니다.",
    "통계 반복 단위 = 신호 14개 (난수 3개 중앙값) · 도달 못 함은 최하위 순위 · Wilcoxon은 Holm 보정");
  img(s, "figB3_sensitivity.png", 0.8, 1.75, 5.9);
  card(s, 7.1, 1.75, 5.65, 4.5);
  T(s, B([
    [["±5 %: ", { bold: true, color: NAVY }], ["칼만 18 · BW 13 ms (순서 역전)", {}]],
    [["±10 / 20 %: ", { bold: true, color: NAVY }], ["칼만 9 · BW 12 / 11 ms", {}]],
    [["d* Friedman p = 1.3×10⁻⁵", { bold: true, color: NAVY }], ["\n칼만 < BW 13/14 신호 (p = 0.002), 칼만 < 1€ 14/14", {}]],
    [["피험자별: ", { bold: true, color: NAVY }], ["S01 · S02 · S03 모두 칼만 9 ms, BW 11–13 ms", {}]],
    [["속도별: ", { bold: true, color: NAVY }], ["SLOW · NORM · FAST 모두 칼만 9 ms", {}]],
  ]), { x: 7.3, y: 1.95, w: 5.3, h: 4.2, fontSize: 15 });
}

// ---------------------------------------------------------------- 8 결과④ 사전 필터 · 참값 검증
{
  const s = slide(BG2, "4. 결과 ④ 사전 필터 · 참값", "사전(취득 단계) 필터는 꼭 필요하고, 참값은 영상과 맞는다",
    "[0:30] 두 가지를 더 확인했습니다. 왼쪽은 120 Hz 신호를 30 Hz로 줄일 때, 그냥 솎아내면 빠른 성분이 접혀 들어와 오차가 커지고, 사전 필터를 거치면 오차가 41 % 줄어듭니다. 이 오차는 나중에 어떤 필터로도 되돌릴 수 없어서 취득 단계 필터가 필요합니다. 오른쪽은 참값 검증으로, 발 IMU의 HS가 240 fps 영상보다 평균 17 ms, 흔들림 4 ms 이내로 맞았습니다.",
    "다운샘플: 4차 Butterworth (새 나이퀴스트의 80 %) 후 솎아내기 · 영상: S03 보통 속도, 오른발, Zeni 2008 기준(발이 가장 앞)");
  card(s, 0.6, 1.7, 5.4, 4.6);
  imgH(s, "figC2_alias.png", 0.85, 1.85, 4.3);
  card(s, 6.3, 1.7, 6.45, 4.6);
  const wv = imgH(s, "figC3_video_hs.png", 6.45, 1.85, 3.35);
  T(s, "발 IMU − 영상 HS: +17 ± 4 ms (87 걸음)\n정강이 HS는 일정하게 더 늦음 (검출 정의 차이, 보정 가능)", { x: 6.5, y: 5.35, w: 6.1, h: 0.85, fontSize: 14, color: NAVY });
}

// ---------------------------------------------------------------- 9 결언
{
  const concl = V === "A"
    ? [["무엇을", "Movella DOT 정강이 자이로에 Butterworth · 1€ · 칼만 × 실시간 · 고정지연 · 사후"],
      ["결과", "실제 보행 14 신호: 칼만 고정지연 d* = 19 ms (2 표본 대기)\n같은 대기에서 오차 칼만 0.88 < 1€ 2.02 < BW 2.39 deg/s"],
      ["의미", "허용 지연 ≥ 20 ms → 고정지연 칼만 / 더 짧으면 실시간 칼만(오차 감수)"],
      ["한계", "3명 · 트레드밀 · 기준(영위상 BW)이 칼만에 유리할 수 있음 → 자체 기준으로도 확인"]]
    : [["무엇을", "Movella DOT 정강이 자이로에 Butterworth · 1€ · 칼만 × 실시간 · 고정지연 · 사후"],
      ["결과", "잡음 주입 14 신호: d* 칼만 9–14 ms, Butterworth 10–16 ms, 1€ 대부분 미도달\n잡음이 클수록 더 기다려야 함"],
      ["의미", "허용 지연 ≥ 15 ms면 고정지연 칼만 · Butterworth 모두 사후 수준"],
      ["한계", "잡음 크기·모양은 가정 → 벤치 리그 실측 잡음으로 보정 필요"]];
  const s = slide(NAVY, "5. 결언", "얼마나 기다리면 충분한가 → 칼만 고정지연, 약 20 ms 이내",
    V === "A"
      ? "[0:25] 정리하면, 실제 보행 자료에서 칼만 고정지연은 약 19 ms, 두 샘플만 기다리면 사후 필터 수준의 HS 검출 정확도를 냈고, 같은 대기에서 다른 필터보다 오차가 3분의 1 수준이었습니다. 따라서 허용 지연이 20 ms 이상인 보조 장치에는 고정지연 칼만을 권장합니다. 감사합니다. 질문 받겠습니다."
      : "[0:25] 정리하면, 잡음이 있는 조건에서 칼만 고정지연은 9에서 14 ms, Butterworth는 10에서 16 ms 기다리면 사후 수준에 도달했고, 잡음이 클수록 더 기다려야 했습니다. 따라서 허용 지연이 15 ms 이상이면 고정지연 필터로 사후 수준 검출이 가능합니다. 감사합니다. 질문 받겠습니다.",
    " ", true);
  concl.forEach(([k, v], i) => {
    const y = 1.75 + i * 1.08;
    T(s, k, { x: 0.8, y, w: 1.5, h: 0.9, fontSize: 18, bold: true, color: ORL });
    T(s, v, { x: 2.4, y, w: 10.3, h: 0.95, fontSize: 17, color: CREAM });
  });
  T(s, "감사합니다 · 질의응답", { x: 0.8, y: 6.15, w: 11, h: 0.55, fontSize: 24, bold: true, color: CREAM });
}

pres.writeFile({ fileName: OUT }).then(() => console.log("saved", OUT));
