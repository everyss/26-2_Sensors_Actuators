// 기말 발표 통합본 (5분, 9장) — 방법 ①(측정한 신호 그대로) + 방법 ②(일부러 잡음을 넣고)를 한 발표에.
// 누구나 이해할 수 있게: 전문용어 없이, 그림 안에 설명.
// 실행: NODE_PATH=<pptxgenjs node_modules> node build_merged.js <aspect2.json>
const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");
const ASPECT = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const ROOT = path.join(__dirname, "..");
const IMG = (f) => path.join(ROOT, "results/slides_final", f);
const OUT = path.join(__dirname, "final_presentation.pptx");

const F = "Malgun Gothic", M = "Courier New";
const NAVY = "16202E", BG = "F7F6F2", BG2 = "ECEFF3", WHITE = "FFFFFF", ACC = "D9572B", ACCD = "B4471D",
  BLUE = "1F5FAD", GREEN = "2E8B57", RED = "C00000", TXT = "3D4756", MUTE = "646D7A", LINE = "CDD3DA", CREAM = "F3F1EA", ORL = "F08A5D", LGREEN = "E8F3EC";
const TOTAL = 9;
const VLAB = "측정 신호 분석 + 잡음 주입 검증";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";
pres.title = `정강이 IMU 보행 이벤트 검출 — 기다리는 필터 (${VLAB})`;
let n = 0;
const T = (s, text, o) => s.addText(text, Object.assign({ fontFace: F, fontSize: 16, color: TXT, margin: 0, valign: "top", isTextBox: true }, o));
const card = (s, x, y, w, h, o = {}) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: o.fill || WHITE }, line: { color: o.line || LINE, width: o.lw || 1 } });
const imgW = (s, f, x, y, w) => { const h = w / ASPECT[f]; s.addImage({ path: IMG(f), x, y, w, h }); return h; };
const imgH = (s, f, x, y, h) => { const w = h * ASPECT[f]; s.addImage({ path: IMG(f), x, y, w, h }); return w; };
// 문단: [[텍스트, 옵션], ...] 한 줄씩
const P = (lines, o = {}) => lines.map((parts, i) => (Array.isArray(parts) ? parts : [[parts, {}]]).map(([tx, op], j, a) =>
  ({ text: tx, options: Object.assign({ breakLine: j === a.length - 1 && i < lines.length - 1, paraSpaceAfter: o.gap || 8 }, op) }))).flat();
const box = (s, x, y, w, h, title, body, col, fill) => {
  card(s, x, y, w, h, { fill: fill || WHITE, line: col || LINE, lw: col ? 1.8 : 1 });
  T(s, title, { x: x + 0.25, y: y + 0.15, w: w - 0.5, h: 0.4, fontSize: 16, bold: true, color: col || NAVY });
  T(s, body, { x: x + 0.25, y: y + 0.62, w: w - 0.5, h: h - 0.75, fontSize: 15, color: TXT });
};

function slide(bg, kicker, title, notes, foot, dark) {
  const s = pres.addSlide(); s.background = { color: bg }; n += 1; s.addNotes(notes);
  if (title) {
    T(s, kicker, { x: 0.6, y: 0.32, w: 11, h: 0.35, fontSize: 14, bold: true, color: dark ? ORL : ACCD });
    T(s, title, { x: 0.6, y: 0.66, w: 12.2, h: 0.8, fontSize: 26, bold: true, color: dark ? CREAM : NAVY });
  }
  T(s, foot || "", { x: 0.6, y: 7.02, w: 10.8, h: 0.35, fontSize: 10.5, color: dark ? "AEB6C2" : MUTE });
  T(s, `${n} / ${TOTAL}`, { x: 11.7, y: 7.05, w: 1.03, h: 0.3, fontSize: 10, color: dark ? "AEB6C2" : MUTE, align: "right", fontFace: M });
  return s;
}

