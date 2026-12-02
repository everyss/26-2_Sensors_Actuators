"""자세 필터 확장 결과 종합 (results/orient_S0x + results/turn) → results/_final/orientation_summary.md, 그림."""
import os

import numpy as np
import pandas as pd

ORDER = ["GYRO", "CF6", "MAHONY6", "MADGWICK6", "EKF6", "CF9", "MAHONY9", "MADGWICK9", "EKF9"]
OUT = os.path.join("results", "_final")


def table(t, nd=1):
    cols = list(t.columns)
    L = ["| 필터 | " + " | ".join(map(str, cols)) + " |", "|---" * (len(cols) + 1) + "|"]
    for i, r in t.iterrows():
        L.append(f"| {i} | " + " | ".join("" if pd.isna(v) else f"{v:.{nd}f}" for v in r.values) + " |")
    return "\n".join(L)


def main():
    os.makedirs(OUT, exist_ok=True)
    O, J, S, C = [], [], [], []
    for s in ("S01", "S02", "S03"):
        d = os.path.join("results", f"orient_{s}")
        for name, acc in (("orientation", O), ("joints", J), ("static", S), ("cost", C)):
            p = os.path.join(d, f"{name}.csv")
            if os.path.exists(p):
                acc.append(pd.read_csv(p).assign(subject=s))
    O, J, S, C = (pd.concat(x) for x in (O, J, S, C))
    walk = O[O.cond.str.contains("WALK")]
    tilt = walk.groupby(["filter", "subject"]).tilt_rmse.mean().unstack()
    tilt["전체"] = walk.groupby("filter").tilt_rmse.mean()
    head = walk.groupby(["filter", "subject"]).heading_rmse.mean().unstack()
    head["전체"] = walk.groupby("filter").heading_rmse.mean()
    st = S[S.cond.str.contains("STATIC")]
    drift = st.assign(a=st.heading_drift_deg_min.abs()).groupby(["filter", "subject"]).a.mean().unstack()
    drift["전체"] = st.assign(a=st.heading_drift_deg_min.abs()).groupby("filter").a.mean()
    tilt_end = st.assign(a=st.tilt_end.abs()).groupby("filter").a.mean()
    jw = J[J.cond.str.contains("WALK") & J.joint.str.contains("KNEE")]
    knee = jw.groupby(["filter", "subject"]).rmse.mean().unstack()
    knee["전체"] = jw.groupby("filter").rmse.mean()
    knee_r = jw.groupby("filter").r.mean()
    cost = C.groupby("filter").us_per_sample.median()
    idx = [f for f in ORDER if f in tilt.index]
    reo = lambda t: t.reindex([f for f in ORDER + ["REF"] if f in t.index])

    turn = pd.read_csv(os.path.join("results", "turn", "turn_rows.csv"))
    tt = turn[turn.kind == "turn"].assign(a=lambda d: d.value.abs()).groupby("filter").a.mean()
    tc = turn[turn.kind == "closure"].assign(a=lambda d: d.value.abs()).groupby("filter").a.mean()
    td = turn[turn.kind == "still_drift"].assign(a=lambda d: d.value.abs()).groupby("filter").a.mean()
    big = pd.DataFrame({"걷기 기울기 RMSE vs Xsens (°)": tilt["전체"], "걷기 방위 RMSE vs Xsens (°)": head["전체"],
                        "무릎각 RMSE vs Xsens (°)": knee["전체"], "무릎각 상관 r": knee_r,
                        "180° 돌기 오차 (°)": tt, "두 번 돌고 되돌아옴 오차 (°)": tc, "돌기 뒤 정지 표류 (°/s)": td,
                        "서 있기 방위 표류 (°/min)": drift["전체"], "계산 (µs/표본, 파이썬)": cost})
    big = big.reindex([f for f in ORDER + ["XSENS"] if f in big.index])
    big.to_csv(os.path.join(OUT, "orientation_table.csv"), float_format="%.3f")

    L = ["# 확장 (대본 Q5): 자세 추정 필터 비교 — 6 축 vs 9 축", "",
         "필터 파라미터 = params/tuned_1130_S08.json (11-30 다른 피험자로 맞춘 값 → 이번 자료에는 처음 적용).",
         "기준 = Movella DOT 센서 안 Xsens 필터 (참값 아님). 180° 돌기는 사람이 돈 각도 (± 몇 도) 가 참값.", "",
         "## 한눈에 (S01 · S02 · S03 평균)", "", table(big, 2), "",
         "## 걷기 기울기 (tilt) RMSE vs Xsens (°)", "", table(reo(tilt)), "",
         "## 걷기 방위 (heading) RMSE vs Xsens (°)", "", table(reo(head)), "",
         "## 걷기 무릎각 RMSE vs Xsens (°)", "", table(reo(knee)), "",
         "## STATIC_STAND 방위 표류 |°/min|", "", table(reo(drift), 2), ""]
    txt = "\n".join(L)
    open(os.path.join(OUT, "orientation_summary.md"), "w", encoding="utf-8").write(txt)
    print(txt)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fl = [f for f in ORDER if f != "GYRO"] + ["XSENS"]
    col = ["#4c72b0" if f.endswith("6") else ("#dd8452" if f.endswith("9") else "#55a868") for f in fl]
    fig, axs = plt.subplots(1, 3, figsize=(15, 4))
    for ax, (k, lab) in zip(axs, (("180° 돌기 오차 (°)", "turn-angle error |Δψ|−180 (deg)"),
                                  ("돌기 뒤 정지 표류 (°/s)", "heading drift while standing after turn (deg/s)"),
                                  ("걷기 기울기 RMSE vs Xsens (°)", "walking tilt RMSE vs Xsens (deg)"))):
        v = big.reindex(fl)[k]
        ax.bar(range(len(fl)), v.values, color=col)
        ax.set_xticks(range(len(fl)), fl, rotation=45, ha="right")
        ax.set_title(lab, fontsize=10)
        ax.grid(alpha=.3, axis="y")
    fig.suptitle("Orientation filters: blue = 6-axis (gyro+acc), orange = 9-axis (+mag), green = Xsens onboard")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_orientation.png"), dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
