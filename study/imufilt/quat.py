"""쿼터니언 도구.

약속 (모든 필터 · 기준 동일):
  q = [w, x, y, z], 센서 좌표 → 지구 좌표 회전.  v_earth = q ⊗ v_sensor ⊗ q*
  지구 좌표 = ENU (x 동, y 북, z 위). Movella DOT 출력 (Quat_W..Z) 과 같은 약속.

필터 안 (한 표본씩) 은 파이썬 float 로 계산 (작은 numpy 배열보다 몇 배 빠름).
분석 (배열 전체) 은 아래쪽 numpy 함수 (N x 4) 를 쓴다.
"""
import math

import numpy as np


# ---------------------------------------------------------------- 한 표본 (float)
def qmul(a, b):
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (aw * bw - ax * bx - ay * by - az * bz,
            aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw)


def qconj(q):
    return (q[0], -q[1], -q[2], -q[3])


def qnorm(q):
    n = math.sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2] + q[3] * q[3])
    if n == 0.0:
        return (1.0, 0.0, 0.0, 0.0)
    return (q[0] / n, q[1] / n, q[2] / n, q[3] / n)


def vnorm(v):
    n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if n == 0.0:
        return None
    return (v[0] / n, v[1] / n, v[2] / n)


def rot(q, v):
    """센서 → 지구: R(q) v"""
    w, x, y, z = q
    vx, vy, vz = v
    return ((1 - 2 * (y * y + z * z)) * vx + 2 * (x * y - w * z) * vy + 2 * (x * z + w * y) * vz,
            2 * (x * y + w * z) * vx + (1 - 2 * (x * x + z * z)) * vy + 2 * (y * z - w * x) * vz,
            2 * (x * z - w * y) * vx + 2 * (y * z + w * x) * vy + (1 - 2 * (x * x + y * y)) * vz)


def rot_t(q, d):
    """지구 → 센서: R(q)^T d"""
    w, x, y, z = q
    dx, dy, dz = d
    return ((1 - 2 * (y * y + z * z)) * dx + 2 * (x * y + w * z) * dy + 2 * (x * z - w * y) * dz,
            2 * (x * y - w * z) * dx + (1 - 2 * (x * x + z * z)) * dy + 2 * (y * z + w * x) * dz,
            2 * (x * z + w * y) * dx + 2 * (y * z - w * x) * dy + (1 - 2 * (x * x + y * y)) * dz)


def jac_rot_t(q, d):
    """d R(q)^T d / dq  (3 x 4, 열 순서 w x y z). Madgwick 경사 · EKF 측정 자코비안에 같이 씀."""
    w, x, y, z = q
    dx, dy, dz = d
    return ((2 * z * dy - 2 * y * dz, 2 * y * dy + 2 * z * dz, -4 * y * dx + 2 * x * dy - 2 * w * dz,
             -4 * z * dx + 2 * w * dy + 2 * x * dz),
            (-2 * z * dx + 2 * x * dz, 2 * y * dx - 4 * x * dy + 2 * w * dz, 2 * x * dx + 2 * z * dz,
             -2 * w * dx - 4 * z * dy + 2 * y * dz),
            (2 * y * dx - 2 * x * dy, 2 * z * dx - 2 * w * dy - 4 * x * dz, 2 * w * dx + 2 * z * dy - 4 * y * dz,
             2 * x * dx + 2 * y * dy))


def qexp_gyro(q, gx, gy, gz, dt):
    """자이로 적분 한 걸음 (정확한 지수 사상, 센서 좌표 각속도 rad/s)."""
    th = math.sqrt(gx * gx + gy * gy + gz * gz) * dt
    if th < 1e-12:
        return q
    s = math.sin(th / 2) / (th / dt)
    return qnorm(qmul(q, (math.cos(th / 2), gx * s, gy * s, gz * s)))


def q_from_two_vectors_z(gx, gy, gz):
    """지구 좌표에서 측정한 '위' 방향 (gx,gy,gz) 를 (0,0,1) 로 돌리는 최소 회전 (Valenti 2015 식 25 와 같은 꼴,
    여기서는 센서→지구 약속이라 부호가 반대)."""
    if gz >= -0.999999:
        s = math.sqrt(2 * (gz + 1))
        return (s / 2, gy / s, -gx / s, 0.0)
    return (0.0, 1.0, 0.0, 0.0)


def lerp_identity(dq, alpha):
    """단위 쿼터니언 dq 를 항등 쪽으로 alpha 만큼만 (LERP + 정규화, 작은 보정에서 SLERP 와 거의 같음)."""
    if dq[0] < 0:
        dq = (-dq[0], -dq[1], -dq[2], -dq[3])
    return qnorm(((1 - alpha) + alpha * dq[0], alpha * dq[1], alpha * dq[2], alpha * dq[3]))


