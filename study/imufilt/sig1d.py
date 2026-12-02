"""1 채널 신호 필터: 세 계열 × 세 처리 시점 (중간발표 9 번 슬라이드).

허용 지연 d (표본) 를 독립변수로:
  d = 0       인과 (filtering)            현재까지 표본만
  0 < d < ∞   고정지연 (fixed-lag)          시각 n 에 x[n-d] 의 추정을 낸다 (미래 d 표본 사용)
  d = ∞       사후 (smoothing)             전체 기록

계열          d = 0                  0 < d < ∞                        d = ∞
Butterworth   2 차 인과 IIR           선형위상 FIR (탭 2d+1, 지연 정확히 d)   filtfilt (영위상)
1€            1€ (Casiez 2012)       1€ 앞으로 + 창 d 만큼 뒤로 다시          1€ 앞으로 + 전체 뒤로
Kalman (등속)  칼만 필터               고정지연 스무더 (창 d RTS)              RTS 스무더

모든 함수는 y 를 '실시간 출력 순서' 로 돌려준다: y[n] 은 시각 n 에 나오는 값 (= x[n-d] 의 추정).
사후 (d = ∞) 는 y[n] = x[n] 의 추정 (지연 0, 대신 실시간 불가).
"""
import math

import numpy as np
from scipy import signal

INF = None   # 사후 표시


# ---------------------------------------------------------------- Butterworth 계열
def butter_causal(x, fs, fc, order=2):
    b, a = signal.butter(order, fc / (fs / 2))
    zi = signal.lfilter_zi(b, a) * x[0]
    return signal.lfilter(b, a, x, zi=zi)[0]


def butter_causal_stream(x, fs, fc):
    """같은 2 차 필터를 표본 하나씩 (MCU 식 직접형 II 전치). H1: 일괄 계산과 같은지 확인용."""
    b, a = signal.butter(2, fc / (fs / 2))
    z1, z2 = signal.lfilter_zi(b, a) * x[0]
    y = np.empty(len(x))
    for i, v in enumerate(x):
        o = b[0] * v + z1
        z1 = b[1] * v - a[1] * o + z2
        z2 = b[2] * v - a[2] * o
        y[i] = o
    return y


def fir_fixed_lag(x, fs, fc, d):
    """선형위상 FIR, 탭 2d+1 → 군지연 정확히 d 표본."""
    if d == 0:
        return x.copy()
    h = signal.firwin(2 * d + 1, fc, fs=fs, window="hamming")
    xp = np.concatenate([np.full(2 * d, x[0]), x])
    return np.convolve(xp, h, mode="valid")


def butter_zero_phase(x, fs, fc, order=2):
    b, a = signal.butter(order, fc / (fs / 2))
    return signal.filtfilt(b, a, x, padlen=min(len(x) - 1, 3 * max(len(a), len(b)) * 10))


# ---------------------------------------------------------------- 1€ 계열
def _alpha(fc, te):
    tau = 1.0 / (2 * math.pi * fc)
    return 1.0 / (1.0 + tau / te)


def one_euro(x, fs, min_cutoff=1.0, beta=0.0, d_cutoff=1.0):
    te = 1.0 / fs
    ad = _alpha(d_cutoff, te)
    y = np.empty(len(x))
    yp, dxp = x[0], 0.0
    for i, v in enumerate(x):
        dx = (v - yp) * fs
        dxp = ad * dx + (1 - ad) * dxp
        a = _alpha(min_cutoff + beta * abs(dxp), te)
        yp = a * v + (1 - a) * yp
        y[i] = yp
    return y


def _one_euro_backward_vec(yf, fs, min_cutoff, beta, d_cutoff, d):
    """시각 n 마다 독립적으로: yf[n] 에서 시작해 yf[n-1] … yf[n-d] 를 거꾸로 1€ → n-d 의 값. 모든 n 을 한꺼번에."""
    te = 1.0 / fs
    ad = _alpha(d_cutoff, te)
    N = len(yf)
    yp = yf.copy()                 # 창마다 상태 (index = 끝 시각 n)
    dxp = np.zeros(N)
    for j in range(1, d + 1):
        src = np.concatenate([np.full(j, yf[0]), yf[:-j]])   # yf[n-j]
        dx = (src - yp) * fs
        dxp = ad * dx + (1 - ad) * dxp
        fc = min_cutoff + beta * np.abs(dxp)
        tau = 1.0 / (2 * np.pi * fc)
        a = 1.0 / (1.0 + tau / te)
        yp = a * src + (1 - a) * yp
    return yp


def one_euro_fixed_lag(x, fs, d, **p):
    yf = one_euro(x, fs, **p)
    if d == 0:
        return yf
    return _one_euro_backward_vec(yf, fs, p.get("min_cutoff", 1.0), p.get("beta", 0.0), p.get("d_cutoff", 1.0), d)


def one_euro_offline(x, fs, **p):
    yf = one_euro(x, fs, **p)
    return one_euro(yf[::-1], fs, **p)[::-1]


