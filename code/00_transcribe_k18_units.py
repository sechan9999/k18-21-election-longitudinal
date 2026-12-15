#!/usr/bin/env python3
"""Transcribe all 18th-election tally sheets (12,586) with Gemini 2.5 Flash via Vertex AI.
Checkpoint: one JSON per sheet under results/json/<province>/<district>/<name>.json; rerun resumes.
Usage: python3 transcribe_full.py [workers] [limit] [json_subdir] [manifest_csv]
manifest_csv defaults to manifest.csv; columns province,district,filename,gcs_path."""
import base64, csv, json, os, subprocess, sys, threading, time
import urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = os.path.dirname(os.path.abspath(__file__))
PROJECT, LOC, MODEL = 'electoral-hub-510410', 'us-central1', 'gemini-2.5-flash'
URL = f'https://{LOC}-aiplatform.googleapis.com/v1/projects/{PROJECT}/locations/{LOC}/publishers/google/models/{MODEL}:generateContent'

PROMPT = """이 이미지는 제18대 대통령선거 개표상황표이다. 표의 숫자를 정확히 전사하라.
손글씨이며 정정(줄 그어 고친 값)이 있으면 최종 정정값을 읽어라. 읽을 수 없으면 null.

두 가지 양식이 있다:
(A) 분류기 양식: 상단에 "제18대 대통령선거 ○○동제N투표구(a/b)"와 [기기번호:N].
    열: 투표지분류기 운영부(인쇄 숫자), 심사·집계부-분류된 투표지 확인(③), 미분류 투표지 개표(④), 계(③+④).
(B) 수개표 양식: "투표구명: ○○구(재외투표)" 또는 "(국내부재자투표)" 등.
    열: 개함·검열부, 심사부, 집계부. 후보별 최종 득표만 있다.

후보 행: 1 박근혜, 2 문재인, 4 박종선, 5 김소연, 6 강지원, 7 김순자.
빈칸/대시(-)/사선은 0으로 읽어라. 쉼표는 제거하고 정수만.

JSON으로만 답하라:
{
 "form": "classifier" 또는 "handcount",
 "precinct_label": "상단 투표구 표기 그대로 (예: 부암동제1투표구(1/3), 종로구(재외투표))",
 "machine_no": 기기번호 정수 또는 null,
 "electorate": 선거인수 또는 null,
 "ballots_cast": 투표수 또는 null,
 "candidates": {
   "박근혜": {"sorter": 분류기 운영부 값 또는 null, "classified_check": 분류된 투표지 확인(③) 또는 null,
              "unclassified": 미분류 투표지 개표(④) 또는 null, "total": 계 또는 최종 득표},
   "문재인": {...}, "박종선": {...}, "김소연": {...}, "강지원": {...}, "김순자": {...}
 },
 "valid_total": 유효투표수 계 또는 계(③) 행 값 또는 null,
 "unclassified_total": 미분류표수(ⓩ) 또는 null,
 "invalid": 무효투표수 또는 null,
 "notes": "정정·판독 어려움 등 특이사항 짧게"
}
수개표 양식에서는 sorter/classified_check/unclassified를 null로 하고 total에 집계부 값을 넣어라."""

_tok = {'v': None, 'ts': 0}
_lock = threading.Lock()
def token(force=False):
    with _lock:
        if force or _tok['v'] is None or time.time() - _tok['ts'] > 3000:
            out = subprocess.run(['bash', '-c', 'unset PYTHONPATH; ~/google-cloud-sdk/bin/gcloud auth print-access-token'],
                                 capture_output=True, text=True)
            _tok['v'] = out.stdout.strip(); _tok['ts'] = time.time()
        return _tok['v']

