"""Movella DOT 녹화 CSV 품질 확인 (Mac · Windows 어디서나, SDK 필요 없음).

    python live_tools/dot_check.py <CSV 폴더> [--map live_tools/dot_sensors.json] [--json 결과.json]

확인하는 것:
  1. 센서별 표본 수 · 길이 · 속도 · 빠진 패킷 (PacketCounter, SampleTimeFine 간격)
  2. 동기화 여부: 동기화된 녹화는 센서들이 같은 시계를 쓰므로 첫 SampleTimeFine 이 거의 같다.
     센서마다 켜진 뒤 시간이 들어 있으면 (수 초 이상 차이) 동기화가 안 된 것 (설명서 3.3.5, 4.2.5.2).
  3. 내보낸 자료 항목 (쿼터니언 · 자기장 · 상태가 빠졌는지)
  4. 자리 추정 (이름표가 없을 때): 각속도 크기로 골반 < 허벅지 < 정강이 ≈ 발, 가속 최대로 발,
     주축 각속도 상관으로 같은 다리 묶기. 좌우는 신호만으로 못 정한다.
  5. 움직임 타임라인 (5 s 칸, 정강이 · 발 각속도 중앙값) → 정지 · 걷기 구간
"""
import argparse
import glob
import itertools
import json
import os
import re

import numpy as np
import pandas as pd

FS_TICK = 1_000_000  # SampleTimeFine = µs


def read_dot_csv(path):
    """앱 CSV (머리말 7 줄) · SDK 로그 CSV 둘 다. 머리말에서 StartTime 등 메타를 뽑는다."""
    meta, hdr = {}, None
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for i, line in enumerate(f):
            if line.startswith("PacketCounter") or line.startswith("SampleTimeFine") or ",SampleTimeFine" in line:
                hdr = i
                break
            if ":" in line and "," in line:
                k, v = line.split(",", 1)
                meta[k.strip().rstrip(":").strip()] = v.strip()
            if i > 40:
                break
    if hdr is None:
        raise ValueError(f"열 이름 줄을 못 찾음: {path}")
    df = pd.read_csv(path, skiprows=hdr)
    df.columns = [c.strip() for c in df.columns]
    return df, meta


def mac_of(path):
    m = re.search(r"([0-9A-F]{12})", os.path.basename(path).upper())
    return m.group(1) if m else os.path.basename(path)


def gyro(df):
    return df[[c for c in ("Gyr_X", "Gyr_Y", "Gyr_Z") if c in df]].to_numpy(float)


def acc(df):
    return df[[c for c in ("Acc_X", "Acc_Y", "Acc_Z") if c in df]].to_numpy(float)


