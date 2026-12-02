"""녹화 하나를 모든 필터에 흘려 보내기."""
import time

import numpy as np

from .filters import initial_state, make_bank

STILL_DPS = 5.0     # 시작 구간 각속도 크기 중앙값이 이보다 작으면 '가만히 있음'


def gyro_bias_from_still(gyr, n0):
    """시작 n0 표본이 정지면 평균 각속도 = 켜짐 편향 (rad/s). 정지가 아니면 None."""
    w = gyr[:n0]
    if np.degrees(np.median(np.linalg.norm(w, axis=1))) > STILL_DPS:
        return None
    return w.mean(0)


def run_trial(tr, names=None, params=None, init_s=1.0, bias_init=True):
    """반환: {필터이름: N x 4 쿼터니언}, {필터이름: 표본당 계산 시간 µs}, info

    bias_init: 시작 init_s 가 정지면 그 평균 각속도를 자이로 편향으로 보고 모든 필터 입력에서 똑같이 뺀다
               (보행 연구에서 흔한 전처리. 끄면 필터 고유의 편향 대응만 비교)."""
    n0 = max(1, int(round(init_s * tr.fs)))
    q0, m_ref = initial_state(tr.acc[:n0], None if tr.mag is None else tr.mag[:n0])
    gyr = tr.gyr
    bias = gyro_bias_from_still(gyr, n0) if bias_init else None
    if bias is not None:
        gyr = gyr - bias
    bank = make_bank(names, params)
    dt = np.diff(tr.t, prepend=tr.t[0] - 1.0 / tr.fs)
    dt = np.clip(dt, 1e-4, 0.1)
    acc = tr.acc.tolist()
    gyr = gyr.tolist()
    mag = tr.mag.tolist() if tr.mag is not None else [None] * len(tr)
    dtl = dt.tolist()
    out, cost = {}, {}
    for f in bank:
        if f.uses_mag and tr.mag is None:
            continue
        f.reset(q0, m_ref)
        Q = np.empty((len(tr), 4))
        upd = f.update
        t0 = time.perf_counter()
        for i in range(len(tr)):
            Q[i] = upd(dtl[i], acc[i], gyr[i], mag[i])
        cost[f.name] = 1e6 * (time.perf_counter() - t0) / len(tr)
        Q[Q[:, 0] < 0] *= -1
        out[f.name] = Q
    info = {"q0": q0, "gyro_bias_dps": None if bias is None else np.degrees(bias).round(3).tolist()}
    return out, cost, info
