// node read.mjs READER [folder]: like read.py, for the JavaScript readers. Run in a folder that has the reader's packages.
import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module"; import { pathToFileURL } from "node:url"; import { spawn } from "node:child_process";
const [name, src = "pdf", one] = process.argv.slice(2), N = 10, req = createRequire(path.join(process.cwd(), "x.js"));
const imp = async m => import(pathToFileURL(m.startsWith("/") ? m : req.resolve(m)));
const RE = /[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff\u{20000}-\u{3ffff}]/gu;
const bag = t => { const b = {}; for (const c of t.normalize("NFKC").match(RE) || []) b[c] = (b[c] || 0) + 1; return b; };
const pdfjs = async (f, o) => { const { getDocument } = await imp("pdfjs-dist/legacy/build/pdf.mjs"); const d = await getDocument({ data: new Uint8Array(fs.readFileSync(f)), ...o }).promise; let t = ""; for (let i = 1; i <= Math.min(N, d.numPages); i++) t += (await (await d.getPage(i)).getTextContent()).items.map(x => x.str || "").join(""); return t; };
const page = (d, i) => d.metadata?.loc?.pageNumber ?? d.metadata?.page_number ?? i + 1;
let whole;   // is there any text in the whole file? Some tools act on that
const docs = d => (whole = d.some(x => (x.pageContent ?? x.text).trim()), d).filter((x, i) => page(x, i) <= N).map(x => x.pageContent ?? x.text).join("");
const readers = {
  "pdfjs-maps": f => pdfjs(f, { cMapUrl: path.join(path.dirname(req.resolve("pdfjs-dist/package.json")), "cmaps") + "/", cMapPacked: true }),   // the reference
  "pdfjs": f => pdfjs(f, {}),
  "n8n-extract": f => pdfjs(f, {}),                          // packages/nodes-base/utils/binary.ts: readPDF({ password, data })
  "lobechat-file": f => pdfjs(f, { useSystemFonts: true }),  // packages/file-loaders/src/loaders/pdf/index.ts
  "lobechat-knowledge": async f => (await req("pdf-parse")(new Uint8Array(fs.readFileSync(f)), { max: N })).text,   // src/libs/document-loaders/loaders/pdf/index.ts (it reads all pages)
  "n8n-loader": async f => { const { PDFParse } = await imp(req.resolve("pdf-parse").replace("cjs/index.cjs", "esm/index.js")); return (await new PDFParse({ data: fs.readFileSync(f) }).getText({ pageJoiner: "" })).pages.slice(0, N).map(p => p.text).join(""); },   // n8n-pdf-loader.ts
  "anythingllm": async f => docs(await new (req("./PDFLoader.cjs"))(f).load()),                                     // its own file
  "langchain-js": async f => docs(await new (await imp("@langchain/community/document_loaders/fs/pdf")).PDFLoader(f).load()),   // the package itself
  "flowise": async f => docs(await new (await imp("@langchain/community/document_loaders/fs/pdf")).PDFLoader(new Blob([fs.readFileSync(f)]), { pdfjs: () => imp("pdf-parse/lib/pdf.js/v1.10.100/build/pdf.js").then(m => m.default ?? m) }).load()),   // nodes/documentloaders/Pdf/Pdf.ts
  "llamaindex-ts": async f => docs(await new (await imp("@llamaindex/readers/pdf")).PDFReader().loadDataAsContent(new Uint8Array(fs.readFileSync(f)))),
};
if (one) { console.log = console.warn = () => {}; let r; try { const t = await readers[name](one); r = { bag: bag(t), chars: [...t.replace(/\s/g, "")].length, whole }; } catch (e) { r = { error: String(e?.message ?? e).slice(0, 100) }; } fs.writeSync(1, "\n@@" + JSON.stringify(r) + "\n"); process.exit(0); }
const files = fs.readdirSync(src).filter(f => f.endsWith(".pdf")).sort(), res = [];
const run = f => new Promise(ok => { const p = spawn(process.execPath, [process.argv[1], name, src, path.resolve(src, f)], { stdio: ["ignore", "pipe", "ignore"] }); let s = ""; p.stdout.on("data", d => s += d); const t = setTimeout(() => p.kill("SIGKILL"), 90000); p.on("close", () => { clearTimeout(t); const m = s.split("\n@@")[1]; ok({ file: f, ...(m ? JSON.parse(m) : { error: "timeout or crash" }) }); }); });
let i = 0; await Promise.all([0, 1, 2, 3].map(async () => { while (i < files.length) { const k = i++; res[k] = await run(files[k]); } }));
const out = process.env.OUT || "out"; fs.mkdirSync(out, { recursive: true }); fs.writeFileSync(`${out}/${name}.jsonl`, res.map(r => JSON.stringify(r)).join("\n") + "\n");