// ================================================================ 1 제목
{
  const s = slide(NAVY, "", "",
    "[0:15] 안녕하세요. 걸을 때 뒤꿈치가 땅에 닿는 순간을, 정강이에 붙인 센서로 늦지 않으면서 정확하게 알아내는 방법을 연구했습니다. 핵심은 '조금만 기다리는 필터'입니다.", "", true);
  T(s, "조금만 기다리면 정확해질까?", { x: 0.9, y: 1.45, w: 11.6, h: 0.7, fontSize: 24, color: ORL, bold: true });
  T(s, "IMU 신호에 고정지연 필터를 적용한\n저지연 보행 이벤트 검출", { x: 0.9, y: 2.15, w: 11.6, h: 1.9, fontSize: 38, bold: true, color: CREAM });
  T(s, "실시간 · 고정지연(조금 기다림) · 사후(녹화 후) 필터의 정확도와 늦어짐 비교", { x: 0.9, y: 4.1, w: 11.6, h: 0.5, fontSize: 19, color: "C9D0DA" });
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.9, y: 4.8, w: 2.2, h: 0.45, rectRadius: 0.22, fill: { color: "22304A" }, line: { color: ORL, width: 1 } });
  T(s, "기말발표", { x: 0.9, y: 4.8, w: 2.2, h: 0.45, fontSize: 14, bold: true, color: ORL, align: "center", valign: "middle" });
  T(s, "[이름] · [학번] · [소속 학과/연구실]\n센서 및 액추에이터 (2026-2) · 2026. 12. [ ]", { x: 0.9, y: 5.6, w: 11, h: 0.9, fontSize: 16, color: "C9D0DA" });
}

// ================================================================ 2 배경
{
  const s = slide(BG, "1. 연구 배경", "필터를 쓰면 '뒤꿈치가 닿는 순간'을 늦게 알아챈다",
    "[0:30] 외골격 같은 보행 보조 장치는 뒤꿈치가 땅에 닿는 순간에 맞춰 힘을 줘야 합니다. 이 순간은 정강이 센서의 회전 속도 그래프에서 찾을 수 있습니다. 그런데 센서 신호는 잔떨림이 있어서 필터로 다듬어야 하고, 실시간으로 다듬으면 그림처럼 결과가 늦어집니다. 실제로 25 ms 늦게 알아챘습니다. 녹화를 다 끝내고 다듬으면 늦지 않지만, 그건 실시간으로 쓸 수 없습니다.",
    "IMU = 관성측정장치 (회전 속도 · 가속도 센서) · 그림: 실제 측정한 한 걸음 (피험자 S03, 보통 속도, 오른쪽 정강이)");
  T(s, P([
    [["보조 장치(외골격)는 ", {}], ["뒤꿈치가 땅에 닿는 순간", { bold: true, color: NAVY }], ["에 맞춰 힘을 준다", {}]],
    [["이 순간은 ", {}], ["정강이 센서의 회전 속도", { bold: true, color: NAVY }], [" 그래프에서 찾는다", {}]],
    [["센서 신호엔 잔떨림 → 필터로 다듬어야 한다", {}]],
    [["실시간 필터", { bold: true, color: BLUE }], [" → 결과가 ", {}], ["늦어진다", { bold: true, color: RED }]],
    [["녹화 후(사후) 필터", { bold: true }], [" → 늦지 않지만 ", {}], ["실시간으로 못 쓴다", { bold: true, color: RED }]],
  ]), { x: 0.6, y: 1.75, w: 4.9, h: 4.3, fontSize: 17 });
  card(s, 5.7, 1.65, 7.05, 5.1);
  imgW(s, "G1_background.png", 5.85, 1.8, 6.75);
}

// ================================================================ 3 목적
{
  const s = slide(BG2, "2. 연구 목적", "세 가지 방식 비교: 몇 ms만 기다리면 녹화 후만큼 정확할까?",
    "[0:35] 필터를 쓰는 방식은 세 가지입니다. 실시간은 지금까지의 값만 보고 바로 답을 냅니다. 사후는 녹화가 끝난 뒤 앞뒤를 다 봅니다. 그 사이에 고정지연이 있습니다. 몇 칸만 기다렸다가 그 사이 들어온 값까지 함께 봅니다. 기다린 만큼 늦지만 훨씬 정확해질 수 있습니다. 필터는 가장 흔한 Butterworth, 움직임에 따라 조절되는 1유로, 움직임을 예측하는 칼만 세 가지를 썼습니다. 질문은 하나, 몇 ms를 기다리면 녹화 후 처리만큼 정확해지는가입니다.",
    "Butterworth = 빠른 떨림을 깎는 가장 흔한 필터 · 1€(원유로) = 움직임이 빠르면 덜 깎는 필터 · 칼만 = 움직임을 예측하고 측정으로 고치는 필터");
  imgW(s, "G2_three_ways.png", 0.6, 1.6, 8.3);
  box(s, 9.15, 1.65, 3.6, 2.35, "비교한 필터 3종", P([
    [["Butterworth", { bold: true, color: BLUE }], [": 가장 흔한 필터", {}]],
    [["1€", { bold: true, color: ACCD }], [": 움직임에 따라 조절", {}]],
    [["칼만", { bold: true, color: GREEN }], [": 움직임을 예측", {}]],
  ], { gap: 4 }));
  card(s, 9.15, 4.2, 3.6, 2.4, { fill: NAVY, line: NAVY });
  T(s, "질문", { x: 9.4, y: 4.35, w: 3.2, h: 0.4, fontSize: 16, bold: true, color: ORL });
  T(s, "몇 ms를 기다리면\n녹화 후 처리만큼\n정확해질까?", { x: 9.4, y: 4.8, w: 3.2, h: 1.4, fontSize: 19, bold: true, color: CREAM });
  T(s, "예상: 약 20 ms", { x: 9.4, y: 6.1, w: 3.2, h: 0.4, fontSize: 14, color: "C9D0DA" });
}

