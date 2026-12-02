"""비교할 자세 추정 필터 (모두 같은 약속: q 센서→ENU, 자이로 rad/s, 가속도 m/s², 자기장 임의 단위).

  GYRO        자이로 적분만 (보정 없음, 표류 기준선)
  CF6 / CF9   상보 필터 (쿼터니언형, Valenti et al. 2015 의 가속도 · 자기 보정 쿼터니언 + 고정 이득)
  MAHONY6/9   Mahony et al. 2008 (비선형 상보, PI 보정, 적분항 = 자이로 편향 추정)
  MADGWICK6/9 Madgwick et al. 2011 (경사 하강, beta)
  EKF6 / EKF9 쿼터니언 4 상태 확장 칼만 필터 (예측: 자이로, 측정: 중력 · 자기 방향)

6 = 가속도 + 자이로, 9 = + 자기장.  모든 필터는 같은 초기 자세 (첫 1 s 평균 가속도 · 자기장 TRIAD) 로 시작.

필터마다 update(dt, acc, gyr, mag) → q (튜플).  파라미터는 DEFAULTS 에 모아 두고 --params JSON 으로 덮어쓴다.
"""
import math

import numpy as np

from .quat import (jac_rot_t, lerp_identity, q_from_two_vectors_z, qconj, qexp_gyro, qmul, qnorm, rot, rot_t,
                   vnorm)

G = 9.81

DEFAULTS = {
    "GYRO": {},
    "CF6": {"tau_acc": 1.0},
    "CF9": {"tau_acc": 1.0, "tau_mag": 2.0},
    "MAHONY6": {"kp": 1.0, "ki": 0.0},
    "MAHONY9": {"kp": 1.0, "ki": 0.0},
    "MADGWICK6": {"beta": 0.1},
    "MADGWICK9": {"beta": 0.1},
    "EKF6": {"sigma_g": 0.02, "sigma_a": 0.1},
    "EKF9": {"sigma_g": 0.02, "sigma_a": 0.1, "sigma_m": 0.2},
}
ORDER = list(DEFAULTS)


class Base:
    uses_mag = False

    def __init__(self, name, **p):
        self.name = name
        self.p = p
        self.q = (1.0, 0.0, 0.0, 0.0)
        self.m_ref = (0.0, 1.0, 0.0)

    def reset(self, q0, m_ref=None):
        self.q = tuple(q0)
        if m_ref is not None:
            self.m_ref = tuple(m_ref)

    def update(self, dt, acc, gyr, mag):
        raise NotImplementedError


class GyroInt(Base):
    def update(self, dt, acc, gyr, mag):
        self.q = qexp_gyro(self.q, gyr[0], gyr[1], gyr[2], dt)
        return self.q


class Complementary(Base):
    """예측 (자이로) → 가속도 보정 (기울기만) → 자기 보정 (방위만). 이득 = dt / (tau + dt)."""

    def __init__(self, name, tau_acc=1.0, tau_mag=2.0, use_mag=False):
        super().__init__(name, tau_acc=tau_acc, tau_mag=tau_mag)
        self.uses_mag = use_mag

    def update(self, dt, acc, gyr, mag):
        q = qexp_gyro(self.q, gyr[0], gyr[1], gyr[2], dt)
        a = vnorm(acc)
        if a is not None:
            g = rot(q, a)                                   # 측정 '위' 를 현재 추정으로 지구 좌표에
            dq = q_from_two_vectors_z(*g)
            q = qnorm(qmul(lerp_identity(dq, dt / (self.p["tau_acc"] + dt)), q))
        if self.uses_mag and mag is not None:
            m = vnorm(mag)
            if m is not None:
                l = rot(q, m)
                th = math.atan2(l[0], l[1])                 # 수평 성분을 +y (북) 로
                a_m = dt / (self.p["tau_mag"] + dt)
                q = qnorm(qmul((math.cos(a_m * th / 2), 0.0, 0.0, math.sin(a_m * th / 2)), q))
        self.q = q
        return q


class Mahony(Base):
    def __init__(self, name, kp=1.0, ki=0.0, use_mag=False):
        super().__init__(name, kp=kp, ki=ki)
        self.uses_mag = use_mag
        self.bi = [0.0, 0.0, 0.0]

    def reset(self, q0, m_ref=None):
        super().reset(q0, m_ref)
        self.bi = [0.0, 0.0, 0.0]

    def update(self, dt, acc, gyr, mag):
        q = self.q
        ex = ey = ez = 0.0
        a = vnorm(acc)
        if a is not None:
            v = rot_t(q, (0.0, 0.0, 1.0))
            ex += a[1] * v[2] - a[2] * v[1]
            ey += a[2] * v[0] - a[0] * v[2]
            ez += a[0] * v[1] - a[1] * v[0]
        if self.uses_mag and mag is not None:
            m = vnorm(mag)
            if m is not None:
                h = rot(q, m)
                b = (0.0, math.hypot(h[0], h[1]), h[2])     # ENU: 북 = +y
                w = rot_t(q, b)
                ex += m[1] * w[2] - m[2] * w[1]
                ey += m[2] * w[0] - m[0] * w[2]
                ez += m[0] * w[1] - m[1] * w[0]
        kp, ki = self.p["kp"], self.p["ki"]
        if ki > 0:
            self.bi[0] += ki * ex * dt
            self.bi[1] += ki * ey * dt
            self.bi[2] += ki * ez * dt
        gx = gyr[0] + kp * ex + self.bi[0]
        gy = gyr[1] + kp * ey + self.bi[1]
        gz = gyr[2] + kp * ez + self.bi[2]
        self.q = qexp_gyro(q, gx, gy, gz, dt)
        return self.q