# ---------------------------------------------------------------- Kalman 계열 (등속 모델)
def _kf(x, fs, q, r):
    """상태 [값, 변화율]. q = 변화율의 백색 가속 잡음 밀도, r = 측정 잡음 SD."""
    dt = 1.0 / fs
    F = np.array([[1, dt], [0, 1]])
    Q = q * np.array([[dt ** 3 / 3, dt ** 2 / 2], [dt ** 2 / 2, dt]])
    N = len(x)
    xf = np.zeros((N, 2))
    Pf = np.zeros((N, 2, 2))
    xp = np.zeros((N, 2))
    Pp = np.zeros((N, 2, 2))
    s = np.array([x[0], 0.0])
    P = np.diag([r ** 2, 1e4])
    for k in range(N):
        if k > 0:
            s = F @ s
            P = F @ P @ F.T + Q
        xp[k], Pp[k] = s, P
        S = P[0, 0] + r * r
        K = P[:, 0] / S
        s = s + K * (x[k] - s[0])
        P = P - np.outer(K, P[0, :])
        xf[k], Pf[k] = s, P
    # RTS 이득 C_k = Pf_k Fᵀ Pp_{k+1}⁻¹ (창에 상관없이 같음)
    C = np.zeros((N, 2, 2))
    for k in range(N - 1):
        C[k] = Pf[k] @ F.T @ np.linalg.inv(Pp[k + 1])
    return xf, xp, C


def kalman(x, fs, q=1e6, r=5.0):
    return _kf(x, fs, q, r)[0][:, 0]


def kalman_fixed_lag(x, fs, d, q=1e6, r=5.0):
    xf, xp, C = _kf(x, fs, q, r)
    if d == 0:
        return xf[:, 0]
    N = len(x)
    S = xf.copy()                  # 창 끝 n 에서 시작
    for j in range(1, d + 1):
        idx = np.arange(N) - j
        ok = idx >= 0
        ii = np.clip(idx, 0, N - 1)
        diff = S - xp[np.clip(ii + 1, 0, N - 1)]
        S_new = xf[ii] + np.einsum("nij,nj->ni", C[ii], diff)
        S = np.where(ok[:, None], S_new, S)
    return S[:, 0]


def kalman_rts(x, fs, q=1e6, r=5.0):
    xf, xp, C = _kf(x, fs, q, r)
    xs = xf.copy()
    for k in range(len(x) - 2, -1, -1):
        xs[k] = xf[k] + C[k] @ (xs[k + 1] - xp[k + 1])
    return xs[:, 0]


# ---------------------------------------------------------------- 묶음
def run(family, x, fs, d, p):
    """family ∈ butter / oneeuro / kalman, d = 표본 수 또는 None (사후)."""
    if family == "butter":
        if d is None:
            return butter_zero_phase(x, fs, p["fc"])
        return butter_causal(x, fs, p["fc"]) if d == 0 else fir_fixed_lag(x, fs, p["fc"], d)
    if family == "oneeuro":
        return one_euro_offline(x, fs, **p) if d is None else one_euro_fixed_lag(x, fs, d, **p)
    if family == "kalman":
        return kalman_rts(x, fs, **p) if d is None else kalman_fixed_lag(x, fs, d, **p)
    raise ValueError(family)


def winter_fc(x, fs, fcs=None):
    """Winter 잔차 분석: 잔차 RMS(fc) 의 높은 주파수 쪽 직선 → 절편 = 잡음 → 잔차가 절편과 같아지는 fc."""
    fn = fs / 2
    fcs = np.arange(1.0, fn * 0.9, 0.5) if fcs is None else fcs
    R = np.array([np.sqrt(np.mean((x - butter_zero_phase(x, fs, f)) ** 2)) for f in fcs])
    hi = fcs > 0.6 * fcs[-1]
    k, a = np.polyfit(fcs[hi], R[hi], 1)
    above = np.where(R <= a)[0]
    fc = float(fcs[above[0]]) if len(above) else float(fcs[-1])
    return fc, fcs, R, a


def run_all_d(family, x, fs, p, ds):
    """같은 파라미터로 여러 d 를 한 번에 (앞 방향 계산은 한 번만). 반환 {d: y}."""
    out = {}
    if family == "butter":
        for d in ds:
            out[d] = run("butter", x, fs, d, p)
    elif family == "oneeuro":
        yf = one_euro(x, fs, **p)
        for d in ds:
            if d is None:
                out[d] = one_euro(yf[::-1], fs, **p)[::-1]
            elif d == 0:
                out[d] = yf
            else:
                out[d] = _one_euro_backward_vec(yf, fs, p.get("min_cutoff", 1.0), p.get("beta", 0.0),
                                                p.get("d_cutoff", 1.0), d)
    elif family == "kalman":
        xf, xp, C = _kf(x, fs, p["q"], p["r"])
        N = len(x)
        for d in ds:
            if d is None:
                xs = xf.copy()
                for k in range(N - 2, -1, -1):
                    xs[k] = xf[k] + C[k] @ (xs[k + 1] - xp[k + 1])
                out[d] = xs[:, 0]
            elif d == 0:
                out[d] = xf[:, 0]
            else:
                S = xf.copy()
                for j in range(1, d + 1):
                    ii = np.clip(np.arange(N) - j, 0, N - 1)
                    S_new = xf[ii] + np.einsum("nij,nj->ni", C[ii], S - xp[np.clip(ii + 1, 0, N - 1)])
                    S = np.where((np.arange(N) - j >= 0)[:, None], S_new, S)
                out[d] = S[:, 0]
    return out