def xcorr(x, y, max_lag):
    x = (x - x.mean()) / (x.std() + 1e-9)
    y = (y - y.mean()) / (y.std() + 1e-9)
    best = (0.0, 0)
    for l in range(-max_lag, max_lag + 1):
        r = np.mean(x[l:] * y[:len(y) - l]) if l >= 0 else np.mean(x[:l] * y[-l:])
        if abs(r) > abs(best[0]):
            best = (float(r), l)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--map", help="자리 → MAC JSON (있으면 추정 대신 이 이름 사용)")
    ap.add_argument("--json")
    a = ap.parse_args()

    files = sorted(glob.glob(os.path.join(a.folder, "*.csv")))
    if not files:
        raise SystemExit(f"CSV 없음: {a.folder}")
    name_of = {}
    if a.map:
        with open(a.map, encoding="utf-8") as f:
            name_of = {re.sub(r"[^0-9A-F]", "", v.upper()): k for k, v in json.load(f).items()
                       if not k.startswith("_")}

    S, META, rep = {}, {}, {"folder": a.folder, "sensors": {}}
    for p in files:
        df, meta = read_dot_csv(p)
        key = name_of.get(mac_of(p), mac_of(p))
        S[key], META[key] = df, meta

    print(f"== {a.folder}  ({len(S)} 개 파일)")
    print(f"{'센서':14} {'표본':>6} {'길이 s':>7} {'Hz':>5} {'빠짐':>5} {'첫 SampleTimeFine s':>20} StartTime")
    st0 = {}
    for k, df in S.items():
        st = df["SampleTimeFine"].to_numpy(np.int64)
        d = np.diff(st)
        d[d < 0] += 2 ** 32
        dt = np.median(d)
        lost = int(np.clip(np.round(d / dt) - 1, 0, None).sum())
        # SDK 로 내보낸 CSV 에는 PacketCounter 가 없음 (빠짐은 SampleTimeFine 간격으로 봄)
        pc_jumps = int((np.diff(df["PacketCounter"].to_numpy(np.int64)) != 1).sum()) if "PacketCounter" in df else 0
        dur = d.sum() / FS_TICK
        st0[k] = st[0] / FS_TICK
        rep["sensors"][k] = {"n": len(df), "dur_s": dur, "hz": FS_TICK / dt, "lost": lost,
                             "pc_jumps": pc_jumps, "st0_s": st0[k], "meta": META[k]}
        print(f"{k:14} {len(df):>6} {dur:7.1f} {FS_TICK / dt:5.0f} {lost:>5} {st0[k]:20.3f} "
              f"{META[k].get('StartTime', '?')}")

    # 조건 (녹화) 별로 묶어서 동기화 판단. 폴더에 여러 조건이 있으면 조건끼리 비교하면 안 된다
    # (예: TABLE 과 STATIC_STAND 는 수백 s 떨어져 녹화됨 → 예전엔 '동기화 안 됨' 으로 잘못 나옴).
    groups = {}
    for k in S:
        m = re.match(r"^(.*)_(PELV|R_THI|L_THI|R_SHK|L_SHK|R_FT|L_FT|BACK)\.csv$", k)
        groups.setdefault(m.group(1) if m else "(이름표 없음)", []).append(k)
    rep["conditions"] = {}
    print(f"\n조건별 동기화 (같은 시계면 시작 · 끝 SampleTimeFine 이 겹침. 시작 명령이 센서마다 ~0.5 s 씩 늦게 닿아\n"
          f"  시작이 수 초 벌어지고 표본 수가 다른 것은 정상 — 분석 때 겹치는 구간만 씀)")
    print(f"{'조건':32} {'센서':>4} {'Hz':>5} {'빠짐':>5} {'시작 퍼짐 s':>11} {'겹침 s':>8}  판정")
    all_ok = True
    for cond, ks in sorted(groups.items()):
        s0 = [rep["sensors"][k]["st0_s"] for k in ks]
        s1 = [rep["sensors"][k]["st0_s"] + rep["sensors"][k]["dur_s"] for k in ks]
        spread, overlap = max(s0) - min(s0), min(s1) - max(s0)
        hz = sorted({round(rep["sensors"][k]["hz"]) for k in ks})
        lost = sum(rep["sensors"][k]["lost"] for k in ks)
        ok = spread < 60 and overlap > 0
        all_ok &= ok and lost == 0 and len(hz) == 1
        verdict = ("같은 시계 (동기화됨)" if ok else "시계 따로 (동기화 안 됨) → 신호로만 맞춤, ±수십 ms") + \
                  ("" if len(hz) == 1 else f" · 표본화가 센서마다 다름 {hz}!") + ("" if lost == 0 else f" · 빠짐 {lost}!")
        rep["conditions"][cond] = {"n": len(ks), "hz": hz, "lost": lost, "spread_s": spread, "overlap_s": overlap,
                                   "synced": ok}
        print(f"{cond:32} {len(ks):>4} {'/'.join(map(str, hz)):>5} {lost:>5} {spread:11.2f} {overlap:8.1f}  {verdict}")
    print("→ 전부 정상" if all_ok else "→ 위 '!' 표시 확인")
    if len(groups) > 1:       # 아래 자리 추정 · 타임라인은 녹화 하나짜리 폴더용
        cols = set(next(iter(S.values())).columns)
        print(f"\n내보낸 열: {sorted(cols)}")
        print("(조건이 여럿이라 자리 확인은 check_placement.py 로: python check_placement.py <폴더> --subject S03)")
        if a.json:
            with open(a.json, "w", encoding="utf-8") as f:
                json.dump(rep, f, ensure_ascii=False, indent=1, default=str)
        return

    cols = set(next(iter(S.values())).columns)
    need = {"쿼터니언": ["Quat_W"], "자기장": ["Mag_X"], "상태": ["Status"], "가속도": ["Acc_X"], "각속도": ["Gyr_X"]}
    miss = [k for k, cs in need.items() if not any(c in cols for c in cs)]
    rep["missing_fields"] = miss
    print(f"\n내보낸 열: {sorted(cols)}")
    if miss:
        print(f"  빠진 항목: {miss} → 센서 안 녹화가 남아 있으면 이 항목까지 골라 다시 내보내기")

    # 자리 추정
    fs = int(round(np.median([v["hz"] for v in rep["sensors"].values()])))
    T = min(len(df) for df in S.values())
    feat = {}
    for k, df in S.items():
        g = np.linalg.norm(gyro(df)[:T], axis=1)
        ac = np.linalg.norm(acc(df)[:T], axis=1)
        feat[k] = {"g95": float(np.percentile(g, 95)), "a_max": float(ac.max())}
    order = sorted(S, key=lambda k: feat[k]["g95"])
    guess = {}
    if not name_of and len(S) == 7:
        guess[order[0]] = "PELV"
        for k in order[1:3]:
            guess[k] = "THI"
        rest = sorted(order[3:], key=lambda k: feat[k]["a_max"])
        for k in rest[:2]:
            guess[k] = "SHK"
        for k in rest[2:]:
            guess[k] = "FT"
    # 같은 다리 묶기: 주축 각속도 상관 (지연 0.25 s 안에서 |r| 최대)
    main_ax = {}
    act = slice(0, T)
    for k, df in S.items():
        G = gyro(df)[act]
        main_ax[k] = G[:, np.argmax(G.var(0))]
    lag_max = int(0.25 * fs)
    pairs = {}
    for p, q in itertools.combinations(S, 2):
        pairs[(p, q)] = xcorr(main_ax[p], main_ax[q], lag_max)
    legs = []
    if guess:
        fts = [k for k, v in guess.items() if v == "FT"]
        for ft in fts:
            leg = [ft]
            for part in ("SHK", "THI"):
                cand = [k for k, v in guess.items() if v == part]
                best = max(cand, key=lambda c: abs(pairs.get((ft, c), pairs.get((c, ft)))[0]))
                leg.append(best)
            legs.append(leg)
        print("\n자리 추정 (신호 기반, 좌우는 모름):")
        print(f"{'센서':14} {'각속도 p95':>10} {'가속 최대':>9} 추정")
        for k in order:
            print(f"{k:14} {feat[k]['g95']:10.0f} {feat[k]['a_max']:9.0f} {guess.get(k, '?')}")
        for i, leg in enumerate(legs):
            print(f"  다리 {'AB'[i]}: 발 {leg[0]} · 정강이 {leg[1]} · 허벅지 {leg[2]}")
        rep["role_guess"], rep["legs"] = guess, legs

    # 움직임 타임라인
    w = 5 * fs
    lim = [k for k in S if guess.get(k) in ("SHK", "FT")] or list(S)
    print(f"\n움직임 (5 s 칸, 정강이 · 발 각속도 중앙값 °/s): ▁ <10 정지 · ▄ 10~60 · █ >60 걷기")
    line, segs = "", []
    for b in range(0, T // w):
        g = np.median([np.median(np.linalg.norm(gyro(S[k])[b * w:(b + 1) * w], axis=1)) for k in lim])
        line += "▁" if g < 10 else ("▄" if g < 60 else "█")
        segs.append(float(g))
    for i in range(0, len(line), 60):
        print(f"  {i * 5:4d} s |{line[i:i + 60]}|")
    rep["timeline_5s"] = segs

    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, ensure_ascii=False, indent=1, default=str)
        print(f"\n→ {a.json}")


if __name__ == "__main__":
    main()