// ================================================================ 4 실험
{
  const s = slide(BG, "3. 실험", "3명이 트레드밀에서 걷고, 정강이 센서로 필터를 시험했다",
    "[0:35] 세 사람이 트레드밀에서 시속 2, 3, 4 km로 2분 넘게 걸었습니다. 몸 여덟 곳에 센서를 붙였는데, 이번 분석에는 두 가지만 씁니다. 파란 정강이 센서는 필터를 시험할 신호이고, 빨간 발 센서는 정답입니다. 발 센서는 뒤꿈치가 닿는 순간이 아주 뚜렷해서, 이 시각을 정답으로 썼습니다. 이 정답이 맞는지는 슬로모션 영상과 비교해 0.017초 이내로 일치함을 확인했습니다. 모두 14개 기록, 1,234 걸음입니다.",
    "센서: Movella DOT 8개, 1초에 120번 측정, 모든 센서가 같은 시계 · 영상: 아이폰 1초 240장 슬로모션, 옆에서 촬영 (피험자 S03)");
  card(s, 0.6, 1.6, 5.0, 5.2);
  imgH(s, "G3_experiment.png", 0.75, 1.7, 4.95);
  box(s, 5.9, 1.6, 3.35, 2.5, "무엇을 했나", P(["3명이 트레드밀에서 걷기", "시속 2 · 3 · 4 km, 2분 이상", "센서 8개 (분석엔 정강이 · 발)"], { gap: 5 }));
  box(s, 9.45, 1.6, 3.3, 2.5, "무엇을 얻었나", P([[["14개 기록", { bold: true, color: NAVY }]], "= 3명 × 속도 × 양다리", [["1,234 걸음", { bold: true, color: NAVY }]]], { gap: 5 }));
  box(s, 5.9, 4.3, 6.85, 2.5, "정답은 믿을 만한가?", P([
    [["발 센서의 '뒤꿈치 닿는 시각'을 ", {}], ["슬로모션 영상", { bold: true }], ["과 비교", {}]],
    [["→ 평균 ", {}], ["0.017초 (17 ms) 차이", { bold: true, color: GREEN }], [", 걸음마다 흔들림 0.004초", {}]],
    [["→ 정답으로 써도 된다", { bold: true, color: GREEN }]],
  ], { gap: 6 }), GREEN, LGREEN);
}

// ================================================================ 5 두 가지 방법
{
  const s = slide(BG2, "4. 비교 방법", "두 가지 방법으로 확인했다",
    "[0:40] 결과는 두 가지 방법으로 확인했습니다. 방법 1은 측정한 신호를 그대로 쓰고, 같은 걸음을 녹화 후 처리한 검은 선을 기준으로 둡니다. 그리고 뒤꿈치 닿는 순간을 기준보다 몇 ms 늦게 알아채는지, 모양이 얼마나 다른지를 잽니다. 이 걸음에서 실시간 Butterworth는 25 ms, 고정지연 칼만은 20 ms 늦었습니다. 방법 2는 시험지에 일부러 오타를 넣는 방식입니다. 실제 걸음 파형을 정답으로 두고 잡음과 착지 충격을 일부러 더한 뒤, 필터가 정답을 얼마나 되찾는지 봅니다. 정답을 정확히 알기 때문에 오차를 분명하게 잴 수 있습니다.",
    "'녹화 후만큼 정확' 판정 — 방법 ①: 모양 차이가 원래 신호의 30 % 이하이고 뒤꿈치 시각의 흔들림이 녹화 후와 비슷 · 방법 ②: 정답과의 차이가 녹화 후 처리 중 최선의 110 % 이내");
  imgW(s, "G9_two_methods.png", 0.6, 1.5, 9.0);
  box(s, 9.85, 1.55, 2.9, 2.45, "방법 ① 측정한 신호", P([
    [["기준: ", { bold: true }], ["녹화 후 결과", {}]],
    [["장점: ", { bold: true, color: GREEN }], ["가정 없음, 실제 그대로", {}]],
  ], { gap: 6 }), BLUE);
  box(s, 9.85, 4.15, 2.9, 2.6, "방법 ② 잡음을 넣고", P([
    [["기준: ", { bold: true }], ["잡음 넣기 전 정답", {}]],
    [["잡음: ", { bold: true }], ["낮음 · 중간 · 높음", {}]],
    [["장점: ", { bold: true, color: GREEN }], ["정답을 정확히 앎", {}]],
  ], { gap: 6 }), ACCD);
}

