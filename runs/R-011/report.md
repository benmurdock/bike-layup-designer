# R-011 Raw report (as returned by software-architect; lists reformatted, all findings kept)

## Escalations
1. **No road–MTB band yet (not faked).** Real bundle: 39 steel tubes — 38 `discipline: null`, 1 MTB, 0 road. Engine reports no band unless both groups have ≥ 1 tube. Unclassified tubes drawn as dashed "U" marks; sticky readout shows absolute values with "no road–MTB band yet". Band and ratios appear automatically once tubes are tagged. Confirm.
2. **Torsion strength has no wrinkling (torsional buckling) check; ovalisation under bending also not covered** — contract has none; listed under "What this does not cover" on the page. Needs an engineering decision.
3. **Contract gaps:** band middle defined as mean of road median and MTB median (not in contract; Python computes no band, so not cross-checked). Example design is heavy with real data: twill skins + four 0° UD on 28.5 mm mandrel → 3.14 mm wall, 217 g; bending strength 191 N·m room vs 78 N·m hot day — the owner will see it on first load.
4. **Process:** commit bf0473c included CTO-placed v1.1 docs via `git add -A`; f0a1753 includes CTO-placed bundle, vectors and docs (not edited). Storage API guessed; isolated in `remoteStore` — check against real capability before publishing.

## Summary
Page, engine and tests built to contract v1.1 (D-024), schemas/labels from `docs/compare-engine.md`. `node app/engine.test.js` passes all 54 Python vectors incl. each `otherCondition` (7,245 values at 0.1 %); worst difference 4.5e-15 over 4,670 numbers; steel formulas match bundle to 1.5e-15. No vector looked wrong; nothing adjusted. Page loads real bundle, falls back to sample with notice.

## Files
`app/engine.js`, `app/engine.test.js`, `app/index.html`, `app/data/bundle.sample.json` (invented, labelled), `docs/app.md`, `runs/R-011/scripts/{make_sample_bundle,page_smoke,crosscheck}.js`. Commits bf0473c (v1), f0a1753 (v1.1).

## Key results
Ply-by-ply stiffness; wrinkling worst of low/nominal/high with case reported; damageKnockdown on strength only; tie rule/labels per compare-engine.md; steel density 7.8e-3; steel stiffness D-016. Page: tube picker with saved counts; mandrel + ply editor with presets; post-cure toggle (RT-ONLY disabled with reason; PC40 disables Hot day with reason); Room/Hot toggle (orange pointer selected, hollow pointer other); assumptions panel (property set, design factor, knock-down note, ply data provenance); one scale per metric with steel marks R/G/M/U, band, governing ply/mode; saved designs (save, save as, delete by double tap, load, compare two, copy JSON, import); db storage with localStorage fallback and notice; no alert/confirm/prompt, no innerHTML, script wrapped.

## Assumptions
Null strengths where no strain; gravel and unclassified tubes on scales but outside band; Geist from Google Fonts.

## Open questions
Band rule and band-middle definition; torsional buckling and ovalisation; real db API.

## Verifier first
Open at 400 px and ~720 px, light and dark; label crowding on DT (12 unclassified marks); both pointers; save/reload with real db; PC40 disables Hot day.

---
## CTO actions (2026-12-03 ~23:00 ET)
- **db path bug found and fixed** (commit a314d6d): `data/users/<id>/designs` is 4 segments = a document path, so `db.collection()` would throw and the page would silently fall back to browser-only storage. Now `db.doc("data/users/<id>/tube-designer").collection("designs")`. Smoke-test mock now enforces the platform's path parity. All smoke checks and 7,432 engine checks pass.
- Merged R-010 then R-011 into main; published as artifact `e6b211ba-ee9c-4f60-8207-e45c7f15d546` (Tube Layup Designer) with files index.html, engine.js, data/bundle.json, data/bundle.sample.json; declared `{db:{}, user:{}}`.
- Band middle definition (mean of road and MTB medians) accepted; to be added to contract v1.2. Torsional buckling: R-008 has a verified-in-isotropic-limit torsion buckling form; to be added in v1.2 with the road/MTB data refresh.