PROMPT2 = PROMPT + """
추가 검산 지시: 답하기 전에 후보별로 분류된 투표지 확인(③)+미분류 투표지 개표(④)=계인지 스스로 검산하라.
맞지 않으면 손글씨 숫자를 다시 읽어라. 특히 미분류 열의 작은 손글씨(두 자리 수)를 계 열 숫자와 혼동하지 마라.
후보 행 순서(1 박근혜, 2 문재인)를 표의 인쇄된 후보 이름으로 다시 확인하라."""

def call(img_path, prompt=PROMPT):
    with open(img_path, 'rb') as f:
        b64 = base64.b64encode(f.read()).decode()
    body = {'contents': [{'role': 'user', 'parts': [
                {'inlineData': {'mimeType': 'image/jpeg', 'data': b64}}, {'text': prompt}]}],
            'generationConfig': {'temperature': 0, 'maxOutputTokens': 2048,
                                 'thinkingConfig': {'thinkingBudget': 0},
                                 'responseMimeType': 'application/json'}}
    last = None
    for attempt in range(8):
        req = urllib.request.Request(URL, data=json.dumps(body).encode(),
            headers={'Authorization': f'Bearer {token()}', 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = json.loads(r.read())
            text = data['candidates'][0]['content']['parts'][0]['text']
            return json.loads(text), data.get('usageMetadata', {})
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 401: token(force=True)
            if e.code in (401, 429, 500, 502, 503, 504):
                time.sleep(min(2 ** attempt * 2, 60)); continue
            raise
        except Exception as e:
            last = e; time.sleep(min(2 ** attempt * 2, 60))
    raise last

def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 32
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    subdir = sys.argv[3] if len(sys.argv) > 3 else 'json'
    manifest = sys.argv[4] if len(sys.argv) > 4 else os.path.join(BASE, 'manifest.csv')
    rows = list(csv.DictReader(open(manifest, encoding='utf-8-sig')))
    if limit: rows = rows[:limit]
    usage_tot = {'promptTokenCount': 0, 'candidatesTokenCount': 0, 'done': 0, 'cached': 0, 'failed': 0}
    ulock = threading.Lock()
    def work(r):
        img = os.path.join(BASE, 'images', r['province'], r['district'], r['filename'])
        outdir = os.path.join(BASE, 'results', subdir, r['province'], r['district'])
        out = os.path.join(outdir, os.path.splitext(r['filename'])[0] + '.json')
        if os.path.exists(out):
            return 'cached', {}
        if not os.path.exists(img):
            return 'missing_image', {}
        try:
            parsed, usage = call(img, PROMPT2 if subdir=='json2' else PROMPT)
        except Exception as e:
            return f'FAIL {r["province"]}/{r["district"]}/{r["filename"]} {e}', {}
        parsed['_file'] = r['filename']; parsed['_province'] = r['province']; parsed['_district'] = r['district']
        parsed['_usage'] = usage
        os.makedirs(outdir, exist_ok=True)
        tmp = out + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as fh:
            json.dump(parsed, fh, ensure_ascii=False, indent=1)
        os.rename(tmp, out)
        return 'done', usage
    t0 = time.time(); n = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(work, r) for r in rows]
        for fut in as_completed(futs):
            status, usage = fut.result(); n += 1
            with ulock:
                for k in ('promptTokenCount', 'candidatesTokenCount'):
                    usage_tot[k] += usage.get(k, 0)
                if status == 'done': usage_tot['done'] += 1
                elif status == 'cached': usage_tot['cached'] += 1
                else:
                    usage_tot['failed'] += 1
                    print(status, flush=True)
            if n % 500 == 0:
                print(f'{n}/{len(rows)} elapsed={time.time()-t0:.0f}s usage={usage_tot}', flush=True)
    print(f'FINISH elapsed={time.time()-t0:.0f}s files={len(rows)} usage={usage_tot}', flush=True)
    with open(os.path.join(BASE, 'logs', f'usage_{subdir}_{int(t0)}.json'), 'w') as f:
        json.dump({'elapsed_s': time.time()-t0, 'files': len(rows), **usage_tot}, f)

if __name__ == '__main__':
    main()
