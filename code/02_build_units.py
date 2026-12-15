"""2단계: 네 선거의 원자료를 하나의 '개표단위' 표로 통일한다.

개표단위 = 개표상황표 1장(투표구 x 투표 종류). 각 단위에 대해
  C = 보수 정당 후보(18 박근혜, 19 홍준표, 20 윤석열, 21 김문수)
  D = 민주당 후보(18 문재인, 19 문재인, 20 이재명, 21 이재명)
  X = 세 번째 후보(19 안철수, 20 심상정, 21 이준석; 18은 기타 후보 합)
의 분류표(cl)와 미분류/재확인대상표(rc)를 둔다.
  18·19대 '미분류' = 분류기가 후보별로 분류하지 못한 투표지
  20·21대 '재확인대상' = 최종 득표 - 분류된 투표지 (개표상황표 인쇄·손글씨 열)
출력: data/derived/units.csv
사용법: python3 -I code/02_build_units.py <repo_root>
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
RAW, DER = ROOT / "data/raw", ROOT / "data/derived"
DER.mkdir(parents=True, exist_ok=True)

SIDO = {  # 시도 이름 통일(약칭·옛 이름 -> 두 글자)
    "서울": "서울", "부산": "부산", "대구": "대구", "인천": "인천", "광주": "광주", "대전": "대전",
    "울산": "울산", "세종": "세종", "경기": "경기", "강원": "강원", "충청북": "충북", "충북": "충북",
    "충청남": "충남", "충남": "충남", "전라북": "전북", "전북": "전북", "전라남": "전남", "전남": "전남",
    "경상북": "경북", "경북": "경북", "경상남": "경남", "경남": "경남", "제주": "제주",
}
REGION_EN = {"seoul": "서울", "busan": "부산", "daegu": "대구", "incheon": "인천", "gwangju": "광주",
             "daejeon": "대전", "ulsan": "울산", "sejong": "세종", "gyeonggi": "경기", "gangwon": "강원",
             "chungbuk": "충북", "chungnam": "충남", "jeonbuk": "전북", "jeonnam": "전남",
             "gyeongbuk": "경북", "gyeongnam": "경남", "jeju": "제주"}


def norm_sido(s):
    s = str(s)
    for k, v in SIDO.items():
        if s.startswith(k):
            return v
    return s


def vote_type(label):
    """개표상황표 투표구 라벨 -> 투표 종류. OCR 오독(제3두, 제2토)도 선거일로 본다."""
    if not isinstance(label, str) or not label.strip():
        return "미상"
    if "관내" in label:
        return "관내사전"
    if "관외" in label or "권외" in label:
        return "관외사전"
    if "거소" in label or "선상" in label:
        return "거소선상"
    if "재외" in label:
        return "재외"
    if "잘못" in label or "투입" in label:
        return "잘못투입"
    if re.search(r"제\s*\d+\s*[투두토루부]", label) or re.fullmatch(r"\d+\s*투", label):
        return "선거일"
    return "미상"


COLS = ["election", "sido", "sigungu", "emd", "unit", "vote_type",
        "C_cl", "D_cl", "X_cl", "O_cl", "C_rc", "D_rc", "X_rc", "O_rc", "inv_rc",
        "source", "quality", "page_id"]

# ---------- 18대: 개표상황표 전사본(개표단위) + 공식 구시군 자료(민감도용 18d) ----------
# 전사본: k18-archive/originals 개표상황표 12,586장 중 분류기 양식, 등급 A/A-repaired만 주 분석.
# 분류·미분류는 02a_k18_match_official.py의 보정값(분류기 열 검증 뒤 공식 득표 − 운영부 또는 확인값)을 쓴다.
# 경남·제주 전체와 경북 6곳, 인천 강화군, 충북 보은군은 개표상황표가 없어 219개 구시군만 덮는다(03_verify V1b).
t = pd.read_csv(RAW / "k18_units_transcription.csv", encoding="utf-8-sig", low_memory=False)
t = t[(t["form"] == "classifier") & t["grade"].isin(["A", "A-repaired"])].copy()
# 02a 결과: 공식 투표구에 맞춘 쪽의 투표 종류와, 공식 계와 어긋난 단일 쪽 투표구의 미분류 보정값(03_verify V1c)
mt = pd.read_csv(DER / "k18_precinct_match.csv", encoding="utf-8-sig")[["image_path", "vote_type", "fix", "C_cl_fixed", "D_cl_fixed", "C_rc_fixed", "D_rc_fixed"]]
t = t.merge(mt, on="image_path", how="left", validate="one_to_one")
others18 = ["박종선", "김소연", "강지원", "김순자"]
u18 = pd.DataFrame({
    "election": 18, "sido": t["sido"].map(norm_sido), "sigungu": t["district_official"], "emd": "",
    "unit": t["precinct_label"].fillna(""), "vote_type": t["vote_type"].fillna("선거일"),
    "C_cl": t["C_cl_fixed"], "D_cl": t["D_cl_fixed"],
    "X_cl": t[[f"{c}_sorter" for c in others18]].sum(axis=1), "O_cl": 0,
    "C_rc": t["C_rc_fixed"], "D_rc": t["D_rc_fixed"],
    "X_rc": t[[f"{c}_unclass" for c in others18]].sum(axis=1), "O_rc": 0,
    "inv_rc": t["invalid"], "source": "k18 tally-sheet transcription", "quality": np.where(t["fix"] == True, t["grade"] + "+official-fix", t["grade"]),
    "page_id": t["image_path"],
})
d = pd.read_csv(RAW / "k18-archive_data.csv")
u18d = pd.DataFrame({
    "election": "18d", "sido": d["시도명"].map(norm_sido), "sigungu": d["구시군명"], "emd": "",
    "unit": d["구시군명"], "vote_type": "분류기개표(구시군)",
    "C_cl": d["분류_박근혜"], "D_cl": d["분류_문재인"], "X_cl": d["분류_기타후보"], "O_cl": 0,
    "C_rc": d["미분류_박근혜"], "D_rc": d["미분류_문재인"], "X_rc": d["미분류_기타후보"], "O_rc": 0,
    "inv_rc": d["미분류_무효"], "source": "k18 data.csv (official district)", "quality": "official", "page_id": "",
})

# ---------- 19대: 투표구(선거일) + 관내사전·관외사전·재외 단위 ----------
d = pd.read_csv(RAW / "k19-archive_data.csv", low_memory=False)
keep = (d["행구분"] == "투표구") | d["종류"].isin(["관내사전", "관외사전", "재외"])
d = d[keep].copy()
# 미분류 열의 빈칸은 0표다(빈칸을 0으로 채우면 모든 행에서 분류+미분류=계가 성립함; 03_verify.py V2)
num_cols = [c for c in d.columns if c.startswith(("분류_", "미분류_", "계_"))]
d[num_cols] = d[num_cols].fillna(0)
vt19 = d["종류"].map({"일반": "선거일", "관내사전": "관내사전", "관외사전": "관외사전", "재외": "재외"})
u19 = pd.DataFrame({
    "election": 19, "sido": d["시도"].map(norm_sido), "sigungu": d["구시군"], "emd": d["읍면동"].fillna(""),
    "unit": d["읍면동"].fillna("") + " " + d["투표구"].fillna("").astype(str), "vote_type": vt19,
    "C_cl": d["분류_홍준표"], "D_cl": d["분류_문재인"], "X_cl": d["분류_안철수"],
    "O_cl": d[["분류_유승민", "분류_심상정", "분류_기타"]].sum(axis=1),
    "C_rc": d["미분류_홍준표"], "D_rc": d["미분류_문재인"], "X_rc": d["미분류_안철수"],
    "O_rc": d[["미분류_유승민", "미분류_심상정", "미분류_기타"]].sum(axis=1),
    "inv_rc": d["미분류_무효"], "source": "k19 data.csv", "quality": "official", "page_id": "",
})


# ---------- 20·21대: 개표상황표 기계 판독값(Gemini 최종값) ----------
def from_digitization(path, e, C, D, X, others):
    d = pd.read_csv(path, encoding="utf-8-sig", low_memory=False)
    num = lambda c: pd.to_numeric(d[c], errors="coerce")
    cl = {k: num(f"g_cl_{k}") for k in [C, D, X] + others}
    rc = {k: num(f"g_rc_{k}") for k in [C, D, X] + others}
    fn = {k: num(f"g_fn_{k}") for k in [C, D, X] + others}
    # 품질 등급: A = ok/ok_reread + 산술 제약 통과 + 4개 핵심 열 재계산(cl+rc=fn) 통과
    arith = np.ones(len(d), bool)
    for k in [C, D, X]:
        arith &= (cl[k] + rc[k] == fn[k]).fillna(False).to_numpy()
        arith &= (cl[k] >= 0).fillna(False).to_numpy() & (rc[k] >= 0).fillna(False).to_numpy()
    ok = d["status"].isin(["ok", "ok_reread"]).to_numpy() & (d["constraint_pass"] == 1).to_numpy()
    q = np.where(ok & arith, "A", "B")
    q = np.where(ok & arith & (d["nec_agree"] == 1).to_numpy(), "A+nec", q)
    return pd.DataFrame({
        "election": e, "sido": d["region"].map(REGION_EN), "sigungu": d["district"].astype(str),
        "emd": "", "unit": d["precinct"].fillna(""), "vote_type": d["precinct"].map(vote_type),
        "C_cl": cl[C], "D_cl": cl[D], "X_cl": cl[X], "O_cl": sum(cl[k].fillna(0) for k in others),
        "C_rc": rc[C], "D_rc": rc[D], "X_rc": rc[X], "O_rc": sum(rc[k].fillna(0) for k in others),
        "inv_rc": np.nan, "source": f"k{e} digitization.csv", "quality": q, "page_id": d["page_id"],
    })


u20 = from_digitization(RAW / "k20-tally-archive_results_digitization.csv", 20, "윤석열", "이재명", "심상정", ["허경영"])
u21m = from_digitization(RAW / "k21-tally-archive_results_digitization.csv", 21, "김문수", "이재명", "이준석", ["권영국", "송진호"])
u21m["election"] = "21m"  # 21대 기계 판독본(교차 검증용)

# ---------- 21대 주 자료: 검증 전사본(투표구명·구분 포함, 3중 검산 통과) ----------
r = pd.read_csv(RAW / "k21_precinct_classified_recheck.csv")
r = r[~r["구분"].astype(str).str.startswith("제외")].copy()
u21 = pd.DataFrame({
    "election": 21, "sido": r["시도명"].map(norm_sido), "sigungu": r["구시군명"], "emd": r["읍면동명"].fillna(""),
    "unit": r["읍면동명"].fillna("") + " " + r["투표구명"].fillna("").astype(str), "vote_type": r["구분"],
    "C_cl": r["분류_김문수"], "D_cl": r["분류_이재명"], "X_cl": r["분류_이준석"],
    "O_cl": r[["분류_권영국", "분류_송진호"]].sum(axis=1),
    "C_rc": r["재확인_김문수"], "D_rc": r["재확인_이재명"], "X_rc": r["재확인_이준석"],
    "O_rc": r[["재확인_권영국", "재확인_송진호"]].sum(axis=1),
    "inv_rc": np.nan, "source": "k21 recheck transcription", "quality": "A(transcribed)",
    "page_id": r["PDF쪽"].astype(str),
})

# 20·21대 기계 판독본: 같은 구시군에서 7개 숫자 열이 모두 같은 쪽은 중복 스캔으로 보고 첫 쪽만 남긴다.
# (예: 20대 서초구는 같은 파일이 두 번 실려 공식 합계의 1.66배가 됨; 03_verify.py V3)
for uu in (u20, u21m):
    key = ["sido", "sigungu", "C_cl", "D_cl", "X_cl", "C_rc", "D_rc", "X_rc", "O_cl"]
    big = (uu["C_cl"].fillna(0) + uu["D_cl"].fillna(0)) > 20
    uu["dup"] = uu.duplicated(key, keep="first") & big
    print(f"{uu['election'].iloc[0]} 중복 스캔으로 제외한 쪽: {int(uu['dup'].sum())}")
u20 = u20[~u20.pop("dup")]
u21m = u21m[~u21m.pop("dup")]
units = pd.concat([u18, u18d, u19, u20, u21, u21m], ignore_index=True)[COLS]
units["sido"] = units["sido"].map(norm_sido)
units.to_csv(DER / "units.csv", index=False, encoding="utf-8-sig")
print(units.groupby(["election", "vote_type"]).size().unstack(fill_value=0).to_string())
print(units.groupby(["election", "quality"]).size().unstack(fill_value=0).to_string())
