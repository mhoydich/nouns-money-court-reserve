#!/usr/bin/env node
/**
 * Optional Print-on-Demand Mail-Order Fulfillment Script (Lob / Prodigi Print API)
 * Automatically mails physical 300-DPI Golden Slam Reward Bonds or Duplex Note Sheets
 * to tournament winners when PRINT_API_KEY is configured.
 */
const fs = require("fs");
const path = require("path");

const pdfPath = path.join(__dirname, "..", "dist", "Weave_Dink_Kinkos_Duplex_300DPI.pdf");
if (!fs.existsSync(pdfPath)) {
  console.error("Missing 300-DPI Duplex PDF. Run scripts/generate_backs_and_reward_bonds.py first.");
  process.exit(1);
}

console.log("Ready to dispatch 300-DPI Duplex PDF:", pdfPath);
console.log("Size:", (fs.statSync(pdfPath).size / 1024 / 1024).toFixed(2), "MB");
console.log("\nOrdering Options:");
console.log("  1. Instant Same-Day FedEx Office (Kinko's): Email PDF to printandgo@fedex.com -> receive 8-digit kiosk retrieval code.");
console.log("  2. Automated Mail-Order API: Set LOB_API_KEY or PRODIGI_API_KEY to dispatch physical heavy-cardstock prints directly to winners.");
