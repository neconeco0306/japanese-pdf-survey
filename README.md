# japanese-pdf-survey

**About 1 in 9 public Japanese PDFs loses its Japanese text, with no error, in the PDF readers inside n8n, AnythingLLM, Flowise, LobeChat, LangChain.js and LlamaIndex.TS.**

I took a random sample of PDFs on Japanese government, municipal, university and company websites from [Common Crawl](https://commoncrawl.org/) (December 2026), and read them with the same library, version and call that each tool uses.

| Reader | Half or more of the Japanese missing, no error |
|---|---|
| n8n 3.7.6, "Extract from File" and the PDF loader for AI nodes | 76 of 651 (11.7%) |
| AnythingLLM 1.21.0 | 76 of 650, before its OCR, see below |
| Flowise 3.1.4 | 76 of 650 |
| LobeChat, code of 2026-12-28 | 76 of 651 |
| LangChain.js, `@langchain/community` 1.1.29 | 76 of 651 |
| LlamaIndex.TS, `@llamaindex/readers` 3.1.22 | 76 of 651 |
| LlamaIndex (Python), `llama-index-readers-file` 0.8.0 | 57 of 651 (8.8%) |
| Open WebUI 0.14.3, default PDF engine | 57 of 651 |
| **Dify 1.21.1** | **0** |
| PyMuPDF 2.3, for comparison | 0 |

In 62 of the 76 files, not one Japanese character came back. The 76 files are on 62 different hosts. By kind of site: companies 26 of 156, universities 21 of 151, municipalities 15 of 176, government 14 of 168. The 95% range for the 11.7% is 9.4% to 14.4%. [RESULTS.md](RESULTS.md) has the table with the ranges, [results.json](results.json) every file.

If such a file goes into a knowledge base, the search does not find it and the model does not know that anything is missing.

## Why

The PDFs do not say which character each glyph is. They only name a standard table, and the reader needs its own copy. pdf.js has the tables, but in Node.js it loads them only if you pass `cMapUrl`. The first six tools in the table call pdf.js, directly or through `pdf-parse` or `unpdf`, without it. The two that use pypdf fail on most of the same files, because pypdf has only some of the tables.

It is not only a problem of old files. At least 17 of the 76 were made in 2025 or 2026, most of them with Adobe software.

## What to do

- **You use one of these tools:** [pdf-missing-cjk](https://github.com/neconeco0306/pdf-missing-cjk) finds such PDFs, and [cjk-pdf-repair](https://github.com/neconeco0306/cjk-pdf-repair) makes a copy that every reader above can read. It repaired 64 of the 76, and pdf.js then found at least 98% of the Japanese in each. It refused the other 12 because they are encrypted.
- **You write such a tool:** pass `cMapUrl` (ending in `/`) and `cMapPacked: true` to `getDocument` or `new PDFParse`. The tables are in the `cmaps` folder of `pdfjs-dist`. With them, the 76 files are read. [cjk-pdf-survival](https://github.com/neconeco0306/cjk-pdf-survival) has small PDFs for your tests.

## How it was measured

1. `collect.py` picked random blocks of the Common Crawl index for `go.jp`, `lg.jp`, `ac.jp` and `co.jp`, 200 PDFs each, at most two per host. Four were copies of another file, which leaves 796, on 453 hosts.
2. The first 10 pages were read by each reader. The reference is pdf.js 6.5.438 with its tables. 651 files have at least 20 Japanese characters in it. The other files are mostly scans.
3. For each file, `score.py` counts how many of the reference's Japanese characters the reader also returned. "Missing" means at least 20 characters, and more than half.

PDFium (in Dify) and PyMuPDF are independent of pdf.js, and both returned at least half of the reference in every file, so the reference is not the cause.

LangChain.js, LlamaIndex, LlamaIndex.TS and AnythingLLM ran their own loader code. For n8n, Flowise, LobeChat, Open WebUI and Dify, I copied the call from their source and used the version they pin. I did not run the full applications.

## Limits

- These are public files that Common Crawl has. The share among the files of a company can be different.
- Files that Common Crawl cut off, and files over 3 MB as stored there, are left out.
- AnythingLLM tries OCR when a PDF gives no text at all. 40 of the 76 gave none on the first 10 pages, so OCR may save those. I did not measure it.
- Most of these tools have other PDF engines or paid parsers as an option. Only the default was measured.
- The PDFs are not in this repository, only their place in Common Crawl. `python3 fetch.py` downloads them (500 MB).

Made with an AI assistant (Claude). Code: MIT license. Tell me if a number is wrong: an issue with the file name is enough.

---

## 日本語

**日本の公開PDFの約9個に1個で、AIの道具に読ませると日本語が黙って消えました。**

官公庁・自治体・大学・会社のサイトにあるPDFを無作為に集め、n8n、AnythingLLM、Flowise、LobeChat、LangChain.js、LlamaIndex と同じ部品・同じ版・同じ呼び方で読みました。日本語のある651個のうち76個(11.7%)で、日本語の半分以上が消えました。エラーは出ません。そのうち62個は、日本語が1文字も取れませんでした。

Dify は1個も消えませんでした。

原因は、文字を読むための変換表を、道具が読み込んでいない事です。古いPDFだけでなく、2025〜26年に作られた物でも起きます。

- 自分のPDFを調べる: [pdf-missing-cjk](https://github.com/neconeco0306/pdf-missing-cjk)
- 直した写しを作る: [cjk-pdf-repair](https://github.com/neconeco0306/cjk-pdf-repair)(76個中64個が直りました。残りは暗号つきなので断ります)

公開されているPDFでの割合なので、会社の中の文書では違うかもしれません。
