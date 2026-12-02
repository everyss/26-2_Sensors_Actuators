"""지연–정확도 평가 (중간발표 11 번 슬라이드).

  D            상호상관으로 구한 실효 지연 (ms). 출력 y (실시간 순서) 가 참값보다 얼마나 늦나.
  RMSE_aligned D 만큼 당겨 맞춘 뒤 파형 RMSE (deg/s) → 지연과 분리한 파형 정확도
  RMSE_own     자기 계열 사후 출력과의 차이 (y[n] vs 사후[n-d]) → '사후 수준 도달' 판정용
  이벤트       HS · TO · MSw 시점 오차: 평균 (보정 가능한 bias) · SD (보정 불가 jitter) ·
               검출 지연 (실시간으로 이벤트를 확정한 시각 − 참값)
  d*           RMSE_aligned 가 같은 계열 사후 값의 (1 + tol) 안에 드는 최소 허용 지연
"""
import numpy as np
from scipy import signal


# ---------------------------------------------------------------- 신호 · 이벤트
def sagittal(gyr, fs):
    """정강이 자이로 (N x 3, rad/s 또는 deg/s) → 주축 성분 deg/s, 유각기 중간 봉우리가 + 가 되게."""
    g = np.asarray(gyr, float)
    if np.nanmax(np.abs(g)) < 50:          # rad/s 로 보임
        g = np.degrees(g)
    gc = g - g.mean(0)
    w, v = np.linalg.eigh(np.cov(gc.T))
    s = g @ v[:, -1]
    if np.percentile(s, 99.5) < -np.percentile(s, 0.5):
        s = -s
    return s


def detect_events(y, fs, thr=None, win_s=0.4):
    """MSw = 큰 양의 봉우리, HS = 그 뒤 win_s 안 최솟값, TO = 그 앞 win_s 안 최솟값. 표본 위치 (포물선 보간, float)."""
    if thr is None:
        thr = 0.5 * np.percentile(y, 99)
    pk, _ = signal.find_peaks(y, height=thr, distance=int(0.6 * fs))
    w = int(win_s * fs)
    ev = {"MSW": [], "HS": [], "TO": []}
    for p in pk:
        ev["MSW"].append(_refine(y, p))
        i = _first_trough(y, p, min(len(y), p + w), forward=True)
        if i is not None:
            ev["HS"].append(_refine(y, i))
        i = _first_trough(y, max(0, p - w), p, forward=False)
        if i is not None:
            ev["TO"].append(_refine(y, i))
    return {k: np.array(v) for k, v in ev.items()}


def _first_trough(y, a, b, forward=True):
    """[a, b) 안 극소 중 깊은 것 (창 최솟값 + 25 % 폭 안) 가운데 MSw 에 가장 가까운 것 (Aminian 2002)."""
    seg = y[a:b]
    if len(seg) < 3:
        return None
    mins = np.where((seg[1:-1] <= seg[:-2]) & (seg[1:-1] < seg[2:]))[0] + 1
    if len(mins) == 0:
        return a + int(np.argmin(seg))
    lo, hi = seg.min(), seg.max()
    deep = mins[seg[mins] <= lo + 0.25 * (hi - lo)]
    if len(deep) == 0:
        return a + int(np.argmin(seg))
    return a + int(deep[0] if forward else deep[-1])


def _refine(y, i):
    if 0 < i < len(y) - 1:
        a, b, c = y[i - 1], y[i], y[i + 1]
        den = a - 2 * b + c
        if den != 0:
            return i + 0.5 * (a - c) / den
    return float(i)


def xcorr_delay(y, ref, fs, max_ms=400):
    """y 가 ref 보다 늦은 정도 (표본, 소수). 끝 2 s 는 뺀다."""
    m = int(2 * fs)
    a, b = y[m:-m] - y[m:-m].mean(), ref[m:-m] - ref[m:-m].mean()
    L = int(max_ms / 1000 * fs)
    best, bl = -np.inf, 0
    cs = []
    for lag in range(0, L + 1):
        c = np.dot(a[lag:], b[:len(b) - lag]) / (len(b) - lag)
        cs.append(c)
        if c > best:
            best, bl = c, lag
    if 0 < bl < L:
        c0, c1, c2 = cs[bl - 1], cs[bl], cs[bl + 1]
        den = c0 - 2 * c1 + c2
        return bl + (0.5 * (c0 - c2) / den if den != 0 else 0.0)
    return float(bl)


