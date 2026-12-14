# Sub-Workflow Blueprints

Use this guide after Phase 1 routing selects the engine track.

## Pre-Track Multimodal Extraction Bridge (`ontology-anything` + `auto-ontology-mcp`)

When Phase 0 receives a large mixed corpus (textbook PDFs, Office decks, EPUBs, lecture videos/audio, codebases, or novel research dossiers) that must become verified entities, relations, and timelines before entering Track C, I, J, or K:
1. Run `ontology-anything extract <path> -f auto_ontology_mcp --verifier exact -o corpus.json` (Apache-2.0 Rust CLI/HTTP/gRPC; CSV/JSON/YAML/code/tables parse offline with zero LLM calls, while prose/media require `ffmpeg` + model provider).
2. Inspect any unverified claims quarantined in `held` before promoting facts into `story_bible.md`, `production_state.json`, or `narrative-stage-3d` beat manifests — preserving exact `_locator` anchors (page, slide, cell, line, or timestamp).
3. For ongoing queryable personal/team knowledge bases, load into `auto-ontology-mcp` (SQLite semantic layer + validated SQL + Obsidian `[[links]]` export) instead of loose unverified Markdown wikis.

## Track A: `livebook-pdf-3d` (PDF Textbook Overlay via `cautonwong/livebook`)

**When to choose**: Multi-page textbook PDFs (e.g., 1981 Middle School Experimental Math, XeLaTeX manuals, K12 textbooks) where learners flip original PDF pages and click figures to pop up interactive 3D/2D lessons.

**Pipeline**:
1. Run `scripts/pdf_intake.py` (or `tools/find_bbox.py` inside `cautonwong/livebook`) to extract figure captions and bounding boxes into `bboxes.json`.
2. Never commit copyrighted PDFs; users drag local PDFs into the browser (`pdfjs-dist` + `src/book/pdfStore.js`).
3. Register the book and lesson in `src/content/books.json`, then implement `src/lessons/<lesson_id>.js` mounted on the book stage (`y = 0` is the page top surface; never penetrate `y < 0`) with `debug.qa` hooks.
4. Verify with `node tools/qa.mjs <lesson_id> --shots --flow` and `node tools/smoke.mjs <lesson_id>`.
5. Export single-file USB-ready offline HTML via `node tools/build_offline.mjs`.

## Track B: `threejs-interactive` (Real-Time Procedural Three.js Workbench / Pop-Up Book / Lightweight 3D Previz)

**When to choose**: Interactive 3D circuits (RC/RLC, 555 monostable/astable, op-amps, bridges, PID plants), physics labs, mechanical linkages, single-spread 3D pop-up science books, or **lightweight 3D camera/spatial previz** (when you only need spatial layout, camera angles, and blocking rather than photorealistic shaders, Three.js is faster and uses far fewer tokens than Blender, and can directly feed Track I short dramas).

**Pipeline**:
1. **TruthSolver**: Pure JS implementation of verified equations from Phase 2 (RK4/Euler ODE integrator for circuits/PID, Kepler solver, kinematics).
2. **SceneBuilder**: Procedural Three.js geometry for **hard-surface** objects (circuits, machines, buildings) or decimated/compressed `.glb` hero assets from Track D1/D2. Keep scenes within 50k-100k tris and **single-digit MB (3-second mobile load rule)**; use `InstancedMesh` for repeated parts, cull hidden backfaces, cap mobile **dynamic shadow lights to 1-2**, and dial down heavy water/post-processing shaders on mobile to prevent thermal throttling. Use high-DPI 2D `CanvasTexture` for crisp CJK/math text and Raycaster UV sampling for interactive magnifiers.
3. **StateStore**: Decoupled state (`bookOpen`, `unfoldProgress`, `selectedObject`, `simulationTime`, `isPlaying`, `isTouring`, `params`, `prediction`, `answerRevealed`). For interactive STEM labs, adopt Track E's **Ideal ↔ Real-Physics toggle**, **PiP schematic sync**, **Magnify Dial modal**, and **zero-occlusion contextual floating controls** rather than cluttering the viewport with static panels.
4. **AutoTour**: Scripted camera waypoints (`overview -> part1 -> part2 -> micro-view -> overview`) with cubic easing; immediately yields to `OrbitControls` on any pointerdown/wheel.
5. **QA Gate & Native Export**: Run `node <skill>/scripts/qa_gate.js <output.html> --out /tmp/edu_live_qa` and verify `file://` opening. To package a Web3D draft as a native Android/iOS/XR app, evaluate Google's open-source **`three-live`**.

## Track C: `narrative-stage-3d` (Interactive 3D Reading Theater for Articles, Essays & Novels)

