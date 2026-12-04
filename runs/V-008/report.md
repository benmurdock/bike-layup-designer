# V-008 Raw report — attempt 2 (as returned by verifier, model sonnet; lists reformatted, findings kept)

**Overall result: PASS WITH NOTES** (commit f7a5963 on run/V-008-verifier). Attempt 1 (4d21283) was INCOMPLETE: usage limit, no web sources read.

**Summary:** sources re-read with WebFetch/WebSearch. Discipline labels, dimensions and the Rock West layup match where fetches returned data. No wrong road/MTB label found for Columbus, Velospec, BFD, Tange, Reynolds or Ceeway rows. Fetches are summarising. Staged data not modified.

**Key results**
- Discipline: confirmed verbatim Metal-Guru kit titles (Life Road, Spirit HSS Disc Road, Zona Road), five Velospec "Mtn" titles, 8 Columbus bend labels (Road, MTB, Gravel, 29er/32er). Confirmed Ceeway "Gravel/MTB 29"" and "Gravel Bike", "Life MTB"/"Thron MTB", Tange NOS 700C and MTB, Tange sheet (all MTB), Reynolds "ALL TERRAIN MAGNUM". BFD parts under "Mountain Bike Tubes" and "Road/Track/CX Bike Tubes" as claimed, except CM4716-1000 road listing and p.27 stay row.
- Dimensions: every current-tube row read matches; 6/6 Reynolds 531 Magnum; 7/9 Tange checked directly (3456, 9505 matched by order/section only).
- Yield/UTS: Reynolds 531 802 MPa and 753 1315 MPa match brochure; 4130 yield 483 MPa (McMaster) and UTS 655 MPa (SAE AMS6374B) match sources. Tange gives composition only.
- Rock West 45245 Rev B: [0,45,-45,45,-45,0,0,0,0,0,0] (11 plies) and dimensions match; CLT values and 280.3 g mass unchecked.

**Escalations / open questions**
1. Ceeway "current" rows with no on-sale evidence: BM-SRM-COL-SLF114OV425, DEDA-MPO240C2022, MPO240C2028, MPV190B6022; recommend `era: unverified` or `historical`.
2. 4130 yield and UTS not from same spec/condition (yield AMS6360/AMS-T-6736; UTS AMS6374B, historical; AMS6374F current); min vs typical unstated; Tange uses generic 4130 values.
3. Kaisei rows still `discipline: [road]` in staged data (CTO gravel decision needs applying); Rene Herse quote confirmed, no "road" label.
4. BM-SRM-BFD-CM4716-1000 seen only under Mountain; confirm road listing or tag [mtb] only.
5. BFD "current" rests on 2018-19 catalogue; no current listing found.
6. Sold-out variants (Spirit HSS seat tubes, Zona single-butted sets, Life tapered HTs) — availability not guaranteed.

**Not checked:** BFD p.27 tip OD 12.5 / taper 235 and `butt_raw`; Kaisei walls; Rock West CLT and mass; Columbus and Velospec grade strengths in metal-grades.yaml.

**Confidence:** medium-high on labels and dimensions. Check 1, 2, 3 first (they affect bands).

---
## CTO decisions (2026-12-04 ~15:40 ET) — D-025 addenda 1–3
Kaisei → gravel (generator override); era `current` = modern design practice, Ceeway/BFD rows kept with `availabilityUnconfirmed`; CM4716-1000 → MTB only; generic 4130 yield flagged low-confidence in UI. Implemented by R-010 rework-3.
