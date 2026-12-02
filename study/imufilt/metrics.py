"""비교 지표.

기준 (REF) = 센서 안 Xsens 필터 쿼터니언 (또는 합성 자료의 참값).
  ※ REF 는 참값이 아니다. 광학 모션캡처 · 각도 지그 같은 참값이 없으면 "Xsens 와의 차이" 로 보고한다.

1. 기울기 오차 (tilt): 센서 좌표에서 본 '위' 방향 사이 각. 지구 좌표의 방위 약속과 무관 → 가장 공정한 지표.
2. 방위 오차 (heading): 지구 z 축에 대한 차이 회전 각. 시작 1 s 의 고정 차이 (초기 방위 약속 차이) 를 뺀 값.
3. 자세 오차 (attitude): 시작 방위 차이만 맞춘 뒤 전체 회전 각.
4. 관절각: 이웃 두 센서의 상대 회전 → 시작 자세 (선 자세) 기준 → 주된 회전 축 (기준에서 PCA) 위 성분.
5. 정지 표류: 움직이지 않은 녹화에서 시작 대비 기울기 · 방위 변화 (기준 불필요).
"""
import numpy as np

from .quat import a_conj, a_mean, a_mul, a_rot_t, a_rotvec, a_yaw_about_z, a_angle, wrap180

Z = np.array([0.0, 0.0, 1.0])


def _angle_between(u, v):
    c = np.clip(np.sum(u * v, axis=1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1)), -1, 1)
    return np.degrees(np.arccos(c))


def orientation_errors(Q, R, fs, init_s=1.0):
    n0 = max(1, int(init_s * fs))
    tilt = _angle_between(a_rot_t(Q, Z), a_rot_t(R, Z))
    D = a_mul(R, a_conj(Q))                       # 추정 지구 → 기준 지구
    yaw = np.unwrap(np.radians(a_yaw_about_z(D)))
    yaw0 = np.median(yaw[:n0])
    head = wrap180(np.degrees(yaw - yaw0))
    q0 = np.array([np.cos(yaw0 / 2), 0, 0, np.sin(yaw0 / 2)])
    att = a_angle(a_mul(np.broadcast_to(a_conj(q0[None]), D.shape), D))
    t = np.arange(len(Q)) / fs
    slope = np.polyfit(t, head, 1)[0] * 60 if len(t) > 2 else np.nan
    return {"tilt": tilt, "heading": head, "attitude": att}, {
        "tilt_rmse": _rms(tilt), "tilt_p95": float(np.percentile(tilt, 95)), "tilt_max": float(tilt.max()),
        "heading_rmse": _rms(head), "heading_end": float(np.mean(head[-n0:])),
        "heading_drift_deg_min": float(slope),
        "att_rmse": _rms(att)}


def _rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def joint_angle(Qp, Qd, fs, init_s=1.0, axis=None):
    """근위 Qp · 원위 Qd → (축 성분 각 deg, 축). 시작 init_s 동안 선 자세라고 가정 (그때 0°)."""
    n0 = max(1, int(init_s * fs))
    rel = a_mul(a_conj(Qp), Qd)
    rel0 = a_mean(rel[:n0])
    relc = a_mul(np.broadcast_to(a_conj(rel0[None]), rel.shape), rel)
    rv = np.degrees(a_rotvec(relc))
    if axis is None:
        C = np.cov(rv.T)
        w, v = np.linalg.eigh(C)
        axis = v[:, -1]
        proj = rv @ axis
        if np.percentile(proj, 99) < -np.percentile(proj, 1):
            axis = -axis
    return rv @ axis, axis


def joint_compare(est, ref):
    e = est - ref
    rom = lambda x: float(np.percentile(x, 99) - np.percentile(x, 1))
    r = float(np.corrcoef(est, ref)[0, 1]) if np.std(est) > 0 and np.std(ref) > 0 else np.nan
    return {"rmse": _rms(e), "bias": float(np.mean(e)), "max_abs": float(np.max(np.abs(e))),
            "rom": rom(est), "rom_ref": rom(ref), "rom_err": rom(est) - rom(ref), "r": r}


def static_drift(Q, fs, init_s=1.0):
    n0 = max(1, int(init_s * fs))
    q0 = a_mean(Q[:n0])
    tilt = _angle_between(a_rot_t(Q, Z), np.broadcast_to(a_rot_t(q0[None], Z), (len(Q), 3)))
    D = a_mul(Q, np.broadcast_to(a_conj(q0[None]), Q.shape))
    head = wrap180(np.degrees(np.unwrap(np.radians(a_yaw_about_z(D)))))
    dur_min = len(Q) / fs / 60
    return {"tilt": tilt, "heading": head}, {
        "tilt_end": float(np.mean(tilt[-n0:])), "heading_end": float(np.mean(head[-n0:])),
        "heading_drift_deg_min": float(np.mean(head[-n0:]) / dur_min) if dur_min > 0 else np.nan}


def motion_level(gyr, fs, win_s=1.0):
    """창마다 각속도 크기 중앙값 (deg/s). 정지 구간 · 걷기 구간 나누는 데 씀."""
    w = max(1, int(win_s * fs))
    g = np.degrees(np.linalg.norm(gyr, axis=1))
    n = len(g) // w
    return np.array([np.median(g[i * w:(i + 1) * w]) for i in range(n)])


def gait_cycles(gyr_shank, fs, min_period_s=0.6):
    """정강이 각속도 주축 → 발뒤꿈치 닿기 (HS) → 주기 [HS_i, HS_i+1) 목록.
    HS = 유각기 중간 최대 각속도 봉우리 직후 0.4 s 안의 최솟값 (Aminian et al. 2002 방식)."""
    from scipy.signal import find_peaks
    g = gyr_shank - gyr_shank.mean(0)
    w, v = np.linalg.eigh(np.cov(g.T))
    s = g @ v[:, -1]
    if np.percentile(s, 99.5) < -np.percentile(s, 0.5):
        s = -s
    s = np.degrees(s)
    h = max(100.0, 0.5 * np.percentile(s, 99))
    pk, _ = find_peaks(s, height=h, distance=int(min_period_s * fs))
    hs = []
    for p in pk:
        seg = s[p:p + int(0.4 * fs)]
        if len(seg) > 2:
            hs.append(int(p + np.argmin(seg)))
    cyc = []
    for a, b in zip(hs[:-1], hs[1:]):
        if 0.6 * fs <= b - a <= 2.5 * fs:
            cyc.append((a, b))
    return cyc


def normalize_cycles(x, cycles, n=101):
    out = []
    for a, b in cycles:
        seg = x[a:b + 1]
        out.append(np.interp(np.linspace(0, len(seg) - 1, n), np.arange(len(seg)), seg))
    return np.array(out)
