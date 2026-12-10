#!/usr/bin/env node
/**
 * WEAVE // DINK — Physical CC0 Noun Banknote Mint & Cryptographic Paper Key Generator
 * Uses official @nouns/assets + @nouns/sdk + Node ECDSA (prime256v1) to mint a
 * print-ready 8-denomination physical pickleball reserve sheet (1, 2, 5, 10, 20, 50, 100, 500 DINK).
 */
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const { ImageData, getNounData } = require("@nouns/assets");
const { buildSVG } = require("@nouns/sdk");

const SERIES = [
  { denom: 1, code: "ONE", title: "KITCHEN FROG · 1/N NOTE", motto: "ONE PICKLEBALL RESERVE", bg: "#f0fdf4", ink: "#065f46", accent: "#10b981", seed: { background: 0, body: 14, accessory: 0, head: 89, glasses: 15 } },
  { denom: 2, code: "TWO", title: "0-0-2 LUCKY DEUCE NOTE", motto: "START OF EVERY MONEY GAME", bg: "#f0fdfa", ink: "#0f766e", accent: "#f43f5e", seed: { background: 0, body: 28, accessory: 32, head: 234, glasses: 18 } },
  { denom: 5, code: "FIVE", title: "ERNE TIGER · WOOLWEAVE", motto: "FIVE NOUNS COURT TENDER", bg: "#eff6ff", ink: "#1e3a8a", accent: "#3b82f6", seed: { background: 0, body: 5, accessory: 130, head: 249, glasses: 4 } },
  { denom: 10, code: "TEN", title: "THE KITCHEN · NVZ NOTE", motto: "STAY OUT OF THE KITCHEN", bg: "#fef2f2", ink: "#991b1b", accent: "#f97316", seed: { background: 1, body: 23, accessory: 88, head: 43, glasses: 13 } },
  { denom: 20, code: "TWENTY", title: "AROUND-THE-POST FLAMINGO", motto: "TWENTY PICKLEBALLS", bg: "#fff7ed", ink: "#9a3412", accent: "#14b8a6", seed: { background: 1, body: 20, accessory: 53, head: 86, glasses: 6 } },
  { denom: 50, code: "FIFTY", title: "SPEED-UP LIGHTNING BANGER", motto: "IN NOUNS WE TRUST", bg: "#fefce8", ink: "#1e293b", accent: "#eab308", seed: { background: 0, body: 13, accessory: 15, head: 116, glasses: 2 } },
  { denom: 100, code: "ONE HUNDRED", title: "SOVEREIGN PICKLE RESERVE", motto: "IN DINK WE TRUST", bg: "#18181b", ink: "#fef08a", accent: "#eab308", dark: true, seed: { background: 1, body: 9, accessory: 46, head: 152, glasses: 15 } },
  { denom: 500, code: "FIVE HUNDRED", title: "GOLDEN SLAM TOURNAMENT BOND", motto: "CHAMPIONSHIP ESCROW BOND", bg: "#1e1b4b", ink: "#fde68a", accent: "#c084fc", dark: true, seed: { background: 1, body: 22, accessory: 10, head: 63, glasses: 11 } },
];

function deterministicMatrixSVG(hexHash, fg) {
  const bits = BigInt("0x" + hexHash);
  let rects = "";
  const N = 13;
  for (let r = 0; r < N; r++) {
    for (let c = 0; c < N; c++) {
      const finder = (r < 3 && c < 3) || (r < 3 && c >= N - 3) || (r >= N - 3 && c < 3);
      const bitIdx = BigInt((r * N + c) % 250);
      const on = finder ? !(r === 1 && c === 1) : ((bits >> bitIdx) & 1n) === 1n;
      if (on) rects += `<rect x="${c * 6}" y="${r * 6}" width="5.2" height="5.2" fill="${fg}" rx="0.8"/>`;
    }
  }
  return `<svg viewBox="0 0 78 78" width="68" height="68">${rects}</svg>`;
}

const minted = SERIES.map((item, idx) => {
  const { publicKey, privateKey } = crypto.generateKeyPairSync("ec", { namedCurve: "prime256v1" });
  const pubDer = publicKey.export({ type: "spki", format: "der" }).toString("hex");
  const privDer = privateKey.export({ type: "pkcs8", format: "der" }).toString("hex");
  const serial = `PB-${String(item.denom).padStart(3, "0")}-${crypto.randomBytes(3).toString("hex").toUpperCase()}-N`;
  const noteHash = crypto.createHash("sha256").update(serial + ":" + pubDer).digest("hex");
  const sig = crypto.sign("sha256", Buffer.from(noteHash, "hex"), privateKey).toString("hex");

  const { parts } = getNounData(item.seed);
  // Transparent background SVG so woven guilloche shows behind the CC0 Noun
  const rawSvg = buildSVG(parts, ImageData.palette, "").replace('fill="#"', 'fill="none"');
  return { ...item, serial, noteHash, pubFingerprint: pubDer.slice(-24), claimSecret: privDer.slice(-20), sig: sig.slice(0, 36), nounSvg: rawSvg };
});

const distDir = path.join(__dirname, "..", "dist");
fs.mkdirSync(distDir, { recursive: true });

