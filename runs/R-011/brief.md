# Brief R-011 — The web app: tube layup comparison page

- **Role:** software-architect · **Gate:** G2 · **Working copy:** `/home/claude/worktrees/R-011`, branch `run/R-011-software-architect`
- **Commit trailers:** `Agent-Role: software-architect`, `Run: R-011`, `Gate: G2`

## The owner's workflow (D-023, his words, condensed)
"I pick a tube (e.g. top tube). I pick a diameter and layup schedule and I see how it compares against benchmarks of metal tubes from frame builder sites. Show road tubes and mountain tubes so I can try and target something in the middle. I should be able to save multiple designs for each tube and move to the next tube to save other designs for that one. If heat treating [post-cure] is important, make a note and a toggle." No ISO standards, no lugs, no Rock West tubes in the UI.

## What to build (in `app/`)
- `app/engine.js` — the calculation engine, written **from `docs/comparison-method.md` only** (do not read `calcs/`; a separate Python reference is being written in parallel and the two are checked against each other). Plain ES module-free JS usable both in the browser and in Node (UMD-style or `module.exports` guard). No dependencies.
- `app/engine.test.js` — Node test (`node app/engine.test.js`, no npm installs) that loads `app/data/test-vectors.json` (when present) and checks every output to 0.1 %; until it exists, include your own hand-check cases (isotropic tube → textbook EI/GJ, yield capacities).
- `app/index.html` — the page; fetches `data/bundle.json` (relative path) at load with a visible loading state. Until the real bundle exists, write `app/data/bundle.sample.json` in the contract's schema with clearly-labelled sample numbers so the page works, and make the page use `bundle.json` if present else the sample with a visible "sample data" notice.

## Page behaviour
1. **Tube picker**: TT, DT, ST, HT, CS, SS (tabs or segmented control), each showing how many designs are saved for it.
2. **Design editor** for the selected tube: name; mandrel diameter (mm, numeric with steppers); ply schedule as an editable list inside → outside (material TW twill / UD, angle; add, remove, duplicate, reorder; quick presets like "±45 twill", "0° UD"); post-cure toggle (PC40/PC60/PC80, default PC80, RT-only shown disabled with reason) with a one-line note on why it matters; condition toggle Room / Hot day; property case (low/nominal/high) and design factor in an "assumptions" panel with plain-language explanations.
3. **Live result** (the picture): for each metric — bending stiffness EI, torsional stiffness GJ, axial stiffness EA, weight per metre, bending strength, torsion strength, compression strength — one horizontal scale showing the **road** steel tubes and the **MTB** steel tubes for this tube type as labelled marks (two colours), the road–MTB band, and the carbon design as the pointer. Plus a compact readout: wall thickness, OD, tube weight, and ratio to the band middle. Governing ply/mode on hover/tap. Clearly state that steel values are yield capacities and carbon values include the design factor.
4. **Saved designs**: save / save as / rename / delete / load, per tube; compare two saved designs side by side (optional but valuable).
5. **Storage**: use the artifact `db` capability (the CTO declares `capabilities: {db: {}, user: {}}` after publishing). Code: `const db = await claude.use("db")` (may resolve `null` — then fall back to `localStorage` in try/catch and show a small notice "saved on this browser only"). With `user`: `const user = await claude.use("user"); const id = await user.id()`. Store each design as a doc `data/users/<id>/designs/<designId>` via `db.collection("data/users/"+id+"/designs")` — check the exact API on the namespace defensively (get/set/delete/onSnapshot exist per the capability docs; time-limit loading to 10 s; one write at a time per doc, only on change). Also offer **Copy all designs (JSON)** and **Import** (paste or file input). No `alert/confirm/prompt`, no downloads, no `window.open`.

## Page rules (from the hosting guide — must follow)
- One HTML document starting `<!DOCTYPE html>`, `<title>` 2–4 words (suggest "Tube Layup Designer"), width=device-width viewport meta. May load its own files by relative path (`engine.js`, `data/bundle.json`). External scripts only from cdnjs/jsdelivr/unpkg (avoid if possible). No remote images.
- Works at 400 px and ~720 px wide, no sideways page scroll; below 600 px stack: title, result, controls; keep the live result visible (slim sticky summary) while editing on a phone.
- Light and dark: honour `data-theme="dark"|"light"` on the root or prefers-color-scheme; explicit body background; use the `:root{color-scheme:light dark;--bg:light-dark(...)}` pattern.
- All values from storage/bundle set via textContent or escaped. Wrap the script in `{ }`, script last in body, stable ids on controls, 44 px targets, 16 px inputs, visible focus. One purposeful motion (pointer moving), off under prefers-reduced-motion.
- Design direction (subject has no colours of its own): "Precision instrument" — Geist 500 + Geist (Google Fonts), aluminium #e9eaec ground, black ink, orange #ff4f00 pointer, night #141517; one long horizontal scale per metric, readout above, controls below. Steel road vs MTB marks in two quiet, distinguishable tones. Open `<style>` with a six-line plan comment (VOICE, IDEA, PICTURE, COLOUR, TYPE, LAYOUT). Leave out: tracked capital eyebrows, emoji icons, accent bars on cards, purple gradients.
- Open in a realistic working state: top tube selected with one example design loaded (marked as an example).

## Deliver
`app/index.html`, `app/engine.js`, `app/engine.test.js`, `app/data/bundle.sample.json`, `docs/app.md` (how it works, how to add a tube type/material). Run the Node test. Report any ambiguity in `docs/comparison-method.md` instead of guessing silently.