**When to choose**: Articles, essays, novels, stories, historical narratives, or foreign-language reading texts where the reader benefits from seeing the spatial world, character positions, power/causal relations, and atmosphere unfold beside the original prose (inspired by Livebook's `reading-stage`, `MengTo/kage`, and `blendi-remade/dioramas`).

**Core design rule**: The text always stays on screen (left page/column); the 3D miniature stage grows beside it (right column) and embodies the **meaning and structure of the prose** (spatial relations, sequence in time, focus/contrast, cause-and-effect) rather than dumping generic decorative clutter.

**Pipeline**:
1. **Beat & World Manifest**: Parse the article/novel chapter into 4-10 narrative beats (`beat_id`, `text_span`, `actors`, `props`, `spatial_relation`, `lighting_mood`, `camera_pose`, `annotations`).
2. **Bidirectional Sync**:
   - Clicking a sentence/beat (or stepping with keyboard arrows / optional Web Speech or TTS audio) smoothly transitions camera, lighting, and actor blocking on the 3D stage.
   - Clicking any actor or prop in the 3D stage highlights the exact phrase/term in the original text and opens a concise annotation card.
3. **Staging Craft**: Treat it like a theater diorama with clear foreground/background hierarchy, atmospheric lighting (time of day, weather matching the text), and pause/scrub at any beat.
4. **QA Gate**: Run `node <skill>/scripts/qa_gate.js <output.html> --out /tmp/edu_live_qa`.

## Track D1: `cad-3d` (Parametric CAD / GLB / Dimensioned Blueprint Engine)

**When to choose**: Fast, deterministic, watertight 3D mechanical/CAD parts, hardware enclosures, gears, flanges, physics apparatus, architectural shells, or **dimensioned vector SVG technical blueprints** for textbooks.

**Engine selection**:
- **Default (`wrong-nebula/sculta`)**: ~1.7 MB native / ~0.8 MB WASM pure-Rust engine (`npx sculta-3d` / `sculta-mcp`, GPL-3.0). Runs in ~15 ms with zero GPU.
  1. Write declarative `Sculta-Pipe` (`box | bevel | shell | cut`, semantic selectors `vertical`, `top_rim`, `| on(base)`).
  2. Run `sculta lint` (checks `INTERSECTING` / `CONTACT` / `NEAR_GAP` / `DISJOINT`, wall thickness, Euler genus) and render a 4-view (`quad`) studio PNG (~2.8 ms) for visual inspection.
  3. Export watertight `.glb` (into Track B/C), `1200x900` dimensioned SVG blueprints (`sculta draw`, into XeLaTeX manuals), or `.step` / `.3mf` / `.stl`.
- **Commercial / Non-GPL Escape Hatch (`build123d`)**: Apache-2.0 Python OCCT B-rep CAD library (`build123d/build123d`). Use when embedding CAD generation inside commercial/closed-source tooling or needing full OpenCASCADE fillets/STEP assemblies.

## Track D2: `blender-3d` (Blender 5.3 via Official MCP / `mcp-for-blender` / `blender-mcp-bridge` / `dcc-mcp-blender`, Headless `bpy`, & 1-Image 3DGS)

**When to choose**: Photorealism, Cycles ray-tracing (glass lenses, prisms, refraction, caustics), organic/anatomical models, rigged character animation, FEM/ParaView `.obj` animation renders, **1-image 3D Gaussian Splatting (3DGS) virtual production**, **Blender 5.3 phone-scanned 3D real-scene relighting**, cinema-grade 3D MP4 videos, or cleaning up AI-generated 3D hero meshes (`Hunyuan3D-2` / `TRELLIS` / Tripo) and baking lightmaps for Three.js/game engines.

**Tooling & Safety**:
- **Interactive MCP**: Blender Foundation Official MCP (`blender.org/lab/mcp-server/`, Blender 5.1+, **executes AI Python with zero sandboxing — isolate in a VM or non-sensitive machine**), community `ahujasid/mcp-for-blender` (**GPL-3.0 since v2.4.0**), `seehiong/blender-mcp-bridge` (98 tools for modeling, materials, rigging, rendering), or progressive-skill `dcc-mcp/dcc-mcp-blender` (200+ typed tools loaded on demand).
- **Automated / Multi-Part Batch (Preferred for 100+ parts or parallel runs)**: Headless `blender -b -P scene.py` driven by parallel section-by-section Python scripts (`cth9191/blender-to-web`); unlike single-window MCP, headless `bpy` supports concurrent multi-instance runs.

**6-Step Engineered Pipeline**:
1. **Reference Gallery, Scene Decomposition & Real Assets First**: Collect visual references to set the quality bar. Use pure code for **hard-surface** objects (buildings, machines, vehicles), never for organic/riggable characters. **Download real open-source assets, real-world DEM elevation data (for distant mountains), or Blender 5.3 phone-scanned scenes** instead of hand-modeling crude blobs (BodyParts3D, NASA Visible Earth, Polyhaven CC0). For large 3D scenes, **inventory every asset into a structured prompt manifest MD first** (e.g., 80+ units), then batch-generate **strict zero-perspective orthographic 3-views** (transparent bg, occluded faces completed, no floating parts) concurrently (10x parallel) using a low-tier model — keeping ground and distant backdrops as single flat plates. For complex historic/modular buildings (e.g., wooden cathedrals), **split like Lego into individual 4-view sub-parts** -> Tripo (25k clean quads) -> Blender UV + 4-view texture projection (`<3 min/part`) -> scripted engine assembly.
2. **Flat Views & `parts.json` + Arithmetic Gate**: For complex multi-part assemblies, write `parts.json` (axis positions, radii/sizes in meters, material, count, attachment, bounding envelope) and run a verification script/agent on arithmetic only (no overlaps, no floating parts, all parts inside envelopes).
3. **Gray-Box Checkpoint + Anti-Runaway Stop Criteria**: Build simplified gray-box geometry first and confirm framing before shading/lighting. Always pass explicit Stop Criteria (`mesh only`, `EEVEE 1280x720 30 samples`, `max 2 visual check loops`) and split work into checkpoints (Structure -> Parts -> Lighting/Materials) so MCP agents never burn tokens in runaway Cycles loops. Add subtle **edge bevels** on hard-surface models for specular realism and generate per-component **albedo + matched normal maps** together. Never connect MCP to a Blender window with important unsaved `.blend` files open.
4. **AI-3D Hero Model Topology & 3-Point Gate** (if importing `Hunyuan3D-2` / `TRELLIS` / Tripo meshes): Raw AI meshes have chaotic "yarn-ball" topology (millions of triangles); run a `bpy` retopology/decimation script (e.g. 4.78M -> 30k tris, or game LODs: simple props 400–1k, standard buildings `<4k`, complex multi-part buildings 6k–8k, characters `<20k` with 2048 OpenGL normals and ≤4 bones per vertex) and fix (a) broken/non-manifold faces & flipped normals, (b) UV unwrap, (c) Origin/Pivot point (`Z=0` at feet center for characters). Split workload by quota: use Agent+Blender MCP for complex/text-bearing hero assets, and Hunyuan3D/Tripo for simple boxy background assets (Hunyuan3D 3.1 bottoms out at 50k tris and struggles with text).
5. **Interpenetration Script + Blind Judge QA & Realism Polish**: Run an automated **`bpy` mesh interpenetration/collision check** to catch clipping parts, then have an independent fresh-context **Blind Judge** compare rendered stills against references ("which looks pro and what 3 details give away the difference?"). Avoid overly clean CG looks by using a non-clipping View Transform, subtle lens glow, vignette, film grain, motion blur, and subsurface scattering (SSS) for organic surfaces.
6. **Render Optimization & Final Output**:
   - **Render speed**: Profile frame time first; disable unnecessary haze/volume light-tree inclusion and heavy volume modes; render 1080p and upscale to 2K for mobile; run parallel headless Blender processes (or cloud GPU offload) for long sequences.
   - **Video mode**: Export 1080p PNG sequence (or transparent-alpha MOV/WebM for compositing) -> FFmpeg / DaVinci Resolve + TTS narration + subtitles.
   - **Web-hybrid mode**: Bake static lightmaps/AO into textures, cull hidden backfaces, slim 90%+ to single-digit MB, export `.glb` with **Draco or Meshopt** compression + **WebP/KTX2** textures (`cth9191/blender-to-web` / `andrewwoan/3D-asset-prep-tools`), then wire into Track B (`threejs-interactive`) or Track J (`ai-game-dev`).

**1-Image to Interactive 3D Gaussian Splatting (3DGS) Virtual Production**:
- **Cloud API Pipeline (~10–15 min splat, ~1 hr end-to-end)**: Generate a single reference plate matched to live-action green-screen focal length, f-stop, and color temp -> run **`neilsonnn/image-blaster`** + **World Labs API** + **fal.ai API** to produce a full interactive 3D Gaussian Splat + panoramic preview plus matching 3D foreground props (~4 props for \$2.30 via fal.ai) -> import into **UE5** via **`TimChen1383/NanoGaussianSplatting`** (Nanite Gaussian Splat plugin) or **Cinema 4D + Octane** (cleaner bloom/glare/DOF).
- **Local Multi-Angle Camera Mode (ComfyUI)**: Generate a wide base scene with maximum visual information (minimizes hallucination) -> convert to local 3D Gaussian Splat -> navigate virtual camera with exact focal length/aspect ratio to extract consistent multi-camera plates with zero re-prompting.
- **2 Mandatory 3DGS Engineering Rules**:
  1. **Add a 3D mesh floor shadow-catcher**: Gaussian Splats do not naturally cast or receive interactive shadows; always place a simple invisible/matte 3D floor mesh beneath foreground actors or props.
  2. **Use flat lighting if relighting later**: Baked directional/floor lighting in the source image stays permanently locked inside the splat; generate flat-lit source plates whenever downstream scene relighting is required.

## Track E: `explorable-2d` (Standalone SVG / Canvas 2D Interactive Lab & Step-Through Diagram)

**When to choose**: High-craft skeuomorphic 2D SVG interactive labs (circuits, geometric optics, mechanics/force analysis, reaction flows — **prefer crisp 2D SVG + real numerical solver over crude 3D** whenever topology and vector precision matter), system design, distributed systems, networking protocols, algorithms, causal/Bayesian graphs, probability distributions, control block diagrams, firmware state machines, or article argument trees / novel character-relationship & timeline maps.

**Core Pipeline**:
1. **DiagramStage**: Vector SVG or Canvas 2D topology on a warm graph-paper canvas (with optional dark mode & grid toggle) with animated packets/tokens/signals/current arrows or highlighted narrative threads moving along explicit paths.
2. **StepSequencer**: Ordered walkthrough (`Step 1 / N`) with Previous/Next/Auto-Play, keyboard arrows (`ArrowLeft`/`ArrowRight`), and clickable nodes.
3. **TelemetryStrip**: Live quantitative readouts (latency breakdown, cache hit ratio, posterior probability, overshoot/settling time) or synchronized quote/summary card.
4. **QA Gate**: Run `node <skill>/scripts/qa_gate.js <output.html> --out /tmp/edu_live_qa`.

**High-Craft Skeuomorphic 2D SVG Lab Pattern (Distilled from `帧理SVG · 电路沙盒`)**:
When building open-ended interactive STEM labs (circuits, optics, mechanics, chemistry), apply these 6 UX/architecture patterns:
1. **Dual-Representation PiP Sync (`实物图 ↔ 抽象符号图`)**: Provide a floating Picture-in-Picture (PiP) synchronized abstract/schematic view alongside the skeuomorphic physical canvas with **auto-layout/alignment**, **bidirectional selection highlight**, **Freeze Window** (lock "before" state to compare topology edits side-by-side), and **one-click canvas swap**.
2. **Global "Ideal Model ↔ Real-World Physics" Toggle**: Default to Ideal Mode (e.g., zero meter/switch resistance, frictionless/ideal optics) for clean intuition building, and toggle Real-World Mode (finite meter/source internal resistance, friction, non-ideal losses) in the same codebase to teach systematic errors.
3. **Zero-Occlusion Contextual Floating Controls**: Avoid bulky permanent sidebars that steal canvas space. Clicking any component pops up a compact top action bar (connect/wire, magnify dial, edit params, rotate/flip, disconnect, delete) and a bottom component-specific control pill (e.g., switch toggle, rheostat slider with **live highlighted active wire length**, rotatable decade-box knobs, draggable probe tips/clips).
4. **Analog "Magnify Dial" Modal (`放大读数`)**: Clicking a meter's magnifier opens a crisp high-res analog dial moving live in sync with the canvas alongside exact digital readout, active range, and status badge (`读数正常` / overload), uniting scale-reading training with small-screen legibility.
5. **Multi-Sensory Physics & Fault Visualization**: Show a live topology status pill (open/closed/short), animate flow arrows strictly on active current-carrying branches (omitting high-Z voltmeter branches to reinforce current-splitting intuition), and render physical cues (power-scaled bulb glow + overload burnout, polarity-reversing motor spin, toggleable bell/buzzer audio).
6. **Built-In Classroom Annotation & Curriculum Presets**: Include a lightweight floating annotation layer (pointer / pen / eraser / clear) directly on the canvas for live teaching, plus tiered preset templates (including dedicated fault-analysis presets like open circuit, shorted load, and source short).


**Single-Point Anti-Fluency-Illusion Lesson Pattern (`lecture-v4`, Distilled from `cautonwong/study-stack`)**:
When fixing a diagnosed student misconception or teaching a single theorem/law, use this 4-beat offline HTML layout instead of long Socratic hint chats:
1. **Step-0 Predict Gate**: Clean diagram + 2–3 intuition choices with targeted misconception feedback unlocking Step 1;
2. **Visual Proportional Strip**: Color-aligned bars exposing the quantitative relation before equations;
3. **Boundary-Breaking Slider Lab**: Live slider/toggle flipping between `Valid` and `Breaks` (with static dual-state print figures) so learners see exactly when a formula stops holding;
4. **Faded Half-Step + Blank Dot-Grid Transfer**: Folded `<details>` answers verified by deterministic anti-spoiler `placeholder` checks and SVG label-overlap checks (`check_svg.py`).

## Track F: `html-video-motion` (HyperFrames HTML-to-MP4 / Automated Raw-Footage Editing / Remotion / Motion Canvas)

**When to choose**: Automated raw-footage AI video editing (talking-head, tutorials, Shorts/Reels, YouTube long-form), programmatic MP4 videos for concept explainers, Vox-style animated data charts, architecture walkthroughs, article/novel visual recaps, Liquid Glass / green-screen callout overlays, or converting an interactive Track B/C/E HTML scene directly into a deterministic 1080p MP4.

**Engine selection**:
- **Default (`heygen-com/hyperframes`, Apache-2.0)**: Write HTML/CSS/JS/Three.js scenes with seekable animations and render directly to frame-deterministic MP4 via CLI or Studio app. Supports **HyperFrames Reverse** (reverse-engineer a reference video into frame-accurate editable HTML + `reverse.md` gap log, then remix) and **one-source dual-output** from Track B/C/E. See also `coleam00/hyperframes-ai-video-generation` and `nexu-io/html-video` (Apache-2.0).
- **React Motion Graphics (`remotion-dev/remotion` + `remotion-dev/skills`)**: Use when building componentized React video templates (`useCurrentFrame()`, `interpolate()`, `spring()`) driven by exact TTS audio frame durations.
- **Procedural TS Animations (`motion-canvas/motion-canvas`, MIT)**: Use when generator-based imperative timelines (`yield*`) express algorithm or state-machine motion cleaner than React.
- **CapCut Project Automation**: Use `matt-j-penny/capcut-kit` when the target handoff is an editable CapCut timeline.

**Mode 1 — Pure Motion / Explainer Playbook**:
1. **Reference Style & Custom Template**: Provide concrete visual reference images/languages (e.g., Vox data chart, documentary, Apple Liquid Glass, tech minimalist) rather than generic "cinematic" prompts; freeze working styles into reusable project templates.
2. **Audio-First Timing Sync**: Generate the narration script (with explicit TTS pause/abbreviation tags) and TTS audio **first** (ElevenLabs, free local **Kokoro**, GLM-TTS, or edge-tts), then lock every HTML scene transition to exact audio timestamps.
3. **Storyboard & Shot-by-Shot Parallel Build**: Render **6-12 keyframe stills** first ("fix 9 frames before rendering 900"). Split long videos into **4-10 second standalone shots** built in parallel rather than one monolithic prompt, specifying exact camera motion (`push-in`, `pan`, `static`, `fade`) and **9:16 / 16:9 safe zones**.
4. **Editor-Style Iteration & Handoff**: Iterate one surgical change at a time ("keep everything else identical, change ONLY X"). Inspect layout overflow frame-by-frame in preview. Hand off tight rhythmic music cuts and custom SFX mixing to a video editor (e.g., DaVinci Resolve) when pro polish is needed.

**Mode 2 — Automated Raw-Footage AI Video Editing Harness (WhisperX / `faster-whisper` + FFmpeg + HyperFrames)**:
Never one-shot raw footage into a full finished render (post-render iteration takes hours). Enforce this 7-stage modular harness with clean workspace directories (`raw/`, `references/`, `b-roll/`, `deliverables/`):
1. **Setup & Audio Sync**: Drop raw camera/screen recordings + reference links/videos; use a **clap test** before recording to auto-sync external mic + camera tracks.
2. **Rough Cut & Lock Timing First**: Run **`WhisperX`** or **`faster-whisper`** for word-level timestamps; auto-cut dead air, filler words, and bad takes while **always keeping the last/best take**. Preview in a local browser rough-cut player, tune pauses/lip-sync, and approve rough-cut timing BEFORE building motion graphics.
3. **Parallel Beat Storyboard Stills**: Concurrently with rough-cut review, break the transcript into visual beats (e.g., ~50 beats for a 10-min video) and render **still frames** per beat first to steer visual direction cheaply.
4. **Isolated Per-Beat Clip Rendering & Partial Re-Render (~10x Faster)**: Render **every beat as its own standalone 10–15s mini-clip** so editing Beat 2 only re-renders that clip instead of the entire 20-min timeline. Apply saved brand presets (short-form top-graphic/bottom-face/middle-captions, TikTok raw, YouTube long-form) and reference exact motion vocabulary (`hyperframes.heygen.com/catalog`).
5. **Fresh Verifier Subagent + Second Pass**: Have a **fresh subagent that did not build the beat** inspect rendered frames via Playwright for text clipping or layout overlap. Scrub in a local review player with timestamped notes for a **Second Pass** (what separates real editing from AI slop).
6. **Curated SFX Whitelist, Captions & Mix**: Raw AI-generated SFX sounds poor; point the agent to an open-source SFX library (e.g., **`Earshot`**) and build a local **Sound Curation Player** to audition and whitelist **10–15 approved SFX**. Reuse the existing rough-cut transcript for styled captions without re-transcribing, and mix background music to **`-23 dB`**.
7. **Hardware-Aware GPU Render & Growth Variants**: Explicitly inspect local GPU/hardware encoders before rendering (otherwise agents default to slow CPU encoding). Freeze winning edits into reusable templates, and exploit code-driven timelines for **rapid recolors** (Trial Reels variants avoiding duplicate filters) and **multi-hook A/B/C exports** (record 3 hooks + 1 body -> auto-render 3 complete videos).

## Track G: `manim-video` (Python Manim + Matplotlib + SymPy + TTS)

**When to choose**: Rigorous STEM and math derivation videos (proofs, calculus, linear algebra, tensor/coordinate changes, FEM weak form, deformation mappings) where mathematical precision is paramount.

**STEM Tool Triad**:
- **Matplotlib**: Fastest path for 2D scientific plots, PDE/phase-field simulations, and quick data animations (avoid for complex 3D aesthetics).
- **Manim**: Best for clean 2D/3D math visuals, algebraic equation transforms, `apply_function` deformation mappings, and basis/vector changes.
- **Blender** (Track D2): Pair with Manim when realistic surface lighting/textures or ParaView FEM `.obj` sequences (`Stop Motion OBJ`) are needed.

**Pipeline**:
1. If working on the 1981 Middle School Experimental Math textbook series, delegate directly to `math-textbook-manim`.
2. Otherwise run: `SymPy truth script -> Storyboard & narration -> Manim Python scene (all visuals y > -2.9 above bottom subtitles) -> TTS sync (or manim-voiceover) -> Low-res smoke render (-ql) -> Visual frame check -> 1080p render (-qh)`.
3. **Alpha-channel compositing**: Export Manim (and Blender) clips with a **transparent background** (`-t` / `.mov` / `.webm`) when combining formulas, 3D physics, and voiceover in DaVinci Resolve or HyperFrames.
4. For live interactive classroom presentations, wrap scenes with `manim-slides` (MIT).

## Track H: `delegate-existing`

Delegate directly when an installed specialized skill already fits the exact single-problem request:
- High-school math desk-book problem -> `edu-math-book`
- Solid geometry 3D problem -> `edu-solid-geometry`
- Analytic geometry conic problem -> `edu-analytic-geometry`
- Chemistry reaction 3D animation -> `edu-chem-reaction`
- Single-problem explainer videos -> `edu-math-video`, `edu-physics-video`, `edu-chem-video`

## Track I: `ai-short-drama` (State-Driven AI Short Drama / Micro-Drama / Stylized Comic Animation)

**When to choose**: Turning a novel chapter, story idea, or historical/educational narrative into a multi-shot 9:16 vertical micro-drama, 16:9 cinematic AI short film, or **stylized comic-book / *Spider-Verse* / *Arcane* AI animation** (AI 短剧 / 漫剧).

**Video Model & Platform Selection**:
- **Seedance 2.0 / 2.5 (4K) / 3.0 (Jimeng / Dreamina / Higgsfield)**: Primary workhorse for multi-shot 15s clips, 4K wide-shot fidelity, and visual-to-voice identity locking. Always **test prompts at 480p first** to save credits before rendering 1080p/4K.
- **HappyWan (Alibaba)**: Best for long continuous narrative takes (up to 45s single generation) and heavy multi-asset scenes (up to 70 multimodal refs: 50 images + 10 videos + 10 audio).
- **Kling 4.0 / 3.0 Pro, Veo 3.1, Sora 2**: Complementary engines for complex action physics, realistic outdoor lighting, or close-up acting.
- **Self-Hosted Canvas / Orchestrators**: `HBAI-Ltd/Toonflow-app` (MIT, infinite canvas + MCP), `Forget-C/Jellyfish` (Apache-2.0), or CLI skill packs (`zenstory-ai/drama-skills`, `A-cat-with-carrots/OnlyShot`).

**5-Stage Industrial Pipeline (DramaFlow + Director Playbook)**:
1. **Script & Episode Structure**: Break into 2-3 min episodes following `Setup -> Rising Action -> Climax -> Resolution`. Keep each shot aligned to the target model's sweet spot (4-15s for Seedance/Kling/Veo; up to 45s for HappyWan).
2. **Explicit Production State (`production_state.json`)**: Never leave continuity implicit in prose prompts. Maintain:
   - **Long-Term Memory (LTM)**: Character IDs, costume/alter-ego variants, recurring prop sheets, voice IDs, color palette per era/flashback.
   - **Short-Term Memory (STM)**: Per-shot actor blocking, screen direction, camera angle, eyeline, and lighting continuity.
3. **Asset Bible & Spatial World Anchoring**:
   - **Characters & Props**: Audition cheaply at low quality first (e.g., Midjourney / Seedream 5.0 Pro for taste, GPT Image 2 for multi-angle Character Reference Sheets including alter-ego/disguise sheets), then lock on high quality using **plain-gray-background 3-view sheets** (front, back, separate close-up headshot) under **soft shadowless lighting** (no harsh face shadows or hair glare). Register as reusable named elements; skip asset sheets for one-shot extras.
   - **Locations (Floor-Plan Ground Truth)**: Draw/generate an overhead **Floor Plan -> labeled Blueprint**, then generate every required camera angle referencing the blueprint + establishing shot (include `3/4 angle` on master locations for depth).
   - **3D Blockout Director Advantage**: For complex choreography or long continuous takes (e.g., spiral car chases, levitating camera transitions), build a fast **Track B (Three.js Previz)** or **Track D2 (Blender primitive gray/color-block animation)** to lock blocking & camera path, then feed directly into Seedance 2.5 / HappyWan / Veo; revisions mean moving one primitive box instead of re-rolling prompts.
4. **Pre-Generation Validation Gate & Director Shooting**:
   - Before spending video-gen GPU credits, validate `production_state.json` transitions (180-degree eyeline rule, costume/prop continuity, spatial consistency).
   - Start dialogue scenes with a **Wide Establishing Shot** to lock actor positions.
   - Write **positive micro-actions and emotion beats only** (zero negative prompts). Use Dutch angles for tension, match shot sizes across whip pans, pass the previous shot's last frame for Match Cuts, and insert a **1-2s silent reaction beat** after flashbacks.
   - Generate in batches of 4 takes and cherry-pick the best wide/close-up/audio segments.
5. **Audio Sync, Stylized Comic Post Tricks & Final Cut**:
   - Lock per-character voice (native model voice-lock or cloned TTS) with explicit pauses and tone cues, add ambient room tone + SFX/music, and assemble in FFmpeg / DaVinci Resolve (optionally overlaying sharp kinetic subtitles/titles via Track F `HyperFrames`).
   - **4 Hand-Animated / Comic-Book Post-Production Tricks**:
     1. **Never bake background music into AI video generations** — overlapping clips with different baked music ruins continuity; add unified music in the edit.
     2. **J-cuts & L-cuts**: Slightly overlap adjacent clip audio trails so incoming shot sound enters before the visual cut, eliminating jarring AI-clip seams.
     3. **Posterize Time (24fps -> 12fps)**: Drop native 24fps AI output in half to **12fps** for an unmistakable hand-animated *Spider-Verse* / *Arcane* cadence.
     4. **Unified Adjustment Layer**: Apply subtle sharpen + film grain across all stitched clips to unify visual texture.

## Track J: `ai-game-dev` (Browser Three.js/WebGPU, Godot 4 MCP, Unity 6 MCP, UE5 C++/Python & Gamified FSRS Learning Games)

**When to choose**: Building playable 2D/3D browser games, educational mini-games, **gamified FSRS memory-drill games (语文/地理/科学/历史/化学/外语)**, solo indie games (Web or Steam), rapid mechanic prototypes, or automated 3D/2D game scene, asset & animation pipelines.

**3-Tier Engine Routing**:
- **Tier 1 — Browser / Zero-Install (`Three.js / WebGPU` or HTML/Canvas)**: Best for educational mini-games, instant-play FSRS memory-drill web games, interactive showcases, and web prototypes. Follow `majidmanzarpour/threejs-game-skills` patterns and Track B mobile/shadow budgets.
- **Tier 2 — Solo Indie & Cross-Platform Edutainment Default (`Godot 4.3–4.7 + Godot MCP`)**: Best overall engine for AI coding agents because `.tscn` scenes and `.gd` scripts are plain text, download is lightweight, and Web/Desktop/Mobile export works out of the box (watch SSR/environment map differences on Web). Use `Coding-Solo/godot-mcp`, `hi-godot/godot-ai`, `yurineko73/Godot-MCP-Native`, or `youichi-uda/godot-mcp-pro`.
- **Tier 3 — Commercial Heavy / Studio (`Unity 6 MCP` or `UE5 C++/Python`)**: Use when targeting existing Unity/UE projects or AAA-style visuals. Unity supports `CoplayDev/unity-mcp` (MIT), official native MCP (`com.unity.ai.assistant@2.4`), and Unity Industry AI Workflows (Asset Manager / Asset Transformer). **For UE5, prefer pure C++ core code + Python scene/Niagara build scripts + runtime screenshot feedback loops** (avoiding brittle binary Blueprint edits via MCP; if MCP is still needed, use `ChiR24/Unreal_mcp` MIT). Cross-engine option: `IvanMurzak/GameDev-MCP-Server` (Apache-2.0 server; note `RQL`/`Code-Exec` deps use PolyForm Shield 1.0.0).

**7-Step "Architect Method" Pipeline (Never One-Shot a Whole Game)**:
1. **Deconstruct & Lock `game_state.json`**: Pick one proven core loop + **1 clear twist** (avoid mashing 3–4 genres together). Specify genre, core loop, entities, hit/win/loss rules, explicit prohibitions, and performance budget; confirm understanding before writing code.
2. **Visual Style Mockups**: Generate 2–3 style mockups first so art direction is locked before building scenes.
3. **Separate Scene, Asset & Motion Pipeline (Track D2 + Dedicated Tools)**: Keep all 3D models in a central `assets.blend` / asset library rather than hard-coding meshes inline:
   - **Scene Decomposition, Lego-Part 4-Views & 1-Image 3DGS**: Inventory full-scene concept art into a structured asset prompt MD first, then batch-generate **strict zero-perspective orthographic 3-views** (10x parallel; ground/backdrop as single flat plates). Split complex architecture like Lego into 4-view sub-parts -> Tripo (25k quads) -> Blender UV/texture (`<3 min/part`) -> scripted assembly. Pull real **DEM elevation data** for distant mountains. For rapid UE5 virtual environments/backdrops, use Track D2's **1-Image 3DGS** (`neilsonnn/image-blaster` + World Labs + **`TimChen1383/NanoGaussianSplatting`**) with a 3D mesh floor shadow-catcher and flat-lit source plates.
   - **Tripo Studio MCP 3 Rules**: (a) Characters must have arms spread in **A-pose / T-pose** (prevent sleeve-torso fusion); (b) generate special outfits, hair, and props separately; (c) lock **5-view ref sheets** (front, side, left/right 45°, back) before 3D generation.
   - **4-Tier TA Refinement Prompts (A -> D)**: **A** natural language part fix -> **B** lock untouched regions against reference art -> **C** numeric TA spec (exact height, tri tier: simple props 400–1k / std building `<4k` / complex building 6k–8k / hero `<20k`, edge bevels, synced albedo+normal maps, feet center `Z=0`, Apply Scale/Rotation, zero `.001` naming) -> **D** mandatory 4-view + wireframe Done Criteria loop.
   - **Rigging, Cross-Model Motion Relay, Audio & 2D Pixels**: Use `seehiong/blender-mcp-bridge` / `bpy` for decimation, 2048 OpenGL normal baking, and rigging (`<= 4` bones per vertex); if AI stalls on simple mesh splitting/primitives, do a 1-minute manual split in Blender and hand back to AI.
     - *Locomotion & Heavy-Weapon Relay*: Use **NVIDIA `MotionBricks`** or **`Kimodo`** for locomotion; when weapon swings look awkward, generate front+side key-pose drawings -> extract skeleton via **MediaPipe** to lock keyframes -> let motion model interpolate transitions.
     - *Non-Humanoid Monster Mocap (Zero Existing Library)*: Sample ~6,000 biologically constrained random poses in Blender -> render 12,000 front+side synthetic images -> train lightweight **Meta DINOv2** (~15 min single GPU) to detect custom monster joints -> generate front+side action video via video model -> extract per-frame joint trajectories onto 3D rig (fix glitch frames in code; strip monster roars from video audio).
     - *2D Pixel & Audio*: Use **`Retro-Diffusion/pixel-art-fixer`** (MIT, 1s grid cleanup) for 2D AI pixel art; pair **fal.ai** (Patina PBR, albedo-to-emission, ElevenLabs SFX v2, Stable Audio 2.5) with **Freesound** real physical impact recordings.
4. **Mandatory Grey-Box Verification**: Build the core mechanic with plain cubes/spheres first and test one small task at a time (movement -> action -> enemies -> waves). If it is not fun with cubes, art will not save it.
5. **Broad-to-Narrow "Juice" Sandbox & Combat Feel**: For UI animations and particle feedback, do **not** over-specify rigid prose docs upfront. Have the agent build a local interactive HTML/Wiki preview showing **3 clickable variations (A/B/C) with a slow-motion speed slider**; pick the winner, narrow feedback, and `git commit` the output to your reusable library. For action/boss combat, tune **5-layer hit feel** on a stationary dummy first (hitstop freeze-frame + mesh flinch + sparks + camera shake + real physical impact SFX), enforce Tab lock-on strafing, cap boss AI (never repeat same move 3x; only strike when player is in front), and inspect **bone X-ray hitbox timing** frame-by-frame.
6. **Polish, Anti-Shortcut Audit & FTUE**: Reject AI visual shortcuts (e.g., flat static snow textures with no footprints -> require **dynamic snow-deformation shader**; flat billboard paper-sheet fire -> require **real Niagara/engine particle system**). Remove distracting props ruthlessly and build a short FTUE tutorial.
7. **Optimize, Playtest & Release**: Enforce triangle budgets (e.g., 34k-tri prop -> 2.8k tris, or UE Nanite for 100k-tri hero foliage) and shadow cost checks. Hand off to **real human playtesters** — AI cannot evaluate fun or game-design balance. For Steam launches, start Steamworks verification early (15–30 day ID check + 30-day wait + \$100 fee) and respect the **AI disclosure rule** (AI-assisted code is exempt; player-visible AI art/audio/text must be disclosed).

**Gamified Spaced-Repetition (FSRS) Edutainment Blueprint (语文 / 地理 / 科学 / 历史 / 化学 / 外语)**:
Use this blueprint whenever turning rote-heavy memory subjects into a high-retention tactical battle / expedition game (solves "can't sit still"):
- **Core Loop**: Wrap **FSRS spaced-repetition scheduling** inside combat/mission actions — answering correctly fires/strikes/advances; answering wrong takes HP damage, persistently flags the item for mandatory end-of-round recap, and boosts its FSRS review priority.
- **Subject-Specific Deck & Prompt Modes**:
  - *语文*: 古诗词上下句填空、文言实词/虚词释义、成语辨析、文学常识配对。
  - *地理*: 地形/气候/洋流/行政区划简称速答、地图定位点选。
  - *历史*: 朝代时间轴排序、事件-条约-人物配对、因果判别。
  - *化学*: 元素符号/化合价、化学方程式配平/产物速选、离子共存/实验现象判别。
  - *科学 / 生物 / 物理常识*: 实验现象归因、概念分类、单位与定律速配。
  - *外语词库*: 移动端双选（看词选意 / 看意选词）+ 桌面端拼写输入。
- **Deck, Filtering & Progression**: Support tiered difficulty filters (`基础必背` / `全部` / `跳过基础`), short rounds (`5 / 10 / 15` items), favorites + persistent wrong-item tagging, **custom UTF-8 TXT/CSV/TSV/JSON deck import** (with pre-save preview & validation), and a light retention meta-loop (multi-zone expedition stages + 100-item Boss challenge + soft currency & pity-capped collectible unlocks).
- **Reusable Godot 4 / Cross-Platform Engineering Patterns**:
  1. **Thin-Shell `.tscn` + Modular Code-Driven UI (`design_tokens.gd`)**: Keep `.tscn` files as minimal shells (`<300B`) and build UI layout/themes purely in code (split cleanly by screen/panel module to avoid 90KB+ monolithic UI files) — far friendlier to AI coding agents than hand-clicked editor trees.
  2. **Decoupled Core Logic ↔ Engine Bridge (`command(action, payload) -> snapshot`)**: Isolate FSRS scheduling, deck parsing, combat state, and persistence in a headless logic core communicating via request/snapshot (or incremental `delta-v1`) payloads. For greenfield Godot games, keep the core in pure GDScript (or Rust GDExtension) for tiny builds; if reusing an existing large TS/JS core across Web + Desktop, bridge via `JavaScriptBridge` on Web and a token-authenticated localhost subprocess on Desktop.
  3. **CLI Isolated QA Save Hooks**: Wire `--qa` / `--flow-qa` / `--study-qa` launch flags to isolated `user://qa-*.json` test saves (auto-cleared on boot) so automated smoke/regression suites never pollute real user progress.

## Track K: `story-book-script` (Long-Form Books, Novels, Web-Novels & Film/Short-Drama Screenplays)

**When to choose**: Writing, outlining, adapting, diagnosing, or revising non-fiction/technical books, long-form novels/web-novels, 90-minute film screenplays (Fountain), or 60–100 episode micro-drama scripts — either as standalone publications (EPUB/PDF/Fountain) or as the upstream canon feeding Track C (`narrative-stage-3d`), Track I (`ai-short-drama`), or Track J (`ai-game-dev`).

**3-Format Routing & Scale-Adaptive Cadence**:
- **Non-Fiction / Technical Books**: File-per-chapter Markdown + verified research/citation index + developmental editing pass (optionally compiled to XeLaTeX PDF / EPUB).
- **Novels & Web-Novels**: File-First project layout (`style_rules.md`, `story_bible.md` or TOML canon, **1 file per character** tracking arc/injuries/knowledge boundaries, `outline.md`, `chapters/ch_XX.md`, `continuity_log.md`). Adapt depth to scale:
  - Short (10k–30k chars): Ideation + chapter SOP only.
  - Medium (30k–100k chars): Lightweight framework + full 5-step loop.
  - Long (100k–300k chars): Mandatory mechanical continuity scan + finalization audit.
  - Serial (500k+ chars): Periodic checkpoint consolidation & outline write-back every 5–10 chapters.
- **Film & Micro-Drama Screenplays**: Use plain-text **Fountain** (`.fountain`) format (Git-diffable, compatible with `betterfountain`, `starc`, `OpenDraft`, Final Draft) plus a per-second scene/beat sheet. For micro-dramas, encode commercial pacing rules explicitly (e.g., Ep 1 hook in first 3s, paywall cliffhanger at Ep 20, 3 major peaks per 10 eps).

**5-Stage Engineered Writing Loop (Director + Multi-Agent Writers' Room)**:
1. **Anti-Cliché Logline & Concept Gate**: Human supplies core conflict/irony. Before outlining, explicitly **name and reject the 2 most obvious/cliché story versions**, present Direction #3, and stop for human sign-off.
2. **Deep Character & World Canon**: Build psychological profiles (`want` vs `need`, core wound, fear, knowledge boundaries, relationship web) and verify real-world domain facts (law, medicine, history, industry) via web research instead of guessing. Require human approval before locking new AI-proposed canon.
3. **Structure & Beat-by-Beat Scene Audit**: Lock major turning points (Act I/II breaks, Dark Night of the Soul) before scene cards. Audit every beat ruthlessly: cut scenes with zero character turn, compress slow exposition into conflict or cross-cutting.
4. **Fresh-Context Drafting + Tough Editor (`Aligner` / `Recorder`) Loop**:
   - Draft **one chapter or episode per fresh context** reading only `style_rules.md`, the outline entry, relevant character states, and recent summaries.
   - Run an independent **Tough Script Editor / `ScriptAligner`** pass (capped at 2–4 rounds to control tokens) checking timeline, pacing, motivation, and converting flat exposition into **subtext and positive/negative dialogue energy**.
   - Run a **`ScriptRecorder`** write-back into `continuity_log.md` / `script.progress.md` so any fresh session resumes with `/status` and zero continuity loss.
   - When diagnosing an existing manuscript/script, lead with an honest verdict (no flattery), cite exact file/scene/line numbers (`verified` vs `inferred`), and offer **Version A (minimal fix preserving author's words)** alongside **Version B (clean rewrite)**.
5. **Continuity, De-AI & Pacing QA Gate**:
   - **Continuity Scan**: Audit physical evidence, timelines, world rules, character knowledge violations, and unresolved foreshadowing threads across all files.
   - **De-AI / Humanizer Pass**: Apply `blader/humanizer` / `Nanako0129/sepia` / `unslop` rules to remove AI tells, symmetry clichés, and over-explaining.
   - **Pacing Diagnostics**: Output chapter word counts, dialogue-to-narration ratio, character appearance frequency, and emotional tension curve before export (EPUB, vertical-layout PDF, XeLaTeX, Fountain, or handoff to Track C/I/J).