def shift(y, lag):
    """y[n + lag] (소수 지연 보간)."""
    n = np.arange(len(y))
    return np.interp(n + lag, n, y, left=np.nan, right=np.nan)


def _rms(e):
    e = e[np.isfinite(e)]
    return float(np.sqrt(np.mean(e ** 2))) if len(e) else np.nan


def match(est, truth, fs, tol_s=0.2):
    """est 각각을 가장 가까운 참값과 짝 (±tol). 반환 (est, truth) 배열."""
    if len(est) == 0 or len(truth) == 0:
        return np.array([]), np.array([])
    i = np.clip(np.searchsorted(truth, est), 1, len(truth) - 1)
    j = np.where(np.abs(truth[i - 1] - est) < np.abs(truth[i] - est), i - 1, i)
    ok = np.abs(truth[j] - est) < tol_s * fs
    return est[ok], truth[j][ok]


# ---------------------------------------------------------------- 평가
def evaluate(y, d, ref, fs, ev_truth=None, own_off=None, thr=None, trim_s=2.0):
    """y: 실시간 순서 출력, d: 허용 지연 (표본, None = 사후), ref: 참값 (또는 기준) 파형."""
    m = int(trim_s * fs)
    D = xcorr_delay(y, ref, fs)
    al = shift(y, D)
    r = {"D_ms": 1000 * D / fs, "rmse_aligned": _rms((al - ref)[m:-m])}
    dd = 0 if d is None else d
    est = shift(y, dd)                                   # 표시된 시각으로 되돌린 추정 x̂[n]
    r["rmse_nominal"] = _rms((est - ref)[m:-m])
    if own_off is not None:
        r["rmse_own_offline"] = _rms((est - own_off)[m:-m])
    if ev_truth is not None:
        ev = detect_events(y, fs, thr)
        for k in ("HS", "TO", "MSW"):
            e, t = match(ev[k] - dd, ev_truth[k], fs)       # 추정 시각 = 출력 위치 − d
            if len(e) == 0:
                continue
            err = 1000 * (e - t) / fs
            # 실시간 확정 시각: 극값은 다음 표본에서 확정 (+1), 고정지연 출력은 그 위치가 곧 실시간 시각
            det = 1000 * ((e + dd + 1) - t) / fs if d is not None else np.full(len(e), np.nan)
            r[f"{k}_bias_ms"] = float(np.mean(err))
            r[f"{k}_jitter_ms"] = float(np.std(err))
            r[f"{k}_det_ms"] = float(np.nanmean(det)) if d is not None else np.nan
            r[f"{k}_n"] = int(len(e))
    return r


# ---------------------------------------------------------------- 합성 정강이 자이로 (참값 있음)
def make_template(sig, fs, n_harm=12):
    """실제 정강이 자이로 → HS 기준 보행 주기 평균 → 푸리에 계수. 실제 자료가 없으면 기본 모양."""
    ev = detect_events(sig, fs)
    hs = ev["HS"].astype(int)
    cyc = []
    for a, b in zip(hs[:-1], hs[1:]):
        if 0.6 * fs < b - a < 2.0 * fs:
            seg = sig[a:b]
            cyc.append(np.interp(np.linspace(0, len(seg), 200, endpoint=False), np.arange(len(seg)), seg))
    T = np.mean(cyc, 0)
    F = np.fft.rfft(T) / len(T)
    return F[:n_harm + 1]


def _eval_template(F, ph):
    ph = np.asarray(ph)
    out = np.real(F[0]) * np.ones_like(ph)
    for k in range(1, len(F)):
        out += 2 * np.real(F[k] * np.exp(2j * np.pi * k * ph))
    return out


