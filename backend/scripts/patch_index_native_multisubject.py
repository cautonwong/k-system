#!/usr/bin/env python3
"""
Idempotently upgrade docs/index.html to native full-canvas multi-subject hot-swapping.
"""
import sys

PATH = "docs/index.html"
with open(PATH, "r", encoding="utf-8") as f:
    html = f.read()

if "window.loadSubjectIntoMainCanvas = function" in html:
    print("docs/index.html already upgraded to native full-canvas multi-subject switching.")
    sys.exit(0)

orig_len = len(html)

old_brand = '''    <div class="w-8 h-8 rounded-lg bg-[#0D5EA6] text-white flex items-center justify-center font-bold text-sm shrink-0">几</div>
    <div class="leading-tight truncate">
      <div class="font-bold text-sm md:text-base text-slate-900 truncate">《中学数学实验教材》311 知识点 · 欧氏公理演绎全景图</div>'''
new_brand = '''    <div id="brandBadge" class="w-8 h-8 rounded-lg bg-[#0D5EA6] text-white flex items-center justify-center font-bold text-sm shrink-0">几</div>
    <div class="leading-tight truncate">
      <div id="brandTitle" class="font-bold text-sm md:text-base text-slate-900 truncate">《中学数学实验教材》311 知识点 · 欧氏公理演绎全景图</div>'''
assert old_brand in html, "Brand header not found"
html = html.replace(old_brand, new_brand, 1)

for var_name in [
    "VIDEO_SECTIONS", "KP_VIDEO_MAP", "NODES", "NODE_MAP", "EDGE_WHY",
    "KP_BODIES", "SEC_PROBLEMS", "VOL_META", "TRACK_META", "PRESET_CHAINS",
    "VOL_BOXES", "WORLD_W", "EDGES"
]:
    pat = f"\nconst {var_name} = "
    rep = f"\nlet {var_name} = "
    assert pat in html, f"Declaration not found: {pat.strip()}"
    html = html.replace(pat, rep, 1)

old_layout_start = """// Compute deterministic, zero-overlap 2D layout across 7 volume columns × 3 tracks
const NODE_W = 148, NODE_H = 32, GAP_X = 20, GAP_Y = 10, PAD_X = 24;
let VOL_BOXES = [];
let curX = 110;"""

old_layout_end = """document.getElementById("statSummary").textContent =
  `311 命题 · ${EDGES.length} 条演绎边（含 ${EDGES.filter(e => e.cross).length} 条跨册枢纽）`;"""

idx_s = html.index(old_layout_start)
idx_e = html.index(old_layout_end) + len(old_layout_end)

new_layout_block = """// Compute deterministic, zero-overlap 2D layout across volume columns × 3 tracks
const NODE_W = 148, NODE_H = 32, GAP_X = 20, GAP_Y = 10, PAD_X = 24;
let VOL_BOXES = [];
let WORLD_W = 2400;
const WORLD_H = 1030;
let EDGES = [];

function computeLayoutAndEdges() {
  VOL_BOXES = [];
  let curX = 110;
  for (const vm of VOL_META) {
    const vNodes = NODES.filter(n => n.v === vm.id);
    const trackCols = {};
    let maxColsInVol = 1;
    for (const tm of TRACK_META) {
      const tNodes = vNodes.filter(n => n.tr === tm.id).sort((a, b) => a.id - b.id);
      const maxRows = Math.max(1, Math.floor((tm.h - 24) / (NODE_H + GAP_Y)));
      const cols = Math.ceil(tNodes.length / maxRows);
      trackCols[tm.id] = { nodes: tNodes, maxRows, cols };
      if (cols > maxColsInVol) maxColsInVol = cols;
    }
    const volW = Math.max(210, maxColsInVol * (NODE_W + GAP_X) + PAD_X * 2 - GAP_X);
    VOL_BOXES.push({ ...vm, x: curX, w: volW });

    for (const tm of TRACK_META) {
      const { nodes, maxRows } = trackCols[tm.id];
      if (!nodes.length) continue;
      const rowsUsed = Math.min(maxRows, nodes.length);
      const actualCols = Math.ceil(nodes.length / rowsUsed);
      const blockW = actualCols * (NODE_W + GAP_X) - GAP_X;
      const startX = curX + (volW - blockW) / 2;
      nodes.forEach((n, idx) => {
        const col = Math.floor(idx / rowsUsed);
        const row = idx % rowsUsed;
        n.x = startX + col * (NODE_W + GAP_X);
        n.y = tm.y0 + 18 + row * (NODE_H + GAP_Y);
      });
    }
    curX += volW + 28;
  }
  WORLD_W = Math.max(960, curX + 40);

  EDGES = [];
  for (const n of NODES) {
    for (const pId of n.p) {
      const pNode = NODE_MAP.get(pId);
      if (pNode) EDGES.push({ u: pId, v: n.id, cross: pNode.v !== n.v });
    }
  }
  document.getElementById("statSummary").textContent =
    `${NODES.length} 命题 · ${EDGES.length} 条演绎边（含 ${EDGES.filter(e => e.cross).length} 条跨篇枢纽）`;
}
computeLayoutAndEdges();"""

