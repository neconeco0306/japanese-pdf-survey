"""Get the PDFs of manifest.jsonl from Common Crawl into pdf/."""
import gzip, hashlib, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
os.makedirs("pdf", exist_ok=True)
def one(r):
    p = "pdf/" + r["file"]
    if os.path.exists(p) and hashlib.sha256(open(p, "rb").read()).hexdigest() == r["sha256"]: return True
    for i in range(4):
        try:
            q = urllib.request.Request("https://data.commoncrawl.org/" + r["warc"], headers={"User-Agent": "japanese-pdf-survey/1.0", "Range": f"bytes={r['offset']}-{r['offset']+r['length']-1}"})
            b = gzip.decompress(urllib.request.urlopen(q, timeout=40).read()).split(b"\r\n\r\n", 2)[2]
            if hashlib.sha256(b).hexdigest() == r["sha256"]: open(p, "wb").write(b); return True
            return False
        except Exception as e: time.sleep(2 + 3 * i)
    return False
with ThreadPoolExecutor(6) as ex: ok = list(ex.map(one, map(json.loads, open("manifest.jsonl"))))
print(sum(ok), "of", len(ok)); sys.exit(sum(ok) != len(ok))
