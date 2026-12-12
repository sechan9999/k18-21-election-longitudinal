"""5단계: 그림. 모든 그림은 results/*.csv만 읽는다(그림 숫자 = 표 숫자).
사용법: python3 -I code/05_figures.py <repo_root>
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
RES, FIG = ROOT / "results", ROOT / "figures"
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "NanumGothic", "axes.unicode_minus": False, "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#999999",
                     "axes.labelcolor": "#191919", "xtick.color": "#666666", "ytick.color": "#666666",
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
BLUE, ORANGE, AQUA, GRAY = "#257de0", "#f47230", "#00b894", "#8c8c8c"
T = pd.read_csv(RES / "k_by_election_votetype.csv", dtype={"election": str})
main = T[(T.vote_type == "전체") & T.election.isin(["18", "19", "20", "21"])].reset_index(drop=True)
XNAME = {"18": "기타 후보 합", "19": "안철수", "20": "심상정", "21": "이준석"}
WINNER = {"18": "당선: 보수 후보", "19": "당선: 민주당 후보", "20": "당선: 보수 후보", "21": "당선: 민주당 후보"}

# 그림 1: 개표단위 안 K(MH)와 전국 합산 K, 세 번째 후보 K
fig, ax = plt.subplots(figsize=(8.4, 4.4))
x = np.arange(len(main))
ax.errorbar(x - 0.15, main.K_MH, yerr=[main.K_MH - main.K_MH_lo, main.K_MH_hi - main.K_MH], fmt="o", ms=8,
            color=BLUE, capsize=3, label="보수 후보 대 민주당 후보: 개표단위 안 K (MH, 95% 구간)")
ax.plot(x - 0.15, main.K_agg, "D", ms=6, mfc="white", mec=BLUE, mew=1.6, ls="none", label="보수 후보 대 민주당 후보: 전국 합산 K")
kx = main[main.election != "18"]
ax.plot(x[1:] + 0.15, kx.KX_MH, "s", ms=8, color=AQUA, ls="none", label="세 번째 후보 대 민주당 후보: 개표단위 안 K")
for i, r in main.iterrows():
    ax.annotate(f"{r.K_MH:.2f}", (i - 0.15, r.K_MH), xytext=(-30, 0), textcoords="offset points", va="center", color="#191919")
    if r.election != "18":
        ax.annotate(f"{XNAME[r.election]} {r.KX_MH:.2f}", (i + 0.15, r.KX_MH), xytext=(8, -2), textcoords="offset points",
                    va="center", color="#191919", fontsize=9)
ax.axhline(1, color=GRAY, lw=1, ls="--")
ax.text(-0.55, 0.97, "K = 1 (미분류율 같음)", va="top", fontsize=8.5, color="#666666")
ax.set_xticks(x, [f"{r.label}\n{WINNER[r.election]}" for _, r in main.iterrows()])
ax.set_ylabel("K (미분류 오즈비)")
ax.set_ylim(0.8, 1.75)
ax.set_xlim(-0.6, 3.9)
ax.legend(loc="upper right", fontsize=8.5, frameon=False)
ax.set_title("그림 1. 네 선거 모두 보수 후보 쪽 K > 1, 당선자와 무관", loc="left", fontsize=11.5)
fig.text(0.01, 0.005, "18대 세 번째 후보 값(기타 후보 합 4.41)은 축 밖이라 표 1에만 적음. 자료: results/k_by_election_votetype.csv",
         fontsize=7.5, color="#666666")
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(FIG / "fig1_k_by_election.png", dpi=180)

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
    ax.annotate(f"평균 {r.K_RE:.2f}\nI2 {r.I2:.0%}", (i + 0.38, r.K_RE), fontsize=8.5, va="center")
ax.axhline(1, color=GRAY, lw=1, ls="--")
ax.set_xticks(range(4), main.label)
ax.set_ylabel("구시군별 K")
ax.set_ylim(0.4, 2.8)
ax.set_title("그림 2. 구시군별 K는 한 값에 모이지 않는다 (점 = 구시군, 주황 = 95% 예측 구간)", loc="left", fontsize=11.5)
fig.tight_layout()
fig.savefig(FIG / "fig2_district_spread.png", dpi=180)

# 그림 3: 투표 종류별 미분류율 변화 (개표 패턴 비교)
V = T[T.election.isin(["18", "19", "20", "21"]) & T.vote_type.isin(["선거일", "관내사전", "관외사전", "분류기개표(구시군)"])].copy()
V.loc[V.vote_type == "분류기개표(구시군)", "vote_type"] = "선거일"  # 18대는 분류기 개표분 전체(투표 종류 구분 없음)
fig, ax = plt.subplots(figsize=(8.4, 4.0))
for vt, col, mk in [("선거일", BLUE, "o"), ("관내사전", ORANGE, "s"), ("관외사전", AQUA, "D")]:
    s = V[V.vote_type == vt].set_index("election").reindex(["18", "19", "20", "21"])
    lab = vt if vt != "선거일" else "선거일 (18대는 분류기 개표분 전체)"
    ax.plot(range(4), s.unclassified_rate * 100, marker=mk, color=col, lw=2, ms=8, label=lab)
    last = s.unclassified_rate.iloc[-1] * 100
for e_i, e in enumerate(["18", "19", "20", "21"]):
    r = main[main.election == e].iloc[0]
    ax.annotate(f"전체 {r.unclassified_rate*100:.1f}%", (e_i, r.unclassified_rate * 100), xytext=(0, 14),
                textcoords="offset points", ha="center", fontsize=8.5)
ax.set_xticks(range(4), main.label)
ax.set_ylabel("미분류(재확인대상) 비율, %")
ax.set_ylim(0, 6.5)
ax.legend(frameon=False, fontsize=8.5, loc="lower left")
ax.set_title("그림 3. 미분류 비율은 20대에 가장 높고 21대에 가장 낮다", loc="left", fontsize=11.5)
fig.tight_layout()
fig.savefig(FIG / "fig3_unclassified_rate.png", dpi=180)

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
    ax.set_title(main[main.election == e].label.iloc[0], fontsize=10)
    ax.set_xlabel("R1 = 분류표 보수 후보 비율")
axs[0].set_ylabel("구시군별 K (로그 눈금)")
axs[0].set_yscale("log")
axs[0].set_yticks([0.7, 1, 1.5, 2, 3], ["0.7", "1", "1.5", "2", "3"])
fig.suptitle("그림 4. 보수 후보 득표 비율이 높은 구시군일수록 K가 크다 (네 선거 공통)", x=0.01, ha="left", fontsize=11.5)
fig.tight_layout()
fig.savefig(FIG / "fig4_logk_vs_r1.png", dpi=180)

# 그림 5: 18대와 21대 구시군 K의 지속성
P = D.assign(k=D.sido + "|" + D.key).pivot_table(index="k", columns="election", values="y").dropna(subset=["18", "21"])
fig, ax = plt.subplots(figsize=(4.8, 4.4))
ax.scatter(np.exp(P["18"]), np.exp(P["21"]), s=10, color=BLUE, alpha=0.5, lw=0)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("18대(2012) 구시군 K"); ax.set_ylabel("21대(2025) 구시군 K")
r = np.corrcoef(P["18"], P["21"])[0, 1]
ax.set_title(f"그림 5. 13년 뒤에도 같은 곳이 높다 (r = {r:.2f}, n = {len(P)})", loc="left", fontsize=10.5)
ticks = [0.8, 1, 1.5, 2]
ax.set_xticks(ticks, [str(t) for t in ticks]); ax.set_yticks(ticks, [str(t) for t in ticks])
fig.tight_layout()
fig.savefig(FIG / "fig5_persistence_18_21.png", dpi=180)
print("figures:", sorted(p.name for p in FIG.glob("*.png")))
