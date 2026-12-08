"""기말발표 최종판 (9장): 사용자가 고친 10장 덱 → 코멘트 반영판.

  python edit_final_v2.py media/final_user_edit_1208.pptx 센서및액츄에이터기말발표_final.pptx

- 입력 = 사용자가 2장(배치) · 4장(설명)을 고친 덱. 고친 배치는 그대로 둔다.
- 5장(비교 방법)을 빼고, 방법 설명은 결과 ① · ② 장 오른쪽에 작은 그림으로 옮긴다 (10장 → 9장).
- 숫자는 12개 기록(3명 × 2 · 4 km/h × 양다리) 기준 (results/A_real, B_semisynth, alias_12).
- 결과 ② 장의 영상은 빼고 격자 그림(G11)을 넣는다 (영상 의뢰는 docs/05_video_brief.md).
- 발표자 노트 = docs/04_final_script_5min.md 의 각 장 대본.
"""
import copy
import os
import re
import sys

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
from PIL import Image

SRC, OUT = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "results", "slides_final")
SCRIPT = os.path.join(HERE, "..", "docs", "04_final_script_5min.md")
FONT = "Malgun Gothic"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NAVY, GREEN, BLUE, ORANGE, MUTE, RED = "16202E", "2E8B57", "1F5FAD", "B4471D", "3D4756", "C00000"

prs = Presentation(SRC)
S = list(prs.slides)
assert len(S) == 10, "입력은 10장 덱이어야 함"


def shape(slide, name):
    return next(sh for sh in slide.shapes if sh.name == name)


def remove(slide, name):
    el = shape(slide, name)._element
    el.getparent().remove(el)


def rewrite(sh, paras, size=None, space_after=None):
    """도형의 첫 run 서식(글꼴 · 크기)을 본떠 문단을 다시 쓴다. paras: [[(글, {bold, color, size}), ...], ...]"""
    body = sh.text_frame._txBody
    ps = body.findall(A + "p")
    r0 = next(iter(body.iter(A + "r")))
    rpr_tpl = copy.deepcopy(r0.find(A + "rPr"))
    ppr_tpl = ps[0].find(A + "pPr")
    ppr_tpl = copy.deepcopy(ppr_tpl) if ppr_tpl is not None else None
    for p in ps:
        body.remove(p)
    for para in paras:
        p = etree.SubElement(body, A + "p")
        if ppr_tpl is not None:
            pp = copy.deepcopy(ppr_tpl)
            if space_after is not None:
                for e in pp.findall(A + "spcAft"):
                    pp.remove(e)
                sa = etree.Element(A + "spcAft"); etree.SubElement(sa, A + "spcPts", val=str(int(space_after * 100)))
                pp.insert(0, sa)
            p.append(pp)
        for txt, o in para:
            r = etree.SubElement(p, A + "r")
            rpr = copy.deepcopy(rpr_tpl); r.append(rpr)
            for k in ("err", "dirty"):
                rpr.attrib.pop(k, None)
            sz = o.get("size", size)
            if sz:
                rpr.set("sz", str(int(sz * 100)))
            rpr.set("b", "1" if o.get("bold") else "0")
            col = o.get("color")
            if col:
                sf = rpr.find(A + "solidFill")
                if sf is None:
                    sf = etree.Element(A + "solidFill")
                    ln = rpr.find(A + "ln")
                    rpr.insert(list(rpr).index(ln) + 1 if ln is not None else 0, sf)
                for c in list(sf):
                    sf.remove(c)
                etree.SubElement(sf, A + "srgbClr", val=col)
            etree.SubElement(r, A + "t").text = txt


def one(sh, text):
    """첫 run 서식 그대로 글자만 바꾼다."""
    tf = sh.text_frame
    p0 = tf.paragraphs[0]
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    p0.runs[0].text = text
    for r in p0.runs[1:]:
        r._r.getparent().remove(r._r)