html = html[:idx_s] + new_layout_block + html[idx_e:]

old_bss = """function buildStaticScene() {
  // Track swimlane backgrounds & left labels"""
new_bss = """function buildStaticScene() {
  bandsLayer.innerHTML = "";
  edgesLayer.innerHTML = "";
  nodesLayer.innerHTML = "";
  // Track swimlane backgrounds & left labels"""
assert old_bss in html, "buildStaticScene not found"
html = html.replace(old_bss, new_bss, 1)

old_vf_start = """// Build volume filter buttons
const vf = document.getElementById("volFilters");
[{ id: 0, label: "全部 7 册" }, ...VOL_META].forEach(item => {"""
old_vf_end = """  vf.appendChild(btn);
});"""
vf_s = html.index(old_vf_start)
vf_e = html.index(old_vf_end, vf_s) + len(old_vf_end)

new_vf_block = """// Build volume filter buttons (reusable across subjects)
const vf = document.getElementById("volFilters");
function rebuildVolFilters(allLabel) {
  vf.innerHTML = "";
  const items = [{ id: 0, label: allLabel || `全部 ${VOL_META.length} 篇` }, ...VOL_META];
  items.forEach(item => {
    const btn = document.createElement("button");
    btn.textContent = item.label;
    btn.dataset.vol = item.id;
    btn.className = "vol-btn px-2 py-0.5 rounded border text-[11px] font-medium transition " +
      (item.id === state.volFilter ? "bg-[#0D5EA6] text-white border-[#0D5EA6]" : "bg-white text-slate-600 border-slate-200 hover:bg-slate-100");
    btn.addEventListener("click", () => {
      state.volFilter = item.id;
      vf.querySelectorAll(".vol-btn").forEach(b => {
        const active = Number(b.dataset.vol) === state.volFilter;
        b.className = "vol-btn px-2 py-0.5 rounded border text-[11px] font-medium transition " +
          (active ? "bg-[#0D5EA6] text-white border-[#0D5EA6]" : "bg-white text-slate-600 border-slate-200 hover:bg-slate-100");
      });
      updateVisuals();
      if (item.id !== 0 && state.view === "graph") {
        const vb = VOL_BOXES.find(v => v.id === item.id);
        const rect = svgEl.getBoundingClientRect();
        if (vb && rect.width) {
          state.scale = Math.min(0.85, (rect.width - 60) / vb.w);
          state.tx = rect.width / 2 - (vb.x + vb.w / 2) * state.scale;
          state.ty = Math.max(10, (rect.height - WORLD_H * state.scale) / 2);
          updateTransform();
        }
      } else if (item.id === 0 && state.view === "graph") {
        fitToScreen();
      }
    });
    vf.appendChild(btn);
  });
}
rebuildVolFilters("全部 7 册");"""
html = html[:vf_s] + new_vf_block + html[vf_e:]

