#!/usr/bin/env bash
# 1단계: 컴피티션 공식 공개 아카이브(4절)에서 원자료를 내려받고 SHA-256을 기록한다.
# 사용법: bash code/01_fetch.sh   (저장소 루트에서 실행)
set -euo pipefail
OUT="data/raw"
mkdir -p "$OUT"
BASE="https://storage.googleapis.com"
FILES=(
  k18-archive/data.csv                       # 18대 분류기 운영결과(선관위 정보공개, 뉴스타파 공개본) 251개 구시군
  k18-archive/results/results.csv            # 18대 선관위 투표구별 개표결과
  k19-archive/data.csv                       # 19대 분류기 운영내역 13,949 개표단위
  k19-archive/results/results.csv            # 19대 선관위 투표구별 개표결과
  k20-tally-archive/results/digitization.csv # 20대 개표상황표 17,377쪽 기계 판독값
  k20-tally-archive/results/results.csv      # 20대 선관위 투표구별 개표결과
  k21-tally-archive/results/digitization.csv # 21대 개표상황표 18,965쪽 기계 판독값
  k21-tally-archive/results/results.csv      # 21대 선관위 투표구별 개표결과
)
for p in "${FILES[@]}"; do
  out="$OUT/$(echo "$p" | tr '/' '_' | sed 's/_results_results/_results_results/')"
  curl -fsS -o "$out" "$BASE/$p"
done
# 21대 검증 전사본(공식 컴피티션 저장소 sechan9999/K18to21Election2, corrected_data/)
curl -fsS -o "$OUT/k21_precinct_classified_recheck.csv" \
  "https://raw.githubusercontent.com/sechan9999/K18to21Election2/main/corrected_data/k21_precinct_classified_recheck.csv"
( cd "$OUT" && sha256sum *.csv > SHA256SUMS.new && cat SHA256SUMS.new )
echo "기존 SHA256SUMS와 비교: diff data/raw/SHA256SUMS data/raw/SHA256SUMS.new"