def text_box(slide, x, y, w, h, paras, size=14, space_after=5):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        for txt, o in para:
            r = p.add_run(); r.text = txt
            f = r.font; f.name = FONT; f.size = Pt(o.get("size", size)); f.bold = o.get("bold", False)
            f.color.rgb = RGBColor.from_string(o.get("color", MUTE))
            rPr = r._r.get_or_add_rPr()
            for tag in ("ea", "cs"):
                rPr.append(rPr.makeelement(A + tag, {"typeface": FONT}))
    return tb


def card(slide, x, y, w, h, line="CDD3DA", fill="FFFFFF", lw=1.5):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.04
    s.fill.solid(); s.fill.fore_color.rgb = RGBColor.from_string(fill)
    s.line.color.rgb = RGBColor.from_string(line); s.line.width = Pt(lw)
    s.shadow.inherit = False
    return s


def picture(slide, path, x, y, w, h, align="center"):
    """상자(x, y, w, h) 안에 비율 유지해서 넣는다."""
    iw, ih = Image.open(path).size
    s = min(w / iw, h / ih); pw, ph = iw * s, ih * s
    px = x + (w - pw) / 2 if align == "center" else x
    return slide.shapes.add_picture(path, Inches(px), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))


def replace_picture(slide, name, path, box=None):
    old = shape(slide, name)
    E = 914400
    x, y, w, h = box or (old.left / E, old.top / E, old.width / E, old.height / E)
    idx = list(old._element.getparent()).index(old._element)
    tree = old._element.getparent(); tree.remove(old._element)
    pic = picture(slide, path, x, y, w, h)
    tree.remove(pic._element); tree.insert(idx, pic._element)
    return pic


def drop_unused_rels(slide):
    used = set()
    for e in slide._element.iter():
        for k, v in e.attrib.items():
            if k.startswith("{%s}" % R_NS):
                used.add(v)
    for rId, rel in list(slide.part.rels.items()):
        if rId not in used and not rel.reltype.endswith(("/slideLayout", "/notesSlide")):
            slide.part.drop_rel(rId)


def fig(name):
    return os.path.join(FIG, name)


B = lambda t, c=NAVY, **k: (t, dict(bold=True, color=c, **k))
N = lambda t, c=MUTE, **k: (t, dict(bold=False, color=c, **k))

# ------------------------------------------------------------------ 2장 연구 배경 (사용자 배치 유지)
s = S[1]
t4 = shape(s, "Text 4"); t4.top = Inches(2.0)
rewrite(t4, [
    [N("보행 보조 로봇(Exo)은 "), B("걸음의 순간"), N("에 맞춰 힘을 준다")],
    [N("예) 뒤꿈치가 땅에 닿는 순간 · 발끝이 떨어지는 순간", "646D7A", size=15)],
    [N("이 순간은 "), B("다리 IMU의 회전 속도"), N(" 그래프에서 찾는다")],
    [N("센서 신호엔 잔떨림 → 필터로 다듬어야 한다")],
    [B("실시간 필터", BLUE), N(" → 결과가 "), B("늦어진다", RED), N(" (오른쪽: 25 ms)")],
    [B("녹화 후(사후) 필터", MUTE), N(" → 늦지 않지만 "), B("실시간으로 못 쓴다", RED)],
    [B("→ 그 사이를 메우는 '고정지연 필터'를 연구했다")],
], size=17, space_after=8)
one(shape(s, "Text 2"), "IMU = 관성측정장치 (회전 속도 · 가속도 센서) · Exo = 보행 보조 로봇 · 그림: 실제 측정한 한 걸음 (S03, 시속 3 km, 오른쪽 정강이)")

# ------------------------------------------------------------------ 3장 연구 목적: 고정지연 설명 상자
s = S[2]
card(s, 0.6, 5.3, 8.3, 1.5, line=GREEN, fill="E8F3EC", lw=1.8)
text_box(s, 0.85, 5.42, 7.85, 1.3, [
    [B("고정지연 필터란?", GREEN, size=15)],
    [N("값이 들어와도 바로 답하지 않고, 정해진 몇 칸(예: 2칸 = 17 ms)만 기다렸다가 그 사이 들어온 값까지 보고 "
       "조금 전 순간의 값을 내놓는다")],
    [B("→ 늘 같은 만큼만 늦고, 정확도는 녹화 후(사후)에 가까워진다", NAVY)],
], size=14, space_after=3)

