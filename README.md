# japanese-pdf-survey

**In a sample of public Japanese PDFs with text, about 1 in 9 lost half or more of its Japanese in the default PDF readers of n8n, LobeChat, Flowise and AnythingLLM. The read call reports success.**

The sample is random PDFs from Japanese government, municipal, university and company websites in [Common Crawl](https://commoncrawl.org/) (December 2026), the same number from each of the four. I read them with the library, the version and the options that each tool uses.

| Reader | Half or more of the Japanese missing or wrong |
|---|---|
| n8n 3.7.6, "Extract from File" and the PDF loader for AI nodes | 76 of 651 (11.7%) |
| LobeChat, commit `faa2118`, both the file loader and the knowledge base loader | 76 of 651 and 76 of 650 |
| Flowise 3.1.4, PDF node with its default settings | 76 of 650 |
| AnythingLLM 1.21.0 | 76 of 650. For 39 of them it then tries OCR, see below |
| Open WebUI 0.14.3, default PDF engine | 57 of 651 (8.8%), wrong characters |
| LlamaIndex (Python), `llama-index-readers-file` 0.8.0 | 57 of 651, wrong characters |
| **Dify 1.21.1** | **0** |
| PyMuPDF 2.3, for comparison | 0 |
| No longer maintained: LangChain.js `@langchain/community` 1.1.29, LlamaIndex.TS `@llamaindex/readers` 3.1.22 | 76 of 651 each |

With pdf.js, not one Japanese character came back from 62 of the 76 files. The 76 files are on 62 different hosts. By kind of site: companies 26 of 156, universities 21 of 151, municipalities 15 of 176, government 14 of 168. The 95% range for the 11.7% is 9.4% to 14.4%. [RESULTS.md](RESULTS.md) has the table with the ranges, [results.json](results.json) every file.

## What the user sees

- **40 of the 76 files give no text at all** on the first 10 pages with pdf.js. A tool can notice that, and some do: n8n's knowledge feature refuses such a file, and AnythingLLM tries OCR. AnythingLLM's OCR reads English unless you choose another language. I did not measure what it gets.
- **The other 36 give some text**, such as numbers, Latin letters or part of the Japanese. Nothing looks wrong to the tool. In a knowledge base, the search does not find the missing part, and the model is not told about it.

- **With pypdf, in Open WebUI and LlamaIndex (Python), all 57 files give text.** It has at least 80% as many characters as the correct text, but they are other characters. In 42 files, none of them is Japanese.

pdf.js can write a warning about `cMapUrl` to the server's log. The caller gets no error.

## Why

These PDFs do not say which character each glyph is. They only name a standard table, and the reader needs its own copy. pdf.js has the tables, but in Node.js it loads them only if you pass `cMapUrl`. The tools with 76 call pdf.js, directly or through another package, without it. The two with 57 use pypdf, which has only some of the tables.

It is not only a problem of old files. At least 17 of the 76 were made in 2025 or 2026, 14 of those with Adobe software ([affected.jsonl](affected.jsonl)).

## What to do

- **You use one of these tools:** [cjk-pdf-repair](https://github.com/neconeco0306/cjk-pdf-repair) makes a repaired copy, or says that there is nothing to repair. It repaired 64 of the 76, and pdf.js without the tables then returned as many Japanese characters as with them. It refused the other 12 because they are encrypted.
- **You write such a tool, with `pdfjs-dist` or `pdf-parse` 2.x:** pass `cMapUrl` (a path ending in `/`) and `cMapPacked: true` to `getDocument` or `new PDFParse`. The tables are in the `cmaps` folder of `pdfjs-dist`. With them, pdf.js reads the 76 files.
- **With `pdf-parse` 1.x:** move to 2.x or to `pdfjs-dist` first. It contains pdf.js 1.10.100, which loads the tables with `XMLHttpRequest`, so in Node.js `cMapUrl` alone does not help. I tried it on the 76 files, and none got better.

[cjk-pdf-survival](https://github.com/neconeco0306/cjk-pdf-survival) has small PDFs for your tests.

## How it was measured

1. `collect.py` picked random blocks of the Common Crawl index for `go.jp`, `lg.jp`, `ac.jp` and `co.jp`, 200 PDFs each, at most two per host. Four were copies of another file, which leaves 796, on 453 hosts.
2. The first 10 pages were read by each reader. The reference is pdf.js 6.5.438 with its tables. 651 files have at least 20 Japanese characters in it. The other files are mostly scans.
3. For each file, `score.py` counts how many of the reference's Japanese characters the reader also returned. A file is in the table if more than half of them, and at least 20, are missing. A wrong character counts as missing.

PDFium (in Dify) and PyMuPDF are independent of pdf.js, and both returned at least half of the reference in every file, so the reference is not the cause.

LangChain.js, LlamaIndex, LlamaIndex.TS and AnythingLLM ran their own loader code. For n8n, Flowise, LobeChat, Open WebUI and Dify, I copied the call from their source and used the version they pin. I did not run the full applications on these files. I did run the real n8n 3.7.6 on the 17 small test PDFs of [cjk-pdf-survival](https://github.com/neconeco0306/cjk-pdf-survival/blob/main/.github/workflows/n8n.yml): "Extract from File" lost all the Japanese, Chinese and Korean text in each, and the run ended with `success`.

## Limits

- The four kinds of site have equal weight, which is not their real share of the web. The rate goes from 8% (government) to 17% (companies).
- These are public files that Common Crawl has. The rate among the files inside a company can be different.
- Files that Common Crawl cut off, and files over 3 MB as stored there, are left out.
- Most of these tools have other PDF engines or paid parsers as an option. Only the default was measured.
- The PDFs are not in this repository, only their place in Common Crawl. `python3 fetch.py` downloads them (500 MB).

Made with an AI assistant (Claude). Code: MIT license. Tell me if a number is wrong: an issue with the file name is enough.

---

## 日本語

**文字の入った日本の公開PDFを651個調べたら、約9個に1個で、AIの道具に読ませると日本語の半分以上が消えるか、別の文字に化けました。読み取りは「成功」と返ります。**

官公庁・自治体・大学・会社のサイトから同じ数ずつPDFを無作為に集め、それぞれの道具と同じ部品・同じ版・同じ設定で読みました。

- n8n、LobeChat、Flowise、AnythingLLM: 76個(11.7%)
- Open WebUI、LlamaIndex(Python): 57個(8.8%)。こちらは消えずに、ほぼ同じ量の別の文字に化けます
- Dify: 0個

76個のうち40個は、文字が1つも取れません(最初の10ページ)。これは道具の側で気づけます。n8nのナレッジ機能は登録を断り、AnythingLLMは画像からの読み取り(OCR、最初の設定は英語)を試します。残りの36個は数字や一部の文字だけが残るので、道具も使う人も気づきにくい物です。

原因は、文字を読むための変換表を、道具が読み込んでいない事です。古いPDFだけでなく、2025〜26年に作られた物でも起きます。

直した写しを作る道具: [cjk-pdf-repair](https://github.com/neconeco0306/cjk-pdf-repair)。直す所がなければ、そう表示します(76個中64個が直りました。残りは暗号つきなので断ります)

公開されているPDFでの割合なので、会社の中の文書では違うかもしれません。この割合は、道具の全体でなく、PDFを読む部分だけで測りました。n8nだけは本物も動かし、小さな試験用PDF 17個の全部で同じ事が起きると確かめました。
