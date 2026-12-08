"""사용자 템플릿(센서및액츄에이터기말발표.pptx)을 유지한 채 고치기.

  python edit_template.py <템플릿.pptx> <영상.mp4> <포스터.png> <출력.pptx>

- 머리 막대·로고·제목 슬라이드는 그대로 둔다 (템플릿 파일을 직접 고침)
- 6장(결과 ①)은 방법 ①만 크게, 방법 ②는 새 7장에 영상으로
- 새 7장은 템플릿의 빈 10번 슬라이드(머리 막대·로고 포함)를 옮겨 만든다
- 쪽 번호 n / 10, 구역 이름(결과 ①~④), 발표자 노트 시간 맞춤
"""
import copy
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Emu, Inches, Pt

TPL, VIDEO, POSTER, OUT = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "..", "results", "slides_final")
FONT = "Malgun Gothic"
NAVY, GREEN, BLUE, ORANGE, MUTE, LINE = (RGBColor.from_string(c) for c in ("16202E", "2E8B57", "1F5FAD", "B4471D", "3D4756", "CDD3DA"))

prs = Presentation(TPL)
S = list(prs.slides)


def shape(slide, name):
    return next(sh for sh in slide.shapes if sh.name == name)


def set_text(sh, text):
    """첫 문단 첫 run의 서식을 유지하고 글자만 바꾼다 (나머지 run/문단 제거)."""
    tf = sh.text_frame
    p0 = tf.paragraphs[0]
    for p in tf.paragraphs[1:]:
        p._p.getparent().remove(p._p)
    runs = p0.runs
    runs[0].text = text
    for r in runs[1:]:
        r._r.getparent().remove(r._r)


def next_id(slide):
    return max(int(e.get("id")) for e in slide.shapes._spTree.iter() if e.tag.endswith("}cNvPr")) + 1


def clone(src_shape, slide):
    el = copy.deepcopy(src_shape._element)
    el.find(".//{*}cNvPr").set("id", str(next_id(slide)))
    slide.shapes._spTree.append(el)
    return slide.shapes[-1]


def text_box(slide, x, y, w, h, paras, size=15):
    """paras: [[(텍스트, {bold, color}), ...], ...]"""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(6)
        for txt, o in para:
            r = p.add_run(); r.text = txt
            f = r.font; f.name = FONT; f.size = Pt(o.get("size", size)); f.bold = o.get("bold", False)
            f.color.rgb = o.get("color", MUTE)
            rPr = r._r.get_or_add_rPr()
            for tag in ("ea", "cs"):
                e = rPr.makeelement(f"{{http://schemas.openxmlformats.org/drawingml/2006/main}}{tag}", {"typeface": FONT}); rPr.append(e)
    return tb


def card(slide, x, y, w, h, line=LINE, fill="FFFFFF", lw=1.5):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = 0.06
    s.fill.solid(); s.fill.fore_color.rgb = RGBColor.from_string(fill)
    s.line.color.rgb = line; s.line.width = Pt(lw)
    s.shadow.inherit = False
    return s


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def remove(sh):
    sh._element.getparent().remove(sh._element)


# ---------------------------------------------------------------- 6장: 방법 ① 결과만
s6 = S[5]
set_text(shape(s6, "Text 1"), "방법 ① 측정한 신호 그대로: 칼만은 19 ms만 늦으면 녹화 후만큼 정확하다")
set_text(shape(s6, "Text 2"), "14개 기록의 중앙값 · 늦어지는 시간 = 뒤꿈치 닿는 순간을 녹화 후 결과보다 늦게 알아채는 시간 · 초록 점선 = 원래 신호 모양 차이의 30 %")
remove(shape(s6, "Image 0"))
img = os.path.join(FIG, "G10_result_A_single.png")
pic = s6.shapes.add_picture(img, Inches(0.45), Inches(1.45), height=Inches(5.45))
card(s6, 9.95, 1.55, 2.85, 4.9)
text_box(s6, 10.15, 1.72, 2.5, 4.6, [
    [("한눈에", {"bold": True, "color": NAVY, "size": 16})],
    [("칼만", {"bold": True, "color": GREEN}), (" 19 ms 늦으면 녹화 후만큼 정확", {})],
    [("Butterworth", {"bold": True, "color": BLUE}), (" 실시간도 24 ms 늦고, 기다려도 기준 못 미침", {})],
    [("1€", {"bold": True, "color": ORANGE}), (" 빠르지만 기다려도 기준 못 미침", {})],
    [("같은 17 ms를 기다리면", {"bold": True, "color": NAVY})],
    [("모양 차이 칼만 0.88 · 1€ 2.02 · BW 2.39", {})],
], size=14.5)
notes(s6, "[0:30] 먼저 방법 1, 측정한 신호 그대로의 결과입니다. 가로는 늦어지는 시간, 세로는 녹화 후 결과와의 모양 차이이고, "
          "아래 초록 영역에 들어가면 녹화 후만큼 정확하다는 뜻입니다. 빈 원은 실시간, 네모 선은 기다리는 시간을 늘려 간 결과입니다. "
          "칼만은 19 ms에서 영역에 들어갔습니다. 실시간 Butterworth는 24 ms나 늦는데도 들어가지 못했고, "
          "Butterworth와 1유로는 100 ms까지 기다려도 들어가지 못했습니다.")

