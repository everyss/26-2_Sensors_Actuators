"""참값을 아는 합성 보행 IMU 자료 (필터 구현 검증 · 파라미터 감각용).

다리 두 마디 (허벅지 · 정강이) 가 시상면에서 흔들리며 걷고, 가끔 제자리에서 방향을 튼다.
가속도 = Rᵀ(선가속도 + g), 자이로 = 몸 좌표 각속도 + 편향 + 잡음, 자기장 = Rᵀ m_e (+ 선택: 자기 왜곡 구간).
"""
import math

import numpy as np

from .io_dot import Trial
from .quat import a_conj, a_mul, a_normalize

INCL = math.radians(53.0)       # 서울 자기 복각 약 53°
M_E = np.array([0.0, math.cos(INCL), -math.sin(INCL)])


def _qaxis(axis, ang):
    ang = np.asarray(ang, float)
    a = np.asarray(axis, float) / np.linalg.norm(axis)
    return np.stack([np.cos(ang / 2), *(a[i] * np.sin(ang / 2) for i in range(3))], axis=-1)


def _orient(t, seg, mount, f_gait, turn_every):
    w = 2 * np.pi * f_gait * t
    if seg == "THI":
        pitch = np.radians(20 * np.sin(w) + 5)
        roll = np.radians(3 * np.sin(w + 0.5))
    else:   # SHK: 무릎이 굽혀지며 더 크게
        pitch = np.radians(20 * np.sin(w) + 5 - (30 + 30 * np.sin(w - 1.2)) * 0.9)
        roll = np.radians(4 * np.sin(w + 1.0))
    # 방향 틀기: turn_every 초마다 2 s 동안 90°
    ph = np.mod(t, turn_every)
    k = np.floor(t / turn_every)
    s = np.clip((ph - (turn_every - 2.0)) / 2.0, 0, 1)
    yaw = np.radians(90 * (k + 0.5 - 0.5 * np.cos(np.pi * s)))
    yaw = yaw + np.radians(30)
    q = a_mul(a_mul(_qaxis([0, 0, 1], yaw), _qaxis([1, 0, 0], pitch)), _qaxis([0, 1, 0], roll))
    return a_mul(q, np.broadcast_to(mount, q.shape))


def make(duration=120.0, fs=120.0, f_gait=0.9, turn_every=30.0, seed=0, gyro_bias_dps=(0.5, -0.3, 0.4),
         gyro_noise_dps=0.3, acc_noise=0.05, mag_noise=0.01, mag_disturb=None, still_s=3.0):
    """반환 {자리: Trial}. Trial.ref = 참값. mag_disturb = (시작 s, 끝 s, 세기) 이면 그 구간에 자기 왜곡."""
    rng = np.random.default_rng(seed)
    n = int(duration * fs)
    t = np.arange(n) / fs
    # 처음 still_s 동안은 서 있기 (초기화용)
    tm = np.where(t < still_s, 0.0, t - still_s)
    move = (t >= still_s).astype(float)
    out = {}
    mounts = {"R_THI": _qaxis([0.3, 1, 0.2], 1.2), "R_SHK": _qaxis([1, -0.4, 0.5], 2.0)}
    h = 1e-3
    for role, mount in mounts.items():
        seg = role.split("_")[1]

        def Q(tt):
            return _orient(np.maximum(np.asarray(tt, float), 0.0), seg, mount, f_gait, turn_every)

        q = Q(tm)
        qp, qm = Q(tm + h), Q(tm - h)
        # 몸 좌표 각속도 ω = 2 vec(q* ⊗ q̇)
        qd = (qp - qm) / (2 * h)
        om = 2 * a_mul(a_conj(q), qd)[:, 1:] * move[:, None]
        q = a_normalize(q)
        # 선가속도: 마디 끝 (무릎 · 발목) 대신 센서 위치를 엉덩이 아래 0.25 m 로, 앞으로 걷는 1.2 m/s 는 등속이라 0
        L = 0.25 if seg == "THI" else 0.6

        def pos(tt):
            qq = Q(tt)
            return -L * np.stack([2 * (qq[:, 1] * qq[:, 3] + qq[:, 0] * qq[:, 2]),
                                  2 * (qq[:, 2] * qq[:, 3] - qq[:, 0] * qq[:, 1]),
                                  1 - 2 * (qq[:, 1] ** 2 + qq[:, 2] ** 2)], axis=1)

        hh = 5e-3
        a_lin = (pos(tm + hh) - 2 * pos(tm) + pos(tm - hh)) / hh ** 2 * move[:, None]
        # 발 디딤 충격 (걸음마다 짧은 위쪽 가속)
        imp = np.exp(-((np.mod(tm * f_gait, 1.0) - 0.05) / 0.01) ** 2) * 15.0 * move
        a_lin[:, 2] += imp
        acc = _rot_t_rows(q, a_lin + np.array([0, 0, 9.81]))
        mag_e = np.broadcast_to(M_E, (n, 3)).copy()
        if mag_disturb:
            t0, t1, s = mag_disturb
            bump = np.clip(np.minimum(t - t0, t1 - t) / 1.0, 0, 1)[:, None]
            mag_e = mag_e + s * bump * np.array([0.6, -0.3, 0.2])
        mag = _rot_t_rows(q, mag_e)
        gyr = om + np.radians(np.array(gyro_bias_dps)) + rng.normal(0, np.radians(gyro_noise_dps), (n, 3))
        acc = acc + rng.normal(0, acc_noise, (n, 3))
        mag = mag + rng.normal(0, mag_noise, (n, 3))
        st = (t * 1e6).astype(np.int64)
        out[role] = Trial(t, acc, gyr, mag, q, name=f"SYNTH_{role}", role=role, st=st)
    return out


def _rot_t_rows(q, v):
    w, x, y, z = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    dx, dy, dz = v[:, 0], v[:, 1], v[:, 2]
    return np.stack([(1 - 2 * (y * y + z * z)) * dx + 2 * (x * y + w * z) * dy + 2 * (x * z - w * y) * dz,
                     2 * (x * y - w * z) * dx + (1 - 2 * (x * x + z * z)) * dy + 2 * (y * z + w * x) * dz,
                     2 * (x * z + w * y) * dx + 2 * (y * z - w * x) * dy + (1 - 2 * (x * x + y * y)) * dz], axis=1)
