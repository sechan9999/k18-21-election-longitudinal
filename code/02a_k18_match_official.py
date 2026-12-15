"""2a단계: 18대 개표상황표 전사본의 쪽을 선관위 투표구별 개표결과에 맞추고, 미분류를 공식 득표에 맞춰 보정한다.
규칙은 K값을 보지 않고 원본 상황표 이미지 판독(verification/v1f)으로 정한 뒤 고정했다.

1) 투표구 맞추기: 구시군 안에서 쪽 x 공식 투표구 점수표를 만들고 Hungarian 일대일 배정
   점수 = 4·[선거인수 같음] + 4·[투표수 같음] + 1.5·[선거인수 한 자리 차이] + 1.5·[투표수 한 자리 차이]
        + 3·자모 유사도(라벨, 공식 이름) + 1·[제N 번호 같음] + 1·[박근혜 계 같음] + 1·[문재인 계 같음]
   채택: 점수 >= 5. 2순위 후보와 점수 차 < 1이면 'ambiguous'(보정하지 않음)
2) 분류기 열 검증: Σ후보별 운영부 + 미분류수(⑭) = 투표수 이면 운영부 전사값을 믿음
3) 미분류 보정(한 쪽짜리 선거일 투표구, 쪽 투표수 = 공식 투표수일 때만)
   운영부를 믿을 때  : 미분류 = 공식 득표 − 운영부, 분류 = 운영부
   운영부를 못 믿을 때: 미분류 = 공식 득표 − 전사된 확인값, 분류 = 확인값
   미분류가 0 미만이거나 공식 득표의 30%(깨끗한 쪽 99.9 백분위)를 넘으면 보정하지 않고 표시만 함
검증: 설계 표본 20칸 20칸 정답, 규칙 고정 뒤 뽑은 검증 표본 11칸 7칸 정답(오차 합 7표, 종전 규칙 89표)
출력: data/derived/k18_precinct_match.csv
사용법: python3 -I code/02a_k18_match_official.py <repo_root>
"""
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
RAW, DER = ROOT / "data/raw", ROOT / "data/derived"
DER.mkdir(parents=True, exist_ok=True)
SIDO = {"서울특별시": "서울", "부산광역시": "부산", "대구광역시": "대구", "인천광역시": "인천", "광주광역시": "광주",
        "대전광역시": "대전", "울산광역시": "울산", "세종특별자치시": "세종", "경기도": "경기", "강원도": "강원",
        "충청북도": "충북", "충청남도": "충남", "전라북도": "전북", "전라남도": "전남", "경상북도": "경북",
        "경상남도": "경남", "제주특별자치도": "제주"}
CANDS = ["박근혜", "문재인", "박종선", "김소연", "강지원", "김순자"]
U_SHARE_MAX = 0.3


def lev(a, b):
    a, b = str(a), str(b)
    p = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        q = [i]
        for j, cb in enumerate(b, 1):
            q.append(min(p[j] + 1, q[j - 1] + 1, p[j - 1] + (ca != cb)))
        p = q
    return p[-1]


def dnum(x, y):
    if pd.isna(x) or pd.isna(y):
        return 3
    return lev(int(x), int(y))


def jamo(s):
    return unicodedata.normalize("NFD", str(s))


def jsim(a, b):
    a, b = jamo(a), jamo(b)
    if not a or not b:
        return 0.0
    return 1 - lev(a, b) / max(len(a), len(b))


def norm(lab, dist):
    s = re.sub(r"\s", "", str(lab))
    s = re.sub(r"[\[(][^\])]*[\])]$", "", s)
    s = s.replace("제18대대통령선거", "")
    if s.startswith(dist):
        s = s[len(dist):]
    s = re.sub(r"[,.]", "", s)
    s = re.sub(r"(제\d+)[투두부루무토주]?[표포프로호]구?$", r"\1투표구", s)
    s = re.sub(r"[지저](\d+)투표구$", r"제\1투표구", s)
    s = re.sub(r"투표구$", "투", s)
    if "부재자" in s:
        s = "국내부재자투표"
    return s


def load():
    o = pd.read_csv(RAW / "k18-archive_results_results.csv")
    o = o[(o["구시군"] != "합계") & ~o["투표구"].isin(["소계", "합계"])].copy()
    o = o[o["투표구"].notna() | o["읍면동"].isin(["국내부재자투표", "재외투표"])].copy()
    o["sido"] = o["시도"].map(SIDO)
    o["dist"] = o["구시군"].str.replace(" ", "").replace({"세종특별자치시": "세종시"})
    o["tg"] = np.where(o["투표구"].notna(), o["투표구"].astype(str).str.replace(" ", ""), o["읍면동"].str.replace(" ", ""))
    o["tg"] = o["tg"].str.replace(r"투표구$", "투", regex=True)
    o["off_type"] = o["읍면동"].map({"국내부재자투표": "부재자", "재외투표": "재외"}).fillna("선거일")
    o = o.rename(columns={"새누리당 박근혜": "off_C", "민주통합당 문재인": "off_D", "선거인수": "off_elec", "투표수": "off_cast"})
    o = o.reset_index(drop=True)
    t = pd.read_csv(RAW / "k18_units_transcription.csv", encoding="utf-8-sig", low_memory=False)
    t = t[(t["form"] == "classifier") & t["grade"].isin(["A", "A-repaired"])].copy().reset_index(drop=True)
    t["dist"] = t["district_official"].astype(str).str.replace(" ", "")
    t["lab"] = [norm(a, b) for a, b in zip(t["precinct_label"], t["dist"])]
    return o, t


