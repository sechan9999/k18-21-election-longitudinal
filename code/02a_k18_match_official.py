"""2a단계: 18대 개표상황표 전사본의 쪽을 선관위 투표구별 개표결과에 맞추고, 공식 계와 어긋난 미분류를 보정한다.

투표구 맞추기(순서대로)
  1) exact      : 라벨에서 추출한 투표구 이름이 공식 이름과 같음
  2) normalized : 전사 오타를 고친 뒤 같음(접두어 '제18대 대통령선거'·구시군명 제거, 두표구·부표구·루표구→투표구, 지N→제N 등)
  3) numbers    : 같은 구시군 안에서 선거인수·투표수가 모두 같은 공식 행이 하나뿐임(국내부재자·재외 행 포함)
  4) fuzzy_name : 같은 구시군·같은 제N투 번호에서 이름 유사도 0.6 이상인 후보가 하나뿐임
미분류 보정
  공식 계와 어긋난 선거일 투표구가 한 쪽뿐이고 그 쪽 투표수가 공식 투표수와 같으면
  미분류 = 공식 득표 − 분류기 운영부(기계 인쇄값). 투표수가 다르면 다른 쪽이 빠졌거나 투표수를 잘못 읽은 것이어서 보정하지 않음
  근거: 원본 상황표 37장 대조(verification/v1e) 결과 상황표 최종값(정정 반영)이 모두 공식 결과와 같음.
  불일치는 정정 전 값 판독과 손글씨 숫자 오독에서 생김.
출력: data/derived/k18_precinct_match.csv
사용법: python3 -I code/02a_k18_match_official.py <repo_root>
"""
import re
import sys
import difflib
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
RAW, DER = ROOT / "data/raw", ROOT / "data/derived"
DER.mkdir(parents=True, exist_ok=True)
SIDO = {"서울특별시": "서울", "부산광역시": "부산", "대구광역시": "대구", "인천광역시": "인천", "광주광역시": "광주",
        "대전광역시": "대전", "울산광역시": "울산", "세종특별자치시": "세종", "경기도": "경기", "강원도": "강원",
        "충청북도": "충북", "충청남도": "충남", "전라북도": "전북", "전라남도": "전남", "경상북도": "경북",
        "경상남도": "경남", "제주특별자치도": "제주"}
OTH = ["박종선", "김소연", "강지원", "김순자"]

# 공식 투표구 행 + 구시군별 국내부재자·재외·잘못투입 행
o = pd.read_csv(RAW / "k18-archive_results_results.csv")
o = o[(o["구시군"] != "합계") & ~o["투표구"].isin(["소계", "합계"])].copy()
o = o[o["투표구"].notna() | o["읍면동"].isin(["국내부재자투표", "재외투표", "잘못 투입·구분된 투표지"])].copy()
o["sido"] = o["시도"].map(SIDO)
o["dist"] = o["구시군"].str.replace(" ", "").replace({"세종특별자치시": "세종시"})
o["tg"] = np.where(o["투표구"].notna(), o["투표구"].astype(str).str.replace(" ", ""), o["읍면동"].str.replace(" ", ""))
o["off_type"] = o["읍면동"].map({"국내부재자투표": "부재자", "재외투표": "재외", "잘못 투입·구분된 투표지": "잘못투입"}).fillna("선거일")
o["off_C"], o["off_D"] = o["새누리당 박근혜"], o["민주통합당 문재인"]
o["off_X"] = o[[f"무소속 {c}" for c in OTH]].sum(axis=1)
o["off_inv"], o["off_elec"], o["off_cast"] = o["무효"], o["선거인수"], o["투표수"]
keys = set(zip(o.sido, o.dist, o.tg))

t = pd.read_csv(RAW / "k18_units_transcription.csv", encoding="utf-8-sig", low_memory=False)
t = t[(t["form"] == "classifier") & t["grade"].isin(["A", "A-repaired"])].copy()
t["dist"] = t["district_official"].astype(str).str.replace(" ", "")


def norm(lab, dist):
    s = re.sub(r"\s", "", str(lab))
    s = re.sub(r"[\[(][^\])]*[\])]$", "", s)              # (1/4), (재출력)
    s = s.replace("제18대대통령선거", "")
    if s.startswith(dist):
        s = s[len(dist):]
    s = re.sub(r"[,.]", "", s)
    s = re.sub(r"(제\d+)[투두부루무토주]?[표포프로호]구?$", r"\1투표구", s)  # 두표구·부표구·루표구·부호구·투표 등
    s = re.sub(r"[지저](\d+)투표구$", r"제\1투표구", s)
    s = re.sub(r"투표구$", "투", s)
    if "부재자" in s:
        s = "국내부재자투표"
    return s


raw_tg = t["precinct_label"].astype(str).str.replace(" ", "").str.extract(r"([가-힣0-9·.]+?제\d+투)표구", expand=False)
t["lab"] = [norm(a, b) for a, b in zip(t["precinct_label"], t["dist"])]
t["tg"], t["method"] = None, None
ex = np.array([(a, b, c) in keys for a, b, c in zip(t.sido, t.dist, raw_tg)])
nm = np.array([(a, b, c) in keys for a, b, c in zip(t.sido, t.dist, t.lab)])
t.loc[ex, "tg"], t.loc[ex, "method"] = raw_tg[ex], "exact"
t.loc[~ex & nm, "tg"], t.loc[~ex & nm, "method"] = t.lab[~ex & nm], "normalized"