def triad_enu(acc, mag):
    """가속도 (위 방향 비력) + 자기장 → 센서→ENU 쿼터니언. mag 없으면 방위 0 (x 축 동쪽 방향 유지)."""
    up = vnorm(acc)
    if up is None:
        return (1.0, 0.0, 0.0, 0.0)
    if mag is not None and vnorm(mag) is not None:
        m = vnorm(mag)
        east = vnorm(_cross(m, up))     # 북쪽 성분 × 위 = 동
        if east is None:
            east = _any_perp(up)
    else:
        east = _any_perp(up)
    north = _cross(up, east)
    # R 의 행 = 지구 축을 센서 좌표로 쓴 것 (east, north, up)
    R = (east, north, up)
    return mat_to_q(((R[0][0], R[0][1], R[0][2]), (R[1][0], R[1][1], R[1][2]), (R[2][0], R[2][1], R[2][2])))


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _any_perp(up):
    # 센서 x 축을 수평면에 투영한 방향을 '동' 으로 (방위 임의)
    x = (1.0, 0.0, 0.0) if abs(up[0]) < 0.9 else (0.0, 1.0, 0.0)
    d = x[0] * up[0] + x[1] * up[1] + x[2] * up[2]
    return vnorm((x[0] - d * up[0], x[1] - d * up[1], x[2] - d * up[2]))


def mat_to_q(R):
    """회전 행렬 (센서→지구, R[i][j]) → 쿼터니언."""
    tr = R[0][0] + R[1][1] + R[2][2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        q = (0.25 * s, (R[2][1] - R[1][2]) / s, (R[0][2] - R[2][0]) / s, (R[1][0] - R[0][1]) / s)
    elif R[0][0] > R[1][1] and R[0][0] > R[2][2]:
        s = math.sqrt(1.0 + R[0][0] - R[1][1] - R[2][2]) * 2
        q = ((R[2][1] - R[1][2]) / s, 0.25 * s, (R[0][1] + R[1][0]) / s, (R[0][2] + R[2][0]) / s)
    elif R[1][1] > R[2][2]:
        s = math.sqrt(1.0 + R[1][1] - R[0][0] - R[2][2]) * 2
        q = ((R[0][2] - R[2][0]) / s, (R[0][1] + R[1][0]) / s, 0.25 * s, (R[1][2] + R[2][1]) / s)
    else:
        s = math.sqrt(1.0 + R[2][2] - R[0][0] - R[1][1]) * 2
        q = ((R[1][0] - R[0][1]) / s, (R[0][2] + R[2][0]) / s, (R[1][2] + R[2][1]) / s, 0.25 * s)
    q = qnorm(q)
    return q if q[0] >= 0 else (-q[0], -q[1], -q[2], -q[3])


# ---------------------------------------------------------------- 배열 (N x 4)
def a_mul(a, b):
    aw, ax, ay, az = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    bw, bx, by, bz = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
    return np.stack([aw * bw - ax * bx - ay * by - az * bz,
                     aw * bx + ax * bw + ay * bz - az * by,
                     aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw], axis=-1)


def a_conj(q):
    return q * np.array([1.0, -1, -1, -1])


def a_normalize(q):
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def a_rot_t(q, d):
    """R(q)^T d, q: N x 4, d: (3,) → N x 3"""
    w, x, y, z = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    dx, dy, dz = d
    return np.stack([(1 - 2 * (y * y + z * z)) * dx + 2 * (x * y + w * z) * dy + 2 * (x * z - w * y) * dz,
                     2 * (x * y - w * z) * dx + (1 - 2 * (x * x + z * z)) * dy + 2 * (y * z + w * x) * dz,
                     2 * (x * z + w * y) * dx + 2 * (y * z - w * x) * dy + (1 - 2 * (x * x + y * y)) * dz], axis=1)


def a_angle(q):
    """회전 각 (deg), 부호 무관."""
    w = np.clip(np.abs(q[..., 0]), 0, 1)
    return np.degrees(2 * np.arccos(w))


def a_rotvec(q):
    """쿼터니언 → 회전 벡터 (rad), w ≥ 0 반구로."""
    q = np.where(q[..., :1] < 0, -q, q)
    v = q[..., 1:]
    s = np.linalg.norm(v, axis=-1)
    ang = 2 * np.arctan2(s, q[..., 0])
    k = np.where(s > 1e-12, ang / np.maximum(s, 1e-12), 2.0)
    return v * k[..., None]


def a_yaw_about_z(q):
    """지구 z 축에 대한 비틀림 각 (swing-twist), deg."""
    return np.degrees(2 * np.arctan2(q[..., 3], q[..., 0]))


def a_mean(q):
    """쿼터니언 평균 (Markley 고유벡터)."""
    q = np.asarray(q, float)
    M = q.T @ q
    w, v = np.linalg.eigh(M)
    m = v[:, -1]
    return m if m[0] >= 0 else -m


def wrap180(a):
    return (np.asarray(a) + 180.0) % 360.0 - 180.0