# ------------------------------------------------------------------ 4장 실험 (12개 기록)
s = S[3]
replace_picture(s, "Image 0", fig("G3_experiment.png"), box=(0.75, 1.72, 4.7, 4.95))
rewrite(shape(s, "Text 7"), [[N("3명이 트레드밀에서 걷기")], [N("시속 2 · 4 km, 각 2분 이상")], [N("센서 8개 (분석엔 정강이 · 발)")]])
rewrite(shape(s, "Text 10"), [[B("12개 기록")], [N("= 3명 × 2속도 × 양다리")], [B("1,070 걸음")]])
rewrite(shape(s, "Text 13"), [
    [N("발 센서의 '뒤꿈치 닿는 시각'을 "), B("슬로모션 영상", MUTE), N("과 비교 (S03, 시속 3 km)")],
    [N("→ 영상보다 늘 17 ms쯤 늦지만, "), B("걸음마다 흔들림은 4 ms", GREEN)],
    [B("→ 정답으로 써도 된다", GREEN)],
])
one(shape(s, "Text 2"), "센서: Movella DOT 8개, 1초에 120번 측정, 모든 센서가 같은 시계 · "
                        "영상: 아이폰 240fps 슬로모션, 옆에서 촬영 (S03, 시속 3 km — 정답 검증용, 분석 기록에는 넣지 않음)")

# ------------------------------------------------------------------ 6장 → 결과 ① (방법 ① 설명을 오른쪽에)
s = S[5]
for nm in ("Picture 123", "Rounded Rectangle 124", "TextBox 125"):
    remove(s, nm)
picture(s, fig("G10_result_A_single.png"), 0.45, 1.5, 7.35, 5.35)
card(s, 8.0, 1.5, 4.85, 3.75, line=BLUE, lw=1.8)
text_box(s, 8.2, 1.6, 4.45, 0.7, [[B("방법 ①  측정한 신호 그대로", BLUE, size=15)],
                                   [N("기준 = 녹화 후 결과 → 얼마나 늦고, 모양이 얼마나 다른가", size=11.5)]], space_after=2)
picture(s, fig("G9a_method1.png"), 8.2, 2.3, 4.45, 2.88)
card(s, 8.0, 5.4, 4.85, 1.45)
text_box(s, 8.15, 5.48, 4.6, 1.3, [
    [B("한눈에", size=14)],
    [B("칼만", GREEN), N(" 19 ms면 녹화 후만큼 정확 (11/12 기록)")],
    [B("Butterworth", BLUE), N(" · "), B("1€", ORANGE), N(" 100 ms를 기다려도 못 미침")],
    [N("17 ms 기다림 → 모양 차이 "), B("칼만 1.06", GREEN), N(" · 1€ 2.43 · BW 2.67")],
], size=12.5, space_after=2)
one(shape(s, "Text 2"), "12개 기록의 중앙값 · 늦어지는 시간 = 뒤꿈치 닿는 순간을 녹화 후 결과보다 늦게 알아채는 시간 · "
                        "초록 점선 = 원래 신호 모양 차이의 30 % (이 안에 들고 뒤꿈치 시각의 흔들림도 녹화 후와 비슷하면 '녹화 후만큼 정확')")

# ------------------------------------------------------------------ 7장 → 결과 ② (영상 대신 격자 그림)
s = S[6]
media = next(sh for sh in s.shapes if sh.shape_type == 16)
media._element.getparent().remove(media._element)
for nm in ("Rounded Rectangle 26", "TextBox 27"):
    remove(s, nm)
drop_unused_rels(s)
picture(s, fig("G11_result_B_grid.png"), 0.45, 1.5, 7.35, 4.25)
text_box(s, 0.7, 5.9, 7.0, 0.9, [
    [N("칸의 숫자 = 녹화 후만큼 정확해지는 데 기다린 시간 (12개 기록의 중앙값)", size=12.5)],
    [N("초록 = 12개 중 절반 이상 기록이 도달 · 회색 = 절반 미만 · 굵은 테두리 = 칼만", size=12.5)],
], space_after=2)
card(s, 8.0, 1.5, 4.85, 3.75, line="D9572B", lw=1.8)
text_box(s, 8.2, 1.6, 4.45, 0.7, [[B("방법 ②  일부러 잡음을 넣고", ORANGE, size=15)],
                                   [N("기준 = 잡음 넣기 전 정답 → 필터가 정답을 되찾나", size=11.5)]], space_after=2)
