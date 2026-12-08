"""3장(연구 목적)의 점 그림 자리에 고정지연 설명 영상을 넣는다.

  python add_video_s3.py 센서및액츄에이터기말발표_final.pptx

영상 = media/fixed_lag_demo.mp4 (10초, 1280×720). 표지 = 마지막 장면(결론 화면).
클릭하면 재생된다 (PowerPoint 기본).
"""
import os
import sys

from pptx import Presentation
from pptx.util import Inches

PATH = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.join(HERE, "media", "fixed_lag_demo.mp4")
POSTER = os.path.join(HERE, "media", "fixed_lag_demo_poster.png")

prs = Presentation(PATH)
s = prs.slides[2]
pics = [sh for sh in s.shapes if sh.name == "Image 0"]
assert len(pics) == 1, "3장 점 그림(Image 0)이 없음 — 이미 영상으로 바뀌었나?"
pics[0]._element.getparent().remove(pics[0]._element)

# 왼쪽 영역 x 0.6–8.9 in, y 1.55–5.2 in 안에 16:9로 가운데 맞춤
h = 3.5; w = h * 16 / 9
x = 0.6 + (8.3 - w) / 2
mv = s.shapes.add_movie(VIDEO, Inches(x), Inches(1.6), Inches(w), Inches(h),
                        poster_frame_image=POSTER, mime_type="video/mp4")
mv.name = "Fixed-lag demo video"
prs.save(PATH)
print("saved", PATH)
