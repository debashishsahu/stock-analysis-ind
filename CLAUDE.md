# Stock analysis: handoff from a claude.ai chat (16 Dec 2026)

## What this is
A screen of 633 Indian stocks (Damodaran style). 64 were marked GREEN. Those 64 were revalued and shown
in a plain-language web page for a non-expert reader. Not investment advice.

## Files
- Stock Analysis Consolidated.xlsx: tabs "All Stocks", "Revalued Dec-2026", "Valuation - Green Picks"
- page.html: web page template; info.txt: one-line business and risk per company
- build.py: reads the workbook and info.txt, writes index.html (needs openpyxl; run `python build.py`)
- Published page (private): https://claude.ai/artifact/VFPiKB2PaRyU2assnHr2kM
- market_map_data.json: the 633-stock market-cap/sector lookup (via MCapital) used by the market map.
  Lives merged into page.html as a second tab ("Market coverage", hash #market) on the main published
  page -- there is no separate market-map page or artifact any more (the original standalone draft,
  market-map.html, and its own artifact were both deleted once the tab was merged in).
  To refresh page.html's market tab: re-run the MCapital lookup for the 633 names (batches of 20 via
  compare_companies, quarters:0 years:1), rebuild market_map_data.json, then regenerate the compact
  MAPD/MISS JSON and substitute it into page.html's `const MAPD=__MAPD__;`/`const MISS=__MISS__;`
  (these tokens only exist right after a fresh substitution -- after that first substitution they're
  gone, so re-editing means finding and replacing the literal `const MAPD=[...]` / `const MISS=[...]`
  lines directly) before running `python build.py`.

## Method
Fair value = average of a DCF value and (peer P/E x trailing EPS). For the 12 stocks originally
flagged cheap, the peer P/E is now the median of 3-7 true listed competitors (picked and priced via
the MCapital connector on 16-Dec-2026 pm); every other stock still uses the industry-wide median P/E.
More than 15% upside = cheap, more than 15% downside = expensive. Cost of equity and growth are from the original work.

## State
- Re-run with true competitors (16-Dec-2026, afternoon): 9 cheap, 18 fair, 37 expensive.
  IIFL Finance, Orient Cement and NALCO dropped from cheap to fair once compared with true peers
  instead of their (richer) industry-wide median; Chambal, HUDCO and Senco Gold are still the only
  three with both estimates above price.
- Peer sets are thin for BLS International (4 peers, none a true visa/passport-outsourcing listed
  company), HUDCO (4 government infra lenders), Senco Gold (4 jewellery retailers, Kalyan Jewellers
  far larger) and NALCO (3 aluminium/diversified-metal names) — flagged as a caution on each card.
- The workbook keeps the superseded industry-median P/E, value and upside for those 12 rows in new
  columns X-AA on "Revalued Dec-2026", and the competitor list used in column AB.
- Prices (and the true-competitor prices/P/Es) are a snapshot from 16-Dec-2026, late morning to
  early afternoon. The page does not refresh itself.
- Verdict labels (GREEN etc.) were not changed. The other 569 stocks were not rechecked, and the
  other 52 of the 64 still use the industry-wide median P/E.
- Ashok Leyland keeps its old multiple (no industry median).
- Industry medians include very small companies and can mislead (e.g. Redington was flagged for
  this on first pass; fixed now that it uses true competitors).
- Cards were built from filings summaries for Senco, Aptus, Chambal, LIC Housing, Can Fin only.
- Workbook also lives in Google Drive folder "Stock-Analysis"; older versions are in "Archive".
- Data source: MCapital connector (mcapital.in).
- build.py no longer trusts the workbook's cached formula results (openpyxl drops ALL of them,
  workbook-wide, on every save, not just edited cells): it recomputes the DCF value and the P/B
  formula itself from each row's own literal inputs (cost of equity and terminal growth come from
  "Valuation - Green Picks", one row below the matching "Revalued Dec-2026" row).
- page.html now draws two Highcharts charts (pinned to cdnjs 11.4.8): a funnel showing the
  633-screened -> 64-passed -> cheap-today narrowing, and a scatter of all 64 (future-earnings
  upside % vs similar-firms upside %) that visualises where the two methods agree. Needs no new
  build.py fields (computed client-side from existing d/c/p). Verified live over a local
  `python -m http.server` (this sandbox's file:// preview blocks cross-origin CDN scripts, so use
  a local server, not a file:// open, when checking this page again).
- The 64-card scroll was replaced with a compact sortable table (name, verdict, upside%, price)
  plus a slide-over detail panel: clicking a table row or a scatter-chart dot opens the panel with
  the full detail (business, risk, peers, caution) instead of expanding inline. Keeps the page to
  one screen of scanning instead of 64 stacked cards.

## Market map (16-Dec-2026, separate from the 64-stock page)
- Of the 633, 542 matched to a real market cap via MCapital (91 didn't: mostly recent IPOs,
  subsidiaries trading under another listed name, or name-matching misses like "Sona BLW
  (Sonacoms)", "Dr Lal PathLabs", "Avenue Supermarts (DMart)" -- full list in market-map.html's
  "Show all 91"). market_map_data.json has the raw per-company match (name, tier, verdict,
  marketCapCr, sector, industry, pe) including the 91 nulls.
- Against the whole market's own cap bands (top 100 = large, >~Rs1,09,609 Cr; next 150 = mid,
  Rs33,232-1,09,609 Cr; rest = small, 5,030 companies, Rs0.09-32,925 Cr): about 76% of the 542
  priced stocks sit below the market's own mid-cap line -- the screen's "Midcap" tier roughly
  straddles the market's real mid-cap line, while its "Smallcap" and "Microcap" tiers sit well
  into the market's "small" bucket (no large-caps in the 633 at all).
- Top sectors by count among the 542: Pharmaceuticals & Biotechnology (42), Industrial Products
  (40), Finance (32), Consumer Durables (32), Auto Components (27).
- The MCapital connector's own "size" field only has 3 buckets (large/mid/small, by rank) -- no
  micro-cap split -- so the market-wide reference lines use those 2 cutoffs only; "Microcap" in
  the chart is this project's own tier label, not MCapital's.

## Possible next steps
1. ~~Use 5-8 true competitors per cheap stock instead of industry medians.~~ Done 16-Dec-2026 pm for
   the 12 originally-cheap stocks; could extend to the other 52 of the 64 next.
2. Reset verdict labels. 3. Test sensitivity to assumptions. 4. Refresh quarterly.
