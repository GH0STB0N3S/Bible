# ProtoBible — Session Rules

Every Claude session working in this repo reads this file first and follows it without exception.
These are ProtoPad's standards; ProtoBible shares its look (tokens, glass, hue clock, Orbitron/Exo 2) and its code rules.

---

## Project

ProtoBible is a single-file, offline Bible reader with a perspective "crawl" mode, targeting mobile and Surface Pro.
Distribution target: one self-contained `index.html` (text, fonts and code embedded). Development happens in `src/index.html` plus the build scripts in `build/`.

Build:
1. `python3 build/parse_bibles.py usfx|osis <source> <out.json>` for each translation (sources: github.com/seven1m/open-bibles).
2. `python3 build/redletter_bsb.py bsb.json web.json bsb_red.json` marks the words of Jesus in the BSB from the WEB markup.
3. `python3 build/build.py <data-dir> <fonts-dir>` writes `index.html` (data-dir holds bsb.json, web.json, kjv.json; fonts-dir holds the @fontsource woff2 files).

Embedded text format: per version, base64 gzip JSON `[{id, name, chapters: [[verse]]}]`. Words of Jesus sit between U+0001 and U+0002. Missing verses are `""`.

---

## Architecture Rules

- One module per concern, named and bounded. No logic bleeding between modules.
- No globals except the single IIFE scope in the final bundle.
- State lives in `store` only. Views never mutate state directly — they call `store.update`.
- DOM creation only through `el()`. Never `innerHTML` with user data. Never string templates with user input.
- Every piece of data, config, or logic has exactly one home. If needed in two places, extract it — never copy it.
- Constants in `config` only. Never redefine a value closer to where it is used.
- If the same condition appears twice, it becomes a named function.
- If the same DOM structure appears twice, it becomes a reusable `el()` factory.
- A module only knows what it is explicitly handed. Views receive the chapter, book and version they draw — they do not load Bible text themselves.
- If two modules need to share behavior, that behavior lives in a named utility — not copied into both.
- No feature should require changes in more than 2 modules to implement. If it does, fix the architecture first.

---

## Function Rules

- Single responsibility. If you need "and" to describe what a function does, split it.
- No function longer than ~40 lines without a documented reason.
- Pure functions where possible — same input, same output, no side effects.
- Name functions for what they return or do, not how they do it.

---

## Naming Rules

- Names are self-documenting. `renderTodoItem()` not `doThing()`.
- Booleans named as questions: `isLocked` not `locked`, `hasDueDate` not `dueDate`.
- No abbreviations unless universal (`el`, `doc`, `id` are fine — `tmp`, `x`, `val` are not).

---

## Data Rules

- Validate before storing. Never trust raw DOM event input.
- Never mutate an object you did not create in that scope.
- Explicit defaults. Never rely on `undefined` behavior.

---

## Error Handling

- Every `localStorage` call wrapped in try/catch.
- Every formula eval sandboxed.
- Fail visibly in dev, silently in prod. No swallowed errors without a `console.warn`.

---

## CSS Rules

- All colors and sizes through CSS variables. No hardcoded values.
- One numbered section per component, commented.
- No inline styles set by JS except for dynamic values that genuinely cannot be a class.
- CSS for a component lives in that component's numbered section only — never scattered.

---

## Event Handling Rules

- Events attached once at mount. Never re-attached on re-render.
- No anonymous functions in event listeners that need to be removed later.
- Use delegation over per-element listeners where a list is involved.

---

## Rendering Rules

- Views are pure render — they receive data and produce DOM. They do not fetch or compute.
- No rendering inside a loop that triggers layout (no reading `offsetHeight` while building rows).
- Re-render is explicit and intentional. Never triggered as a side effect.

---

## Change Rules

- One feature at a time, fully complete before the next.
- No dead code committed. If it is commented out, delete it.
- Every change diffs cleanly. Do not reformat unrelated code.
- Show the diff or changed sections before rewriting a whole file.
- A bug fix touches one section. If it touches two, the structure is wrong — fix the structure.

---

## Copyright / IP Rules