// ================================================================ 6 결과 ① 두 방법 나란히
{
  const s = slide(BG, "5. 결과 ①", "두 방법 모두: 칼만이 가장 짧게 기다리고도 녹화 후만큼 정확하다",
    "[0:40] 두 방법의 결과를 나란히 놓았습니다. 가로는 늦어지는 시간, 세로는 기준과의 차이이고, 아래 초록 영역에 들어가면 녹화 후만큼 정확하다는 뜻입니다. 빈 원은 실시간, 네모 선은 기다리는 시간을 늘려 간 결과입니다. 측정한 신호 그대로에서는 칼만이 19 ms에서 영역에 들어갔고, Butterworth와 1유로는 100 ms를 기다려도 들어가지 못했습니다. 잡음을 넣은 경우에도 칼만이 9 ms로 가장 먼저 들어갔고, Butterworth는 12에서 17 ms였습니다. 두 방법 모두 칼만이 가장 짧았습니다.",
    "14개 기록의 중앙값 (방법 ②는 같은 조건 3번 반복) · 늦어지는 시간 = 녹화 후 결과보다 늦게 알아채는 시간 · 빈 원 = 실시간, 네모 = 조금 기다리는 방식");
  imgH(s, "G8_results_both.png", (13.333 - 5.35 * ASPECT["G8_results_both.png"]) / 2, 1.5, 5.35);
}

// ================================================================ 7 결과 ② 정리 표
const tbl = (s, rows, x, y, w, colW, hl, fs) => s.addTable(rows.map((r, i) => r.map((c, j) => ({
  text: c, options: {
    bold: i === 0 || j === 0, color: i === 0 ? WHITE : NAVY, align: j === 0 ? "left" : "center", valign: "middle",
    fill: { color: i === 0 ? NAVY : (hl && hl(i, j)) ? LGREEN : j === 0 ? "EEF0F3" : WHITE },
  },
}))), { x, y, w, colW, fontFace: F, fontSize: fs || 14, border: { type: "solid", color: LINE, pt: 0.75 }, rowH: 0.45 });
{
  const s = slide(BG2, "5. 결과 ②", "칼만은 약 20 ms 이내로 충분하다 — 사람 · 속도가 달라도 같다",
    "[0:35] 숫자로 정리했습니다. 표의 숫자는 녹화 후만큼 정확해지는 데 늦어지는 시간입니다. 측정한 신호 그대로에서 칼만은 19 ms였고 나머지는 기준에 못 미쳤습니다. 잡음을 넣으면 칼만은 9, 9, 14 ms, Butterworth는 10, 12, 16 ms로, 잡음이 셀수록 더 기다려야 했습니다. 세 사람, 세 속도 모두 같은 결과였고, 칼만이 가장 정확한 것은 우연일 확률이 0.1에서 0.2 % 미만이었습니다.",
    "표의 숫자 = 녹화 후만큼 정확해지는 데 늦어지는 시간 (기록들의 중앙값) · ( ) = 기준에 도달한 기록 수 / 14 · 통계: Friedman · Wilcoxon 검정 · 판정 기준을 아주 엄격히(±5 %) 하면 방법 ②에서 Butterworth 13 < 칼만 18 ms");
  tbl(s, [["", "Butterworth", "1€", "칼만"],
    ["① 측정한 신호 그대로", "못 미침", "못 미침", "19 ms"],
    ["② 잡음 넣음 · 낮음", "10 ms", "못 미침", "9 ms"],
    ["② 잡음 넣음 · 중간", "12 ms", "18 ms (6/14)", "9 ms"],
    ["② 잡음 넣음 · 높음", "16 ms", "18 ms (12/14)", "14 ms"]], 0.6, 1.65, 7.6, [2.7, 1.55, 1.85, 1.5], (i, j) => j === 3 && i > 0, 15);
  box(s, 8.5, 1.65, 4.25, 2.3, "사람 · 속도가 달라도?", P([
    [["① 칼만: ", { bold: true, color: GREEN }], ["3명 모두, 3속도 모두 18–19 ms", {}]],
    [["② 칼만: ", { bold: true, color: GREEN }], ["3명 모두, 3속도 모두 9 ms", {}]],
  ], { gap: 6 }));
  box(s, 8.5, 4.15, 4.25, 2.1, "우연이 아닌가?", P([
    [["① 14개 기록 ", {}], ["모두", { bold: true, color: GREEN }], ["에서 칼만이 가장 정확", {}]],
    [["② 14개 중 13개에서 칼만이 가장 짧음", {}]],
    [["우연일 확률 ", {}], ["0.2 % 미만", { bold: true, color: GREEN }]],
  ], { gap: 5 }), GREEN, LGREEN);
  T(s, "잡음이 셀수록 더 기다려야 한다 → 칼만은 어느 경우든 가장 짧다", { x: 0.6, y: 4.5, w: 7.6, h: 0.5, fontSize: 16, bold: true, color: NAVY });
}

