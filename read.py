"""python read.py READER: writes out/READER.jsonl with how often each Chinese/Japanese character occurs on the first 10 pages of each PDF."""
import collections, json, multiprocessing as mp, os, sys, unicodedata, glob, logging
name = sys.argv[1]; src = sys.argv[2] if len(sys.argv) > 2 else "pdf"; N = 10
def cjk(c): o = ord(c); return 0x3040 <= o <= 0x30ff or 0x3400 <= o <= 0x9fff or 0xf900 <= o <= 0xfaff or 0x20000 <= o <= 0x3ffff
def bag(t): return dict(collections.Counter(c for c in unicodedata.normalize("NFKC", t) if cjk(c)))
def open_webui(f):          # backend/open_webui/retrieval/loaders/pdf.py calls PdfReader(file) and page.extract_text(...)
    from pypdf import PdfReader
    return "".join(p.extract_text() for p in PdfReader(f).pages[:N])
def llama_index(f):         # the package itself
    from pathlib import Path; from llama_index.readers.file import PDFReader
    return "".join(d.text for d in PDFReader().load_data(Path(f))[:N])
def dify(f):                # api/core/rag/extractor/pdf_extractor.py: page.get_textpage().get_text_range()
    import pypdfium2
    d = pypdfium2.PdfDocument(f); return "".join(d[i].get_textpage().get_text_range() for i in range(min(N, len(d))))
def pymupdf(f):
    import pymupdf
    d = pymupdf.open(f); return "".join(d[i].get_text() for i in range(min(N, len(d))))
def work(f, q):
    logging.disable(50)
    try: t = globals()[name.replace("-", "_")](f); q.put({"bag": bag(t), "chars": len("".join(t.split()))})
    except BaseException as e: q.put({"error": type(e).__name__ + ": " + str(e)[:80]})
def run(f):
    q = mp.Queue(); p = mp.Process(target=work, args=(f, q)); p.start()
    try: r = q.get(timeout=90)
    except Exception: r = {"error": "timeout or crash"}
    p.kill(); p.join(); return {"file": os.path.basename(f), **r}
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs("out", exist_ok=True)
    with ThreadPoolExecutor(4) as ex, open(f"out/{name}.jsonl", "w") as o:
        for r in ex.map(run, sorted(glob.glob(src + "/*.pdf"))): o.write(json.dumps(r, ensure_ascii=False) + "\n")
