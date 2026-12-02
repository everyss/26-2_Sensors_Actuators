"""Movella DOT CSV 읽기 (SDK 내보내기 · 앱 내보내기 · 이 프로그램의 실시간 기록 모두).

열: SampleTimeFine (µs, 32 bit 돌아감), Acc_X..Z (m/s², 중력 포함), Gyr_X..Z (deg/s), Mag_X..Z (a.u.),
    Quat_W..Z (센서 안 Xsens 필터 = 기준), Euler_X..Z, Status
"""
import glob
import os
import re

import numpy as np
import pandas as pd

ROLES = ["PELV", "R_THI", "L_THI", "R_SHK", "L_SHK", "R_FT", "L_FT", "BACK"]
# 관절 = (근위, 원위)
JOINTS = {"R_HIP": ("PELV", "R_THI"), "L_HIP": ("PELV", "L_THI"),
          "R_KNEE": ("R_THI", "R_SHK"), "L_KNEE": ("L_THI", "L_SHK"),
          "R_ANKLE": ("R_SHK", "R_FT"), "L_ANKLE": ("L_SHK", "L_FT")}


class Trial:
    """한 센서 한 녹화. t (s, 0 부터), acc, gyr (rad/s), mag (없으면 None), ref (Xsens 쿼터니언, 없으면 None)."""

    def __init__(self, t, acc, gyr, mag, ref, name="", role="", st=None):
        self.t, self.acc, self.gyr, self.mag, self.ref = t, acc, gyr, mag, ref
        self.name, self.role = name, role
        self.st = st            # SampleTimeFine 펼친 값 (µs), 센서 사이 맞추기용

    @property
    def fs(self):
        return 1.0 / np.median(np.diff(self.t))

    def __len__(self):
        return len(self.t)


def read_csv(path, gyro_units="deg"):
    hdr = 0
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for i, line in enumerate(f):
            if "SampleTimeFine" in line or line.startswith("PacketCounter"):
                hdr = i
                break
            if i > 40:
                break
    df = pd.read_csv(path, skiprows=hdr)
    df.columns = [c.strip() for c in df.columns]
    acc = df[["Acc_X", "Acc_Y", "Acc_Z"]].to_numpy(float)
    ok = np.linalg.norm(acc, axis=1) > 0.5           # 첫 줄이 0 인 경우 (센서가 아직 값 없음)
    df = df[ok].reset_index(drop=True)
    st = df["SampleTimeFine"].to_numpy(np.int64)
    d = np.diff(st)
    d[d < 0] += 2 ** 32
    st_u = st[0] + np.concatenate([[0], np.cumsum(d)])
    t = (st_u - st_u[0]) / 1e6
    acc = df[["Acc_X", "Acc_Y", "Acc_Z"]].to_numpy(float)
    gyr = df[["Gyr_X", "Gyr_Y", "Gyr_Z"]].to_numpy(float)
    if gyro_units == "deg":
        gyr = np.radians(gyr)
    mag = df[["Mag_X", "Mag_Y", "Mag_Z"]].to_numpy(float) if "Mag_X" in df else None
    ref = df[["Quat_W", "Quat_X", "Quat_Y", "Quat_Z"]].to_numpy(float) if "Quat_W" in df else None
    if ref is not None:
        ref = ref / np.linalg.norm(ref, axis=1, keepdims=True)
    return Trial(t, acc, gyr, mag, ref, name=os.path.splitext(os.path.basename(path))[0], st=st_u)


def role_from_name(name):
    for r in sorted(ROLES, key=len, reverse=True):
        if name.upper().endswith("_" + r) or name.upper() == r:
            return r
    return None


def find_trials(folder):
    """폴더 안 CSV 를 녹화 조건별로 묶음: {조건이름: {자리: 경로}}.
    파일 이름 규칙 (dot_session.py): <MMDD>_<피험자>_<조건>_<자리>.csv"""
    out = {}
    for p in sorted(glob.glob(os.path.join(folder, "**", "*.csv"), recursive=True)):
        name = os.path.splitext(os.path.basename(p))[0]
        role = role_from_name(name)
        if role is None:
            continue
        trial = re.sub(r"_" + role + r"$", "", name, flags=re.I)
        out.setdefault(trial, {})[role] = p
    return out


def align_common(trials, tol_us=20000):
    """동기화된 녹화: SampleTimeFine 이 같은 시계. 겹치는 구간만 자르고 길이를 맞춘다.
    첫 시각 차이가 tol 보다 크면 (동기화 안 된 녹화) 자르지 않고 앞에서부터 길이만 맞춘다."""
    st0 = [tr.st[0] for tr in trials.values()]
    synced = max(st0) - min(st0) < 60_000_000   # 시작 명령이 센서마다 ~0.5 s 씩 늦게 닿아 8 개면 4 s 넘게 벌어짐
    if synced:
        t_lo = max(st0)
        for tr in trials.values():
            i0 = int(np.searchsorted(tr.st, t_lo - tol_us // 2))
            _crop(tr, i0, len(tr))
    n = min(len(tr) for tr in trials.values())
    for tr in trials.values():
        _crop(tr, 0, n)
    return synced


def _crop(tr, i0, i1):
    for k in ("t", "acc", "gyr", "mag", "ref", "st"):
        v = getattr(tr, k)
        if v is not None:
            setattr(tr, k, v[i0:i1])
    tr.t = tr.t - tr.t[0]
