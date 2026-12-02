"""필터 구현 검증 (참값 있는 합성 자료). 실행: python tests/test_filters.py   (pytest 로도 됨)"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from imufilt import synth  # noqa: E402
from imufilt.engine import run_trial  # noqa: E402
from imufilt.metrics import joint_angle, joint_compare, orientation_errors  # noqa: E402
from imufilt.quat import jac_rot_t, mat_to_q, qnorm, rot, rot_t, triad_enu  # noqa: E402


def test_jacobian_numeric():
    rng = np.random.default_rng(1)
    for _ in range(20):
        q = qnorm(tuple(rng.normal(size=4)))
        d = tuple(rng.normal(size=3))
        J = np.array(jac_rot_t(q, d))
        Jn = np.zeros((3, 4))
        for j in range(4):
            e = np.zeros(4)
            e[j] = 1e-6
            Jn[:, j] = (np.array(rot_t(tuple(np.add(q, e)), d)) - np.array(rot_t(tuple(np.subtract(q, e)), d))) / 2e-6
        assert np.allclose(J, Jn, atol=1e-5)


def test_rot_roundtrip_and_triad():
    q = qnorm((0.3, -0.2, 0.8, 0.4))
    v = (0.1, 0.5, -0.7)
    assert np.allclose(rot_t(q, rot(q, v)), v)
    # TRIAD: 센서에서 본 중력 · 자기장 → 그 자세를 되찾는가
    up = rot_t(q, (0, 0, 1))
    mag = rot_t(q, (0, math.cos(1.0), -math.sin(1.0)))
    q2 = triad_enu(up, mag)
    assert min(np.abs(np.dot(q, q2)), 1) > 0.9999


def _run(mag_disturb=None):
    S = synth.make(duration=90, mag_disturb=mag_disturb)
    res = {}
    Q = {}
    for role, tr in S.items():
        out, cost, _ = run_trial(tr, bias_init=False)   # 합성은 첫 3 s 정지 → 편향 빼면 너무 쉬움
        Q[role] = out
        for name, q in out.items():
            _, m = orientation_errors(q, tr.ref, tr.fs)
            res.setdefault(name, {})[role] = m
    th, sh = S["R_THI"], S["R_SHK"]
    ref_knee, ax = joint_angle(th.ref, sh.ref, th.fs)
    for name in Q["R_THI"]:
        k, _ = joint_angle(Q["R_THI"][name], Q["R_SHK"][name], th.fs, axis=ax)
        res[name]["KNEE"] = joint_compare(k, ref_knee)
    return res


def _table(res, title):
    print(f"\n== {title}")
    print(f"{'필터':10} {'기울기 RMSE°':>12} {'방위 RMSE°':>10} {'방위 끝°':>9} {'무릎 RMSE°':>10} {'무릎 r':>7}")
    for name, r in res.items():
        tilt = np.mean([r[k]["tilt_rmse"] for k in ("R_THI", "R_SHK")])
        head = np.mean([r[k]["heading_rmse"] for k in ("R_THI", "R_SHK")])
        end = np.mean([abs(r[k]["heading_end"]) for k in ("R_THI", "R_SHK")])
        print(f"{name:10} {tilt:12.2f} {head:10.2f} {end:9.2f} {r['KNEE']['rmse']:10.2f} {r['KNEE']['r']:7.3f}")


def test_filters_synthetic():
    res = _run()
    _table(res, "합성 보행 90 s (자이로 편향 0.3~0.5 °/s, 90° 회전 여러 번)")
    gyro_tilt = max(res["GYRO"][k]["tilt_rmse"] for k in ("R_THI", "R_SHK"))
    assert gyro_tilt > 10.0                                   # 적분만 하면 흐름 (편향 0.5 °/s)
    for name, r in res.items():
        tilt = max(r[k]["tilt_rmse"] for k in ("R_THI", "R_SHK"))
        if name != "GYRO":
            # 보정 필터는 기울기가 수렴. Madgwick6 은 편향 보상이 없어 오차 ≈ 편향/beta (약 5°) 가 남는 게 정상
            assert tilt < 0.5 * gyro_tilt and tilt < 8.0, (name, tilt)
        if name.endswith("9"):
            for k in ("R_THI", "R_SHK"):                      # 자기 쓰는 필터는 방위 안 흐름
                assert abs(r[k]["heading_end"]) < 8.0, (name, k, r[k]["heading_end"])


if __name__ == "__main__":
    test_jacobian_numeric()
    test_rot_roundtrip_and_triad()
    test_filters_synthetic()
    _table(_run(mag_disturb=(40, 60, 0.8)), "같은 자료 + 40~60 s 자기 왜곡")
    print("\n모든 검사 통과")
