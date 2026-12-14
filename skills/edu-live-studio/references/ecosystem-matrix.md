# Open-Source Ecosystem Matrix (Verified Reference)

Use this matrix to select the right open-source engine and verify license compatibility before starting a build.

## 1. Interactive Textbooks, Learning OS & Web3D Narrative

| Project | License | Role |
| :--- | :--- | :--- |
| `cautonwong/livebook` (fork of `derekfuture/livebook`) | CC BY-NC-SA 4.0 | Local PDF overlay (`pdfjs-dist`), 3D pop-up textbook pages, single-file offline HTML bundler, Playwright QA scripts, 3D reading stage skill |
| `cautonwong/study-stack` (`junxi-lab/study-stack`) | MIT | Anti-fluency-illusion AI learning OS: 3-min `micro-probe`, first-break homework diagnosis, `<=5` Active Focus cap, `lecture-v4` boundary-breaking HTML lessons, `0–5` multi-day unhinted graduation, zero-dependency Python SVG/card/vault validators |
| `pmndrs/react-three-fiber` | MIT | React renderer for Three.js for multi-page interactive apps |
| `MengTo/threeui` & `MengTo/kage` | MIT / Reference | Three.js interactive UI components and 5-chapter 3D narrative walkthrough aesthetic reference |
| `blendi-remade/dioramas` | MIT | Cinematic interactive 3D diorama website framework |
| `Aaryan1524/Visualize` | Open Source | Agent Skill turning one-line requests into model-checked step-through visual explanations |

## 2. 3D Modeling, CAD, Blender MCP & 3DGS Asset Factory

| Project | License | Role |
| :--- | :--- | :--- |
| `wrong-nebula/sculta` (`sculta-3d`) | GPL-3.0 | Pure-Rust ~1.7 MB native / ~0.8 MB WASM headless 3D/CAD engine (`Sculta-Pipe`, `sculta lint`, 4-view PNG, dimensioned SVG blueprints, `.glb`/`.step`, MCP) |
| `build123d/build123d` | Apache-2.0 | Python OCCT B-rep CAD library; preferred non-GPL commercial escape hatch for precision CAD |
| Blender Official Lab MCP (`blender.org/lab/mcp-server/`, Blender 5.1+) | GPL-3.0 | Official Blender drag-and-drop MCP add-on + Claude connector (zero sandboxing — run isolated) |
| `ahujasid/mcp-for-blender` | GPL-3.0 (v2.4.0+) | Community Blender MCP server (`uvx mcp-for-blender setup`) for LLM-driven modeling, lighting, rigging, baking, and rendering |
| `seehiong/blender-mcp-bridge` & `dcc-mcp/dcc-mcp-blender` | Open Source | 98-tool Blender bridge & 200+ progressive-loaded typed Blender MCP tools |
| `Tencent-Hunyuan/Hunyuan3D-2` & `microsoft/TRELLIS` | Custom / MIT | Generative 3D mesh from text/image (always run through Blender 3-point cleanup & decimation gate before Web3D/game import) |
| `neilsonnn/image-blaster` & `TimChen1383/NanoGaussianSplatting` | Open Source | 1-image to 3D Gaussian Splatting (World Labs / fal.ai) + UE5 Nanite Gaussian Splat import |

## 3. Code-Driven Video & Animation

| Project | License | Role |
| :--- | :--- | :--- |
| `heygen-com/hyperframes` | Apache-2.0 | Write HTML/CSS/JS/Three.js, render deterministic 1080p MP4; primary bridge from interactive HTML pages to video & raw-footage per-beat motion graphics |
| `nexu-io/html-video` | Apache-2.0 | Pluggable HTML-to-MP4 coding-agent framework with templates |
| `remotion-dev/remotion` + `remotion-dev/skills` | Custom / Skills | React programmatic video engine + official coding-agent skills |
| `motion-canvas/motion-canvas` | MIT | TypeScript generator-based procedural animation engine |
| `ManimCommunity/manim` + `manim-voiceover` + `manim-slides` | MIT | Rigorous mathematical/STEM derivation videos, audio sync, and interactive presentation slides |
| `zhuyansen/awesome-claude-video-skills` | Curated List | Directory of 180+ coding-agent video/animation skills |
| `artemnovitckii/claude-animation-skills` | MIT | Zero-footage programmatic animation skills for coding agents |

## 4. AI Game Engines, Godot MCP & Asset Utilities

| Project | License | Role |
| :--- | :--- | :--- |
| `hi-godot/godot-ai` (v4.4.1+, Godot 4.7+) | MIT | Godot MCP server (install from GitHub Releases with SHA check; disable default Telemetry via `GODOT_AI_DISABLE_TELEMETRY=true`) |
| `Coding-Solo/godot-mcp`, `yurineko73/Godot-MCP-Native`, `youichi-uda/godot-mcp-pro` | MIT / Open Source | Alternative Godot 4 MCP servers for scene/script/runtime inspection |
| `LÖVE2D` (`love2d.org`) | zlib | Ultra-lightweight 100% code-driven 2D Lua game engine (used by *Balatro*); ideal pure-2D AI coding target |
| `CoplayDev/unity-mcp` & `ChiR24/Unreal_mcp` | MIT | Unity 6 and Unreal Engine 5 MCP servers (for UE5, prefer C++ + Python scripts over Blueprint MCP) |
| `IvanMurzak/GameDev-MCP-Server` | Apache-2.0 (`RQL`/`Code-Exec` PolyForm Shield 1.0.0) | Cross-engine GameDev MCP server (free for commercial games; restricts competing AI game-dev tools) |
| `Retro-Diffusion/pixel-art-fixer` | MIT | 1-second pixel grid alignment cleanup for 2D AI pixel art sprites |

## 5. Multimodal Ontology Extraction & Grounded Knowledge Base (Ontology Trilogy)

| Project | License | Role |
| :--- | :--- | :--- |
| `gogoymh/ontology-anything` | Apache-2.0 | Stateless Rust CLI + HTTP/gRPC multimodal ontology extractor (text, PDF, Office, HWP, EPUB, code, audio, video -> schema-grounded graph with exact page/cell/line/timestamp provenance & `--verifier exact` zero-hallucination gate; offline zero-LLM parsing for tables/structured files) |
| `gogoymh/auto-ontology-mcp` | Apache-2.0 | Local SQLite semantic layer + validated Text-to-SQL + personal knowledge base MCP server (pairs with `ontology-anything -f auto_ontology_mcp`, exports Obsidian `[[links]]` vault replacing loose LLM Wikis) |
| `gogoymh/meta-ontology-lean` | Open Source | Formal Lean-checked ontology mapping verifier bridging multi-group schemas into `auto-ontology-mcp` |