# ---------------------------------------------------------------- 새 7장: 방법 ② 영상 (템플릿 10번 슬라이드 활용)
s7 = S[9]
set_text(shape(s7, "TextBox 6"), "V. 결과 ②")
t_title = clone(shape(s6, "Text 1"), s7); set_text(t_title, "방법 ② 일부러 잡음을 넣고: 칼만이 가장 먼저(9 ms) 녹화 후만큼 정확해진다")
t_foot = clone(shape(s6, "Text 2"), s7)
set_text(t_foot, "영상: 위 막대 = 기다리는 시간, 칸 = 필터 3종 × 잡음 세기 3단계, 초록 칸 = 14개 기록 중 절반 이상이 녹화 후만큼 정확 (기록마다 잡음 3번 반복의 중앙값)")
t_page = clone(shape(s6, "Text 3"), s7)
vw = 9.75; vh = vw * 720 / 1280
movie = s7.shapes.add_movie(VIDEO, Inches(0.45), Inches(1.42), Inches(vw), Inches(vh), poster_frame_image=POSTER, mime_type="video/mp4")
movie.name = "결과 영상 (방법 2)"
card(s7, 10.4, 1.5, 2.45, 5.05)
text_box(s7, 10.58, 1.67, 2.12, 4.8, [
    [("영상 보는 법", {"bold": True, "color": NAVY, "size": 16})],
    [("위 막대", {"bold": True, "color": NAVY}), (": 기다리는 시간 0 → 25 ms", {})],
    [("칸", {"bold": True, "color": NAVY}), (": 필터 3종 × 잡음 세기 3단계", {})],
    [("초록으로 바뀜", {"bold": True, "color": GREEN}), (" = 녹화 후만큼 정확해짐", {})],
    [("결과", {"bold": True, "color": NAVY})],
    [("칼만 9 · 9 · 14 ms", {"bold": True, "color": GREEN})],
    [("BW 10 · 12 · 16 ms", {"bold": True, "color": BLUE})],
    [("1€ 잡음 셀 때만 일부", {"bold": True, "color": ORANGE})],
], size=13.5)
notes(s7, "[0:40] (영상 재생) 방법 2, 일부러 잡음을 넣은 경우를 영상으로 보겠습니다. 위 막대가 기다리는 시간이고, 아래 칸은 필터 세 개와 잡음 세기 세 단계입니다. "
          "기다리는 시간을 늘려 가면, 14개 기록 중 절반 이상이 녹화 후만큼 정확해진 칸이 초록으로 바뀝니다. "
          "칼만이 9 ms에서 가장 먼저 바뀌고, Butterworth는 10에서 16 ms, 1유로는 잡음이 셀 때만 일부 도달합니다. "
          "잡음이 셀수록 조금 더 기다려야 합니다.")
# 10번째 → 7번째 자리로
lst = prs.slides._sldIdLst
el = list(lst)[9]; lst.remove(el); lst.insert(6, el)

# ---------------------------------------------------------------- 구역 이름 · 쪽 번호 · 노트
S = list(prs.slides)
set_text(shape(S[7], "Text 0"), "V. 결과 ③")
set_text(shape(S[8], "Text 0"), "V. 결과 ④")
total = len(S)              # 원래 템플릿처럼 제목 슬라이드 포함 전체 장수
for i, sl in enumerate(S[1:], start=2):
    for sh in sl.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().endswith(f"/ 9") and len(sh.text_frame.text) <= 8:
            set_text(sh, f"{i} / {total}")
    if sl is s7:
        set_text(t_page, f"{i} / {total}")
notes(S[0], "[0:15] 안녕하세요. 걸을 때 뒤꿈치가 땅에 닿는 순간을, 정강이에 붙인 센서로 늦지 않으면서 정확하게 알아내는 방법을 연구했습니다. 핵심은 '조금만 기다리는 필터'입니다.")
notes(S[2], "[0:30] 필터를 쓰는 방식은 세 가지입니다. 실시간은 지금까지의 값만 보고 바로 답을 내고, 사후는 녹화가 끝난 뒤 앞뒤를 다 봅니다. "
            "그 사이의 고정지연은 몇 칸만 기다렸다가 그 사이 들어온 값까지 함께 봅니다. 기다린 만큼 늦지만 훨씬 정확해질 수 있습니다. "
            "필터는 Butterworth, 1유로, 칼만 세 가지이고, 질문은 몇 ms를 기다리면 녹화 후 처리만큼 정확해지는가입니다.")
notes(S[4], "[0:35] 결과는 두 가지 방법으로 확인했습니다. 방법 1은 측정한 신호를 그대로 쓰고, 녹화 후 처리한 검은 선을 기준으로 "
            "뒤꿈치 닿는 순간을 몇 ms 늦게 알아채는지, 모양이 얼마나 다른지를 잽니다. 이 걸음에서 실시간 Butterworth는 25 ms, 고정지연 칼만은 20 ms 늦었습니다. "
            "방법 2는 실제 걸음 파형을 정답으로 두고 잡음과 착지 충격을 일부러 더한 뒤, 필터가 정답을 얼마나 되찾는지 봅니다.")
notes(S[7], "[0:25] 숫자로 정리하면, 측정한 신호 그대로에서 칼만은 19 ms였고 나머지는 기준에 못 미쳤습니다. "
            "잡음을 넣으면 칼만은 9, 9, 14 ms, Butterworth는 10, 12, 16 ms였습니다. 세 사람, 세 속도 모두 같은 결과였고, "
            "칼만이 가장 정확한 것은 우연일 확률이 0.2 % 미만이었습니다.")
prs.save(OUT)
print("saved", OUT, "slides", len(S))