// ================================================================ 8 사전 필터
{
  const s = slide(BG, "5. 결과 ③", "기록하기 전에 먼저 걸러야 한다 — 나중엔 되돌릴 수 없다",
    "[0:30] 중간발표에서 말씀드린 사전 필터도 확인했습니다. 왼쪽처럼 아주 빠른 진동을 느리게 재면, 실제로는 없는 느린 파도가 생깁니다. 한번 이렇게 기록되면 나중에 어떤 필터로도 진짜와 구분할 수 없습니다. 우리 자료를 1초 120번에서 30번으로 줄여 기록해 보니, 먼저 거르고 줄였을 때 오차가 41 % 줄었습니다. 그래서 측정 단계의 필터가 꼭 필요합니다.",
    "이 현상 = 앨리어싱 · 우리 자료: 1초 120번 → 30번으로 줄일 때, 그냥 줄인 경우와 먼저 거른(사전 필터) 경우의 오차 비교 (14개 기록, 22–52 % 감소)");
  imgW(s, "G7_prefilter.png", 0.6, 1.7, 12.15);
  card(s, 0.6, 5.65, 12.15, 0.95, { fill: WHITE, line: ACC, lw: 1.5 });
  T(s, [{ text: "결론: ", options: { bold: true, color: ACCD } }, { text: "측정할 때 먼저 거르는 필터(사전 필터)가 필요하다. 한번 잘못 기록된 신호는 나중에 고칠 수 없다.", options: { color: NAVY } }],
    { x: 0.85, y: 5.65, w: 11.7, h: 0.95, fontSize: 17, valign: "middle" });
}

// ================================================================ 9 결언
{
  const lines = [["질문", "몇 ms를 기다리면 녹화 후 처리만큼 정확해질까?"],
    ["답", "칼만 고정지연 — 측정한 신호에서 약 19 ms, 잡음이 있어도 9–14 ms\n같은 시간을 기다리면 다른 필터보다 모양 차이가 1/3"],
    ["쓸모", "보조 장치가 20 ms 늦어도 괜찮다면 → 고정지연 칼만으로 실시간이면서 녹화 후만큼 정확"],
    ["한계", "3명 · 트레드밀 · 방법 ②의 잡음은 가정 → 더 많은 사람, 실제 보조 장치로 확인 필요"]];
  const s = slide(NAVY, "6. 결언", "조금(약 20 ms)만 기다리면, 실시간으로도 녹화 후만큼 정확하다",
    "[0:25] 정리하겠습니다. 몇 ms를 기다리면 녹화 후만큼 정확해지는가에 대한 답은, 칼만 고정지연으로 측정한 신호에서 약 19 ms, 잡음이 있어도 9에서 14 ms였습니다. 보조 장치가 20 ms 정도의 늦어짐을 허용한다면, 실시간이면서도 녹화 후 처리만큼 정확하게 뒤꿈치 닿는 순간을 알 수 있습니다. 감사합니다.",
    "", true);
  lines.forEach(([k, v], i) => {
    const y = 1.7 + i * 1.08;
    T(s, k, { x: 0.8, y, w: 1.3, h: 0.9, fontSize: 19, bold: true, color: ORL });
    T(s, v, { x: 2.2, y, w: 10.5, h: 0.95, fontSize: 18, color: CREAM });
  });
  T(s, "감사합니다 · 질의응답", { x: 0.8, y: 6.15, w: 11, h: 0.55, fontSize: 24, bold: true, color: CREAM });
}

pres.writeFile({ fileName: OUT }).then(() => console.log("saved", OUT));
