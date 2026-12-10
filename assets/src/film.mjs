// node film.mjs <page.html> <width> <height> <folder> [frames a second] [scale]: one picture for every frame of a page that has seek(seconds) and LENGTH
import { spawn } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path"; import { pathToFileURL } from "node:url"
const [page, w, h, folder, fps = 30, scale = 1] = process.argv.slice(2), profile = fs.mkdtempSync(path.join(os.tmpdir(), "film-"))
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless=new", "--remote-debugging-port=0", "--use-mock-keychain", "--hide-scrollbars",
  "--allow-file-access-from-files", "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1", "--user-data-dir=" + profile, pathToFileURL(path.resolve(page)) + "#film"])
const port = await new Promise(ok => chrome.stderr.on("data", d => { const m = /127\.0\.0\.1:(\d+)/.exec(d); if (m) ok(m[1]) }))
const tab = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t => t.type === "page")
const ws = new WebSocket(tab.webSocketDebuggerUrl), waiting = {}; let id = 0
await new Promise(ok => ws.onopen = ok)
ws.onmessage = e => { const m = JSON.parse(e.data); waiting[m.id]?.(m) }
const ask = (method, params = {}) => new Promise((ok, no) => { waiting[++id] = m => m.error || m.result.exceptionDetails ? no(new Error(JSON.stringify(m))) : ok(m.result); ws.send(JSON.stringify({ id, method, params })) })
const run = expression => ask("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true })
await ask("Emulation.setDeviceMetricsOverride", { width: +w, height: +h, deviceScaleFactor: +scale, mobile: false })
await ask("Emulation.setDefaultBackgroundColorOverride", { color: { r: 0, g: 0, b: 0, a: 0 } })
const length = (await run(`new Promise(ok => document.readyState === "complete" ? ok() : addEventListener("load", ok)).then(() => Promise.all([...document.images].map(i => i.decode()))).then(() => LENGTH)`)).result.value
fs.mkdirSync(folder, { recursive: true })
const shoot = async (t, name) => { await run(`seek(${t})`); fs.writeFileSync(path.join(folder, name), Buffer.from((await ask("Page.captureScreenshot", { format: "png" })).data, "base64")) }
for (let i = 0; i < Math.round(length * fps); i++) await shoot(i / fps, String(i).padStart(4, "0") + ".png")
await shoot((await run("STILL")).result.value, "still.png")
ws.close(); chrome.kill()
