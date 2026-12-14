---
name: edu-live-studio
description: Unified engineered workflow turning any textbook PDF, article, novel, book/script idea, raw footage, problem screenshot, game concept, or topic into an interactive webpage, 3D/3DGS lab, CAD blueprint, edited/animated video, AI short drama, playable 2D/3D game, or full book/novel/screenplay. Classifies input, runs SymPy/Python truth or explicit JSON/file-based state modeling, routes across 12 tracks (livebook PDF overlay, Three.js workbench/previz, 3D narrative stage, Sculta/build123d CAD, Blender MCP/bpy/3DGS, 2D SVG/Canvas, HyperFrames/WhisperX raw-footage & motion video, Manim STEM video, state-driven AI short drama, AI game dev via Three.js/Godot/Unity/UE5, long-form book/novel/screenplay writing, or specialized edu-* skills), and enforces automated QA gates.
---
# Edu Live Studio (Project-Level Built-In Skill for k-system)

This skill powers `k-system`'s multi-track interactive learning, Livebook PDF overlay (`cautonwong/livebook`), Manim STEM video generation, and automated QA gates.

## Core 5-Phase Pipeline

1. **Phase 0: Input Intake**: Run `scripts/pdf_intake.py <pdf_path> --out /tmp/intake_manifest.json` to extract TOC, page count, section text, and figure bounding boxes. Never commit copyrighted textbook PDFs into git.
2. **Phase 1: Automatic Sub-Workflow Router**: Route to the optimal track documented in `references/subworkflows.md` and `references/ecosystem-matrix.md` (`livebook-pdf-3d`, `threejs-interactive`, `explorable-2d`, `manim-video`, `html-video-motion`, `ai-game-dev`, etc.).
3. **Phase 2: Truth-First Modeling**: Verify all STEM equations, coordinates, and numerical bounds in Python (`sympy` / `numpy`) before generating visuals or videos.
4. **Phase 3: Vertical Slice & Anti-Fluency-Illusion Pedagogy**: Follow `references/pedagogy-and-quality.md` (`micro-probe`, single-point `lecture-v4` interactive lessons, `0-5` multi-day unhinted mastery ledger).
5. **Phase 4: Automated Engineering QA Gate**: Run `node scripts/qa_gate.js <html-or-url> --out /tmp/edu_live_qa` and verify zero `console.error` / `pageerror`, visible canvas/SVG, and working interactive controls before shipping.
