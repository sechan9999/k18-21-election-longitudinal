"""4단계: 종단 분석. 같은 정의(K = 미분류 쪽 C/D 비 ÷ 분류 쪽 C/D 비)를 네 선거에 똑같이 적용한다.

추정량
  K_agg  전국 합산 K. 모든 단위의 표를 먼저 더한 뒤 한 번 계산(튜토리얼 4절 방식)
  K_MH   개표단위 안 비교(Mantel-Haenszel 공통 오즈비). 같은 개표상황표 안에서 C표와 D표의 미분류 오즈를 비교
         -> 지역 구성 차이(예: 보수 우세 지역일수록 미분류율이 높은 현상)를 걸러낸 값
  tau    구시군별 K의 실제 흩어짐(DerSimonian-Laird 무작위효과 표준편차, log 척도)
  I2     구시군별 K의 흩어짐 중 표본 잡음이 아닌 실제 이질성 비율
출력: results/*.csv
사용법: python3 -I code/04_analysis.py <repo_root>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
DER, RES = ROOT / "data/derived", ROOT / "results"
RES.mkdir(exist_ok=True)
u = pd.read_csv(DER / "units.csv", low_memory=False)
u["election"] = u["election"].astype(str)
for c in ["C_cl", "D_cl", "X_cl", "O_cl", "C_rc", "D_rc", "X_rc", "O_rc"]:
    u[c] = pd.to_numeric(u[c], errors="coerce").fillna(0)
# 분석 표본: 18·19 공식 자료 전부, 20 기계 판독 등급 A 이상, 21 검증 전사본. 21m은 교차 검증용.
u = u[(u["election"].isin(["18", "18d", "19", "21"])) | (u["quality"].isin(["A", "A+nec", "A-repaired"]))].copy()
LABEL = {"18": "18대(2012)", "18d": "18대 공식 구시군(민감도)", "19": "19대(2017)", "20": "20대(2022)", "21": "21대(2025)", "21m": "21대 기계판독(교차검증)"}
WIN = {"18": "C", "18d": "C", "19": "D", "20": "C", "21": "D", "21m": "D"}


def mh(a, b, c, d):
    """a=C_rc b=C_cl c=D_rc d=D_cl. Mantel-Haenszel OR와 Robins-Breslow-Greenland 95% 구간."""
    n = a + b + c + d
    m = n > 0
    a, b, c, d, n = a[m], b[m], c[m], d[m], n[m]
    R, S = a * d / n, b * c / n
    P, Q = (a + d) / n, (b + c) / n
    sR, sS = R.sum(), S.sum()
    if sR == 0 or sS == 0:
        return np.nan, np.nan, np.nan
    v = (P * R).sum() / (2 * sR ** 2) + (P * S + Q * R).sum() / (2 * sR * sS) + (Q * S).sum() / (2 * sS ** 2)
    lo = np.log(sR / sS)
    return np.exp(lo), np.exp(lo - 1.96 * np.sqrt(v)), np.exp(lo + 1.96 * np.sqrt(v))


def dl(y, v):
    """DerSimonian-Laird: 구시군별 log K의 무작위효과 요약."""
    w = 1 / v
    ybar = (w * y).sum() / w.sum()
    Q = (w * (y - ybar) ** 2).sum()
    df = len(y) - 1
    t2 = max(0.0, (Q - df) / (w.sum() - (w ** 2).sum() / w.sum()))
    ws = 1 / (v + t2)
    mu = (ws * y).sum() / ws.sum()
    return dict(k_districts=len(y), K_RE=np.exp(mu), tau=np.sqrt(t2), I2=max(0, (Q - df) / Q) if Q > 0 else 0,
                PI95_lo=np.exp(mu - 1.96 * np.sqrt(t2)), PI95_hi=np.exp(mu + 1.96 * np.sqrt(t2)), Q=Q, df=df)


def district_logk(g, num="C", den="D"):
    a = g.groupby(["sido", "sigungu"])[[f"{num}_rc", f"{num}_cl", f"{den}_rc", f"{den}_cl"]].sum()
    a = a[(a > 0).all(axis=1)]
    y = np.log(a[f"{num}_rc"] * a[f"{den}_cl"] / (a[f"{num}_cl"] * a[f"{den}_rc"]))
    v = 1 / a[f"{num}_rc"] + 1 / a[f"{num}_cl"] + 1 / a[f"{den}_rc"] + 1 / a[f"{den}_cl"]
    return a.assign(y=y, v=v)


def summarize(g, e, vt):
    s = g[["C_cl", "D_cl", "X_cl", "O_cl", "C_rc", "D_rc", "X_rc", "O_rc"]].sum()
    tot_cl, tot_rc = s[["C_cl", "D_cl", "X_cl", "O_cl"]].sum(), s[["C_rc", "D_rc", "X_rc", "O_rc"]].sum()
    row = dict(election=e, label=LABEL[e], vote_type=vt, units=len(g), ballots=tot_cl + tot_rc,
               unclassified_rate=tot_rc / (tot_cl + tot_rc),
               u_C=s.C_rc / (s.C_rc + s.C_cl), u_D=s.D_rc / (s.D_rc + s.D_cl),
               u_X=s.X_rc / (s.X_rc + s.X_cl) if s.X_rc + s.X_cl > 0 else np.nan,
               R1=s.C_cl / (s.C_cl + s.D_cl), R2=s.C_rc / (s.C_rc + s.D_rc),
               K_agg=(s.C_rc / s.D_rc) / (s.C_cl / s.D_cl), winner=WIN[e])
    row["K_MH"], row["K_MH_lo"], row["K_MH_hi"] = mh(g.C_rc.values, g.C_cl.values, g.D_rc.values, g.D_cl.values)
    row["KX_MH"], row["KX_MH_lo"], row["KX_MH_hi"] = mh(g.X_rc.values, g.X_cl.values, g.D_rc.values, g.D_cl.values)
    row["K_agg_over_K_MH"] = row["K_agg"] / row["K_MH"]
    # 18대 구시군 분포는 전사본이 덮지 못하는 구시군이 있어 공식 구시군 자료(18d)로 계산
    dlk = district_logk(u[u.election == "18d"]) if e == "18" else district_logk(g)
    if len(dlk) > 10:
        row.update(dl(dlk.y.values, dlk.v.values))
        row["K_district_median"] = float(np.exp(dlk.y.median()))
    return row


rows = []
for e, g in u.groupby("election"):
    rows.append(summarize(g, e, "전체"))
    for vt, gg in g.groupby("vote_type"):
        if len(gg) >= 20 and vt not in ("미상",):
            rows.append(summarize(gg, e, vt))
tab = pd.DataFrame(rows)
tab.to_csv(RES / "k_by_election_votetype.csv", index=False, encoding="utf-8-sig")
pd.set_option("display.width", 250)
show = ["label", "vote_type", "units", "ballots", "unclassified_rate", "u_C", "u_D", "u_X", "K_agg", "K_MH", "K_MH_lo",
        "K_MH_hi", "KX_MH", "K_RE", "tau", "I2", "PI95_lo", "PI95_hi", "K_district_median"]
print(tab[show].round(4).to_string())

# ---------- 민감도: 20대 자료 품질 등급, 19대 소계 불일치 구시군 제외 ----------
sens = []
full = pd.read_csv(DER / "units.csv", low_memory=False)
full["election"] = full["election"].astype(str)
for c in ["C_cl", "D_cl", "X_cl", "O_cl", "C_rc", "D_rc", "X_rc", "O_rc"]:
    full[c] = pd.to_numeric(full[c], errors="coerce").fillna(0)
_cov = pd.read_csv(ROOT / "verification" / "v_k20_district_coverage.csv")
OVER20 = set((_cov.sido + "|" + _cov["구시군"])[(_cov.cover_C > 1.005) | (_cov.cover_D > 1.005)])
# 18대 보정 전 전사값과 공식 계 일치 투표구만(02a 결과)
_m18 = pd.read_csv(DER / "k18_precinct_match.csv", encoding="utf-8-sig").set_index("image_path")
_g18 = full[full.election == "18"].copy()
_raw18 = _g18.assign(C_rc=_g18.page_id.map(_m18["박근혜_unclass"]).values, D_rc=_g18.page_id.map(_m18["문재인_unclass"]).values)
cases = {
    "18 개표단위 등급 A 이상, 공식 투표구 대조 보정(주 분석)": _g18,
    "18 보정 전 전사값(종전 주 분석)": _raw18,
    "18 공식 투표구 계와 일치한 쪽만": _g18[_g18.page_id.map(_m18["precinct_ok"]) == True],
    "18 선거일 투표구만(부재자·재외 제외)": _g18[_g18.vote_type == "선거일"],
    "18 공식 구시군 층화(종전 방식)": full[full.election == "18d"],
    "20 등급 A 이상(주 분석)": full[(full.election == "20") & full.quality.isin(["A", "A+nec"])],
    "20 등급 A+선관위 일치만": full[(full.election == "20") & (full.quality == "A+nec")],
    "20 등급 B 포함 전체": full[full.election == "20"],
    "21 검증 전사본(주 분석)": full[full.election == "21"],
    "21 기계판독 등급 A 이상": full[(full.election == "21m") & full.quality.isin(["A", "A+nec"])],
    "21 기계판독 등급 A+선관위 일치만": full[(full.election == "21m") & (full.quality == "A+nec")],
    "20 등급 A 이상, 공식 득표 0.5% 초과 11개 구시군 제외": full[(full.election == "20") & full.quality.isin(["A", "A+nec"])
        & ~(full.sido + "|" + full.sigungu).isin(OVER20)],
    "19 전체(주 분석)": full[full.election == "19"],
    "19 소계 불일치 5개 구시군 제외": full[(full.election == "19") & ~full.sigungu.isin(["송파구", "청주시상당구", "영동군", "증평군", "봉화군"])],
}
for name, g in cases.items():
    k, lo, hi = mh(g.C_rc.values, g.C_cl.values, g.D_rc.values, g.D_cl.values)
    s = g[["C_rc", "C_cl", "D_rc", "D_cl"]].sum()
    sens.append(dict(case=name, units=len(g), K_MH=k, lo=lo, hi=hi, K_agg=(s.C_rc / s.D_rc) / (s.C_cl / s.D_cl)))
sens = pd.DataFrame(sens)
sens.to_csv(RES / "sensitivity.csv", index=False, encoding="utf-8-sig")
print("\n", sens.round(4).to_string())

# ---------- 구시군 메타회귀: log K를 무엇이 설명하는가 ----------
# 공변량: R1(분류표 C 비율), 미분류율, 60세 이상 투표자 비율(18대 자료의 2012년 값을 대리 지표로 사용)
age = pd.read_csv(ROOT / "data/raw/k18-archive_data.csv")[["시도명", "구시군명", "60대이상", "50대", "20대", "30대"]]
age["key"] = age["구시군명"].str.replace(" ", "")
reg = []
for e in ["18", "19", "20", "21"]:
    g = u[(u.election == ("18d" if e == "18" else e))]  # 18대 구시군 분석은 공식 완전 자료
    a = district_logk(g).reset_index()
    tot = g.groupby(["sido", "sigungu"])[["C_cl", "D_cl", "X_cl", "O_cl", "C_rc", "D_rc", "X_rc", "O_rc"]].sum().reset_index()
    a = a.merge(tot[["sido", "sigungu", "X_cl", "O_cl", "X_rc", "O_rc"]], on=["sido", "sigungu"])
    a["R1"] = a.C_cl / (a.C_cl + a.D_cl)
    a["U"] = (a.C_rc + a.D_rc + a.X_rc + a.O_rc) / (a.C_rc + a.D_rc + a.X_rc + a.O_rc + a.C_cl + a.D_cl + a.X_cl + a.O_cl)
    a["key"] = a["sigungu"].astype(str).str.replace(" ", "")
    a = a.merge(age, left_on=["sido", "key"], right_on=["시도명", "key"], how="left")
    a["election"] = e
    reg.append(a)
reg = pd.concat(reg, ignore_index=True)
reg.to_csv(RES / "district_logk.csv", index=False, encoding="utf-8-sig")
print("\n나이 대리 지표 매칭률:", reg.groupby("election")["60대이상"].apply(lambda s: round(s.notna().mean(), 3)).to_dict())
mr = []
for e, g in reg.dropna(subset=["60대이상"]).groupby("election"):
    t2 = dl(g.y.values, g.v.values)["tau"] ** 2
    X = pd.DataFrame({"older60": g["60대이상"] / 100, "R1": g.R1, "U": g.U})
    X = (X - X.mean()) / X.std()
    fit = sm.WLS(g.y, sm.add_constant(X), weights=1 / (g.v + t2)).fit(cov_type="HC3")
    t2_res = max(0, ((fit.resid ** 2) * (1 / (g.v + t2))).sum() - (len(g) - 4))
    for name in fit.params.index:
        mr.append(dict(election=e, term=name, coef=fit.params[name], se=fit.bse[name], p=fit.pvalues[name], n=len(g),
                       R2_w=fit.rsquared))
mr = pd.DataFrame(mr)
mr.to_csv(RES / "meta_regression.csv", index=False, encoding="utf-8-sig")
print("\n메타회귀(표준화 계수, log K 척도):\n", mr.round(4).to_string())

# 상관: 선거 간 구시군 log K의 지속성
piv = reg.assign(k=reg.sido + "|" + reg.key).pivot_table(index="k", columns="election", values="y")
print("\n선거 간 구시군 log K 상관(피어슨):\n", piv.corr().round(3).to_string())
piv.corr().to_csv(RES / "district_logk_corr.csv", encoding="utf-8-sig")
print("\n선거 간 구시군 log K 상관(스피어만):\n", piv.corr(method="spearman").round(3).to_string())
piv.corr(method="spearman").to_csv(RES / "district_logk_corr_spearman.csv", encoding="utf-8-sig")
print("쌍별 구시군 수:\n", piv.notna().astype(int).T.dot(piv.notna().astype(int)).to_string())

# ---------- 지역 블록별 K_MH ----------
BLOC = {"호남": ["광주", "전북", "전남"], "영남": ["대구", "경북", "부산", "울산", "경남"]}
reg = []
for e, g in u.groupby("election"):
    for name, m in [("호남", g.sido.isin(BLOC["호남"])), ("영남", g.sido.isin(BLOC["영남"])),
                    ("그 외", ~g.sido.isin(BLOC["호남"] + BLOC["영남"]))]:
        gg = g[m]
        k, lo, hi = mh(gg.C_rc.values, gg.C_cl.values, gg.D_rc.values, gg.D_cl.values)
        s2 = gg[["C_cl", "D_cl"]].sum()
        reg.append(dict(election=e, region=name, units=len(gg), R1=s2.C_cl / (s2.C_cl + s2.D_cl), K_MH=k, lo=lo, hi=hi))
reg = pd.DataFrame(reg)
reg.to_csv(RES / "k_by_region_bloc.csv", index=False, encoding="utf-8-sig")
print("\n", reg.round(3).to_string())

# ---------- 당선자 기준: 공식 최종 격차와 미분류 표의 당선자 순이득 ----------
# 순이득(단순 차) = 당선자 미분류 표 - 2위 후보 미분류 표
# 초과분 = Σ_i [W_rc,i - (W_rc,i + L_rc,i) · W_cl,i / (W_cl,i + L_cl,i)]
#        = 개표단위 안에서 분류된 표의 비율대로 미분류 표가 나뉘었을 때보다 당선자가 더 받은 표
OFF = {"18": ("k18-archive_results_results.csv", "새누리당 박근혜", "민주통합당 문재인"),
       "19": ("k19-archive_results_results.csv", "자유한국당 홍준표", "더불어민주당 문재인"),
       "20": ("k20-tally-archive_results_results.csv", "윤석열", "이재명"),
       "21": ("k21-tally-archive_results_results.csv", "국민의힘 김문수", "더불어민주당 이재명")}
NAME = {"18": ("박근혜", "문재인"), "19": ("홍준표", "문재인"), "20": ("윤석열", "이재명"), "21": ("김문수", "이재명")}
win = []
for e, (f, ccol, dcol) in OFF.items():
    r = pd.read_csv(ROOT / "data/raw" / f)
    nat = r[r["시도"] == "전국"]
    if nat.empty:
        nat = r[r["구시군"].astype(str).str.startswith("합계")]
    Coff, Doff = float(nat[ccol].sum()), float(nat[dcol].sum())
    g = u[u.election == e]
    # 18대 미분류 표·초과분·범위는 공식 전국 구시군 자료(18d), K는 전사본 개표단위
    gg = u[u.election == "18d"] if e == "18" else g
    W, L = ("C", "D") if Coff > Doff else ("D", "C")
    Woff, Loff = (Coff, Doff) if W == "C" else (Doff, Coff)
    k, lo, hi = mh(g.C_rc.values, g.C_cl.values, g.D_rc.values, g.D_cl.values)
    cl2 = gg[f"{W}_cl"] + gg[f"{L}_cl"]
    m = cl2 > 0
    excess = (gg[f"{W}_rc"] - (gg[f"{W}_rc"] + gg[f"{L}_rc"]) * gg[f"{W}_cl"] / cl2)[m].sum()
    cover = (gg[["C_cl", "C_rc", "D_cl", "D_rc"]].sum().sum()) / (Coff + Doff)
    wn, ln = (NAME[e][0], NAME[e][1]) if W == "C" else (NAME[e][1], NAME[e][0])
    win.append(dict(election=e, winner=wn, runner_up=ln, final_margin=Woff - Loff,
                    winner_rc=gg[f"{W}_rc"].sum(), runner_up_rc=gg[f"{L}_rc"].sum(),
                    net_raw=gg[f"{W}_rc"].sum() - gg[f"{L}_rc"].sum(), excess_vs_classified_share=excess,
                    K_MH_winner=k if W == "C" else 1 / k, data_cover_two_cand=cover))
win = pd.DataFrame(win)
win.to_csv(RES / "winner_margin_vs_unclassified.csv", index=False, encoding="utf-8-sig")
print("\n", win.round(3).to_string())
# ---------- 기준 후보 표 + 검증 기준(감사) 수량 ----------
# 보수 후보 기준 K와 당선자 기준 K는 역수 관계(19·21대). 당선자 기준 방향과
# 미분류 풀 차이, 최종 표차를 함께 제시한다. 공식 최종 득표는 각 아카이브 results.csv 전국 행.
OFFICIAL = {  # (보수 후보 최종, 민주당 후보 최종) 공식 전국 득표
    "18": (15773128, 14692632), "19": (7852849, 13423800),
    "20": (16394815, 16147738), "21": (14395639, 17287513)}
ra = []
for e in ["18", "19", "20", "21"]:
    g = u[u.election == e]
    # 18대 표차·미분류 차이는 공식 전국 구시군 자료(18d)로 계산(전사본은 219곳만 덮음)
    s = (u[u.election == "18d"] if e == "18" else g)[["C_cl", "D_cl", "C_rc", "D_rc"]].sum()
    k_agg = (s.C_rc / s.D_rc) / (s.C_cl / s.D_cl)
    k_mh, lo, hi = mh(g.C_rc.values, g.C_cl.values, g.D_rc.values, g.D_cl.values)
    win_c = WIN[e] == "C"
    ra.append(dict(
        election=e, units=len(g),
        K_agg_conservative=k_agg, K_MH_conservative=k_mh, K_MH_lo=lo, K_MH_hi=hi,
        K_agg_winner=k_agg if win_c else 1 / k_agg,
        K_MH_winner=k_mh if win_c else 1 / k_mh,
        # 당선자 기준 95% 구간: 보수 기준 구간의 역수(하한·상한이 뒤바뀜)
        K_MH_winner_lo=lo if win_c else 1 / hi,
        K_MH_winner_hi=hi if win_c else 1 / lo,
        classified_margin_C_minus_D=s.C_cl - s.D_cl,
        unclassified_diff_C_minus_D=s.C_rc - s.D_rc,
        unclassified_diff_winner_minus_runner=(s.C_rc - s.D_rc) if win_c else (s.D_rc - s.C_rc),
        official_final_margin=abs(OFFICIAL[e][0] - OFFICIAL[e][1]),
        coverage_note={"18": "K는 전사본 219개 구시군 등급 A 이상 단위, 표차·미분류 차이는 공식 전국 자료",
                       "19": "분류기 개표분(수개표 제외)",
                       "20": "등급 A 이상, 공식 득표 77.8% 범위(부산·제주 없음)",
                       "21": "검증 전사본, 공식 득표 98.0% 범위"}[e]))
ra = pd.DataFrame(ra)
# 구시군별 당선자 기준 K가 1보다 작은 비율(district_logk의 y = log K, 보수 기준)
_dl = pd.read_csv(RES / "district_logk.csv", dtype={"election": str})
ra["districts"] = ra.election.map(_dl.groupby("election").size())
ra["share_districts_K_winner_lt1"] = ra.election.map(
    {e: float(((g.y if WIN[e] == "C" else -g.y) < 0).mean()) for e, g in _dl.groupby("election")})
ra.to_csv(RES / "reference_audit.csv", index=False, encoding="utf-8-sig")
print("\n기준 후보·검증 수량:\n", ra.round(4).to_string())
