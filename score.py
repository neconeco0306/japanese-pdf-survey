"""Compares every out/*.jsonl with the reference, pdf.js with its map files. Writes RESULTS.md and results.json."""
import glob, json, math, os, sys
L = lambda f: {r["file"]: r for r in map(json.loads, open(f, encoding="utf-8"))}
R = {os.path.basename(f)[:-6]: L(f) for f in glob.glob("out/*.jsonl")}; ref = R.pop("pdfjs-maps"); versions = {os.path.basename(f)[:-8]: open(f).read().strip() for f in glob.glob("out/*.version")}
n = lambda b: sum(b.values()); base = {f: r["bag"] for f, r in ref.items() if "bag" in r and n(r["bag"]) >= 20}
rows, res = [], {}
for k in sorted(R):
    lost = half = err = 0; per = {}
    for f, b in base.items():
        r = R[k].get(f, {"error": "no result"})
        if "error" in r: err += 1; per[f] = "error"; continue
        got = sum(min(v, r["bag"].get(c, 0)) for c, v in b.items()); t = n(b); per[f] = round(got / t, 3)
        if t - got >= 20 and got < .95 * t: lost += 1
        if t - got >= 20 and got < .5 * t: half += 1
    m = max(1, len(base) - err); p = half / m; z = 1.96; c = (p + z*z/(2*m)) / (1 + z*z/m); s = z * math.sqrt(p*(1-p)/m + z*z/(4*m*m)) / (1 + z*z/m)      # Wilson interval
    rows.append(f"| {k} | {versions.get(k, '')} | {m} | **{half} ({p:.1%})** | {max(0, c-s):.1%} to {c+s:.1%} | {lost} | {err} |"); res[k] = {"read": m, "half_missing": half, "some_missing": lost, "errors": err, "found": per}
short = sum("bag" in r and n(r["bag"]) < 20 for r in ref.values()); bad = sum("error" in r for r in ref.values())
open("RESULTS.md", "w", encoding="utf-8").write(f"# Results\n\n{len(ref)} PDFs. {len(base)} have at least 20 Japanese characters on the first 10 pages when read with pdf.js and its map files, the reference here. {short} have fewer (scans, mostly, and other languages), {bad} could not be opened.\n\n| Reader | Version | PDFs read without an error | Half or more of the Japanese missing, no error | 95% range | At least 5% missing | Errors |\n|---|---|---|---|---|---|---|\n" + "\n".join(rows) + "\n")
json.dump({"versions": versions, "reference_characters": {f: n(b) for f, b in base.items()}, "readers": res}, open("results.json", "w"), indent=0); print(open("RESULTS.md").read())
