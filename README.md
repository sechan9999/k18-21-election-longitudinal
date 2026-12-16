# 18~21대 대선 미분류 패턴 종단 분석: 재현 안내

**한국어** | [English](README.en.md)

- 보고서: `report_ko.md` (영어판 `report_en.md`)
- 환경: Python 3.13, pandas 3.0, numpy 2.5, scipy 1.18, statsmodels 0.15, matplotlib 3.11, 나눔고딕 글꼴
- 재현 확인: 2026-12-12 빈 폴더에서 아래 5단계를 다시 실행해 원자료 해시와 결과 CSV 12개가 모두 같음을 확인
- 18대 투표구 대조 보정(2026-12-15 추가): 2a단계에서 전사본을 선관위 투표구별 개표결과와 맞춰 오독한 미분류 값을 보정. 18대 주 분석 K_MH 1.356 → 1.379. 보정 규칙은 원본 이미지 기준표(31칸)로 정한 뒤 고정. 결과는 보고서 3절 V1c·V1e·V1f
- 18대 개표단위 전사본(2026-12-14 추가): 개표상황표 12,586장을 Gemini 2.5 Flash로 전사한 `data/raw/k18_units_transcription.csv`가 저장소에 포함됨. 재생성 스크립트는 `code/00_transcribe_k18_units.py`(Vertex AI 비용 약 $34, 이중 판독 포함). 2단계부터는 저장소 파일만으로 재현 가능

```bash
pip install pandas numpy scipy statsmodels matplotlib
sudo apt-get install fonts-nanum          # 그림의 한글 글꼴
bash code/01_fetch.sh                     # 1단계
python3 -I code/02a_k18_match_official.py .  # 2a단계: 18대 투표구 대조 (2단계 전에 실행)
python3 -I code/02_build_units.py .       # 2단계
python3 -I code/03_verify.py .            # 3단계
python3 -I code/04_analysis.py .          # 4단계
python3 -I code/05_figures.py .           # 5단계
```

- 아래 코드 조각은 각 단계의 핵심만 줄여 옮긴 요지. 실제 실행 코드는 `code/` 폴더의 파일

---

## 1단계. 원자료 내려받기 `code/01_fetch.sh`

- 대회 공식 공개 아카이브 8개 파일과 21대 검증 전사본 1개를 내려받음
- 내려받은 파일의 SHA-256을 `SHA256SUMS.new`에 기록해 `data/raw/SHA256SUMS`와 비교

```bash
BASE="https://storage.googleapis.com"
for p in "${FILES[@]}"; do
  out="$OUT/$(echo "$p" | tr '/' '_')"   # 경로의 /를 _로 바꿔 파일 이름으로 사용
  curl -fsS -o "$out" "$BASE/$p"
done
( cd "$OUT" && sha256sum *.csv > SHA256SUMS.new )
```

## 2단계. 네 선거를 하나의 개표단위 표로 통일 `code/02_build_units.py`

- 출력 `data/derived/units.csv`: 한 행 = 개표단위 1개
- 열: 선거, 시도, 구·시·군, 투표 방식, 후보 묶음 C·D·X·기타별 분류 표(`_cl`)와 미분류 표(`_rc`), 품질 등급

```python
# 20·21대 기계 판독본: 분류(g_cl) + 재확인(g_rc) = 최종(g_fn)이 C·D·X 모두 성립하는 쪽만 등급 A
ok = status.isin(["ok", "ok_reread"]) & constraint_pass
arith = all((cl[k] + rc[k] == fn[k]) for k in ["C", "D", "X"])
quality = np.where(ok & arith & nec_agree, "A+nec", np.where(ok & arith, "A", "B"))

# 중복 스캔 제거: 구·시·군과 핵심 수치 9개가 같은 쪽은 하나만 남김
key = ["sido", "sigungu", "C_cl", "D_cl", "X_cl", "C_rc", "D_rc", "X_rc", "O_cl"]
units = units[~(units.duplicated(key) & (units.C_cl + units.D_cl > 20))]
```

- 투표 방식은 쪽 제목의 정규식으로 판별. OCR 변형(제1투·제1두 등)도 같은 방식으로 처리

## 2a단계. 18대 전사본과 공식 투표구 대조 `code/02a_k18_match_official.py`

- 출력 `data/derived/k18_precinct_match.csv`: 한 행 = 등급 A 이상 분류기 쪽 1장. 맞춘 투표구, 배정 점수, 분류기 열 검증 결과, 보정한 분류·미분류 값
- 2단계가 이 파일의 `C_cl_fixed`·`D_cl_fixed`·`C_rc_fixed`·`D_rc_fixed`를 18대 분류·미분류 값으로 씀
- 규칙은 K값을 보지 않고 원본 이미지 판독(`verification/v1f_k18_image_reference.csv`)으로 정한 뒤 고정함

```python
# 1) 투표구 맞추기: 구·시·군 안에서 쪽 x 공식 투표구 점수표 -> 일대일 배정
score = 4*(elec == off_elec) + 4*(cast == off_cast) + 1.5*(한_자리_차이) + 3*jamo_sim(lab, tg) + ...
rows, cols = linear_sum_assignment(-score)          # 점수 5 이상, 2순위와 1 이상 차이만 채택

# 2) 분류기 열 검증: 인쇄된 운영부 값의 합 + 미분류수 = 투표수이면 운영부 전사값을 믿음
sorter_ok = (sum_sorter + unclassified_total == ballots_cast)

# 3) 공식 득표 T에 맞춰 미분류 계산 (한 쪽짜리 선거일 투표구, 쪽 투표수 = 공식 투표수)
cl = np.where(sorter_ok, C_sorter, C_check)
u = off_C - cl
good = elig & (u >= 0) & (u <= 0.3 * off_C)          # 벗어나면 전사값 유지하고 표시
C_rc_fixed = np.where(good, u, C_unclass)
```