old_init = """// Init
buildStaticScene();
updateVisuals();"""
new_init = """// Snapshot built-in 1981 Math dataset for seamless native subject hot-swapping
const BUILTIN_MATH_SNAPSHOT = {
  VIDEO_SECTIONS, KP_VIDEO_MAP, NODES, EDGE_WHY, KP_BODIES, SEC_PROBLEMS,
  VOL_META, TRACK_META, PRESET_CHAINS,
  presetOptionsHtml: document.getElementById("presetSelect").innerHTML,
  brandBadge: "几",
  brandTitle: "《中学数学实验教材》311 知识点 · 欧氏公理演绎全景图",
  defaultSelectedId: 305,
  allVolLabel: "全部 7 册",
  livebookUrl: null,
};
window.ACTIVE_SUBJECT_SLUG = "math-1981-exp";
window.ACTIVE_SUBJECT_LIVEBOOK = null;

window.loadSubjectIntoMainCanvas = function(slug, data) {
  const brandBadgeEl = document.getElementById("brandBadge");
  const brandTitleEl = document.getElementById("brandTitle");
  const presetEl = document.getElementById("presetSelect");

  if (slug === "math-1981-exp" || !data) {
    VIDEO_SECTIONS = BUILTIN_MATH_SNAPSHOT.VIDEO_SECTIONS;
    KP_VIDEO_MAP = BUILTIN_MATH_SNAPSHOT.KP_VIDEO_MAP;
    NODES = BUILTIN_MATH_SNAPSHOT.NODES;
    NODE_MAP = new Map(NODES.map(n => [n.id, n]));
    EDGE_WHY = BUILTIN_MATH_SNAPSHOT.EDGE_WHY;
    KP_BODIES = BUILTIN_MATH_SNAPSHOT.KP_BODIES;
    SEC_PROBLEMS = BUILTIN_MATH_SNAPSHOT.SEC_PROBLEMS;
    VOL_META = BUILTIN_MATH_SNAPSHOT.VOL_META;
    TRACK_META = BUILTIN_MATH_SNAPSHOT.TRACK_META;
    PRESET_CHAINS = BUILTIN_MATH_SNAPSHOT.PRESET_CHAINS;
    if (brandBadgeEl) brandBadgeEl.textContent = BUILTIN_MATH_SNAPSHOT.brandBadge;
    if (brandTitleEl) brandTitleEl.textContent = BUILTIN_MATH_SNAPSHOT.brandTitle;
    if (presetEl) presetEl.innerHTML = BUILTIN_MATH_SNAPSHOT.presetOptionsHtml;
    window.ACTIVE_SUBJECT_SLUG = "math-1981-exp";
    window.ACTIVE_SUBJECT_LIVEBOOK = null;
    state.selectedId = BUILTIN_MATH_SNAPSHOT.defaultSelectedId;
    state.trail = [BUILTIN_MATH_SNAPSHOT.defaultSelectedId];
    state.volFilter = 0;
    state.preset = "all";
    state.search = "";
    document.getElementById("searchInput").value = "";
    document.getElementById("clearSearchBtn").classList.add("hidden");
    computeLayoutAndEdges();
    rebuildVolFilters(BUILTIN_MATH_SNAPSHOT.allVolLabel);
  } else {
    const sub = data.subject || {};
    const rawNodes = data.nodes || [];
    const rawEdges = data.edges || [];

    const pMap = new Map(), cMap = new Map();
    rawNodes.forEach(n => { pMap.set(n.id, []); cMap.set(n.id, []); });
    const newEdgeWhy = {};
    rawEdges.forEach(e => {
      if (pMap.has(e.target) && cMap.has(e.source)) {
        pMap.get(e.target).push(e.source);
        cMap.get(e.source).push(e.target);
        if (e.why) newEdgeWhy[`${e.source}->${e.target}`] = e.why;
      }
    });

    const roleMap = { axiom: "axiom", law: "axiom", bridge: "bridge", transform: "bridge", theorem: "theorem", method: "method", design_rule: "method", circuit_topology: "method" };
    const newNodes = rawNodes.map(n => ({
      id: n.id,
      t: n.title || `KP ${n.id}`,
      v: n.vol || 1,
      vn: n.vol_label || `第${n.vol || 1}篇`,
      vname: n.vname || n.page_ref || "",
      turn: n.source_book ? n.source_book.split("(")[0].trim() : (sub.short_name || sub.name || ""),
      ch: n.chapter || "",
      tr: typeof n.track === "number" ? n.track : 1,
      r: roleMap[n.role] || "theorem",
      d: typeof n.depth === "number" ? n.depth : 0,
      p: pMap.get(n.id) || [],
      c: cMap.get(n.id) || [],
    }));

    const newBodies = {};
    const newSecProbs = {};
    const newKpVidMap = {};
    const newVidSecs = {};
    rawNodes.forEach(n => {
      const k = String(n.id);
      newBodies[k] = n.book_html || `<p class="leading-relaxed">${n.chapter || n.title}</p>`;
      newKpVidMap[k] = [n.id];
      newSecProbs[k] = {
        v: n.vol || 1, c: n.vol || 1, s: n.id,
        t: n.title || `KP ${n.id}`,
        p: n.page_ref || "",
        ex: n.examples || [],
        pr: n.exercises || [],
      };
      newVidSecs[k] = {
        i: n.id, v: n.vol || 1, c: n.vol || 1, s: n.id,
        t: n.title || `KP ${n.id}`,
        p: n.page_ref || "",
        d: "原版教材 PDF + 交互实验室",
        m: `原书出处：${n.source_book || "Drive 教材"}（${n.page_ref || ""}）。点击下方按钮打开 Google Drive 原版教材 PDF 或顶部「📖 Livebook」进入交互实验台。`,
        f: n.source_url || "",
        vs: n.source_url ? [{ label: "打开原版教材 PDF ↗", url: n.source_url, id: "" }] : [],
        srt: "", py: "",
      };
    });

    const volColors = [
      { color: "#EFF6FF", accent: "#1D4ED8" },
      { color: "#F0FDF4", accent: "#15803D" },
      { color: "#FEFCE8", accent: "#B45309" },
      { color: "#FAF5FF", accent: "#7E22CE" },
      { color: "#FFF1F2", accent: "#BE123C" },
    ];
    let newVolMeta = sub.vol_meta;
    if (!Array.isArray(newVolMeta) || !newVolMeta.length) {
      const vols = [...new Set(newNodes.map(n => n.v))].sort((a, b) => a - b);
      newVolMeta = vols.map((vid, idx) => {
        const sample = newNodes.find(n => n.v === vid);
        const pal = volColors[idx % volColors.length];
        return { id: vid, label: sample?.vn || `第${vid}篇`, sub: sample?.vname || "", ...pal };
      });
    }
    const newTrackMeta = (Array.isArray(sub.track_meta) && sub.track_meta.length) ? sub.track_meta : [
      { id: 0, label: "基础定律与理论轴", y0: 66, h: 290, bg: "#FFFFFF" },
      { id: 1, label: "核心分析与方法轴", y0: 370, h: 310, bg: "#F8FAFC" },
      { id: 2, label: "系统综合与应用轴", y0: 694, h: 290, bg: "#FFFFFF" },
    ];

    const newPresets = {};
    const presetOpts = [];
    const subPresets = sub.presets || { all: { label: `全景模式（全部 ${newNodes.length} 命题）`, ids: [] } };
    for (const [pk, pv] of Object.entries(subPresets)) {
      if (pk !== "all" && Array.isArray(pv.ids)) newPresets[pk] = pv.ids;
      presetOpts.push(`<option value="${pk}">${pv.label || pk}</option>`);
    }

    NODES = newNodes;
    NODE_MAP = new Map(NODES.map(n => [n.id, n]));
    EDGE_WHY = newEdgeWhy;
    KP_BODIES = newBodies;
    SEC_PROBLEMS = newSecProbs;
    KP_VIDEO_MAP = newKpVidMap;
    VIDEO_SECTIONS = newVidSecs;
    VOL_META = newVolMeta;
    TRACK_META = newTrackMeta;
    PRESET_CHAINS = newPresets;

    const badgeCharMap = {
      "ee-circuits-analog": "电",
      "ee-digital-hardware": "数",
      "ee-signals-dsp": "信",
      "ee-control-power": "控",
    };
    if (brandBadgeEl) brandBadgeEl.textContent = badgeCharMap[slug] || (sub.short_name || "科").slice(0, 1);
    if (brandTitleEl) brandTitleEl.textContent = `《${sub.name || slug}》${newNodes.length} 知识点 · 原书公理演绎全景图`;
    if (presetEl) presetEl.innerHTML = presetOpts.join("");

    window.ACTIVE_SUBJECT_SLUG = slug;
    window.ACTIVE_SUBJECT_LIVEBOOK = sub.livebook_url || "./livebooks/ee-lab-workbench.html";
    const initNode = newNodes.find(n => n.r === "bridge") || newNodes[0];
    state.selectedId = initNode ? initNode.id : null;
    state.trail = state.selectedId ? [state.selectedId] : [];
    state.volFilter = 0;
    state.preset = "all";
    state.search = "";
    document.getElementById("searchInput").value = "";
    document.getElementById("clearSearchBtn").classList.add("hidden");
    computeLayoutAndEdges();
    rebuildVolFilters(`全部 ${VOL_META.length} 篇`);
  }

  buildStaticScene();
  if (typeof treeState !== "undefined") treeState.built = false;
  updateVisuals();
  if (state.view === "graph") {
    fitToScreen();
  } else if (state.view === "tree" && typeof buildTreeView === "function") {
    buildTreeView();
  } else if (state.view === "ego" && typeof renderEgoView === "function") {
    renderEgoView();
  } else if (state.view === "table" && typeof renderTableView === "function") {
    renderTableView();
  }
};

// Init
buildStaticScene();
updateVisuals();"""
assert old_init in html, "Init block not found"
html = html.replace(old_init, new_init, 1)