def synth_gyro(F, duration=120.0, fs_out=120.0, fs_hi=1200.0, stride_s=1.1, cv=0.03, noise=3.0,
               impact=80.0, impact_hz=30.0, vib_amp=20.0, vib_hz=None, aaf=True, seed=0):
    """참값 · 측정 신호 · 참값 이벤트 (출력 표본 위치). 고속 (fs_hi) 으로 만든 뒤 fs_out 으로 표본화.
    aaf=True 면 표본화 전에 저역통과 (센서 안 AAF 흉내), False 면 그냥 솎아냄 → 진동 vib_hz 가 접혀 들어옴."""
    rng = np.random.default_rng(seed)
    if vib_hz is None:        # 표본화 후 4 Hz 로 접히는 진동 (발표 6 번: 100 Hz 에서 104 Hz)
        vib_hz = fs_out + 4.0
    n = int(duration * fs_hi)
    t = np.arange(n) / fs_hi
    # 보폭마다 주기가 조금씩 다름 → 위상 φ(t)
    T = []
    tt = 0.0
    while tt < duration + 3:
        T.append(stride_s * (1 + cv * rng.standard_normal()))
        tt += T[-1]
    starts = np.concatenate([[0], np.cumsum(T)])
    k = np.searchsorted(starts, t, side="right") - 1
    ph = (t - starts[k]) / np.array(T)[k]
    clean = _eval_template(F, ph)
    # 착지 충격 (HS 직후 감쇠 진동) + 백색 잡음 + 외부 진동
    meas = clean.copy()
    for s in starts:
        m = (t >= s) & (t < s + 0.15)
        tau = t[m] - s
        meas[m] += impact * np.exp(-tau / 0.03) * np.sin(2 * np.pi * impact_hz * tau)
    meas += noise * rng.standard_normal(n) + vib_amp * np.sin(2 * np.pi * vib_hz * t + 0.3)
    q = int(round(fs_hi / fs_out))
    if aaf:   # 인과 4 차 버터워스, 차단 = 나이퀴스트의 80 % (센서 안 AAF 처럼 수 ms 지연)
        sos = signal.butter(4, 0.8 * fs_out / 2, fs=fs_hi, output="sos")
        meas = signal.sosfilt(sos, meas)
    y = meas[::q]
    ref = clean[::q]
    ev = detect_events(ref, fs_out)
    return ref, y, ev


def foot_events(foot_gyr, fs, shank_sig):
    """발 센서로 HS · TO (정강이와 다른 센서라 독립 기준; 같은 시계).
    발 주축 각속도의 부호를 정강이에 맞춘 뒤 (유각기에 둘 다 + 로 앞으로 흔듦):
      TO = 유각기 봉우리 앞 0.4 s 안의 가장 깊은 음의 봉우리 (밀기 = 발바닥 굽힘 최대, 발가락 떼기 순간)
      HS = 유각기 봉우리 뒤 + → − 로 0 을 지나는 순간 (발뒤꿈치가 닿으며 발이 바닥 쪽으로 돌기 시작)
    (Sabatini 2005, Mariani 2013 의 발 IMU 이벤트 정의와 같은 꼴). 표본 위치 (float)."""
    from .sig1d import butter_zero_phase
    f = butter_zero_phase(sagittal(foot_gyr, fs), fs, 15.0)
    pk_s, _ = signal.find_peaks(shank_sig, height=0.5 * np.percentile(shank_sig, 99), distance=int(0.6 * fs))
    if len(pk_s) and np.mean(f[pk_s]) < 0:
        f = -f
    pk, _ = signal.find_peaks(f, height=0.5 * np.percentile(f, 99), distance=int(0.6 * fs))
    w = int(0.4 * fs)
    hs, to = [], []
    for p in pk:
        seg = f[p:min(len(f), p + w)]
        z = np.where((seg[:-1] > 0) & (seg[1:] <= 0))[0]
        if len(z):
            i = p + z[0]
            hs.append(i + f[i] / (f[i] - f[i + 1]))
        lo = max(0, p - w)
        if p - lo > 2:
            to.append(_refine(f, lo + int(np.argmin(f[lo:p]))))
    return {"HS": np.array(hs), "TO": np.array(to)}


def inject_noise(truth, fs, hs, sd, impact, impact_hz=30.0, tau=0.03, seed=0):
    """반합성 측정 신호: 실제 보행 파형 (참값) + 백색 잡음 sd + 착지 순간마다 감쇠 진동 (연부조직 흔들림 ·
    충격). hs = 착지 시점 (표본, float; 발 센서 HS 를 쓰면 정강이 파형과 독립). 충격 크기는 착지마다 ±30 %."""
    rng = np.random.default_rng(seed)
    n = len(truth)
    t = np.arange(n) / fs
    y = np.asarray(truth, float) + sd * rng.standard_normal(n)
    for h in hs:
        t0 = h / fs
        m = (t >= t0) & (t < t0 + 5 * tau)
        u = t[m] - t0
        y[m] += impact * (1 + 0.3 * rng.standard_normal()) * np.exp(-u / tau) * np.sin(2 * np.pi * impact_hz * u)
    return y
