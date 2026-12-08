"""기말발표 최종판 v3 (8장): v2 결과(9장)를 사용자가 고친 대본(docs/04_final_script_5min.md)에 맞춘다.

  python edit_final_v3.py 센서및액츄에이터기말발표_final.pptx 센서및액츄에이터기말발표_final.pptx

- 사전 필터(다운샘플링) 장을 뺀다 (9장 → 8장).
- 3장 고정지연 설명, 5 · 6 · 7장 문구를 대본에 맞춰 '실시간 / 고정지연'을 분명히 쓴다.
- 발표자 노트 = 대본의 각 장 본문 (시간 표시 없음).
"""
import copy
import os
import re
import sys

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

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
assert len(S) == 9, "입력은 v2 결과(9장)여야 함"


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


B = lambda t, c=NAVY, **k: (t, dict(bold=True, color=c, **k))
N = lambda t, c=MUTE, **k: (t, dict(bold=False, color=c, **k))

# 3장: 고정지연 설명 상자
rewrite(shape(S[2], "TextBox 124"), [
    [B("고정지연 필터란?", GREEN, size=15)],
    [N("답을 아주 잠깐 미룬다: 17 ms 전 순간을, 그 뒤 17 ms 동안 들어온 값까지 보고 판단한다", size=13.5)],
    [B("→ 앞뒤를 다 보니 정확하다. 대가는 17 ms 늦어지는 것뿐", NAVY, size=13.5)],
])

# 5장: 결과 ①
s = S[4]
one(shape(s, "Text 1"), "방법 ① 측정한 신호 그대로: 고정지연 칼만은 19 ms 늦으면 녹화 후만큼 정확하다")
rewrite(shape(s, "TextBox 128"), [
    [B("한눈에", size=14)],
    [B("고정지연 칼만", GREEN, size=12.5), N(": 19 ms에 녹화 후만큼 정확 (11/12)", size=12.5)],
    [B("실시간 Butterworth", BLUE, size=12.5), N(": 24 ms 늦고도 못 미침", size=12.5)],
    [B("고정지연 BW · 1€", ORANGE, size=12.5), N(": 100 ms 기다려도 못 미침", size=12.5)],
], space_after=3)

# 6장: 결과 ②
s = S[5]
one(shape(s, "Text 1"), "방법 ② 일부러 잡음을 넣고: 고정지연 칼만이 가장 먼저(9 ms) 녹화 후만큼 정확해진다")
rewrite(shape(s, "TextBox 28"), [
    [B("방법 ②  일부러 잡음을 넣고", ORANGE, size=15)],
    [N("정답 = 잡음 넣기 전 걸음 파형 → 필터가 원래 파형을 되찾나", size=11.5)],
], space_after=2)
rewrite(shape(s, "TextBox 31"), [
    [B("한눈에", size=14)],
    [B("고정지연 칼만 9 · 9 · 10 ms", GREEN, size=12.5), N(" — 가장 짧음", size=12.5)],
    [B("실시간 Butterworth", BLUE, size=12.5), N(" 10 · 12 · 16 ms", size=12.5)],
    [B("고정지연 1€", ORANGE, size=12.5), N(": 잡음이 강할 때만 19 ms", size=12.5)],
], space_after=3)

# 7장: 결과 ③ 종합
s = S[6]
one(shape(s, "Text 1"), "고정지연 칼만은 약 20 ms 이내로 충분하다 — 사람 · 속도가 달라도 같다")
one(shape(s, "Text 2"), "표의 숫자 = 녹화 후만큼 정확해지는 데 늦어지는 시간 (기록들의 중앙값) · ( ) = 기준에 도달한 기록 수 / 12 · "
    "칼만 · 1€ = 고정지연, ② Butterworth = 실시간으로 도달 · 판정 기준을 아주 엄격히(±5 %) 하면 방법 ②에서 Butterworth 13 < 칼만 18 ms")
rewrite(shape(s, "Text 6"), [[B("① 고정지연 칼만: ", GREEN), N("3명 모두 18–19 ms, 2 · 4 km/h 모두 18–19 ms")],
                             [B("② 고정지연 칼만: ", GREEN), N("3명 · 두 속도 모두 9 ms")]])
rewrite(shape(s, "Text 9"), [
    [N("움직임 모델로 다음 값을 예측해 둔다 → "), B("두 칸(17 ms)만 더 봐도", GREEN), N(" 지난 값을 바로 고친다")],
    [N("고정지연 Butterworth · 1€는 100 ms를 기다려도 기준에 못 미침")],
])

# 사전 필터 장(8장) 삭제 → 8장
sld = prs.slides._sldIdLst
victim = list(sld)[7]
prs.part.drop_rel(victim.rId)
sld.remove(victim)
S = list(prs.slides)

sections = [None, "I. 연구 배경", "II. 연구 목적", "III. 실험", "IV. 결과 ①", "IV. 결과 ②", "IV. 결과 ③", "V. 결언"]
md = open(SCRIPT, encoding="utf-8").read()
blocks = re.split(r"\n## (\d+)\. ", md.split("\n---\n\n## 질의응답")[0])
notes = {}
for i in range(1, len(blocks), 2):
    body = blocks[i + 1].split("\n")
    notes[int(blocks[i])] = "\n".join(l for l in body[1:] if l.strip() and not l.startswith(">")).strip()
assert len(notes) == len(S) == 8, notes.keys()
for i, s in enumerate(S, 1):
    if i > 1:
        sec = next((sh for sh in s.shapes if sh.name in ("Text 0", "TextBox 6") and sh.top < Inches(0.3)), None)
        one(sec, sections[i - 1])
        one(shape(s, "Text 3"), f"{i} / {len(S)}")
    s.notes_slide.notes_text_frame.text = notes[i]

prs.save(OUT)
print("saved", OUT, len(S), "slides")