old_subj_listener = """  subjSelect?.addEventListener("change", async () => {
    const slug = subjSelect.value;
    if (slug === "math-1981-exp") {
      subOverlay?.classList.add("hidden");
      return;
    }
    try {
      let data = null;
      try {
        const res = await fetch(`/api/subjects/${encodeURIComponent(slug)}/graph`);
        if (res.ok) data = await res.json();
      } catch (_) {}
      if (!data) {
        const res2 = await fetch(`./subjects/${encodeURIComponent(slug)}.json`);
        if (!res2.ok) throw new Error("加载学科图谱失败");
        data = await res2.json();
      }
      renderImportedSubjectGraph(data);
      subOverlay?.classList.remove("hidden");
    } catch (err) {
      alert(err.message || "无法加载该学科图谱");
      subjSelect.value = "math-1981-exp";
    }
  });"""

new_subj_listener = """  subjSelect?.addEventListener("change", async () => {
    const slug = subjSelect.value;
    subOverlay?.classList.add("hidden");
    if (slug === "math-1981-exp") {
      if (typeof window.loadSubjectIntoMainCanvas === "function") {
        window.loadSubjectIntoMainCanvas("math-1981-exp", null);
      }
      return;
    }
    try {
      let data = null;
      try {
        const res = await fetch(`/api/subjects/${encodeURIComponent(slug)}/graph`);
        if (res.ok) data = await res.json();
      } catch (_) {}
      if (!data) {
        const res2 = await fetch(`./subjects/${encodeURIComponent(slug)}.json`);
        if (!res2.ok) throw new Error("加载学科图谱失败");
        data = await res2.json();
      }
      if (typeof window.loadSubjectIntoMainCanvas === "function") {
        window.loadSubjectIntoMainCanvas(slug, data);
      }
    } catch (err) {
      alert(err.message || "无法加载该学科图谱");
      subjSelect.value = "math-1981-exp";
      if (typeof window.loadSubjectIntoMainCanvas === "function") {
        window.loadSubjectIntoMainCanvas("math-1981-exp", null);
      }
    }
  });"""
assert old_subj_listener in html, "subjSelect listener not found"
html = html.replace(old_subj_listener, new_subj_listener, 1)

old_lb_btn = """  document.getElementById("openLivebookBtn")?.addEventListener("click", () => {
    const kpId = state.selectedId || 305;
    document.getElementById("lbKpBadge").textContent = `KP ${kpId}`;"""
new_lb_btn = """  document.getElementById("openLivebookBtn")?.addEventListener("click", () => {
    if (window.ACTIVE_SUBJECT_LIVEBOOK) {
      window.open(window.ACTIVE_SUBJECT_LIVEBOOK, "_blank", "noopener");
      return;
    }
    const kpId = state.selectedId || 305;
    document.getElementById("lbKpBadge").textContent = `KP ${kpId}`;"""
assert old_lb_btn in html, "openLivebookBtn listener not found"
html = html.replace(old_lb_btn, new_lb_btn, 1)

with open(PATH, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Successfully patched {PATH}: {orig_len} -> {len(html)} bytes (+{len(html)-orig_len})")