def num_of(s):
    m = re.search(r"제(\d+)투$", str(s))
    return m.group(1) if m else None


def score_block(tp, op):
    S = np.zeros((len(tp), len(op)))
    on = [num_of(x) for x in op.tg]
    for i, r in enumerate(tp.itertuples()):
        rn = num_of(r.lab)
        for j, q in enumerate(op.itertuples()):
            s = 0.0
            de, dc = dnum(r.electorate, q.off_elec), dnum(r.ballots_cast, q.off_cast)
            s += 4 * (de == 0) + 1.5 * (de == 1) + 4 * (dc == 0) + 1.5 * (dc == 1)
            s += 3 * jsim(r.lab, q.tg)
            s += 1 * (rn is not None and rn == on[j])
            s += 1 * (r._asdict().get("C_total") == q.off_C) + 1 * (r._asdict().get("D_total") == q.off_D)
            S[i, j] = s
    return S


def match(o, t, cap=2, thr=5.0, margin=1.0):
    t = t.rename(columns={"박근혜_total": "C_total", "문재인_total": "D_total"})
    t["tg2"], t["score"], t["second"], t["mstatus"] = None, np.nan, np.nan, "unmatched"
    for (sd, ds), tp in t.groupby(["sido", "dist"]):
        op = o[(o.sido == sd) & (o.dist == ds)]
        if op.empty:
            continue
        S = score_block(tp, op)
        Sx = np.hstack([S] + [S - 0.5 * k for k in range(1, cap)])   # 같은 투표구에 둘째 쪽은 0.5 감점
        ri, ci = linear_sum_assignment(-Sx)
        srt = np.sort(S, axis=1)
        for a, b in zip(ri, ci):
            j = b % S.shape[1]
            idx = tp.index[a]
            best, sec = S[a, j], (srt[a, -2] if S.shape[1] > 1 else 0)
            t.at[idx, "score"], t.at[idx, "second"] = best, sec
            if best >= thr:
                t.at[idx, "tg2"] = op.tg.iloc[j]
                t.at[idx, "mstatus"] = "matched" if best - sec >= margin else "ambiguous"
    return t.rename(columns={"C_total": "박근혜_total", "D_total": "문재인_total"})




o, t = load()
t = match(o, t)
t = t.merge(o[["sido", "dist", "tg", "off_type", "off_C", "off_D", "off_elec", "off_cast"]],
            left_on=["sido", "dist", "tg2"], right_on=["sido", "dist", "tg"], how="left")
ok = t.mstatus == "matched"
t["pages_in_precinct"] = t.groupby(["sido", "dist", "tg2"])["image_path"].transform("size")
grp = t.groupby(["sido", "dist", "tg2"])
t["precinct_ok"] = ok & (grp["박근혜_total"].transform("sum") == t.off_C) & (grp["문재인_total"].transform("sum") == t.off_D)
t["cast_ok"] = grp["ballots_cast"].transform("sum") == t.off_cast
elig = ok & (t.pages_in_precinct == 1) & (t.off_type == "선거일") & (t.ballots_cast == t.off_cast)
ss = sum(t[f"{c}_sorter"].fillna(0) for c in CANDS)
t["sorter_ok"] = ss + t["unclassified_total"].fillna(-9) == t["ballots_cast"]
fixed_any = pd.Series(False, index=t.index)
for cand, T, k in (("박근혜", "off_C", "C"), ("문재인", "off_D", "D")):
    s, c, TT = t[f"{cand}_sorter"], t[f"{cand}_check"], t[T]
    cl = np.where(t.sorter_ok, s, c)
    u = TT - cl
    good = elig & (u >= 0) & (u <= U_SHARE_MAX * TT)
    t[f"{k}_cl_fixed"] = np.where(good, cl, s)
    t[f"{k}_rc_fixed"] = np.where(good, u, t[f"{cand}_unclass"])
    t[f"{k}_review"] = np.select([~elig, ~good, ~t.sorter_ok], ["not_eligible", "flagged_kept", "check_used"], "sorter_used")
    fixed_any |= good & ((t[f"{k}_rc_fixed"] != t[f"{cand}_unclass"]) | (t[f"{k}_cl_fixed"] != s))
t["fix"] = fixed_any
t["tg"], t["method"] = t["tg2"], t["mstatus"]
t["vote_type"] = t["off_type"].fillna("선거일")
out = t[["image_path", "filename", "sido", "dist", "precinct_label", "tg", "method", "score", "second", "vote_type",
         "pages_in_precinct", "precinct_ok", "cast_ok", "sorter_ok", "fix", "C_review", "D_review",
         "박근혜_unclass", "문재인_unclass", "C_cl_fixed", "C_rc_fixed", "D_cl_fixed", "D_rc_fixed",
         "electorate", "ballots_cast", "off_elec", "off_cast", "off_C", "off_D"]]
out.to_csv(DER / "k18_precinct_match.csv", index=False, encoding="utf-8-sig")
print("쪽", len(t), "| 배정", t["mstatus"].value_counts().to_dict())
print("투표 종류", t["vote_type"].value_counts().to_dict())
print("분류기 열 검증 통과율", round(t.sorter_ok.mean(), 4))
for k in "CD":
    print(k, t[f"{k}_review"].value_counts().to_dict())
print("값이 바뀐 쪽", int(t.fix.sum()))