picture(s, fig("G9b_method2.png"), 8.2, 2.3, 4.45, 2.88)
card(s, 8.0, 5.4, 4.85, 1.45)
text_box(s, 8.2, 5.48, 4.5, 1.3, [
    [B("한눈에", size=14)],
    [B("칼만 9 · 9 · 10 ms", GREEN), N(" — 모든 단계에서 가장 짧음")],
    [B("Butterworth", BLUE), N(" 10 · 12 · 16 ms · "), B("1€", ORANGE), N(" 센 잡음에서만 19 ms")],
    [N("잡음이 셀수록 더 기다려야 한다")],
], size=12.5, space_after=2)
one(shape(s, "Text 2"), "'녹화 후만큼 정확' = 정답과의 차이가 녹화 후 처리 중 최선의 110 % 이내 · 잡음 3단계 = 잔잡음 2 · 5 · 10 도/초 + "
                        "착지 충격 30 · 80 · 150 도/초 · 기록마다 잡음 3번 반복의 중앙값")

# ------------------------------------------------------------------ 8장 → 결과 ③ 종합 표
s = S[7]
tbl = shape(s, "Table 0").table
rows = [["", "Butterworth", "1€", "칼만"],
        ["① 측정한 신호 그대로", "못 미침", "못 미침", "19 ms"],
        ["② 잡음 · 약함", "10 ms", "못 미침", "9 ms"],
        ["② 잡음 · 중간", "12 ms", "못 미침 (5/12)", "9 ms"],
        ["② 잡음 · 셈", "16 ms", "19 ms (10/12)", "10 ms"]]
for r in range(1, 5):
    for c in range(4):
        p = tbl.cell(r, c).text_frame.paragraphs[0]
        p.runs[0].text = rows[r][c]
        for x in p.runs[1:]:
            x._r.getparent().remove(x._r)
rewrite(shape(s, "Text 6"), [[B("① 칼만: ", GREEN), N("3명 모두 18–19 ms, 2 · 4 km/h 모두 18–19 ms")],
                             [B("② 칼만: ", GREEN), N("3명 · 두 속도 모두 9 ms")]])
one(shape(s, "Text 8"), "왜 칼만이 가장 빠른가?")
rewrite(shape(s, "Text 9"), [
    [N("움직임 모델로 다음 값을 예측해 둔다 → "), B("두 칸(17 ms)만 더 봐도", GREEN), N(" 지난 값을 바로 고친다")],
    [N("Butterworth는 35 ms를 기다려도 기준에 못 미침")],
])
rewrite(shape(s, "Text 10"), [[B("잡음이 셀수록 더 기다려야 한다 → 칼만은 어느 경우든 가장 짧다")]])
text_box(s, 0.6, 5.2, 7.6, 1.0, [
    [B("같은 17 ms를 기다리면 (방법 ①, 모양 차이 · 도/초)", size=15)],
    [B("칼만 1.06", GREEN, size=15), N("  ·  1€ 2.43  ·  Butterworth 2.67  → ", size=15), B("칼만이 절반 이하", GREEN, size=15)],
], space_after=4)
one(shape(s, "Text 2"), "표의 숫자 = 녹화 후만큼 정확해지는 데 늦어지는 시간 (기록들의 중앙값) · ( ) = 기준에 도달한 기록 수 / 12 · "
                        "판정 기준을 아주 엄격히(±5 %) 하면 방법 ②에서 Butterworth 13 < 칼만 18 ms")

# ------------------------------------------------------------------ 9장 → 결과 ④ 사전 필터
s = S[8]
replace_picture(s, "Image 0", fig("G7_prefilter.png"))
one(shape(s, "Text 2"), "이 현상 = 앨리어싱 · 우리 자료: 1초 120번 → 30번으로 줄일 때(다운샘플링), 그냥 줄인 경우와 먼저 거른(사전 필터) 경우의 "
                        "오차 비교 (12개 기록, 22–52 % 감소, 중앙값 약 40 %)")

