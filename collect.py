"""Common Crawl の索引ファイルを必要な所だけ読み、公開PDFを無作為に集める。使い方: SSL_CERT_FILE=/etc/ssl/cert.pem python3 -I atsumeru.py 置き場 ドメイン 個数 秒数"""
import hashlib, sys, json, random, urllib.request, urllib.parse, gzip, zlib, time, os, collections
from concurrent.futures import ThreadPoolExecutor
out, dom, n, limit = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); R = random.Random("1228" + dom); os.makedirs(out, exist_ok=True)
B = "https://data.commoncrawl.org/"; I = B + "cc-index/collections/CC-MAIN-2026-51/indexes/"
def get(u, a, l):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "pdf-text-survey/1.0", "Range": f"bytes={a}-{a+l-1}"}), timeout=25).read()
        except Exception as e: err = e; time.sleep(1 + 2 * i)
    raise err
t0 = time.time()
size = int(urllib.request.urlopen(urllib.request.Request(I + "cluster.idx", method="HEAD", headers={"User-Agent": "pdf-text-survey/1.0"}), timeout=25).headers["Content-Length"])
def first(pos):                      # pos の後の最初の行の先頭のキー
    if pos <= 0: return get(I + "cluster.idx", 0, 2000).split(b"\n")[0]
    return get(I + "cluster.idx", pos, 4000).split(b"\n")[1]
def find(key):
    lo, hi = 0, size
    while hi - lo > 4000:
        m = (lo + hi) // 2
        if first(m) < key: lo = m
        else: hi = m
    return lo
pre = ",".join(reversed(dom.split("."))).encode()
a, z = find(pre + b","), find(pre + b"-"); a = max(0, a - 2000)
blocks = [l for l in get(I + "cluster.idx", a, z - a + 6000).split(b"\n")[1:-1] if l.startswith(pre + b",")]
total = len(blocks); R.shuffle(blocks); print(dom, "index blocks", total, round(time.time() - t0), "s", flush=True)
def rows(l):
    try: _, f, o, s, *_ = l.decode().split("\t"); txt = gzip.decompress(get(I + f, int(o), int(s))).decode("utf-8", "replace")
    except Exception as e: return []
    q = []
    for x in txt.splitlines():
        if '"application/pdf"' in x and x.startswith(pre.decode() + ","): q.append(json.loads(x.split(" ", 2)[2]))
    return q
def pdf(r):
    try:
        w = gzip.decompress(get(B + r["filename"], int(r["offset"]), int(r["length"]))); b = w.split(b"\r\n\r\n", 2)[2]
        return (r, b) if 0 <= b.find(b"%PDF", 0, 1100) else (r, None)
    except Exception: return (r, None)
host = collections.Counter(); got = pdfs = 0; log = open(f"{out}/{dom}.jsonl", "w")
with ThreadPoolExecutor(4) as ex:
    for i in range(0, total, 8):
        if got >= n or time.time() - t0 > limit: break
        pick = []
        for q in ex.map(rows, blocks[i:i+8]):
            pdfs += len(q); R.shuffle(q)
            for r in q:
                h = urllib.parse.urlsplit(r["url"]).hostname
                if r.get("status") == "200" and not r.get("truncated") and host[h] < 2 and int(r["length"]) <= 3_000_000: host[h] += 1; pick.append(r)
        for r, b in ex.map(pdf, pick):
            if b is None or got >= n: continue
            name = f"{dom}-{got:03}.pdf"; open(f"{out}/{name}", "wb").write(b); log.write(json.dumps({"file": name, "url": r["url"], "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "warc": r["filename"], "offset": int(r["offset"]), "length": int(r["length"])}) + "\n"); got += 1
print(dom, "pdf rows seen", pdfs, "got", got, "hosts", len(host), round(time.time() - t0), "s")