class Madgwick(Base):
    def __init__(self, name, beta=0.1, use_mag=False):
        super().__init__(name, beta=beta)
        self.uses_mag = use_mag

    def update(self, dt, acc, gyr, mag):
        q = self.q
        grad = [0.0, 0.0, 0.0, 0.0]
        a = vnorm(acc)
        if a is not None:
            _add_grad(grad, q, (0.0, 0.0, 1.0), a)
            if self.uses_mag and mag is not None:
                m = vnorm(mag)
                if m is not None:
                    h = rot(q, m)
                    _add_grad(grad, q, (0.0, math.hypot(h[0], h[1]), h[2]), m)
        # q_dot = 0.5 q ⊗ ω - beta * grad / |grad|
        qd = qmul(q, (0.0, gyr[0], gyr[1], gyr[2]))
        n = math.sqrt(sum(g * g for g in grad))
        b = self.p["beta"] / n if n > 0 else 0.0
        self.q = qnorm(tuple(q[i] + (0.5 * qd[i] - b * grad[i]) * dt for i in range(4)))
        return self.q


def _add_grad(grad, q, d, s):
    f = rot_t(q, d)
    f = (f[0] - s[0], f[1] - s[1], f[2] - s[2])
    J = jac_rot_t(q, d)
    for j in range(4):
        grad[j] += J[0][j] * f[0] + J[1][j] * f[1] + J[2][j] * f[2]


class EKF(Base):
    """상태 q (4). 예측 q⁻ = q ⊗ exp(ω dt/2), P⁻ = F P Fᵀ + Q.
    측정 z = [â; m̂] (정규화), h(q) = [R(q)ᵀ g; R(q)ᵀ m_ref], H = ∂h/∂q (Madgwick 와 같은 자코비안)."""

    def __init__(self, name, sigma_g=0.02, sigma_a=0.1, sigma_m=0.2, use_mag=False):
        super().__init__(name, sigma_g=sigma_g, sigma_a=sigma_a, sigma_m=sigma_m)
        self.uses_mag = use_mag
        self.P = np.eye(4) * 1e-4

    def reset(self, q0, m_ref=None):
        super().reset(q0, m_ref)
        self.P = np.eye(4) * 1e-4

    def update(self, dt, acc, gyr, mag):
        wx, wy, wz = gyr
        q0 = self.q
        Om = np.array([[0, -wx, -wy, -wz], [wx, 0, wz, -wy], [wy, -wz, 0, wx], [wz, wy, -wx, 0]])
        F = np.eye(4) + 0.5 * dt * Om
        w, x, y, z = q0
        Xi = np.array([[-x, -y, -z], [w, -z, y], [z, w, -x], [-y, x, w]])
        Q = (0.5 * dt * self.p["sigma_g"]) ** 2 * (Xi @ Xi.T)
        q = qexp_gyro(q0, wx, wy, wz, dt)
        P = F @ self.P @ F.T + Q

        zs, hs, Hs, rs = [], [], [], []
        a = vnorm(acc)
        if a is not None:
            zs.extend(a)
            hs.extend(rot_t(q, (0.0, 0.0, 1.0)))
            Hs.extend(jac_rot_t(q, (0.0, 0.0, 1.0)))
            rs.extend([self.p["sigma_a"] ** 2] * 3)
        if self.uses_mag and mag is not None:
            m = vnorm(mag)
            if m is not None:
                zs.extend(m)
                hs.extend(rot_t(q, self.m_ref))
                Hs.extend(jac_rot_t(q, self.m_ref))
                rs.extend([self.p["sigma_m"] ** 2] * 3)
        if zs:
            H = np.array(Hs)
            S = H @ P @ H.T + np.diag(rs)
            K = np.linalg.solve(S, H @ P).T          # P Hᵀ S⁻¹ (S 대칭)
            dq = K @ (np.array(zs) - np.array(hs))
            q = qnorm((q[0] + dq[0], q[1] + dq[1], q[2] + dq[2], q[3] + dq[3]))
            P = (np.eye(4) - K @ H) @ P
            P = 0.5 * (P + P.T)
        self.q = q
        self.P = P
        return self.q


CLASSES = {
    "GYRO": (GyroInt, {}),
    "CF6": (Complementary, {"use_mag": False}),
    "CF9": (Complementary, {"use_mag": True}),
    "MAHONY6": (Mahony, {"use_mag": False}),
    "MAHONY9": (Mahony, {"use_mag": True}),
    "MADGWICK6": (Madgwick, {"use_mag": False}),
    "MADGWICK9": (Madgwick, {"use_mag": True}),
    "EKF6": (EKF, {"use_mag": False}),
    "EKF9": (EKF, {"use_mag": True}),
}


def make_bank(names=None, params=None):
    """필터 묶음. params = {"MADGWICK9": {"beta": 0.05}, ...} 로 기본값 덮어쓰기."""
    params = params or {}
    bank = []
    for n in names or ORDER:
        cls, fixed = CLASSES[n]
        p = dict(DEFAULTS[n])
        p.update(params.get(n, {}))
        bank.append(cls(n, **p, **fixed))
    return bank


def initial_state(acc_win, mag_win=None):
    """첫 구간 평균 가속도 · 자기장 → 초기 자세 q0 와 지구 자기 기준 m_ref (ENU, 정규화)."""
    from .quat import triad_enu
    a = tuple(np.mean(acc_win, axis=0))
    m = tuple(np.mean(mag_win, axis=0)) if mag_win is not None and len(mag_win) else None
    q0 = triad_enu(a, m)
    m_ref = (0.0, 1.0, 0.0)
    if m is not None and vnorm(m) is not None:
        h = rot(q0, vnorm(m))
        m_ref = vnorm((0.0, math.hypot(h[0], h[1]), h[2]))
    return q0, m_ref