- Every library, font, icon, algorithm, and UI pattern gets a license check before use.
- Permitted licenses: MIT, Apache 2.0, ISC, SIL Open Font License.
- Avoid: GPL. Never use: proprietary.
- If a license is unclear, treat it as proprietary until confirmed.
- If something is blocked, always provide: what it was, why it is blocked, a license-compatible alternative, and that alternative's confirmed license.
- No anonymous Stack Overflow code without checking attribution requirements.
- UI patterns are not copyrightable. Visual clones of a specific product's exact design can create trade dress issues — keep the aesthetic original.
- Never block without offering a path forward.

---

## Reading Rules

- Scripture text is white (`--color-scripture`). Words of Jesus use the hue-clock accent (`.words-of-jesus`), never a fixed red.
- The header is always version · book · chapter.
- Text is never altered: no paraphrase, no merged verses. Only markup (words of Jesus) is added.
- Crawl input: `pointerType` is checked; touch, pen and mouse all scrub and tap; nothing draws. A tap on a verse or Space plays/pauses; a tap on the stars toggles full screen.
- Highlighting is a hold of `HIGHLIGHT_HOLD_MS` (2 s) on a verse in either mode, with a fill-in while holding; only moving more than `TAP_SLOP_PX` from where the finger landed cancels it (finger tremble never adds up). Highlighted neighbours join into one highlight (`scripture.joinHighlights`).
- Respect `prefers-reduced-motion` for UI transitions; the crawl itself only moves when the reader starts it.
- The reader scrolls the document (not an inner div) so iOS gives native momentum, bounce and status-bar tap-to-top. The crawl uses `scrollPhysics` (fling, rubber band, spring) and never scrolls the page (no tricks with the document scroll: they made the crawl slide on open on iOS). Scroll restoration is manual. The crawl opens full screen.
- Reader lines animate word by word as they scroll in (`scrollEffects`, styles after the Cask tweak, Helix default; the Color flash is a separate toggle, on by default). Crawl lines get the same effect as they rise past `CRAWL_REVEAL_LINE` (`crawlView`), but only when the reader moves the crawl; auto crawl shows lines plainly. Words are inline-block spans so lines wrap exactly as plain text; only words move. Effects are off when the device asks for reduced motion. The crawl's layout never changes.
- Stars are an even field of crisp white pin-points (no band, no tints). Fast manual scrolling (reader scroll or crawl drag/fling, never autoplay) sends them into hyperspace: stars live in 3D and fly toward the viewer from dead centre, plus a dense blue-white tunnel of long streaks (`starfield`, `WARP`); the canvas bitmap is device-pixel sized and CSS pins it to the screen; it eases out when scrolling stops. Text carries a dark backing (`--text-backing`) so stars always read as behind it.
- Haptics (`haptics`): Vibration API where present; on iPhone only Safari 17.4–26.4's switch-control tick, and only inside a live user activation.

---

## Content and Licenses (confirmed)

| Item | Source | License |
|---|---|---|
| Berean Standard Bible (BSB) | berean.bible via seven1m/open-bibles | Public domain (dedicated April 30, 2023) |
| World English Bible (WEB, Classic edition: uses "Yahweh") | ebible.org via seven1m/open-bibles | Public domain ("World English Bible" is an eBible.org trademark; allowed because the text is kept verbatim) |
| King James Version (KJV) | seven1m/open-bibles | Public domain in the US |
| BSB words-of-Jesus markup | Ours (derived from the WEB markup) | Ours |
| Orbitron, Exo 2 | @fontsource/orbitron, @fontsource/exo-2 | SIL Open Font License 1.1 |
| Icons | Ours | Ours |

Not used: **NLT** (Tyndale, copyrighted; no free redistribution). **Free Bible Version** is CC BY-SA 4.0 (share-alike, not on the permitted list) and its eBible.org edition is New Testament and Psalms only; the closest permitted complete modern text is the BSB. **Open English Bible** (CC0) has an incomplete Old Testament, so it is not shipped yet.

Installable app: `manifest.webmanifest`, `sw.js` and `icon.svg` / `icon-192.png` / `icon-512.png` sit beside `index.html`. They are optional extras for install and offline caching when served over https; `index.html` alone runs everything.

---

## The One-Line Test

Before committing anything: "Would I be embarrassed if a senior dev read this cold?" If yes, rewrite it.
