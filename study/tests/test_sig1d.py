"""1 채널 필터 검증. 실행: python tests/test_sig1d.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from imufilt import sig1d  # noqa: E402
from imufilt.latency import xcorr_delay  # noqa: E402

FS = 120.0


def _sig(n=3000, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(n) / FS
    return 100 * np.sin(2 * np.pi * 0.9 * t) + 40 * np.sin(2 * np.pi * 2.7 * t) + 5 * rng.standard_normal(n)


def test_h1_stream_equals_batch():
    x = _sig()
    assert np.max(np.abs(sig1d.butter_causal_stream(x, FS, 8) - sig1d.butter_causal(x, FS, 8))) < 1e-9


def test_kalman_fixed_lag_equals_rts_on_prefix():
    x = _sig(600)
    p = {"q": 1e6, "r": 5.0}
    for d in (1, 5, 12):
        y = sig1d.run_all_d("kalman", x, FS, p, [d])[d]
        for n in (100, 333, 599):
            rts = sig1d.kalman_rts(x[:n + 1], FS, **p)
            assert abs(y[n] - rts[n - d]) < 1e-8, (d, n)
        assert np.allclose(y, sig1d.kalman_fixed_lag(x, FS, d, **p))


def test_oneeuro_fixed_lag_matches_backward_window():
    x = _sig(400)
    p = {"min_cutoff": 2.0, "beta": 0.003, "d_cutoff": 1.0}
    yf = sig1d.one_euro(x, FS, **p)
    for d in (1, 6):
        y = sig1d.one_euro_fixed_lag(x, FS, d, **p)
        for n in (50, 222, 399):
            w = sig1d.one_euro(yf[n - d:n + 1][::-1], FS, **p)[::-1]
            assert abs(y[n] - w[0]) < 1e-9


def test_fir_delay_is_d():
    x = _sig()
    for d in (2, 6, 12):
        y = sig1d.fir_fixed_lag(x, FS, 10, d)
        assert abs(xcorr_delay(y, sig1d.butter_zero_phase(x, FS, 10), FS) - d) < 0.3, d


if __name__ == "__main__":
    for f in [v for k, v in list(globals().items()) if k.startswith("test_")]:
        f()
        print("통과", f.__name__)
