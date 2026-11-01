"""Private (not published). Fetches the Constituição Estadual and the Leis Complementares of São Paulo from ALESP.

    python -X utf8 fetch.py [--types 2,9] [--limit N]

One process, one request at a time, at least 3 s between requests (two hosts: baleg-api-prd.al.sp.gov.br and
www.al.sp.gov.br), at most 5,000 requests per host per UTC day (then it waits for the next UTC day; counts in
.cache/daily.json). Any challenge (403/429 or a challenge/captcha page) stops it for good: .cache/STOPPED.
Cache: .cache/raw/<sha256(url)>, .cache/requests.jsonl. Index: .cache/index.json (norma records with the text URLs).
"""
import argparse, hashlib, json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / '.cache'
RAW = CACHE / 'raw'
RAW.mkdir(parents=True, exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
API = 'https://baleg-api-prd.al.sp.gov.br'
_last = [0.0]
DELAY = 3.0  # coordinator rule 2026-10-31: no stated Crawl-delay -> at most 1 request per 3 s
PER_DAY = 5000  # requests per host per UTC day
DAILY = CACHE / 'daily.json'
STOPPED = CACHE / 'STOPPED'


def count_request(url):
    """Counts a request against its host for the UTC day; sleeps until the next UTC day when the host is at PER_DAY."""
    host = url.split('/')[2]
    while True:
        day = time.strftime('%Y-%m-%d', time.gmtime())
        d = json.loads(DAILY.read_text(encoding='utf-8')) if DAILY.exists() else {}
        d = {day: d.get(day, {})}
        if d[day].get(host, 0) < PER_DAY:
            d[day][host] = d[day].get(host, 0) + 1
            DAILY.write_text(json.dumps(d), encoding='utf-8')
            return
        print(f'{host}: {PER_DAY} requests today, waiting for the next UTC day', flush=True)
        time.sleep(86400 - time.time() % 86400 + 60)


def challenge(code, path):
    if code in ('403', '429'):
        return True
    try:
        body = Path(path).read_bytes()
        if code == '200' and len(body) > 30000:  # a law page, not an interstitial (law texts can say "acesso negado")
            return False
        head = body[:20000].lower()
    except OSError:
        return False
    return any(m in head for m in (b'cf-challenge', b'challenge-platform', b'captcha', b'just a moment', b'access denied'))


def get(url, delay=DELAY):
    p = RAW / hashlib.sha256(url.encode()).hexdigest()
    if p.exists():
        return p.read_bytes()
    if Path(str(p) + '.404').exists():
        return None
    code = ''
    if STOPPED.exists():
        raise SystemExit(f'stopped for good: {STOPPED.read_text(encoding="utf-8")}')
    delay = max(delay, DELAY)
    for i in range(5):
        w = delay - (time.time() - _last[0])
        if w > 0:
            time.sleep(w)
        count_request(url)
        _last[0] = time.time()
        r = subprocess.run(['curl', '-sS', '-L', '--compressed', '-m', '120', '-A', UA, '-o', str(p) + '.tmp',
                            '-w', '%{http_code}', url], capture_output=True)
        code = r.stdout.decode().strip()
        with open(CACHE / 'requests.jsonl', 'a', encoding='utf-8') as f:
            f.write(json.dumps({'url': url, 'status': code, 'at': time.strftime('%Y-%m-%dT%H:%M:%S')}) + '\n')
        if challenge(code, str(p) + '.tmp'):
            STOPPED.write_text(f'{code} challenge on {url} at {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())} UTC',
                               encoding='utf-8')
            raise SystemExit(f'challenge ({code}) on {url}: stopped for good')
        if code == '200':
            os.replace(str(p) + '.tmp', p)
            return p.read_bytes()
        if code in ('404', '410'):
            Path(str(p) + '.404').touch()
            return None
        if code.startswith('5'):
            time.sleep(30 * (i + 1))
        else:
            time.sleep(5 * (i + 1))
    raise RuntimeError(f'{url}: {code}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--types', default='2')
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    idx_p = CACHE / 'index.json'
    idx = json.loads(idx_p.read_text(encoding='utf-8')) if idx_p.exists() else {}
    ids = ['155101']  # Constituição Estadual
    for t in a.types.split(','):
        page = 0
        while True:
            b = get(f'{API}/normas?idsTipo={t}&idsSituacao=1&page={page}&size=100')
            d = json.loads(b)
            ids += [c['idNorma'] for c in d['content']]
            if d.get('last', True) or not d['content']:
                break
            page += 1
    if a.limit:
        ids = ids[:a.limit]
    print(len(ids), 'normas', flush=True)
    for n, i in enumerate(ids):
        rec = json.loads(get(f'{API}/norma/{i}'))
        for k in ('urlIntegraOriginal', 'urlIntegraAtualizada'):
            if rec.get(k):
                get(rec[k])
        idx[i] = {k: rec.get(k) for k in ('idNorma', 'tipo', 'nuNorma', 'data', 'dataPublicacao', 'nomeNorma', 'dsEmenta',
                                           'dsSituacao', 'nomePublicacaoDO', 'urlPublicacaoDO', 'urlIntegraOriginal',
                                           'urlIntegraAtualizada', 'completa')}
        if n % 20 == 0:
            idx_p.write_text(json.dumps(idx, ensure_ascii=False, indent=0), encoding='utf-8')
            print(n, rec.get('nomeNorma'), flush=True)
    idx_p.write_text(json.dumps(idx, ensure_ascii=False, indent=0), encoding='utf-8')
    print('done', len(idx), flush=True)


if __name__ == '__main__':
    sys.exit(main())