const html = `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>WEAVE // DINK — CC0 Nouns Printable Physical Currency Sheet (300 DPI Vector)</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; background: #f4f3ee; color: #111827; padding: 24px; }
  .toolbar { max-width: 1080px; margin: 0 auto 20px; display: flex; justify-content: space-between; align-items: center; background: #111827; color: #f9fafb; padding: 14px 20px; border-radius: 12px; }
  .toolbar button { background: #10b981; color: #052e16; border: none; font-weight: 800; padding: 10px 18px; border-radius: 8px; cursor: pointer; font-family: inherit; }
  .sheet { max-width: 1080px; margin: 0 auto; display: grid; grid-template-columns: repeat(2, 1fr); gap: 18px; }
  .bill { position: relative; aspect-ratio: 16 / 9; border-radius: 10px; border: 2px dashed #9ca3af; padding: 10px; background: #fff; page-break-inside: avoid; }
  .bill-inner { position: relative; width: 100%; height: 100%; border: 3px double var(--ink); border-radius: 6px; background: var(--bg); color: var(--ink); overflow: hidden; display: grid; grid-template-columns: 1fr 140px 88px; padding: 12px; align-items: center; }
  .weave-bg { position: absolute; inset: 0; opacity: 0.14; background-image: repeating-linear-gradient(45deg, var(--ink) 0, var(--ink) 1px, transparent 1px, transparent 9px), repeating-linear-gradient(-45deg, var(--accent) 0, var(--accent) 1px, transparent 1px, transparent 9px); pointer-events: none; }
  .holo-strip { position: absolute; top: 0; bottom: 0; right: 92px; width: 22px; background: linear-gradient(180deg, #fde047, #5eead4, #f472b6, #93c5fd, #fde047); opacity: 0.78; border-left: 1px solid var(--ink); border-right: 1px solid var(--ink); display: flex; flex-direction: column; justify-content: space-around; align-items: center; font-size: 9px; color: #111; font-weight: 900; }
  .left-col { position: relative; z-index: 2; display: flex; flex-direction: column; justify-content: space-between; height: 100%; padding-right: 8px; }
  .denom-big { font-size: 34px; font-weight: 900; line-height: 1; letter-spacing: -1px; }
  .title { font-size: 11px; font-weight: 800; letter-spacing: 0.6px; margin-top: 3px; }
  .serial { font-size: 10px; font-weight: 700; opacity: 0.9; }
  .noun-medallion { position: relative; z-index: 2; width: 126px; height: 126px; border-radius: 50%; border: 2.5px solid var(--ink); display: flex; align-items: center; justify-content: center; overflow: hidden; background: rgba(255,255,255,0.12); }
  .noun-medallion svg { width: 112px; height: 112px; }
  .qr-col { position: relative; z-index: 2; display: flex; flex-direction: column; align-items: flex-end; justify-content: space-between; height: 100%; text-align: right; }
  .qr-box { background: #fff; padding: 4px; border-radius: 6px; border: 1.5px solid var(--ink); }
  @media print {
    body { background: #fff; padding: 0; }
    .toolbar { display: none; }
    .sheet { gap: 10px; max-width: 100%; }
  }
</style>
</head>
<body>
  <div class="toolbar">
    <div>
      <div style="font-weight:900;font-size:15px;">⌐◨-◨ WEAVE // DINK — CC0 NOUNS PHYSICAL RESERVE PRESS</div>
      <div style="font-size:12px;opacity:0.8;">8 Cryptographically Signed ECDSA P-256 Bearer Bills · Cut along dashed trim guides</div>
    </div>
    <button onclick="window.print()">Print 300-DPI Vector Sheet</button>
  </div>
  <div class="sheet">
    ${minted.map(m => `
      <div class="bill" style="--bg:${m.bg};--ink:${m.ink};--accent:${m.accent};">
        <div class="bill-inner">
          <div class="weave-bg"></div>
          <div class="holo-strip"><span>⌐◨</span><span>●</span><span>⌐◨</span><span>●</span></div>
          <div class="left-col">
            <div>
              <div style="font-size:9px;font-weight:800;letter-spacing:1.2px;opacity:0.85;">PICKLEBALL RESERVE NOTE · CC0</div>
              <div class="denom-big">${m.denom} <span style="font-size:14px;">DINK</span></div>
              <div class="title">${m.title}</div>
            </div>
            <div>
              <div class="serial">${m.serial}</div>
              <div style="font-size:9px;opacity:0.78;">SIG:${m.sig.slice(0, 20)}…</div>
              <div style="font-size:9px;font-weight:800;margin-top:2px;">${m.motto}</div>
            </div>
          </div>
          <div class="noun-medallion">${m.nounSvg}</div>
          <div class="qr-col">
            <div style="font-size:16px;font-weight:900;">${m.denom}</div>
            <div class="qr-box">${deterministicMatrixSVG(m.noteHash, "#111827")}</div>
            <div style="font-size:8px;opacity:0.85;">CLAIM KEY<br/>${m.claimSecret.slice(0, 10)}</div>
          </div>
        </div>
      </div>
    `).join("")}
  </div>
</body>
</html>`;

fs.writeFileSync(path.join(distDir, "printable_cc0_dink_sheet.html"), html);
fs.writeFileSync(path.join(distDir, "mint_manifest.json"), JSON.stringify(minted.map(({ nounSvg, ...rest }) => rest), null, 2));
console.log("Minted 8 cryptographic CC0 Noun DINK bills -> dist/printable_cc0_dink_sheet.html");