# ------------------------------------------------------------------ 10장 → 결언 (주장 강화)
s = S[9]
one(shape(s, "Text 1"), "약 20 ms만 기다리면, 실시간 필터보다 덜 늦고 녹화 후만큼 정확하다")
for nm in ("Text 4", "Text 5", "Text 6", "Text 7", "Text 8", "Text 9", "Text 10", "Text 11"):
    remove(s, nm)
LAB = dict(size=18)
rowsC = [(1.55, "질문", [[N("몇 ms를 기다리면 녹화 후 처리만큼 정확해질까?", NAVY, size=17)]]),
         (2.25, "답", [[B("칼만 고정지연, 약 20 ms", NAVY, size=17), N(" — 측정한 신호 19 ms, 잡음이 있어도 9–10 ms", NAVY, size=17)],
                       [N("같은 17 ms를 기다리면 모양 오차가 다른 필터의 절반 이하", NAVY, size=17)]]),
         (4.95, "한계", [[N("3명 · 트레드밀 · 뒤꿈치 닿는 순간만, 방법 ②의 잡음은 가정 → 더 많은 사람 · 실제 로봇 제어로 확인", NAVY, size=16)]])]
for y, lab, body in rowsC:
    text_box(s, 0.8, y, 1.3, 0.5, [[B(lab, ORANGE, **LAB)]])
    text_box(s, 2.2, y + 0.03, 10.5, 0.9, body, space_after=3)
card(s, 0.6, 3.25, 12.15, 1.5, line=GREEN, fill="E8F3EC", lw=1.8)
text_box(s, 0.8, 3.38, 1.3, 0.5, [[B("주장", GREEN, **LAB)]])
text_box(s, 2.2, 3.4, 10.4, 1.3, [
    [B("빠르기와 정확도 중 하나를 포기할 필요가 없다", GREEN, size=17)],
    [N("흔히 쓰는 실시간 Butterworth: ", NAVY, size=16), B("24 ms 늦고도 부정확", RED, size=16),
     N("  →  고정지연 칼만: ", NAVY, size=16), B("19 ms, 녹화 후만큼 정확", GREEN, size=16)],
    [N("→ 보행 보조 로봇은 약 20 ms만 기다리는 칼만 필터로 걸음의 순간을 실시간으로 정확히 잡을 수 있다", NAVY, size=16)],
], space_after=3)
shape(s, "Text 12").top = Inches(6.1)

# ------------------------------------------------------------------ 5장(비교 방법) 삭제 → 9장
sld = prs.slides._sldIdLst
victim = list(sld)[4]
prs.part.drop_rel(victim.rId)
sld.remove(victim)
S = list(prs.slides)

# 구역 이름 · 쪽 번호 · 노트
sections = [None, "I. 연구 배경", "II. 연구 목적", "III. 실험", "IV. 결과 ①", "IV. 결과 ②", "IV. 결과 ③", "IV. 결과 ④", "V. 결언"]
md = open(SCRIPT, encoding="utf-8").read()
blocks = re.split(r"\n## (\d+)\. ", md.split("\n---\n\n## 질의응답")[0])
notes = {}
for i in range(1, len(blocks), 2):
    body = blocks[i + 1].split("\n")
    tm = re.search(r"\[(\d:\d\d)\]", body[0]).group(1)
    txt = "\n".join(l for l in body[1:] if l.strip() and not l.startswith(">")).strip()
    notes[int(blocks[i])] = f"[{tm}] {txt}"
assert len(notes) == 9, notes.keys()
for i, s in enumerate(S, 1):
    if i > 1:
        sec = next((sh for sh in s.shapes if sh.name in ("Text 0", "TextBox 6") and sh.top < Inches(0.3)), None)
        one(sec, sections[i - 1])
        one(shape(s, "Text 3"), f"{i} / {len(S)}")
    s.notes_slide.notes_text_frame.text = notes[i]

prs.save(OUT)
print("saved", OUT, len(S), "slides")
