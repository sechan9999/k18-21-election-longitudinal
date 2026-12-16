"""5단계: 그림. 모든 그림은 results/*.csv만 읽는다(그림 숫자 = 표 숫자).
사용법: python3 -I code/05_figures.py <repo_root> [ko|en|all]   (기본 all: 한국어 fig*.png와 영어 fig*_en.png를 함께 생성)
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
for _f in (Path.home() / ".local/share/fonts").glob("NotoSansCJKkr-*.ttf"):
    fm.fontManager.addfont(str(_f))
import numpy as np
import pandas as pd

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
RES, FIG = ROOT / "results", ROOT / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": ["Noto Sans CJK KR", "NanumGothic"], "axes.unicode_minus": False, "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#999999",
                     "axes.labelcolor": "#191919", "xtick.color": "#666666", "ytick.color": "#666666",
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#8c8c8c"
T = pd.read_csv(RES / "k_by_election_votetype.csv", dtype={"election": str})
main0 = T[(T.vote_type == "전체") & T.election.isin(["18", "19", "20", "21"])].reset_index(drop=True)

LANG = {
    "ko": dict(
        elec={"18": "18대(2012)", "19": "19대(2017)", "20": "20대(2022)", "21": "21대(2025)"},
        xname={"18": "기타 후보 합", "19": "안철수", "20": "심상정", "21": "이준석"},
        winner={"18": "당선: 보수 후보", "19": "당선: 민주당 후보", "20": "당선: 보수 후보", "21": "당선: 민주당 후보"},
        f1_mh="보수 후보 대 민주당 후보: 개표단위 안 K (MH, 95% 구간)", f1_agg="보수 후보 대 민주당 후보: 전국 합산 K",
        f1_x="세 번째 후보 대 민주당 후보: 개표단위 안 K", k1="K = 1 (미분류율 같음)", f1_y="K (미분류 오즈비)",
        f1_t="그림 1. 보수 후보 기준 K는 네 선거 모두 1보다 크다 (당선자 기준은 19·21대 역수)",
        f1_note="18대는 개표상황표 전사본 등급 A 이상 단위(219개 구시군), 공식 투표구 대조 보정값. 기타 후보 합(4.05)은 축 밖이라 표에만 적음.\n당선자 기준 K는 보고서 5-5절. 자료: results/k_by_election_votetype.csv",
        f2_ann="평균 {:.2f}\nI2 {:.0%}", dK="구시군별 K",
        f2_t="그림 2. 구시군별 K는 한 값에 모이지 않는다 (점 = 구시군, 주황 = 95% 예측 구간)",
        vt={"선거일": "선거일", "관내사전": "관내사전", "관외사전": "관외사전"},
        f3_ann="전체 {:.1f}%", f3_y="미분류(재확인대상) 비율, %", f3_t="그림 3. 미분류 비율은 20대에 가장 높고 21대에 가장 낮다",
        f4_x="R1 = 분류표 보수 후보 비율", f4_y="구시군별 K (로그 눈금)",
        f4_t="그림 4. 보수 후보 득표 비율이 높은 구시군일수록 K가 크다 (네 선거 공통)",
        f5_x="18대(2012) 구시군 K", f5_y="21대(2025) 구시군 K", f5_t="그림 5. 13년 뒤에도 같은 곳이 높다 (r = {:.2f}, n = {})",
        wname={"18": "당선 박근혜", "19": "당선 문재인", "20": "당선 윤석열", "21": "당선 이재명"},
        f6_c="보수 후보 기준 K (MH, 95% 구간)", f6_w="당선자 기준 K (MH, 95% 구간)",
        f6_share="당선자 기준 K < 1\n구시군 {:.0%}",
        f6_t="그림 6. 미분류 쏠림은 당선자가 아니라 보수 후보 쪽 (당선자 기준 K는 19·21대에 1 미만)",
        f6_note="K = (기준 후보 미분류/분류) ÷ (상대 후보 미분류/분류). 당선자 기준 = 18·20대는 보수 기준과 같고 19·21대는 역수.\n95% 구간은 점보다 좁음. 자료: results/reference_audit.csv"),
    "en": dict(
        elec={"18": "18th (2012)", "19": "19th (2017)", "20": "20th (2022)", "21": "21st (2025)"},
        xname={"18": "Others combined", "19": "Ahn Cheol-soo", "20": "Sim Sang-jung", "21": "Lee Jun-seok"},
        winner={"18": "Winner: conservative", "19": "Winner: Democratic", "20": "Winner: conservative", "21": "Winner: Democratic"},
        f1_mh="Conservative vs Democratic: within-unit K (MH, 95% CI)", f1_agg="Conservative vs Democratic: national pooled K",
        f1_x="Third candidate vs Democratic: within-unit K", k1="K = 1 (equal unclassified rates)", f1_y="K (unclassified odds ratio)",
        f1_t="Figure 1. Conservative-referenced K exceeds 1 in all four elections\n(winner-referenced K is the reciprocal in the 19th and 21st)",
        f1_note="18th: grade-A transcribed tally-sheet units (219 districts), corrected against official precinct counts. Others combined (4.05) is off the axis.\nWinner-based K: report section 5-5. Data: results/k_by_election_votetype.csv",
        f2_ann="Mean {:.2f}\nI2 {:.0%}", dK="District K",
        f2_t="Figure 2. District K does not converge to one value (dot = district, orange = 95% prediction interval)",
        vt={"선거일": "Election day", "관내사전": "In-district early voting", "관외사전": "Out-of-district early voting"},
        f3_ann="All {:.1f}%", f3_y="Unclassified (recheck) rate, %", f3_t="Figure 3. The unclassified rate was highest in the 20th and lowest in the 21st",
        f4_x="R1 = conservative share of classified ballots", f4_y="District K (log scale)",
        f4_t="Figure 4. K is larger in districts with a higher conservative share (all four elections)",
        f5_x="18th (2012) district K", f5_y="21st (2025) district K", f5_t="Figure 5. Same districts high 13 years later (r = {:.2f}, n = {})",
        wname={"18": "won: Park Geun-hye", "19": "won: Moon Jae-in", "20": "won: Yoon Suk-yeol", "21": "won: Lee Jae-myung"},
        f6_c="Conservative-referenced K (MH, 95% CI)", f6_w="Winner-referenced K (MH, 95% CI)",
        f6_share="Districts with\nwinner K < 1: {:.0%}",
        f6_t="Figure 6. Unclassified ballots lean toward the conservative candidate, not the winner\n(winner-referenced K is below 1 in the 19th and 21st)",
        f6_note="K = (reference unclassified/classified) / (opponent unclassified/classified). \nWinner reference equals conservative reference in the 18th and 20th, its reciprocal in the 19th and 21st.\n95% CIs are narrower than the dots. Data: results/reference_audit.csv"),
}

def draw(L, SUF):
    main = main0.assign(label=main0.election.map(L["elec"]))
    XNAME = L["xname"]
    WINNER = L["winner"]

    # 그림 1: 개표단위 안 K(MH)와 전국 합산 K, 세 번째 후보 K
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    x = np.arange(len(main))
    ax.errorbar(x - 0.15, main.K_MH, yerr=[main.K_MH - main.K_MH_lo, main.K_MH_hi - main.K_MH], fmt="o", ms=8,
                color=BLUE, capsize=3, label=L["f1_mh"])
    ax.plot(x - 0.15, main.K_agg, "D", ms=6, mfc="white", mec=BLUE, mew=1.6, ls="none", label=L["f1_agg"])
    kx = main[main.election != "18"]
    ax.plot(x[1:] + 0.15, kx.KX_MH, "s", ms=8, color=AQUA, ls="none", label=L["f1_x"])
    for i, r in main.iterrows():
        ax.annotate(f"{r.K_MH:.2f}", (i - 0.15, r.K_MH), xytext=(-30, 0), textcoords="offset points", va="center", color="#191919")
        if r.election != "18":
            ax.annotate(f"{XNAME[r.election]} {r.KX_MH:.2f}", (i + 0.15, r.KX_MH), xytext=(8, -2), textcoords="offset points",
                        va="center", color="#191919", fontsize=9)
    ax.axhline(1, color=GRAY, lw=1, ls="--")
    ax.text(-0.55, 0.97, L["k1"], va="top", fontsize=8.5, color="#666666")
    ax.set_xticks(x, [f"{r.label}\n{WINNER[r.election]}" for _, r in main.iterrows()])
    ax.set_ylabel(L["f1_y"])
    ax.set_ylim(0.8, 1.75)
    ax.set_xlim(-0.6, 3.9)
    ax.legend(loc="upper right", fontsize=8.5, frameon=False)
    ax.set_title(L["f1_t"], loc="left", fontsize=11.5)
    fig.text(0.01, 0.005, L["f1_note"],
             fontsize=7.5, color="#666666")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(FIG / f"fig1_k_by_election{SUF}.png", dpi=180)

    # 그림 2: 구시군별 K 분포(실제 흩어짐) + 무작위효과 평균과 95% 예측 구간
    D = pd.read_csv(RES / "district_logk.csv", dtype={"election": str})
    fig, ax = plt.subplots(figsize=(8.4, 4.2))
    for i, e in enumerate(["18", "19", "20", "21"]):
        k = np.exp(D[D.election == e].y)
        jitter = np.random.default_rng(1).uniform(-0.18, 0.18, len(k))
        ax.scatter(i + jitter, k, s=9, color=BLUE, alpha=0.35, lw=0)
        r = main[main.election == e].iloc[0]
        ax.plot([i - 0.3, i + 0.3], [r.K_RE] * 2, color="#191919", lw=2)
        ax.vlines(i + 0.34, r.PI95_lo, r.PI95_hi, color=ORANGE, lw=3)
        ax.annotate(L["f2_ann"].format(r.K_RE, r.I2), (i + 0.38, r.K_RE), fontsize=8.5, va="center")
    ax.axhline(1, color=GRAY, lw=1, ls="--")
    ax.set_xticks(range(4), main.label)
    ax.set_ylabel(L["dK"])
    ax.set_ylim(0.4, 2.8)
    ax.set_title(L["f2_t"], loc="left", fontsize=11.5)
    fig.tight_layout()
    fig.savefig(FIG / f"fig2_district_spread{SUF}.png", dpi=180)

    # 그림 3: 투표 종류별 미분류율 변화 (개표 패턴 비교)
    V = T[T.election.isin(["18", "19", "20", "21"]) & T.vote_type.isin(["선거일", "관내사전", "관외사전", "분류기개표(구시군)"])].copy()
    V.loc[V.vote_type == "분류기개표(구시군)", "vote_type"] = "선거일"  # 18대는 분류기 개표분 전체(투표 종류 구분 없음)
    fig, ax = plt.subplots(figsize=(8.4, 4.0))
    for vt, col, mk in [("선거일", BLUE, "o"), ("관내사전", ORANGE, "s"), ("관외사전", AQUA, "D")]:
        s = V[V.vote_type == vt].set_index("election").reindex(["18", "19", "20", "21"])
        lab = L["vt"][vt]
        ax.plot(range(4), s.unclassified_rate * 100, marker=mk, color=col, lw=2, ms=8, label=lab)
        last = s.unclassified_rate.iloc[-1] * 100
    for e_i, e in enumerate(["18", "19", "20", "21"]):
        r = main[main.election == e].iloc[0]
        ax.annotate(L["f3_ann"].format(r.unclassified_rate * 100), (e_i, r.unclassified_rate * 100), xytext=(0, 14),
                    textcoords="offset points", ha="center", fontsize=8.5)
    ax.set_xticks(range(4), main.label)
    ax.set_ylabel(L["f3_y"])
    ax.set_ylim(0, 6.5)
    ax.legend(frameon=False, fontsize=8.5, loc="lower left")
    ax.set_title(L["f3_t"], loc="left", fontsize=11.5)
    fig.tight_layout()
    fig.savefig(FIG / f"fig3_unclassified_rate{SUF}.png", dpi=180)

    # 그림 4: 구시군 log K 와 R1(분류표 보수 후보 비율)
    fig, axs = plt.subplots(1, 4, figsize=(11, 3.4), sharey=True)
    for ax, e in zip(axs, ["18", "19", "20", "21"]):
        g = D[D.election == e]
        ax.scatter(g.R1, np.exp(g.y), s=8, color=BLUE, alpha=0.45, lw=0)
        w = 1 / g.v
        b = np.polyfit(g.R1, g.y, 1, w=np.sqrt(w))
        xs = np.linspace(g.R1.min(), g.R1.max(), 50)
        ax.plot(xs, np.exp(np.polyval(b, xs)), color=ORANGE, lw=2)
        ax.axhline(1, color=GRAY, lw=1, ls="--")
        ax.set_title(L["elec"][e], fontsize=10)
    fig.supxlabel(L["f4_x"], fontsize=10)
    axs[0].set_ylabel(L["f4_y"])
    axs[0].set_yscale("log")
    axs[0].set_yticks([0.7, 1, 1.5, 2, 3], ["0.7", "1", "1.5", "2", "3"])
    fig.suptitle(L["f4_t"], x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout()
    fig.savefig(FIG / f"fig4_logk_vs_r1{SUF}.png", dpi=180)

    # 그림 5: 18대와 21대 구시군 K의 지속성
    P = D.assign(k=D.sido + "|" + D.key).pivot_table(index="k", columns="election", values="y").dropna(subset=["18", "21"])
    fig, ax = plt.subplots(figsize=(4.8, 4.4))
    ax.scatter(np.exp(P["18"]), np.exp(P["21"]), s=10, color=BLUE, alpha=0.5, lw=0)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel(L["f5_x"]); ax.set_ylabel(L["f5_y"])
    r = np.corrcoef(P["18"], P["21"])[0, 1]
    ax.set_title(L["f5_t"].format(r, len(P)), loc="left", fontsize=10.5)
    ticks = [0.8, 1, 1.5, 2]
    ax.set_xticks(ticks, [str(t) for t in ticks]); ax.set_yticks(ticks, [str(t) for t in ticks])
    fig.tight_layout()
    fig.savefig(FIG / f"fig5_persistence_18_21{SUF}.png", dpi=180)
    plt.close("all")

    # 그림 6: 기준 후보에 따른 K (보수 후보 기준 vs 당선자 기준)
    A = pd.read_csv(RES / "reference_audit.csv", dtype={"election": str})
    fig, ax = plt.subplots(figsize=(8, 4.4))
    x = np.arange(len(A))
    ax.axhline(1, color="#555555", lw=1, ls="--")
    ax.text(len(A) - 0.55, 1.02, L["k1"], color="#555555", fontsize=8.5, ha="right", va="bottom")
    for dx, (c, lo, hi, col, lab) in zip((-0.12, 0.12), [
            ("K_MH_conservative", "K_MH_lo", "K_MH_hi", GRAY, L["f6_c"]),
            ("K_MH_winner", "K_MH_winner_lo", "K_MH_winner_hi", BLUE, L["f6_w"])]):
        ax.errorbar(x + dx, A[c], yerr=[A[c] - A[lo], A[hi] - A[c]], fmt="o", ms=8, color=col,
                    ecolor=col, elinewidth=2, capsize=0, label=lab, zorder=3)
    for i, r in A.iterrows():
        ax.annotate(f"{r.K_MH_winner:.2f}", (i + 0.12, r.K_MH_winner), xytext=(9, 0), textcoords="offset points",
                    va="center", fontsize=9, color="#191919")
        ax.text(i, 0.53, L["f6_share"].format(r.share_districts_K_winner_lt1), ha="center", fontsize=8, color="#666666")
    ax.set_yscale("log"); ax.set_ylim(0.5, 1.8)
    ax.set_yticks([0.6, 0.8, 1, 1.2, 1.5], ["0.6", "0.8", "1", "1.2", "1.5"]); ax.minorticks_off()
    ax.set_xticks(x, [L["elec"][e] + "\n" + L["wname"][e] for e in A.election])
    ax.set_xlim(-0.6, len(A) - 0.4)
    ax.set_ylabel(L["f1_y"])
    ax.legend(loc="lower left", fontsize=8.5, frameon=False, bbox_to_anchor=(0, 0.2))
    ax.set_title(L["f6_t"], loc="left", fontsize=10.5)
    fig.text(0.01, 0.01, L["f6_note"], fontsize=7.5, color="#666666")
    fig.tight_layout(rect=(0, 0.11, 1, 1))
    fig.savefig(FIG / f"fig6_k_winner_reference{SUF}.png", dpi=180)
    plt.close("all")

LANGS = {"ko": [("ko", "")], "en": [("en", "_en")], "all": [("ko", ""), ("en", "_en")]}[sys.argv[2] if len(sys.argv) > 2 else "all"]
for lang, suf in LANGS:
    draw(LANG[lang], suf)
print("figures:", sorted(p.name for p in FIG.glob("*.png")))
