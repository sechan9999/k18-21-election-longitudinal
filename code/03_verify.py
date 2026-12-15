"""3단계: 원자료 검증. 모든 분석 수치의 출발점이 되는 파일을 공식 결과와 내부 산술로 대조한다.

V1  18대: 파일 합계 = 공식 득표, 후보별 분류+미분류+수개표 = 계, 구시군별 계 = 공식 구시군 합계
V1c 18대 전사본: 공식 투표구별 결과와 쪽 단위 대조, 어긋난 칸 유형, 원본 상황표 대조 37장
V2  19대: 개표단위별 분류+미분류 = 계, 파일(분류기 개표분) 구시군 합계 대 공식 합계의 범위
V3  20대: 기계 판독 쪽의 산술 검산 등급, 등급 A 쪽이 덮는 공식 득표 비율(구시군별)
V4  21대: 검증 전사본의 산술 검산과 공식 구시군 합계 대조, 전사본 대 기계 판독본 쪽 단위 일치율
출력: verification/*.csv, verification/summary.txt
사용법: python3 -I code/03_verify.py <repo_root>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
RAW, DER, VER = ROOT / "data/raw", ROOT / "data/derived", ROOT / "verification"
VER.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / "code"))
lines = []


def log(s=""):
    print(s)
    lines.append(str(s))


def key(s):
    return str(s).replace(" ", "").replace("·", "")


SIDO2 = lambda s: next((v for k, v in [("서울", "서울"), ("부산", "부산"), ("대구", "대구"), ("인천", "인천"),
                                       ("광주", "광주"), ("대전", "대전"), ("울산", "울산"), ("세종", "세종"),
                                       ("경기", "경기"), ("강원", "강원"), ("충청북", "충북"), ("충북", "충북"),
                                       ("충청남", "충남"), ("충남", "충남"), ("전라북", "전북"), ("전북", "전북"),
                                       ("전라남", "전남"), ("전남", "전남"), ("경상북", "경북"), ("경북", "경북"),
                                       ("경상남", "경남"), ("경남", "경남"), ("제주", "제주")] if str(s).startswith(k)), s)


def official(e, ccol, dcol):
    f = RAW / (f"k{e}-tally-archive_results_results.csv" if e >= 20 else f"k{e}-archive_results_results.csv")
    r = pd.read_csv(f)
    nat = r[(r["시도"] == "전국")]
    if nat.empty:  # 20대 공식 파일에는 전국 행이 없어 시도 합계 행을 더한다
        nat = r[r["구시군"].astype(str).str.startswith("합계")].select_dtypes("number").sum().to_frame().T
    t = r[(r["읍면동"] == "합계") & ~r["구시군"].astype(str).str.startswith("합계")].copy()
    t["sido"] = t["시도"].map(SIDO2)
    t["k"] = t["sido"] + "|" + t["구시군"].map(key)
    return t.rename(columns={ccol: "C_off", dcol: "D_off", "투표수": "votes_off"})[["k", "sido", "구시군", "C_off", "D_off", "votes_off"]], nat


checks = []


def check(name, expected, observed, tol=0):
    ok = abs(float(expected) - float(observed)) <= tol
    checks.append({"check": name, "expected": expected, "observed": observed, "pass": ok})
    log(f"[{'PASS' if ok else 'FAIL'}] {name}: expected {expected:,} observed {observed:,}")


# ---------------- V1: 18대 ----------------
log("== V1 18대 분류기 운영결과(k18 data.csv, 251 구시군)")
d = pd.read_csv(RAW / "k18-archive_data.csv")
off18, nat18 = official(18, "새누리당 박근혜", "민주통합당 문재인")
check("18 file 계_박근혜 합 = 공식 전국 박근혜", int(nat18["새누리당 박근혜"].iloc[0]), int(d["계_박근혜"].sum()))
check("18 file 계_문재인 합 = 공식 전국 문재인", int(nat18["민주통합당 문재인"].iloc[0]), int(d["계_문재인"].sum()))
for c in ["박근혜", "문재인", "기타후보"]:
    bad = (d[f"분류_{c}"] + d[f"미분류_{c}"] + d[f"수개표_{c}"] != d[f"계_{c}"]).sum()
    check(f"18 구시군별 분류+미분류+수개표=계 ({c}) 불일치 행 수", 0, int(bad))
bad = (d["분류_계"] + d["미분류_계"] != d["분류기개표_계"]).sum()
check("18 구시군별 분류_계+미분류_계=분류기개표_계 불일치 행 수", 0, int(bad))
d["k"] = d["시도명"].map(SIDO2) + "|" + d["구시군명"].map(key)
m = d.merge(off18, on="k", how="left")
log(f"   공식 구시군 행과 이름 매칭: {m['C_off'].notna().sum()}/{len(m)}; 미매칭: {m.loc[m['C_off'].isna(),'k'].tolist()}")
mm = m[m["C_off"].notna()]
check("18 매칭 구시군에서 계_박근혜 = 공식 박근혜 불일치 행 수", 0, int((mm["계_박근혜"] != mm["C_off"]).sum()))
check("18 매칭 구시군에서 계_문재인 = 공식 문재인 불일치 행 수", 0, int((mm["계_문재인"] != mm["D_off"]).sum()))
log(f"   18대 분석 범위: 분류기 개표분 {d['분류기개표_계'].sum():,}표 / 총투표 {d['계_총투표수'].sum():,}표 "
    f"= {d['분류기개표_계'].sum()/d['계_총투표수'].sum():.4f} (나머지는 수개표: 부재자 등)")


# ---------------- V1b: 18대 개표상황표 전사본 ----------------
log("\n== V1b 18대 개표상황표 전사본(k18_units_transcription.csv, 12,586장)")
tr = pd.read_csv(RAW / "k18_units_transcription.csv", encoding="utf-8-sig", low_memory=False)
log("   양식: " + str(tr["form"].value_counts(dropna=False).to_dict()))
log("   등급: " + str(tr["grade"].value_counts(dropna=False).to_dict()))
log(f"   개표상황표 있는 구시군: {tr.groupby(['sido','district_official']).ngroups}곳 / 공식 251곳 "
    "(공식 219곳과 일치; 경남·제주 전체, 경북 6곳, 인천 강화군, 충북 보은군 없음)")
recon = pd.read_csv(VER / "v1b_k18_district_recon.csv", encoding="utf-8-sig")
mm = recon[recon["_merge"] == "both"]
for a, b in [("박근혜_sorter", "분류_박근혜"), ("문재인_sorter", "분류_문재인"),
             ("박근혜_unclass", "미분류_박근혜"), ("문재인_unclass", "미분류_문재인")]:
    dd = mm[a] - mm[b]
    log(f"   구시군 합계 대조 {a}: 정확 일치 {(dd == 0).sum()}/{len(mm)}곳, 합계 차이 {dd.sum():,.0f}")
hc = pd.read_csv(VER / "v6_k18_handcheck_sample30.csv", encoding="utf-8-sig")
log(f"   수작업 대조 표본 30장 240필드 정확도: {(hc['match'] == True).mean():.3f} "
    f"({int((hc['match'] == True).sum())}/240)")
checks.append({"check": "18 전사본 수작업 대조 필드 정확도", "expected": 1.0,
               "observed": round(float((hc['match'] == True).mean()), 4), "pass": None})

# ---------------- V1c: 18대 전사본 대 공식 투표구 결과 ----------------
log("\n== V1c 18대 전사본 대 선관위 투표구별 개표결과(02a_k18_match_official.py)")
mt = pd.read_csv(DER / "k18_precinct_match.csv", encoding="utf-8-sig")
tr18 = tr[(tr["form"] == "classifier") & tr["grade"].isin(["A", "A-repaired"])].merge(
    mt[["image_path", "tg", "method", "vote_type", "precinct_ok", "cast_ok", "fix", "pages_in_precinct", "off_C", "off_D", "off_cast"]],
    on="image_path", how="left", validate="one_to_one")
log("   투표구 맞추기 방법(쪽): " + str(mt["method"].value_counts().to_dict()))
log("   투표 종류(쪽): " + str(mt["vote_type"].value_counts().to_dict()))
mm18 = tr18[tr18.method != "unmatched"]
pr = mm18.drop_duplicates(["sido", "district_official", "tg"])
big = mm18.groupby(["sido", "district_official", "tg"]).apply(
    lambda g: max(abs(g["박근혜_total"].sum() - g.off_C.iloc[0]), abs(g["문재인_total"].sum() - g.off_D.iloc[0])), include_groups=False)
log(f"   맞춘 투표구 {len(pr):,}곳 중 후보 계가 공식과 다른 곳 {int((~pr.precinct_ok).sum()):,}곳 "
    f"({(~pr.precinct_ok).mean():.1%}), 10표 넘게 다른 곳 {int((big > 10).sum()):,}곳 ({(big > 10).mean():.1%})")
bad = mm18[~mm18.precinct_ok.astype(bool)]
log(f"   어긋난 쪽의 투표수 = 공식 투표수 비율: {(bad.ballots_cast == bad.off_cast).mean():.3f} (같은 투표구 문서임을 뜻함)")
log(f"   어긋난 쪽 {len(bad):,}장 중 미분류 보정 {int(bad.fix.sum()):,}장, 보정하지 않음 {int((~bad.fix.astype(bool)).sum()):,}장"
    f"(투표수 불일치·부재자·재외·여러 쪽 투표구: 쪽 누락이나 투표수 오독일 수 있어 전사값 유지)")
bad = bad[bad.fix.astype(bool)]


def _one_digit(a, b):
    a, b = str(int(a)), str(int(b))
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def _mtype(r):
    out = []
    for p, oc in [("박근혜", "off_C"), ("문재인", "off_D")]:
        s_, c_, u_, t_, O = r[f"{p}_sorter"], r[f"{p}_check"], r[f"{p}_unclass"], r[f"{p}_total"], r[oc]
        d_ = t_ - O
        if d_ == 0:
            continue
        if abs(d_) <= 2:
            out.append("1~2표")
        elif c_ != s_ and s_ + u_ == O:
            out.append("확인값 오독")
        elif O - s_ >= 0 and _one_digit(u_, O - s_):
            out.append("미분류 한 자리 오독")
        elif _one_digit(t_, O):
            out.append("계 한 자리 오독")
        elif O - s_ >= 0 and len(str(int(u_))) != len(str(int(O - s_))):
            out.append("미분류 자릿수 오독")
        else:
            out.append("기타")
    return ";".join(out)


b1 = bad.copy()
b1["type"] = b1.apply(_mtype, axis=1)
log("   어긋난 후보 칸 유형: " + str(b1["type"].str.split(";").explode().value_counts().to_dict()))
b1["C_rc_implied"], b1["D_rc_implied"] = b1.off_C - b1["박근혜_sorter"], b1.off_D - b1["문재인_sorter"]
log(f"   어긋난 쪽 미분류 전사값 대 공식 역산값: 박근혜 {int(b1['박근혜_unclass'].sum()):,} 대 {int(b1.C_rc_implied.sum()):,}, "
    f"문재인 {int(b1['문재인_unclass'].sum()):,} 대 {int(b1.D_rc_implied.sum()):,}")
log(f"   등급별 어긋난 쪽 비율: A {(~mm18[mm18.grade == 'A'].precinct_ok.astype(bool)).mean():.3f}, "
    f"A-repaired {(~mm18[mm18.grade == 'A-repaired'].precinct_ok.astype(bool)).mean():.3f}")
b1[["filename", "sido", "district_official", "precinct_label", "tg", "method", "grade", "type",
    "박근혜_sorter", "박근혜_check", "박근혜_unclass", "박근혜_total", "off_C", "C_rc_implied",
    "문재인_sorter", "문재인_check", "문재인_unclass", "문재인_total", "off_D", "D_rc_implied",
    "ballots_cast", "off_cast", "image_path"]].to_csv(VER / "v1c_k18_precinct_mismatch.csv", index=False, encoding="utf-8-sig")
img = pd.read_csv(VER / "v1e_k18_image_check.csv", encoding="utf-8-sig")
log(f"   원본 상황표 대조 {len(img)}장: 정정 반영 최종값 = 공식 {int(img.sheet_final_equals_official.sum())}장; "
    "원인 " + str(img.image_cause.value_counts().to_dict()))
checks.append({"check": "18 원본 상황표 대조에서 최종값=공식 비율", "expected": 1.0,
               "observed": round(float(img.sheet_final_equals_official.mean()), 4), "pass": bool(img.sheet_final_equals_official.all())})

# ---------------- V1f: 18대 보정 규칙의 원본 이미지 기준표 ----------------
log("\n== V1f 18대 보정 규칙 대 원본 상황표 이미지 판독(verification/v1f_k18_image_reference.csv)")
ref = pd.read_csv(VER / "v1f_k18_image_reference.csv", encoding="utf-8-sig")
for smp, g in ref.groupby("sample"):
    for col, nm in [("v1_unclass", "종전 규칙"), ("v3_unclass", "고정 규칙")]:
        log(f"   {smp} {len(g)}칸 {nm}: 정답 {int((g[col] == g.truth_unclass).sum())}칸, "
            f"오차 합 {int((g[col] - g.truth_unclass).abs().sum())}표")
log("   판독 근거: 행별 확인 + 미분류 = 계, 유효투표수 계 행의 열 합계. design은 규칙 설계용, holdout은 규칙 고정 뒤 무작위 추출")
checks.append({"check": "18 고정 규칙 검증 표본 정답 비율", "expected": None,
               "observed": round(float((ref[ref["sample"] == "holdout"].v3_unclass == ref[ref["sample"] == "holdout"].truth_unclass).mean()), 4), "pass": None})

# ---------------- V2: 19대 ----------------
log("\n== V2 19대 분류기 운영내역(k19 data.csv)")
d = pd.read_csv(RAW / "k19-archive_data.csv", low_memory=False)
u = d[(d["행구분"] == "투표구") | d["종류"].isin(["관내사전", "관외사전", "재외"])].copy()
nc = [c for c in u.columns if c.startswith(("분류_", "미분류_", "계_"))]
log(f"   빈칸 셀 수(분류·미분류·계 열): {int(u[nc].isna().sum().sum())} -> 0표로 채움")
u[nc] = u[nc].fillna(0)
for c in ["문재인", "홍준표", "안철수", "유승민", "심상정"]:
    bad = (u[f"분류_{c}"] + u[f"미분류_{c}"] != u[f"계_{c}"]).sum()
    check(f"19 개표단위별 분류+미분류=계 ({c}) 불일치 행 수", 0, int(bad))
badrows = u[(u["분류_홍준표"] + u["미분류_홍준표"] != u["계_홍준표"]) | (u["분류_문재인"] + u["미분류_문재인"] != u["계_문재인"]) | (u["분류_안철수"] + u["미분류_안철수"] != u["계_안철수"])]
badrows.to_csv(VER / "v2_k19_row_arith_mismatch.csv", index=False, encoding="utf-8-sig")
log(f"   산술 불일치 개표단위 {len(badrows)}행을 v2_k19_row_arith_mismatch.csv에 기록(분석에서는 원자료 그대로 쓰고 민감도 분석에서 제외)")
sub = d[(d["행구분"] == "구시군소계") & d["종류"].isna()]
agg = u.groupby(["시도", "구시군"])[["계_문재인", "계_홍준표"]].sum()
cmp_ = sub.set_index(["시도", "구시군"])[["계_문재인", "계_홍준표"]].join(agg, rsuffix="_units", how="left")
diff = (cmp_["계_문재인"] - cmp_["계_문재인_units"]).abs()
log(f"   구시군 소계 {len(cmp_)}행 중 개표단위 합과 문재인 계가 다른 행: {(diff > 0).sum()} (최대 차이 {diff.max():,.0f})")
checks.append({"check": "19 구시군소계 = 개표단위 합(문재인) 다른 행 수", "expected": 0, "observed": int((diff > 0).sum()), "pass": bool((diff > 0).sum() == 0)})
off19, nat19 = official(19, "더불어민주당 문재인", "자유한국당 홍준표")
nat_file = u["계_문재인"].sum()
log(f"   19대 파일 문재인 합 {nat_file:,} / 공식 {int(nat19['더불어민주당 문재인'].iloc[0]):,} "
    f"= {nat_file/nat19['더불어민주당 문재인'].iloc[0]:.4f} (파일 범위: 분류기 개표분. 거소·선상·일부 수개표 제외)")
cmp_.reset_index().to_csv(VER / "v2_k19_subtotal_vs_units.csv", index=False, encoding="utf-8-sig")

# ---------------- V3/V4: 20·21대 ----------------
units = pd.read_csv(DER / "units.csv", low_memory=False)
for e, ccol, dcol in [(20, "윤석열", "이재명"), (21, "국민의힘 김문수", "더불어민주당 이재명")]:
    log(f"\n== V{3 if e == 20 else 4} {e}대")
    off, nat = official(e, ccol, dcol)
    ue = units[units["election"].astype(str) == str(e)].copy()
    if e == 20:
        log("   쪽 품질 등급: " + str(ue["quality"].value_counts().to_dict()))
        ue = ue[ue["quality"].isin(["A", "A+nec"])]
    else:
        for c in ["C", "D", "X"]:
            bad = ((ue[f"{c}_cl"] < 0) | (ue[f"{c}_rc"] < 0)).sum()
            check(f"21 전사본 음수 값 행 수 ({c})", 0, int(bad))
    ue["k"] = ue["sido"] + "|" + ue["sigungu"].map(key)
    g = ue.groupby("k")[["C_cl", "C_rc", "D_cl", "D_rc"]].sum()
    g["C_fn"], g["D_fn"] = g["C_cl"] + g["C_rc"], g["D_cl"] + g["D_rc"]
    cov = off.set_index("k").join(g, how="left")
    cov["cover_C"] = cov["C_fn"] / cov["C_off"]
    cov["cover_D"] = cov["D_fn"] / cov["D_off"]
    cov.reset_index().to_csv(VER / f"v_k{e}_district_coverage.csv", index=False, encoding="utf-8-sig")
    tot = (g["C_fn"].sum() + g["D_fn"].sum()) / (nat[ccol].iloc[0] + nat[dcol].iloc[0])
    log(f"   공식 구시군 {len(off)}곳 중 자료가 있는 곳 {cov['C_fn'].notna().sum()}곳; "
        f"분석 자료가 덮는 두 후보 공식 득표 비율 {tot:.4f}")
    log(f"   구시군별 덮는 비율(C) 사분위: {cov['cover_C'].quantile([.1,.25,.5,.75,.9]).round(3).to_dict()}")
    over = cov[cov["cover_C"] > 1.005]
    log(f"   공식 합계를 0.5% 넘게 초과한 구시군 {len(over)}곳(중복 스캔 또는 구시군 라벨 오류 후보)")
    checks.append({"check": f"{e} 두 후보 공식 득표 대비 분석 자료 범위", "expected": 1.0, "observed": round(tot, 4), "pass": None})

# 21대 전사본 대 기계 판독본: 같은 구시군·같은 쪽
t = units[units["election"].astype(str) == "21"].copy()
mch = units[units["election"].astype(str) == "21m"].copy()
mch["page"] = mch["page_id"].str.extract(r"_p(\d+)$")[0].astype(float)
t["page"] = pd.to_numeric(t["page_id"], errors="coerce")
for x in (t, mch):
    x["k"] = x["sido"] + "|" + x["sigungu"].map(key)
j = t.merge(mch, on=["k", "page"], suffixes=("_t", "_m"))
cols = ["C_cl", "D_cl", "C_rc", "D_rc"]
eq = pd.concat([(j[f"{c}_t"] == j[f"{c}_m"]) for c in cols], axis=1)
log(f"\n== V4b 21대 전사본 대 기계 판독본(구시군+쪽 번호로 대조): 대조 {len(j):,}쪽")
log(f"   4개 핵심 열 모두 일치 {eq.all(axis=1).mean():.4f}; 열별 일치 " + ", ".join(f"{c} {eq[i].mean():.4f}" for i, c in enumerate(cols)))
for qq in ["A+nec", "A", "B"]:
    s = j["quality_m"] == qq
    log(f"   기계 판독 등급 {qq}: {s.sum():,}쪽, 4열 모두 일치 {eq[s].all(axis=1).mean():.4f}")
j.assign(all_equal=eq.all(axis=1))[["k", "page", "unit_t", "unit_m", "quality_m", "all_equal"] + [f"{c}_{s}" for c in cols for s in "tm"]] \
    .to_csv(VER / "v4b_k21_transcription_vs_machine.csv", index=False, encoding="utf-8-sig")

pd.DataFrame(checks).to_csv(VER / "checks.csv", index=False, encoding="utf-8-sig")
(VER / "summary.txt").write_text("\n".join(lines), encoding="utf-8")
