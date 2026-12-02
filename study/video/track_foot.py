"""측면 슬로모션 영상 → 카메라 쪽 발 (주황 센서가 보이는 발) 의 자취 · 신발 앞뒤 바닥 높이 (프레임마다).

    python video/track_foot.py data/live/1202/video/IMG_0001.MOV --out results/video_S03/track.npz

- 시각: 영상 패킷 pts (가변 프레임율도 정확). 프레임 k = 표시 순서 k 번째.
- 관심 영역 (원본 1920x1080 기준 crop) 을 절반 크기로 줄여 처리.
- 주황 덩어리 (센서 로고) 중 가장 아래 것 = 카메라 쪽 발 센서.
- 흰 신발: 배경 (프레임 중앙값) 보다 확실히 밝고 (회색 차이 > 28) 채도 낮은 화소. 그림자 (배경보다 어두움) 는
  자연히 빠지고, 밝게 비친 벨트 · 늘 있는 흰 물체도 배경과 같아서 빠진다.
- 그 발 신발 = 센서 x 의 [-L, +L] 안 흰 화소. 뒤쪽 25 % 의 가장 낮은 점 = 뒤꿈치 바닥, 앞쪽 25 % = 앞코 바닥.
"""
import argparse
import json
import os
import subprocess

import cv2
import numpy as np

CROP = (1400, 280, 200, 800)      # w, h, x, y (원본 화소)
SCALE = 2                         # 절반 크기로


def frame_times(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time",
                          "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout
    t = np.array([float(x) for x in out.split() if x.strip() and x.strip() != "N/A"])
    return np.sort(t)


def frames(path):
    w, h, x, y = CROP
    W, H = w // SCALE, h // SCALE
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-an", "-fps_mode", "passthrough",
           "-vf", f"crop={w}:{h}:{x}:{y},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * H * 3 * 16)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    p.wait()


def masks(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    orange = (((h <= 20) | (h >= 170)) & (s > 110) & (v > 110)).astype(np.uint8)
    white = ((v > 165) & (s < 60)).astype(np.uint8)
    return orange, white


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--half-len", type=int, default=85, help="신발 반 길이 (절반 크기 화소)")
    ap.add_argument("--max-frames", type=int, default=0)
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    t = frame_times(a.video)
    print(f"프레임 {len(t)} 개, {t[0]:.3f} ~ {t[-1]:.3f} s, 평균 {len(t) / (t[-1] - t[0]):.1f} fps")

    # 1) 배경 (늘 흰 곳) — 고르게 뽑은 프레임의 중앙값
    step = max(1, len(t) // 300)
    bg = [f for i, f in enumerate(frames(a.video)) if i % step == 0]
    bgm = np.median(np.stack(bg), 0).astype(np.uint8)
    bg_gray = cv2.cvtColor(bgm, cv2.COLOR_BGR2GRAY).astype(np.int16)
    cv2.imwrite(os.path.splitext(a.out)[0] + "_bg.png", bgm)

    rows = []
    prev = None
    for i, img in enumerate(frames(a.video)):
        if a.max_frames and i >= a.max_frames:
            break
        orange, _ = masks(img)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.int16)
        sat = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[..., 1]
        white = ((gray - bg_gray > 28) & (sat < 70)).astype(np.uint8)
        white = cv2.morphologyEx(white, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        motion = float(np.mean(np.abs(gray - prev))) if prev is not None else 0.0
        prev = gray
        r = [np.nan] * 9
        n, lab, st, cen = cv2.connectedComponentsWithStats(orange, 8)
        cand = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 15]
        if cand:
            k = max(cand, key=lambda k: cen[k][1])          # 가장 아래 주황 = 발 센서
            cx, cy = cen[k]
            x0, x1 = int(max(0, cx - a.half_len)), int(min(img.shape[1], cx + a.half_len))
            y0 = max(0, int(cy) - 10)                        # 센서보다 아래쪽 (신발 옆면 · 밑창)
            sub = np.ascontiguousarray(white[y0:, x0:x1])
            # 센서 가까이 있는 큰 덩어리만 (끈 앞뒤로 갈린 신발 두 조각). 벨트 위 작은 점은 버림
            m2, lab2, st2, _ = cv2.connectedComponentsWithStats(sub, 8)
            keep = np.zeros(m2, bool)
            for j in range(1, m2):
                bx, by_, bw, bh, ar = st2[j]
                dx = max(bx - (cx - x0), (cx - x0) - (bx + bw), 0)
                dy = max(by_ - (cy - y0), (cy - y0) - (by_ + bh), 0)
                keep[j] = ar >= 40 and np.hypot(dx, dy) < 30
            ys, xs = np.nonzero(keep[lab2])
            if len(xs) > 30:
                ys = ys + y0
                xs = xs + x0
                lo, hi = xs.min(), xs.max()
                Lb = hi - lo
                rear = xs <= lo + 0.25 * Lb
                front = xs >= hi - 0.25 * Lb
                r = [cx, cy, st[k, cv2.CC_STAT_AREA], ys[rear].max(), ys[front].max(), lo, hi, ys.max(), len(xs)]
            else:
                r = [cx, cy, st[k, cv2.CC_STAT_AREA]] + [np.nan] * 6
        rows.append(r + [motion])
        if i % 5000 == 0:
            print(f"  {i} / {len(t)}", flush=True)
    R = np.array(rows, float)
    n = min(len(R), len(t))
    np.savez_compressed(a.out, t=t[:n], cx=R[:n, 0], cy=R[:n, 1], area=R[:n, 2], heel_y=R[:n, 3], toe_y=R[:n, 4],
                        xmin=R[:n, 5], xmax=R[:n, 6], bottom_y=R[:n, 7], npx=R[:n, 8], motion=R[:n, 9],
                        meta=json.dumps({"crop": CROP, "scale": SCALE, "video": os.path.abspath(a.video)}))
    print(f"저장: {a.out}  (센서 찾은 프레임 {np.mean(np.isfinite(R[:n, 0])) * 100:.1f} %, "
          f"신발 찾은 프레임 {np.mean(np.isfinite(R[:n, 3])) * 100:.1f} %)")


if __name__ == "__main__":
    main()