---
## R-011 v1.2 update (commit 2d07b58) — summary of agent's report
Engine and page at contract v1.2: `node app/engine.test.js` passes all 59 vectors incl. otherCondition and bandRatios (9,550 values at 0.1 %, labels/case names exact); recomputes all 42 bundle bands (counts, IDs, medians match); worst JS–Python difference 4.6e-15; 57 round steel tubes recomputed in JS match bundle to 1.2e-15 (6 ovals skipped as instructed). Page: road–MTB band per metric with ratio and tube counts ("2R/3M"), "thin" note where one side has a single tube; marks R/M/B/G/U, historical faded; `*` notes (estimated yield, low-confidence yield, availability unconfirmed, discipline re-tagged, section notes, oval "30×17" with other-axis EI); torsional buckling explained; opening example 4-ply (TW ±45, UD 0, UD 0, TW ±45); footer keeps ovalisation as uncovered. Escalations: (1) realistic 4-ply example far below band (TT, low, PC80, DF 1.5: EI 0.61/0.58, bending strength 0.30/0.12, torsion 0.17/0.07, compression 0.31/0.12 room/hot; wall 1.94 mm, 130 g); (2) "symmetric" undefined — now mechanical (mirrored plies equal t and Q̄), V56 [TW 45/TW −45] symmetric: true; (3) thin bands labelled; (4) db guard changed to check `db.doc`, path kept.
## CTO (2026-12-04 ~15:20 ET)
Merged; on main: 10,177 JS checks pass, page smoke pass, 247 Python tests pass; bundle identical to R-010's. "Symmetric" definition added to compare-engine.md. Republished artifact (version 1796415021-772d); capabilities db+user carried over.
CTO sweep (page engine, TT, PC80, room, DF 1.5): lightest layup reaching the band middle on EI and all strengths — low case: mandrel 44, 3 twill ±45 each side + 4 UD 0°, wall 4.63 mm, OD 53.3, 494 g; nominal case: mandrel 36, 2 twill ±45 each side + 3 UD 0°, wall 2.60 mm, OD 41.2, 233 g.

---
## R-011 rework (06e8ddd, D-027) — summary
Click/tap/Enter/Space pins a mark's note (hover/focus previews); one pin at a time; closes on another pin, × (44 px), Escape, or click outside; survives re-renders (by benchmark id); marks are focusable buttons; first-time hint "click to pin · links open in a new tab" (remembered per browser); Sources list from `links` (https-only, target=_blank, rel=noopener noreferrer, labels via textContent, "(retrieved …)"); "no source link recorded" when empty; links also in steel table; no window.open/innerHTML. Engine unchanged (10,177 pass); smoke 3/3. Not browser-tested.
## CTO (2026-12-04 15:25 ET)
Merged R-010 then R-011 (kept R-010 bundle with links); on main: 63/63 benchmarks with links, 10,177 JS checks, page smoke, 249 Python tests pass. Republished version 1796415535-170d.

---
## R-011 rework-2 (4db1bd2, D-028) — summary
"Frame" tab after SS: per-tube saved-design selector (default: most recent saved until first change), length (blank = typical), count 0–2 (CS/SS default 2); each design computed with its own saved settings; tube weight = g/m × length × count; large sticky total, carbon and steel breakdown bars; steel weights from band middle and road/MTB medians for the same rows (rows without band named; thin bands noted); "Tubes only — excludes BB shell, head-tube cups, dropouts, joints and paint."; saved doc `{schema:"tube-frame/1", id:"default", rows, updated}` at data/users/<id>/tube-designer/frames/default (debounced 0.4 s, one write at a time) with localStorage fallback; included in copy/import; "missing" for deleted designs; phone layout stacks. Smoke test extended (weights vs engine, steel vs bands, persistence, missing, copy/import, reload). Escalations: frame doc storage untested on real platform; carbon tubes much lighter than steel partly because far weaker (TT + SS pair: 192 g carbon vs 491 g steel middle). Open: offer steel total for all six tubes regardless of selection.
## CTO (2026-12-04 15:45 ET)
Merged; 10,177 JS checks and smoke pass; frame db path checked (6 segments, valid). Republished version 1796417036-93ae.

---
## R-011 rework-3 (1561254, D-029) — summary
Each metric header is a button (aria-expanded/controls, ≥ 44 px; click/tap/Enter/Space). Collapsed row: name, carbon value, other-condition value, ratio to band middle with road/MTB counts, ▾. Show all / Hide all graphs. Preference in localStorage `tube-layup-designer/collapsed-metrics/v1` (try/catch), across tubes and visits; default expanded. Collapsing closes a pinned note there; hidden body `visibility:hidden` (marks leave tab order); 0.18 s height transition, off under reduced motion; phone sticky readout unchanged. Smoke test extended (by-id selectors; collapse, hide/show all, persistence across tube switch and reload). Engine unchanged (10,177 pass). Not browser-tested.
## CTO (2026-12-04 16:02 ET)
Merged; 10,177 JS checks + smoke pass; 63/63 links intact. Republished version 1796418102-c345.