og = o.groupby(["sido", "dist"])
for i in t.index[t["tg"].isna()]:
    r = t.loc[i]
    if (r.sido, r.dist) not in og.groups:
        continue
    c = og.get_group((r.sido, r.dist))
    num = c[(c.off_elec == r.electorate) & (c.off_cast == r.ballots_cast)]
    if len(num) == 1:
        t.at[i, "tg"], t.at[i, "method"] = num.tg.iloc[0], "numbers"
        continue
    m = re.search(r"제(\d+)투$", r.lab)
    if m:
        cc = c[c.tg.str.endswith(f"제{m.group(1)}투")]
        if len(cc):
            s = cc.tg.map(lambda x: difflib.SequenceMatcher(None, r.lab, x).ratio())
            j = s.idxmax()
            if s[j] >= 0.6 and (s >= s[j] - 0.05).sum() == 1:
                t.at[i, "tg"], t.at[i, "method"] = cc.tg[j], "fuzzy_name"
t["method"] = t["method"].fillna("unmatched")
# 5) 이름으로 맞췄지만 선거인수·투표수가 둘 다 공식과 다르면, 숫자로 하나뿐인 다른 투표구가 있을 때 그쪽으로 바꿈(라벨 번호 오기)
ref = o.set_index(["sido", "dist", "tg"])[["off_elec", "off_cast"]]
for i in t.index[t["method"].isin(["exact", "normalized", "fuzzy_name"])]:
    r = t.loc[i]
    e, c0 = ref.loc[(r.sido, r.dist, r.tg)]
    if pd.isna(r.electorate) or (r.electorate == e) or (r.ballots_cast == c0):
        continue
    c = og.get_group((r.sido, r.dist))
    num = c[(c.off_elec == r.electorate) & (c.off_cast == r.ballots_cast)]
    if len(num) == 1 and num.tg.iloc[0] != r.tg:
        t.at[i, "tg"], t.at[i, "method"] = num.tg.iloc[0], "numbers_override"

# 투표구 단위 합계와 공식 비교
t = t.merge(o[["sido", "dist", "tg", "off_type", "off_C", "off_D", "off_X", "off_inv", "off_elec", "off_cast"]],
            on=["sido", "dist", "tg"], how="left")
t["pages_in_precinct"] = t.groupby(["sido", "dist", "tg"])["filename"].transform("size")
grp = t.groupby(["sido", "dist", "tg"])
t["sumC"], t["sumD"] = grp["박근혜_total"].transform("sum"), grp["문재인_total"].transform("sum")
matched = t["method"] != "unmatched"
t["precinct_ok"] = matched & (t.sumC == t.off_C) & (t.sumD == t.off_D)
t["sum_cast"] = grp["ballots_cast"].transform("sum")
t["cast_ok"] = t.sum_cast == t.off_cast   # 쪽 투표수 합 = 공식 투표수: 투표구 전체를 덮는 쪽
# 보정 조건: 선거일 투표구, 쪽 하나, 그 쪽이 투표구 전체를 덮음(투표수 일치), 운영부 값이 공식 득표를 넘지 않음
t["fix"] = (matched & ~t.precinct_ok & (t.pages_in_precinct == 1) & t.cast_ok & (t.off_type == "선거일")
            & (t["박근혜_sorter"] <= t.off_C) & (t["문재인_sorter"] <= t.off_D))
t["C_rc_fixed"] = np.where(t.fix, (t.off_C - t["박근혜_sorter"]).clip(lower=0), t["박근혜_unclass"])
t["D_rc_fixed"] = np.where(t.fix, (t.off_D - t["문재인_sorter"]).clip(lower=0), t["문재인_unclass"])
t["vote_type"] = t["off_type"].fillna("선거일")
out = t[["image_path", "filename", "sido", "dist", "precinct_label", "tg", "method", "vote_type", "pages_in_precinct",
         "precinct_ok", "cast_ok", "fix", "박근혜_unclass", "문재인_unclass", "C_rc_fixed", "D_rc_fixed",
         "electorate", "ballots_cast", "off_elec", "off_cast", "off_C", "off_D"]]
out.to_csv(DER / "k18_precinct_match.csv", index=False, encoding="utf-8-sig")
print("쪽", len(t), "| 방법별", t["method"].value_counts().to_dict())
print("투표 종류", t["vote_type"].value_counts().to_dict())
mt = t[matched]
pr = mt.drop_duplicates(["sido", "dist", "tg"])
print(f"맞춘 투표구 {len(pr):,} / 공식 계와 어긋난 투표구 {int((~pr.precinct_ok).sum()):,} ({(~pr.precinct_ok).mean():.1%})"
      f" / 보정한 쪽 {int(t.fix.sum()):,} / 어긋났지만 보정하지 않은 쪽 {int((matched & ~t.precinct_ok & ~t.fix).sum())}")
print("이름으로 맞춘 쪽의 선거인수 일치율", round(((mt.electorate == mt.off_elec) | mt.electorate.isna())[mt.method != "numbers"].mean(), 4))
