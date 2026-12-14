# Pedagogy, Aesthetics, and Quality Standards

Distilled from Livebook (`QUALITY.md`, `DESIGN-物理.md`, `DESIGN-数学.md`), StudyStack (`cautonwong/study-stack`), Every Joule, Electronics 101, and Designed to Scale.

## 1. Content Rigor (Priority #1)

1. **Zero conceptual errors**: Principles, causal direction, operation sequence, and textbook terminology must match standard curriculum/engineering consensus.
2. **Graphics speak truth**: Position, direction, order, relative scale, and color all convey meaning. A wrong arrow direction or unphysical spring motion is a factual bug.
3. **Explicit simplifications**: If scale or speed is compressed for teaching (e.g., planetary distances or electron drift velocity), mark it explicitly or provide a toggle between "Teaching Scale" and "True Scale".
4. **Verifiable numbers**: Every displayed metric must come from a verified equation or documented dataset, never hardcoded guesses.

## 2. Interactive Pedagogy Loop

1. **Situate with a real question**: Open with a concrete question the learner cannot yet answer by intuition alone. Do not open with a wall of definitions or a manual.
2. **Expose intuition first (Predict)**: Offer an optional prediction card before revealing the phenomenon. Never block progression or grade right/wrong; place the learner's prediction side-by-side with the observed result.
3. **Direct manipulation**: The learner acts directly on the object in the scene (drag weights, flip switches, swap resistors, scrub time). Side panels are secondary aids that read and write the exact same state.
4. **Meaningful mistakes**: Allow textbook "do not do this" mistakes and render the real physical consequence (e.g., releasing a cart before turning on the ticker timer leaves a blank tape; omitting a current-limiting resistor overheats/burns out the LED) with a one-click reset.
5. **Short, repeatable loops**: One focused concept per page. "Reset" restores the exact initial state cleanly.

## 3. Tactile Feel and Micro-Interactions

- **Hover hints**: Keep tooltips short (under 12 Chinese characters or 6 English words) in `Action: Effect` format (e.g. `左右拖：调电阻值`, `点一下：闭合开关`).
- **Click vs. Drag discipline**: Discrete toggles (switches, buttons, flaps) use click. Continuous or spatial actions (moving components, pulling springs, placing probes) use drag.
- **Snap-back on misplacement**: If a dragged component is released outside a valid drop zone, smoothly animate it back to its origin in `0.3s - 0.6s` rather than teleporting or auto-completing for the user.
- **No overlapping hitboxes**: Pickable objects must not stack at the origin or occlude each other from the default camera angle.

## 4. Visual Craft

- **Restrained editorial aesthetic**: Warm paper (`#f6f0e3` / `#f4ebe0`), crisp dark ink (`#1c2433`), subtle pencil hatching or thin `EdgesGeometry` outlines, and soft grounding shadows. Avoid neon gaming HUDs.
- **Color is reserved for concepts**: Assign one consistent color per physical quantity or signal type (e.g., kinetic energy, potential energy, voltage high/low, heat loss) and keep that mapping invariant across every lesson.
- **The transformation moment**: Design the transition from flat page to 3D pop-up (or from static schematic to live current/packet flow) so it unfolds with real hinges and easing rather than popping in abruptly.
- **Readable typography in 3D**: Render Chinese/math book pages onto high-DPI 2D `CanvasTexture` (2x pixel ratio) with unlit or contrast-preserving shading so scene lights never wash out text.
- **True magnifier pattern** (when zooming book text or fine apparatus): Use Raycaster UV lookup to sample the source `CanvasTexture` at 2x-3x into the lens mesh (or a secondary camera + `WebGLRenderTarget` for 3D detail).

## 5. Technical Guardrails

- Pure-function geometry/math helpers (`model(param)` must be deterministic, continuous, and fast).
- Single `requestAnimationFrame` loop with clamped `dt`.
- WebGL fallback banner if context creation fails.
- Clean desktop (`1440x900`) and narrow/tablet layout without clipping primary controls.

## 6. Anti-Fluency-Illusion & Mastery Verification (Distilled from StudyStack)

Smooth LLM explanations inflate confidence while hurting delayed recall. Enforce these 5 empirical learning-science & harness rules on STEM lessons, homework diagnosis, and self-study vaults:

1. **3-Minute Visual `micro-probe` Before Any New Chapter**: Decompose the topic into 3–5 core blocks (`<=45s`/item, clean diagram), asking only **the first move/equation + one changed condition that makes the rule break**. Skip lectures completely on passed blocks (tag overlapping curricula as `A covered / B delta / C net-new`).
2. **First-Break Diagnosis & Active Focus Cap**: When grading typed or photographed handwritten work, inspect high-res original crops and transcribe visible writing first (mark unclear ink `UNREADABLE` instead of guessing or fudging point totals). Trace strictly to the **first invalid step** (downstream ripples = `blocked / untested`) and route 3 ways: (a) missing premise/term -> atomic flashcards, (b) one-off slip on a solid skill -> log only, (c) concept or route-selection gap -> weakness ledger with a hard cap of **`<=5` Active Focus items total (`<=2` per subject)**.
3. **Single-Point Offline Lesson (`lecture-v4`) Over Leading Socratic Hints**: Avoid Socratic hint chains that quietly steal the hardest step (e.g., naming the auxiliary line). Build one self-contained offline HTML lesson in 4 beats:
   - *Step-0 Predict Gate*: Clean diagram + 2–3 intuition choices with targeted misconception feedback before Step 1 unlocks;
   - *Visual Proportional Strip*: Aligned colored bars revealing the relationship before algebraic symbols;
   - *Boundary-Breaking Slider Lab*: Live slider/toggle flipping between `Valid` and `Breaks` (with static dual-state print figures);
   - *Faded Half-Step + 1–2 Blank Dot-Grid Transfer Items*: Folded `<details>` answers with **zero spoiler hints inside input `placeholder` attributes**.
4. **Separate 90s First-Break Flash Drills from Multi-Day Unhinted Graduation (`0–5` Ledger)**:
   - Same-day post-lesson fixes cap at **`2/5`** (short-term recall only);
   - 90-second first-break flash drill (draw auxiliary line + bridge equation only) or 1 delayed unhinted pass reaches **`3/5`**;
   - **`>=2` unhinted passes across distinct days** (including `>=1` full task; flash drills banned for multi-step algebra, significant figures, enumeration, or proof ordering) graduates to **`4/5`** and archives out of the active pool;
   - **`>=14`-day spiral check** reaches **`5/5`** (also scan unhinted correct multi-step solutions for FIRe implicit review credit).
5. **Trust Pyramid Validators & Independent Read-Only Reviewer**: Lock recurring AI mistakes into zero-dependency Python/Node validators (SVG label overlap, spoiler `placeholder` scan, atomic flashcard `$` math balance & self-contained front check, vault/ledger schema rules) rather than bloating system prompts past 100KB. Dispatch a separate read-only reviewer inspecting desktop light (`1280px`), desktop dark (`1280px`), and mobile (`390px`) screenshots, scoring **Artifact Verdict** (`SHIP / REVISE / REWRITE`) independently from **Task Completeness**.