## 3단계. 검증 `code/03_verify.py`

- 출력 `verification/summary.txt`, `checks.csv` 등. 결과 요약은 보고서 3절

```python
def check(name, expected, observed, tol=0):
    ok = abs(expected - observed) <= tol
    log(f"[{'PASS' if ok else 'FAIL'}] {name}: expected {expected:,} observed {observed:,}")

# V1 예: 18대 파일 합계가 공식 전국 득표와 같은지
check("18 file 계_박근혜 합 = 공식 전국 박근혜", official(18, "박근혜"), k18["계_박근혜"].sum())
```

- V5 원본 이미지 대조는 사람이 읽는 작업이라 코드 대신 `verification/v5_image_sample.csv`에 쪽 주소와 읽은 값을 기록

## 4단계. 추정 `code/04_analysis.py`

- 개표단위 층화 Mantel–Haenszel K와 95% 신뢰구간

```python
def mh(a, b, c, d):                 # a=C_rc b=C_cl c=D_rc d=D_cl (단위별 배열)
    n = a + b + c + d
    R, S = a * d / n, b * c / n     # 단위별 기여분
    K = R.sum() / S.sum()
    # Robins–Breslow–Greenland 분산으로 log K의 95% 구간
```

- 구·시·군 log K와 DerSimonian–Laird 랜덤효과 요약

```python
y = np.log(C_rc * D_cl / (C_cl * D_rc))         # 구·시·군 log K
v = 1/C_rc + 1/C_cl + 1/D_rc + 1/D_cl           # 분산
t2 = max(0, (Q - df) / (sum(w) - sum(w**2)/sum(w)))   # τ²
```

- 메타회귀: 가중치 `1/(v+τ²)`, HC3 표준오차, 설명 변수 표준화

```python
sm.WLS(y, sm.add_constant(Z[["older60", "R1", "U"]]), weights=1/(v + t2)).fit(cov_type="HC3")
```

- 당선자 기준 비교: 선거별 공식 최종 격차와 미분류 표의 당선자 수혜량

```python
net_raw = W_rc.sum() - L_rc.sum()                                  # W = 당선자, L = 2위
excess  = (W_rc - (W_rc + L_rc) * W_cl / (W_cl + L_cl)).sum()      # 개표단위 안 분류 비율을 넘는 몫
```

- 출력

| 파일 | 내용 |
|---|---|
| `results/k_by_election_votetype.csv` | 선거·투표 방식별 미분류 비율, K_agg, K_MH, KX, 랜덤효과 요약 |
| `results/sensitivity.csv` | 자료 품질 조건별 K_MH |
| `results/district_logk.csv` | 구·시·군별 log K |
| `results/meta_regression.csv` | 메타회귀 계수 |
| `results/district_logk_corr.csv` | 선거 간 구·시·군 log K 상관(피어슨) |
| `results/district_logk_corr_spearman.csv` | 선거 간 구·시·군 log K 상관(스피어만) |
| `results/reference_audit.csv` | 기준 후보(보수/당선자) K와 검증 기준 수량 |
| `results/k_by_region_bloc.csv` | 호남·영남·그 외 K_MH |
| `results/winner_margin_vs_unclassified.csv` | 당선자 기준 최종 격차, 미분류 표 단순 차·초과분, 당선자 기준 K |

## 5단계. 그림 `code/05_figures.py`

| 그림 | 내용 |
|---|---|
| `fig1_k_by_election.png` | 선거별 K_agg·K_MH와 95% 신뢰구간 |
| `fig2_district_spread.png` | 구·시·군 K 분포와 95% 예측구간 |
| `fig3_unclassified_rate.png` | 투표 방식별 후보 묶음 미분류 비율 |
| `fig4_logk_vs_r1.png` | 구·시·군 log K와 보수 후보 비중 R1 |
| `fig5_persistence_18_21.png` | 18대와 21대 구·시·군 log K 산점도 |
| `fig6_k_winner_reference.png` | 보수 후보 기준 K와 당선자 기준 K(19·21대 K < 1) |

- 색: 보수 후보 묶음 주황, 민주당 후보 묶음 파랑, 제3후보 청록. 모든 그림에 수치 라벨을 붙이고 보고서에 표를 함께 실음
- 언어: `python3 -I code/05_figures.py . ko`는 한국어 그림(`*.png`), `en`은 영어 그림(`*_en.png`), `all`(기본값)은 둘 다 만듦

## 라이선스

- 코드(`code/`): MIT 라이선스. `LICENSE` 참조
- 보고서·README·그림·결과표·검증표(`report_*.md`, `README*.md`, `figures/`, `results/`, `verification/`): CC BY 4.0. `LICENSE-CC-BY-4.0.md` 참조
- 저작권: Copyright (c) 2026 OhMyCode LLC
- 원자료(`data/raw/`)와 그 가공 자료(`data/derived/`): 1단계에 적은 대회 공개 아카이브 파일과 21대 검증 전사본. 각 출처의 이용 조건을 따름
