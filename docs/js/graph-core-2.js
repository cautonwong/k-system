function renderTable() {
  const tbody = document.getElementById("tableBody");
  const q = state.search.trim().toLowerCase();
  const presetSet = state.preset !== "all" ? new Set(PRESET_CHAINS[state.preset]) : null;
  const rows = NODES.filter(n => {
    if (state.volFilter !== 0 && n.v !== state.volFilter) return false;
    if (presetSet && !presetSet.has(n.id)) return false;
    if (q && !(String(n.id).includes(q) || n.t.toLowerCase().includes(q) || n.ch.toLowerCase().includes(q))) return false;
    return true;
  });
  document.getElementById("tableCount").textContent = `显示 ${rows.length} / 311 条命题`;
  tbody.innerHTML = rows.map(n => {
    const st = ROLE_STYLE[n.r];
    const active = n.id === state.selectedId ? "bg-sky-50" : "hover:bg-slate-50";
    return `<tr data-row="${n.id}" class="cursor-pointer ${active}">
      <td class="py-1.5 px-2 font-mono font-bold text-[#0D5EA6]">#${n.id}</td>
      <td class="py-1.5 px-2 text-slate-600">${n.vn}</td>
      <td class="py-1.5 px-2 font-medium text-slate-900">${n.t}</td>
      <td class="py-1.5 px-2"><span class="px-1.5 py-0.5 rounded text-[10px] font-medium ${st.badge}">${st.name}</span></td>
      <td class="py-1.5 px-2 text-center font-mono text-slate-500">L${n.d}</td>
      <td class="py-1.5 px-2 font-mono text-[11px] text-blue-700">${n.p.map(x => "#"+x).join(", ") || "—"}</td>
      <td class="py-1.5 px-2 font-mono text-[11px] text-emerald-700">${n.c.map(x => "#"+x).join(", ") || "—"}</td>
    </tr>`;
  }).join("");

  tbody.querySelectorAll("tr[data-row]").forEach(tr => {
    tr.addEventListener("click", () => {
      const id = Number(tr.getAttribute("data-row"));
      state.selectedId = id;
      switchView("graph");
      updateVisuals();
      centerOnNode(id, 0.9);
    });
  });
}

function switchView(v) {
  state.view = v;
  document.getElementById("graphPane").classList.toggle("hidden", v !== "graph");
  document.getElementById("treePane").classList.toggle("hidden", v !== "tree");
  document.getElementById("egoPane").classList.toggle("hidden", v !== "ego");
  document.getElementById("tablePane").classList.toggle("hidden", v !== "table");
  const activeCls = "pill-btn px-2.5 py-1 text-xs font-medium rounded bg-[#0D5EA6] text-white";
  const idleCls = "pill-btn px-2.5 py-1 text-xs font-medium rounded text-slate-600 hover:text-slate-900";
  document.getElementById("viewGraphBtn").className = v === "graph" ? activeCls : idleCls;
  document.getElementById("viewTreeBtn").className = v === "tree" ? activeCls : idleCls;
  document.getElementById("viewEgoBtn").className = v === "ego" ? activeCls : idleCls;
  document.getElementById("viewTableBtn").className = v === "table" ? activeCls : idleCls;
  if (v === "table") {
    renderTable();
  } else if (v === "ego") {
    if (typeof window.renderEgoGraph === "function") window.renderEgoGraph();
  } else if (v === "tree") {
    if (!treeState.built) {
      buildTreeScene();
      fitTreeToScreen();
    } else {
      updateTreeVisuals();
    }
  }
}

// Build volume filter buttons (reusable across subjects)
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
rebuildVolFilters("全部 7 册");

// Pan & zoom interactions
let isPanning = false, startX = 0, startY = 0;
svgEl.addEventListener("mousedown", (e) => {
  isPanning = true; startX = e.clientX - state.tx; startY = e.clientY - state.ty;
});
window.addEventListener("mousemove", (e) => {
  if (!isPanning) return;
  state.tx = e.clientX - startX;
  state.ty = e.clientY - startY;
  updateTransform();
});
window.addEventListener("mouseup", () => { isPanning = false; });
svgEl.addEventListener("wheel", (e) => {
  e.preventDefault();
  const rect = svgEl.getBoundingClientRect();
  const mx = e.clientX - rect.left, my = e.clientY - rect.top;
  const factor = e.deltaY < 0 ? 1.12 : 0.89;
  const newScale = Math.max(0.08, Math.min(2.4, state.scale * factor));
  state.tx = mx - (mx - state.tx) * (newScale / state.scale);
  state.ty = my - (my - state.ty) * (newScale / state.scale);
  state.scale = newScale;
  updateTransform();
}, { passive: false });

// Wire controls
document.getElementById("zoomInBtn").addEventListener("click", () => { state.scale = Math.min(2.2, state.scale * 1.2); updateTransform(); });
document.getElementById("zoomOutBtn").addEventListener("click", () => { state.scale = Math.max(0.08, state.scale / 1.2); updateTransform(); });
document.getElementById("fitBtn").addEventListener("click", fitToScreen);
document.getElementById("resetSelBtn").addEventListener("click", () => {
  state.selectedId = null; state.preset = "all"; state.search = "";
  document.getElementById("presetSelect").value = "all";
  document.getElementById("searchInput").value = "";
  document.getElementById("clearSearchBtn").classList.add("hidden");
  updateVisuals(); fitToScreen();
});
document.getElementById("viewGraphBtn").addEventListener("click", () => switchView("graph"));
document.getElementById("viewTableBtn").addEventListener("click", () => switchView("table"));
document.getElementById("presetSelect").addEventListener("change", (e) => {
  state.preset = e.target.value;
  if (state.preset !== "all") { state.selectedId = null; fitToScreen(); }
  updateVisuals();
});
const searchInput = document.getElementById("searchInput");
const clearSearchBtn = document.getElementById("clearSearchBtn");
searchInput.addEventListener("input", () => {
  state.search = searchInput.value;
  clearSearchBtn.classList.toggle("hidden", !state.search);
  updateVisuals();
});
clearSearchBtn.addEventListener("click", () => {
  searchInput.value = ""; state.search = "";
  clearSearchBtn.classList.add("hidden");
  updateVisuals();
});

// Wire inspector tabs & wide toggle
document.getElementById("tabRelBtn").addEventListener("click", () => { state.inspTab = "rel"; renderInspector(); });
document.getElementById("tabBookBtn").addEventListener("click", () => { state.inspTab = "book"; renderInspector(); });
document.getElementById("tabProbBtn").addEventListener("click", () => { state.inspTab = "prob"; renderInspector(); });
document.getElementById("tabVidBtn").addEventListener("click", () => { state.inspTab = "vid"; renderInspector(); });

// Panoramic Video Modal logic
let activePanoId = PANO_VIDEOS[0].id;
function renderPanoModal() {
  const sel = document.getElementById("panoSelector");
  const iframe = document.getElementById("panoIframe");
  const meta = document.getElementById("panoMetaBar");
  const cur = PANO_VIDEOS.find(v => v.id === activePanoId) || PANO_VIDEOS[0];
  sel.innerHTML = PANO_VIDEOS.map(v => `
    <button data-pano="${v.id}" class="text-left p-2.5 rounded-lg border transition ${v.id === cur.id ? 'border-amber-500 bg-amber-50/70 ring-1 ring-amber-400' : 'border-slate-200 bg-white hover:bg-slate-50'}">
      <div class="text-[10px] font-bold ${v.id === cur.id ? 'text-amber-700' : 'text-slate-500'}">${v.badge}</div>
      <div class="text-xs font-bold text-slate-900 mt-0.5 leading-snug">${v.title}</div>
      <div class="text-[10px] text-slate-500 mt-0.5">${v.duration}</div>
    </button>
  `).join("");
  sel.querySelectorAll("[data-pano]").forEach(btn => {
    btn.addEventListener("click", () => {
      activePanoId = btn.getAttribute("data-pano");
      renderPanoModal();
    });
  });
  iframe.src = `https://drive.google.com/file/d/${cur.file_id}/preview`;
  meta.innerHTML = `
    <div class="text-slate-700 max-w-xl leading-relaxed">${cur.desc}</div>
    <div class="flex flex-wrap gap-1.5 shrink-0">
      <a href="${cur.view_url}" target="_blank" rel="noopener" class="px-2.5 py-1 rounded bg-[#0D5EA6] hover:bg-sky-800 text-white font-semibold">高清原片 ↗</a>
      <a href="${cur.srt_url}" target="_blank" rel="noopener" class="px-2.5 py-1 rounded border border-slate-300 bg-white hover:bg-slate-100 text-slate-700">SRT字幕</a>
      <a href="${cur.py_url}" target="_blank" rel="noopener" class="px-2.5 py-1 rounded border border-slate-300 bg-white hover:bg-slate-100 text-slate-700">Manim源码</a>
      <a href="${MANIM_ROOT_URL}" target="_blank" rel="noopener" class="px-2.5 py-1 rounded border border-emerald-300 bg-emerald-50 hover:bg-emerald-100 text-emerald-800 font-semibold">全套 161 节云盘 ↗</a>
    </div>
  `;
}
document.getElementById("openPanoBtn").addEventListener("click", () => {
  document.getElementById("panoModal").classList.remove("hidden");
  renderPanoModal();
});
document.getElementById("closePanoBtn").addEventListener("click", () => {
  document.getElementById("panoModal").classList.add("hidden");
  document.getElementById("panoIframe").src = "";
});
document.getElementById("panoModal").addEventListener("click", (e) => {
  if (e.target.id === "panoModal") {
    document.getElementById("panoModal").classList.add("hidden");
    document.getElementById("panoIframe").src = "";
  }
});
document.getElementById("expandInspBtn").addEventListener("click", (e) => {
  state.wideInsp = !state.wideInsp;
  const aside = document.getElementById("inspector");
  aside.classList.toggle("sm:w-[420px]", !state.wideInsp);
  aside.classList.toggle("sm:w-[620px]", state.wideInsp);
  e.target.textContent = state.wideInsp ? "收窄侧栏" : "加宽阅读";
  setTimeout(fitToScreen, 220);
});

// Snapshot built-in 1981 Math dataset for seamless native subject hot-swapping
const BUILTIN_MATH_SNAPSHOT = {
  VIDEO_SECTIONS, KP_VIDEO_MAP, NODES, EDGE_WHY, KP_BODIES, SEC_PROBLEMS,
  VOL_META, TRACK_META, PRESET_CHAINS,
  presetOptionsHtml: document.getElementById("presetSelect").innerHTML,
  treeRootFilterHtml: (document.getElementById("treeRootFilter") || {}).innerHTML || "",
  fsrsVolFilterHtml: (document.getElementById("fsrsVolFilter") || {}).innerHTML || "",
  brandBadge: "几",
  brandTitle: "《中学数学实验教材》311 知识点 · 欧氏公理演绎全景图",
  defaultSelectedId: 305,
  allVolLabel: "全部 7 册",
  livebookUrl: null,
  pillarMeta: [
    { key: "ROOT_0", tr: 0, title: "数·代数与分析之根", sub: "算术通性 → 方程 → 多项式 → 实数极限", color: "#0D5EA6", fill: "#EFF6FF" },
    { key: "ROOT_1", tr: 1, title: "数形合流与微积分之根", sub: "坐标化 → 函数 → 微商 → 定积分", color: "#D97706", fill: "#FFFBEB" },
    { key: "ROOT_2", tr: 2, title: "形·欧氏与空间几何之根", sub: "实验几何 → 逻辑公理 → 向量 → 空间解析", color: "#059669", fill: "#ECFDF5" },
  ],
};
window.ACTIVE_SUBJECT_SLUG = "math-1981-exp";
window.ACTIVE_SUBJECT_LIVEBOOK = null;
    window.KP_MATERIALS = {};
    window.KP_LIVEBOOKS = {};
    window.ACTIVE_SUBJECT_SPINE = [];
    state.activeMatIdx = -1;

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
    window.KP_MATERIALS = {};
    window.KP_LIVEBOOKS = {};
    window.ACTIVE_SUBJECT_SPINE = [];
    state.activeMatIdx = -1;
    if (typeof PILLAR_META !== "undefined") PILLAR_META = BUILTIN_MATH_SNAPSHOT.pillarMeta.map(x => ({ ...x }));
    const trfMath = document.getElementById("treeRootFilter");
    if (trfMath && BUILTIN_MATH_SNAPSHOT.treeRootFilterHtml) { trfMath.innerHTML = BUILTIN_MATH_SNAPSHOT.treeRootFilterHtml; trfMath.value = "all"; }
    const fvfMath = document.getElementById("fsrsVolFilter");
    if (fvfMath && BUILTIN_MATH_SNAPSHOT.fsrsVolFilterHtml) { fvfMath.innerHTML = BUILTIN_MATH_SNAPSHOT.fsrsVolFilterHtml; fvfMath.value = "0"; }
    if (typeof treeState !== "undefined") treeState.rootFilter = "all";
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

    // Build adjacency lists & EDGE_WHY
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

    // Normalize nodes to exact main-canvas schema
    const roleMap = { axiom: "axiom", law: "axiom", bridge: "bridge", transform: "bridge", theorem: "theorem", method: "method", design_rule: "method", circuit_topology: "method" };
    const newNodes = rawNodes.map(n => ({
      id: n.id,
      t: n.title || `KP ${n.id}`,
      v: n.vol || 1,
      vn: n.vol_label || `第${n.vol || 1}篇`,
      vname: n.vname || n.page_ref || "",
      turn: n.turn || (n.source_book ? n.source_book.split("(")[0].trim() : (sub.short_name || sub.name || "")),
      ch: n.chapter || "",
      tr: typeof n.track === "number" ? n.track : 1,
      r: roleMap[n.role] || "theorem",
      d: typeof n.depth === "number" ? n.depth : 0,
      p: pMap.get(n.id) || [],
      c: cMap.get(n.id) || [],
      spineStep: n.spine_step || null,
      spineLabel: n.spine_label || "",
    }));

    // Populate KP_BODIES, SEC_PROBLEMS, KP_VIDEO_MAP, VIDEO_SECTIONS natively
    const newBodies = {};
    const newMaterials = {};
    const newLivebooks = {};
    const newSecProbs = {};
    const newKpVidMap = {};
    const newVidSecs = {};
    if (Array.isArray(data.video_sections)) {
      data.video_sections.forEach(vs => {
        const vidKey = String(10000 + (vs.i || 0));
        newVidSecs[vidKey] = {
          i: vs.i || 0, v: vs.v || 1, c: vs.c || 1, s: vs.s || vs.i || 1,
          t: vs.t || "Manim 专题精讲",
          p: vs.p || "",
          d: vs.d || "1080p Manim 脚本",
          m: vs.m || "",
          f: vs.f || "",
          vs: Array.isArray(vs.vs) ? vs.vs : [],
          srt: vs.srt || "", py: vs.py || vs.f || "",
        };
      });
    }
    rawNodes.forEach(n => {
      const k = String(n.id);
      newBodies[k] = n.book_html || `<p class="leading-relaxed">${n.chapter || n.title}</p>`;
      if (Array.isArray(n.materials) && n.materials.length) newMaterials[k] = n.materials;
      if (Array.isArray(n.livebooks) && n.livebooks.length) newLivebooks[k] = n.livebooks;
      const matchedManims = Array.isArray(data.video_sections)
        ? data.video_sections.filter(vs => Array.isArray(vs.kp_ids) && vs.kp_ids.includes(n.id))
        : [];
      newKpVidMap[k] = [n.id, ...matchedManims.map(m => 10000 + (m.i || 0))];
      newSecProbs[k] = {
        v: n.vol || 1, c: n.vol || 1, s: n.id,
        t: n.title || `KP ${n.id}`,
        p: n.page_ref || "",
        ex: n.examples || [],
        pr: n.exercises || [],
      };
      const primaryManim = matchedManims[0] || null;
      const vidLinks = [];
      if (n.source_url) vidLinks.push({ label: "打开原版教材 PDF ↗", url: n.source_url, id: "" });
      if (Array.isArray(n.materials)) {
        const seenUrl = new Set(n.source_url ? [n.source_url] : []);
        n.materials.forEach(m => {
          if (m.book_url && !seenUrl.has(m.book_url)) {
            seenUrl.add(m.book_url);
            vidLinks.push({ label: `📖 ${(m.book_title || "教材").split("(")[0].trim()} PDF ↗`, url: m.book_url, id: "" });
          }
        });
      }
      newVidSecs[k] = {
        i: n.id, v: n.vol || 1, c: n.vol || 1, s: n.id,
        t: n.title || `KP ${n.id}`,
        p: n.page_ref || "",
        d: matchedManims.length ? `原版 PDF + ${matchedManims.length} 节 Manim 精讲` : "原版教材 PDF + 交互实验室",
        m: `原书出处：${n.source_book || "Drive 教材"}（${n.page_ref || ""}）。${primaryManim ? primaryManim.m : "点击下方按钮打开 Google Drive 原版教材 PDF 或顶部「📖 Livebook」进入交互实验台。"}`,
        f: n.source_url || "",
        vs: vidLinks,
        srt: "", py: primaryManim ? (primaryManim.f || "") : "",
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

    // Presets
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
    window.KP_MATERIALS = newMaterials;
    window.KP_LIVEBOOKS = newLivebooks;
    window.ACTIVE_SUBJECT_SPINE = Array.isArray(sub.spine) ? sub.spine : [];
    state.activeMatIdx = -1;
    SEC_PROBLEMS = newSecProbs;
    KP_VIDEO_MAP = newKpVidMap;
    VIDEO_SECTIONS = newVidSecs;
    VOL_META = newVolMeta;
    TRACK_META = newTrackMeta;
    PRESET_CHAINS = newPresets;

    const badgeCharMap = {
      "ee-unified-spine": "电",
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
    // Pick a rich bridge/hub node or last node as initial selection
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
    // Sync Axiom Growth Tree pillars & dropdown filters to active subject
    const pillarColors = [
      { color: "#0D5EA6", fill: "#EFF6FF" },
      { color: "#D97706", fill: "#FFFBEB" },
      { color: "#059669", fill: "#ECFDF5" },
    ];
    if (typeof PILLAR_META !== "undefined") {
      PILLAR_META = [0, 1, 2].map(tr => {
        const tm = TRACK_META[tr] || { name: `主线 ${tr + 1}` };
        const trNodes = newNodes.filter(n => n.tr === tr);
        const subPreview = trNodes.slice(0, 3).map(n => n.t.split(/[：:(（]/)[0].slice(0, 10)).join(" → ") || tm.name;
        return { key: `ROOT_${tr}`, tr, title: tm.name, sub: subPreview, color: pillarColors[tr].color, fill: pillarColors[tr].fill };
      });
    }
    const rootCount = newNodes.filter(n => n.r === "axiom" || !n.p || n.p.length === 0).length;
    const trfEl = document.getElementById("treeRootFilter");
    if (trfEl) {
      trfEl.innerHTML = [
        `<option value="all">全部三脉（${rootCount} 根 → ${newNodes.length} 节点）</option>`,
        ...PILLAR_META.map(pm => `<option value="${pm.tr}">${pm.title}</option>`)
      ].join("");
      trfEl.value = "all";
    }
    const fvfEl = document.getElementById("fsrsVolFilter");
    if (fvfEl) {
      fvfEl.innerHTML = [
        `<option value="0">全部 ${VOL_META.length} 篇</option>`,
        ...VOL_META.map(vm => `<option value="${vm.id ?? vm.v}">${vm.label}</option>`)
      ].join("");
      fvfEl.value = "0";
    }
    if (typeof treeState !== "undefined") treeState.rootFilter = "all";
  }

  // Rebuild full main canvas + reset alternate views
  buildStaticScene();
  if (typeof treeState !== "undefined") treeState.built = false;
  updateVisuals();
  if (state.view === "graph") {
    fitToScreen();
  } else if (state.view === "tree" && typeof buildTreeScene === "function") {
    buildTreeScene();
  } else if (state.view === "ego" && typeof renderEgoView === "function") {
    renderEgoView();
  } else if (state.view === "table" && typeof renderTableView === "function") {
    renderTableView();
  }
};

// Init
buildStaticScene();
updateVisuals();
window.addEventListener("load", fitToScreen);
window.addEventListener("resize", fitToScreen);
setTimeout(fitToScreen, 60);

// ============================================================================
// AXIOM GROWTH TREE VIEW (公理生长树 — Independent Pane, Horizontal Graph Untouched)
// ============================================================================
var treeState = {
  built: false,
  dir: "up",          // "up" (roots at bottom growing up) | "down" (roots at top)
  rootFilter: "all",  // "all" | "0" | "1" | "2"
  maxDepth: 99,
  showAllCross: false,
  tx: 40,
  ty: 40,
  scale: 0.35,
  dragging: false,
  dragX: 0,
  dragY: 0,
  worldW: 3000,
  worldH: 1800,
  posMap: new Map(),       // key -> {x, y, level, kind, data, isLeaf}
  primaryParent: new Map(),// kpId -> parentKey ("ROOT_0" or kpId)
  treeChildren: new Map(), // key -> [childKey...]
  nodeEls: new Map(),      // key -> svg <g>
  branchEls: [],           // {from, to, el, isPrimary}
};

let PILLAR_META = [
  { key: "ROOT_0", tr: 0, title: "数·代数与分析之根", sub: "算术通性 → 方程 → 多项式 → 实数极限", color: "#0D5EA6", fill: "#EFF6FF" },
  { key: "ROOT_1", tr: 1, title: "数形合流与微积分之根", sub: "坐标化 → 函数 → 微商 → 定积分", color: "#D97706", fill: "#FFFBEB" },
  { key: "ROOT_2", tr: 2, title: "形·欧氏与空间几何之根", sub: "实验几何 → 逻辑公理 → 向量 → 空间解析", color: "#059669", fill: "#ECFDF5" },
];

function computePrimaryTree() {
  treeState.primaryParent.clear();
  treeState.treeChildren.clear();
  treeState.treeChildren.set("TRUNK", []);
  PILLAR_META.forEach(pm => {
    treeState.treeChildren.set(pm.key, []);
    if (treeState.rootFilter === "all" || String(pm.tr) === treeState.rootFilter) {
      treeState.treeChildren.get("TRUNK").push(pm.key);
      treeState.primaryParent.set(pm.key, "TRUNK");
    }
  });
  NODES.forEach(n => treeState.treeChildren.set(n.id, []));

  // Determine primary parent for each KP (preserve monotonic depth & track affinity)
  const allowedPillars = new Set(treeState.treeChildren.get("TRUNK"));
  // First assign every node a primary parent in the full DAG
  const fullParent = new Map();
  NODES.forEach(n => {
    if (n.r === "axiom" || !n.p || n.p.length === 0) {
      fullParent.set(n.id, `ROOT_${n.tr}`);
    } else {
      // Pick the parent that best represents direct logical growth: deepest depth, preferring same track, then closest id
      let best = n.p[0];
      let bestScore = -1e9;
      for (const pid of n.p) {
        const pn = NODE_MAP.get(pid);
        if (!pn) continue;
        const score = pn.d * 10 + (pn.tr === n.tr ? 6 : 0) - Math.abs(n.id - pid) * 0.01;
        if (score > bestScore) { bestScore = score; best = pid; }
      }
      fullParent.set(n.id, best);
    }
  });

  // Find which root pillar each KP belongs to
  const pillarOf = new Map();
  function getPillar(id) {
    if (pillarOf.has(id)) return pillarOf.get(id);
    let cur = id;
    let guard = 0;
    while (typeof cur === "number" && guard++ < 100) {
      cur = fullParent.get(cur);
    }
    pillarOf.set(id, cur);
    return cur;
  }

  // Build visible tree children
  NODES.forEach(n => {
    const pil = getPillar(n.id);
    if (!allowedPillars.has(pil)) return;
    const p = fullParent.get(n.id);
    treeState.primaryParent.set(n.id, p);
    if (treeState.treeChildren.has(p)) {
      treeState.treeChildren.get(p).push(n.id);
    }
  });

  // Sort children by volume & id for clean progression
  for (const [k, arr] of treeState.treeChildren.entries()) {
    arr.sort((a, b) => {
      if (typeof a === "number" && typeof b === "number") return a - b;
      return String(a).localeCompare(String(b));
    });
  }
}

function buildTreeScene() {
  computePrimaryTree();
  const vp = document.getElementById("treeViewport");
  vp.innerHTML = "";
  treeState.posMap.clear();
  treeState.nodeEls.clear();
  treeState.branchEls = [];

  const SLOT_W = 176;
  const LEVEL_H = 108;
  const NODE_W = 156;
  const NODE_H = 44;

  // Compute tidy Reingold-Tilford-like leaf-slot X positions & depth levels
  let nextSlot = 0;
  let maxLvl = 0;
  const visibleKeys = new Set();

  function dfsLayout(key, lvl) {
    if (lvl > treeState.maxDepth + 2) return null; // +2 accounts for TRUNK(0) + PILLAR(1)
    visibleKeys.add(key);
    if (lvl > maxLvl) maxLvl = lvl;
    const rawKids = treeState.treeChildren.get(key) || [];
    const laidKids = [];
    for (const ck of rawKids) {
      const res = dfsLayout(ck, lvl + 1);
      if (res !== null) laidKids.push(res);
    }
    let x;
    if (laidKids.length === 0) {
      x = nextSlot * SLOT_W + 120;
      nextSlot += 1;
    } else {
      x = (laidKids[0] + laidKids[laidKids.length - 1]) / 2;
    }
    const isKP = typeof key === "number";
    const isLeaf = isKP && ((treeState.treeChildren.get(key) || []).length === 0);
    treeState.posMap.set(key, { x, lvl, isKP, isLeaf, hiddenKids: rawKids.length - laidKids.length });
    return x;
  }

  dfsLayout("TRUNK", 0);

  const worldW = Math.max(1200, nextSlot * SLOT_W + 240);
  const worldH = Math.max(760, (maxLvl + 2) * LEVEL_H + 140);
  treeState.worldW = worldW;
  treeState.worldH = worldH;

  // Compute final Y coordinates based on direction ("up" = roots at bottom, leaves at top)
  for (const [k, p] of treeState.posMap.entries()) {
    p.y = treeState.dir === "up"
      ? (maxLvl - p.lvl) * LEVEL_H + 90
      : p.lvl * LEVEL_H + 80;
  }

  // Layer groups: subtle level bands, cross-branch edges, primary trunk branches, nodes
  const gBg = svgElCreate("g");
  const gCross = svgElCreate("g");
  const gBranches = svgElCreate("g");
  const gNodes = svgElCreate("g");
  vp.appendChild(gBg);
  vp.appendChild(gCross);
  vp.appendChild(gBranches);
  vp.appendChild(gNodes);

  // Subtle horizontal stratum labels (公理根基 / 主干推演 / 叶冠前沿)
  for (let lv = 0; lv <= maxLvl; lv++) {
    const y = treeState.dir === "up" ? (maxLvl - lv) * LEVEL_H + 90 : lv * LEVEL_H + 80;
    const line = svgElCreate("line", {
      x1: 30, y1: y, x2: worldW - 30, y2: y,
      stroke: lv === 0 ? "#CBD5E1" : "#E2E8F0",
      "stroke-width": lv <= 2 ? 1.2 : 0.8,
      "stroke-dasharray": lv <= 1 ? "" : "4,6",
      opacity: 0.7
    });
    gBg.appendChild(line);
    const lblText = lv === 0 ? "公理总根" : (lv === 1 ? "三大根系" : (lv === 2 ? "L0 原始公理" : `L${lv - 2} 生长层`));
    const lbl = svgElCreate("text", {
      x: 36, y: y - 6, fill: "#94A3B8", "font-size": 10, "font-weight": lv <= 2 ? 700 : 500
    });
    lbl.textContent = lblText;
    gBg.appendChild(lbl);
  }

  const tip = document.getElementById("treeTooltip");
  function showEdgeTip(ev, fromId, toId, isCross) {
    const fn = NODE_MAP.get(fromId), tn = NODE_MAP.get(toId);
    if (!fn || !tn) return;
    const why = getWhy(fromId, toId);
    tip.innerHTML = `
      <div class="font-bold text-sky-300 mb-1">${isCross ? '⚡ 跨枝融合边' : '🌿 主干生长边'}：#${fromId} → #${toId}</div>
      <div class="text-slate-200 mb-1">${fn.t} → ${tn.t}</div>
      <div class="text-amber-200 border-t border-slate-700 pt-1">${why}</div>
    `;
    tip.classList.remove("hidden");
    tip.style.left = Math.min(window.innerWidth - 320, ev.clientX + 14) + "px";
    tip.style.top = Math.min(window.innerHeight - 130, ev.clientY + 14) + "px";
  }
  function hideEdgeTip() { tip.classList.add("hidden"); }

  // 1. Draw primary tree branches (smooth organic cubic curves)
  let primaryCount = 0;
  for (const [childKey, parentKey] of treeState.primaryParent.entries()) {
    if (!visibleKeys.has(childKey) || !visibleKeys.has(parentKey)) continue;
    const p1 = treeState.posMap.get(parentKey);
    const p2 = treeState.posMap.get(childKey);
    const midY = (p1.y + p2.y) / 2;
    const d = `M ${p1.x} ${p1.y} C ${p1.x} ${midY}, ${p2.x} ${midY}, ${p2.x} ${p2.y}`;
    const baseW = p1.lvl === 0 ? 4.2 : (p1.lvl === 1 ? 2.8 : Math.max(1.2, 2.2 - p1.lvl * 0.1));
    const path = svgElCreate("path", {
      d, fill: "none",
      stroke: p1.lvl <= 1 ? "#94A3B8" : "#CBD5E1",
      "stroke-width": baseW,
      "stroke-linecap": "round"
    });
    if (typeof parentKey === "number" && typeof childKey === "number") {
      primaryCount++;
      path.style.cursor = "pointer";
      path.addEventListener("mousemove", ev => showEdgeTip(ev, parentKey, childKey, false));
      path.addEventListener("mouseleave", hideEdgeTip);
    }
    gBranches.appendChild(path);
    treeState.branchEls.push({ from: parentKey, to: childKey, el: path, isPrimary: true, baseW });
  }

  // 2. Draw cross-branch synthesis edges (DAG edges not in primary spanning tree)
  let crossCount = 0;
  EDGES.forEach(({ u, v }) => {
    if (!visibleKeys.has(u) || !visibleKeys.has(v)) return;
    if (treeState.primaryParent.get(v) === u) return; // already primary
    crossCount++;
    const p1 = treeState.posMap.get(u);
    const p2 = treeState.posMap.get(v);
    const dx = p2.x - p1.x;
    const bend = Math.min(90, Math.abs(dx) * 0.18 + 26) * (treeState.dir === "up" ? -1 : 1);
    const cx = (p1.x + p2.x) / 2;
    const cy = (p1.y + p2.y) / 2 + bend;
    const d = `M ${p1.x} ${p1.y} Q ${cx} ${cy}, ${p2.x} ${p2.y}`;
    const path = svgElCreate("path", {
      d, fill: "none",
      stroke: "#F59E0B",
      "stroke-width": 1.1,
      "stroke-dasharray": "5,4",
      opacity: treeState.showAllCross ? 0.35 : 0
    });
    path.style.pointerEvents = treeState.showAllCross ? "stroke" : "none";
    path.addEventListener("mousemove", ev => showEdgeTip(ev, u, v, true));
    path.addEventListener("mouseleave", hideEdgeTip);
    gCross.appendChild(path);
    treeState.branchEls.push({ from: u, to: v, el: path, isPrimary: false, baseW: 1.1 });
  });

  document.getElementById("treeStatsPill").textContent = `主干 ${primaryCount} 枝 · 跨枝 ${crossCount} 边`;

  // 3. Draw nodes (TRUNK, PILLARS, and all visible KPs)
  for (const [key, p] of treeState.posMap.entries()) {
    const g = svgElCreate("g", { transform: `translate(${p.x}, ${p.y})`, class: "cursor-pointer" });

    if (key === "TRUNK") {
      const rect = svgElCreate("rect", {
        x: -145, y: -24, width: 290, height: 48, rx: 12,
        fill: "#0F172A", stroke: "#F59E0B", "stroke-width": 2.4
      });
      const t1 = svgElCreate("text", { x: 0, y: -3, "text-anchor": "middle", fill: "#FBBF24", "font-size": 12, "font-weight": 700 });
      t1.textContent = "🌱 《中学数学实验教材》公理总根";
      const t2 = svgElCreate("text", { x: 0, y: 14, "text-anchor": "middle", fill: "#CBD5E1", "font-size": 10 });
      t2.textContent = "33 条原始公理/定义 → 生长出全套 311 命题";
      g.appendChild(rect); g.appendChild(t1); g.appendChild(t2);
      g.addEventListener("click", () => fitTreeToScreen());
    } else if (typeof key === "string" && key.startsWith("ROOT_")) {
      const pm = PILLAR_META.find(x => x.key === key);
      const rect = svgElCreate("rect", {
        x: -115, y: -22, width: 230, height: 44, rx: 10,
        fill: pm.fill, stroke: pm.color, "stroke-width": 2.2
      });
      const t1 = svgElCreate("text", { x: 0, y: -3, "text-anchor": "middle", fill: pm.color, "font-size": 12, "font-weight": 700 });
      t1.textContent = pm.title;
      const t2 = svgElCreate("text", { x: 0, y: 13, "text-anchor": "middle", fill: "#475569", "font-size": 9.5 });
      t2.textContent = pm.sub;
      g.appendChild(rect); g.appendChild(t1); g.appendChild(t2);
      g.addEventListener("click", () => {
        treeState.rootFilter = treeState.rootFilter === String(pm.tr) ? "all" : String(pm.tr);
        document.getElementById("treeRootFilter").value = treeState.rootFilter;
        buildTreeScene();
        fitTreeToScreen();
      });
    } else {
      const n = NODE_MAP.get(key);
      const isAxiom = n.r === "axiom";
      const isHub = n.r === "hub";
      const strokeCol = isAxiom ? "#D97706" : (isHub ? "#E11D48" : (p.isLeaf ? "#059669" : "#0D5EA6"));
      const fillCol = isAxiom ? "#FFFBEB" : (isHub ? "#FFF1F2" : (p.isLeaf ? "#ECFDF5" : "#FFFFFF"));
      const rect = svgElCreate("rect", {
        x: -NODE_W / 2, y: -NODE_H / 2, width: NODE_W, height: NODE_H, rx: 8,
        fill: fillCol, stroke: strokeCol, "stroke-width": isAxiom || isHub ? 2 : 1.4,
        class: "tree-node-rect"
      });
      const badge = svgElCreate("text", {
        x: -NODE_W / 2 + 8, y: -6, fill: strokeCol, "font-size": 9.5, "font-weight": 700
      });
      const leafTag = p.isLeaf ? " 🍃" : (p.hiddenKids > 0 ? ` (+${p.hiddenKids})` : "");
      badge.textContent = `KP ${n.id} · ${n.vn}${leafTag}`;

      const title = svgElCreate("text", {
        x: -NODE_W / 2 + 8, y: 11, fill: "#0F172A", "font-size": 10.5, "font-weight": 600
      });
      const shortT = n.t.length > 12 ? n.t.slice(0, 12) + "…" : n.t;
      title.textContent = shortT;

      g.appendChild(rect); g.appendChild(badge); g.appendChild(title);
      g.addEventListener("click", (ev) => {
        ev.stopPropagation();
        state.selectedId = n.id;
        if (!state.trail.includes(n.id)) state.trail.push(n.id);
        updateVisuals();
      });
    }
    gNodes.appendChild(g);
    treeState.nodeEls.set(key, g);
  }

  treeState.built = true;
  updateTreeVisuals();
}

function updateTreeTransform() {
  const vp = document.getElementById("treeViewport");
  if (!vp) return;
  vp.setAttribute("transform", `translate(${treeState.tx},${treeState.ty}) scale(${treeState.scale})`);
  const lbl = document.getElementById("treeZoomLabel");
  if (lbl) lbl.textContent = Math.round(treeState.scale * 100) + "%";
}

function fitTreeToScreen() {
  const svg = document.getElementById("treeSvg");
  if (!svg) return;
  const r = svg.getBoundingClientRect();
  if (!r.width || !r.height) return;
  const s = Math.max(0.08, Math.min(1.0, Math.min((r.width - 48) / treeState.worldW, (r.height - 96) / treeState.worldH)));
  treeState.scale = s;
  treeState.tx = (r.width - treeState.worldW * s) / 2;
  treeState.ty = (r.height - treeState.worldH * s) / 2 + 12;
  updateTreeTransform();
}

function centerTreeOnNode(id, targetScale = 0.85) {
  const p = treeState.posMap.get(id);
  const svg = document.getElementById("treeSvg");
  if (!p || !svg) return;
  const r = svg.getBoundingClientRect();
  treeState.scale = Math.max(treeState.scale, targetScale);
  treeState.tx = r.width / 2 - p.x * treeState.scale;
  treeState.ty = r.height / 2 - p.y * treeState.scale;
  updateTreeTransform();
}

function updateTreeVisuals() {
  if (!treeState.built) return;
  const sel = state.selectedId;
  let anc = new Set(), desc = new Set();
  if (sel) {
    const lin = getLineage(sel);
    anc = lin.anc;
    desc = lin.desc;
  }
  const hasSel = Boolean(sel);
  const q = (state.search || "").trim().toLowerCase();

  // Also trace root pillars along primaryParent for selected node
  const activePillars = new Set();
  if (sel) {
    [sel, ...anc].forEach(id => {
      let cur = id, g = 0;
      while (cur !== undefined && g++ < 80) {
        if (typeof cur === "string") activePillars.add(cur);
        cur = treeState.primaryParent.get(cur);
      }
    });
    activePillars.add("TRUNK");
  }

  for (const [key, g] of treeState.nodeEls.entries()) {
    const isKP = typeof key === "number";
    const rect = g.querySelector("rect");
    if (!isKP) {
      g.style.opacity = !hasSel || activePillars.has(key) ? "1" : "0.28";
      continue;
    }
    const n = NODE_MAP.get(key);
    const matchSearch = q && (String(n.id).includes(q) || n.t.toLowerCase().includes(q) || n.ch.toLowerCase().includes(q));
    if (hasSel) {
      if (key === sel) {
        g.style.opacity = "1";
        rect.setAttribute("stroke", "#F59E0B");
        rect.setAttribute("stroke-width", "3.4");
      } else if (anc.has(key)) {
        g.style.opacity = "1";
        rect.setAttribute("stroke", "#0D5EA6");
        rect.setAttribute("stroke-width", "2.6");
      } else if (desc.has(key)) {
        g.style.opacity = "1";
        rect.setAttribute("stroke", "#1E9E63");
        rect.setAttribute("stroke-width", "2.6");
      } else {
        g.style.opacity = matchSearch ? "0.95" : "0.14";
        rect.setAttribute("stroke-width", "1.2");
      }
    } else {
      const volOk = state.volFilter === 0 || n.v === state.volFilter;
      const p = treeState.posMap.get(key);
      const baseStroke = n.r === "axiom" ? "#D97706" : (n.r === "hub" ? "#E11D48" : (p.isLeaf ? "#059669" : "#0D5EA6"));
      rect.setAttribute("stroke", matchSearch ? "#F59E0B" : baseStroke);
      rect.setAttribute("stroke-width", matchSearch ? "3" : (n.r === "axiom" || n.r === "hub" ? "2" : "1.4"));
      g.style.opacity = (q ? (matchSearch ? "1" : "0.18") : (volOk ? "1" : "0.18"));
    }
  }

  // Update branch & cross-branch edge highlighting
  for (const b of treeState.branchEls) {
    const { from, to, el, isPrimary, baseW } = b;
    if (!hasSel) {
      if (isPrimary) {
        el.setAttribute("stroke", typeof from === "string" ? "#94A3B8" : "#CBD5E1");
        el.setAttribute("stroke-width", baseW);
        el.setAttribute("opacity", "0.9");
        el.removeAttribute("marker-end");
      } else {
        el.setAttribute("stroke", "#F59E0B");
        el.setAttribute("stroke-width", "1.1");
        el.setAttribute("opacity", treeState.showAllCross ? "0.32" : "0");
        el.style.pointerEvents = treeState.showAllCross ? "stroke" : "none";
        el.removeAttribute("marker-end");
      }
      continue;
    }

    const isUpEdge = (to === sel || anc.has(to)) && (anc.has(from) || activePillars.has(from));
    const isDownEdge = (from === sel || desc.has(from)) && desc.has(to);

    if (isUpEdge) {
      el.setAttribute("stroke", isPrimary ? "#0D5EA6" : "#D97706");
      el.setAttribute("stroke-width", isPrimary ? Math.max(2.6, baseW) : "2.1");
      el.setAttribute("opacity", "0.95");
      el.style.pointerEvents = "stroke";
      el.setAttribute("marker-end", isPrimary ? "url(#tArrUp)" : "url(#tArrCross)");
    } else if (isDownEdge) {
      el.setAttribute("stroke", isPrimary ? "#1E9E63" : "#10B981");
      el.setAttribute("stroke-width", isPrimary ? Math.max(2.6, baseW) : "2.0");
      el.setAttribute("opacity", "0.95");
      el.style.pointerEvents = "stroke";
      el.setAttribute("marker-end", "url(#tArrDown)");
    } else {
      el.setAttribute("opacity", isPrimary ? "0.08" : "0");
      el.style.pointerEvents = "none";
      el.removeAttribute("marker-end");
    }
  }
}

// Wire Tree View Button & Controls
document.getElementById("viewTreeBtn").addEventListener("click", () => switchView("tree"));

document.getElementById("treeDirBtn").addEventListener("click", () => {
  treeState.dir = treeState.dir === "up" ? "down" : "up";
  document.getElementById("treeDirBtn").textContent =
    treeState.dir === "up" ? "🌱 向上生长（根→叶）" : "🌳 向下展开（根→叶）";
  buildTreeScene();
  fitTreeToScreen();
});

document.getElementById("treeRootFilter").addEventListener("change", (e) => {
  treeState.rootFilter = e.target.value;
  buildTreeScene();
  fitTreeToScreen();
});

document.getElementById("treeDepthFilter").addEventListener("change", (e) => {
  treeState.maxDepth = Number(e.target.value);
  buildTreeScene();
  fitTreeToScreen();
});

document.getElementById("treeCrossToggle").addEventListener("change", (e) => {
  treeState.showAllCross = e.target.checked;
  updateTreeVisuals();
});

document.getElementById("treeZoomIn").addEventListener("click", () => {
  treeState.scale = Math.min(2.2, treeState.scale * 1.25);
  updateTreeTransform();
});
document.getElementById("treeZoomOut").addEventListener("click", () => {
  treeState.scale = Math.max(0.06, treeState.scale / 1.25);
  updateTreeTransform();
});
document.getElementById("treeFitBtn").addEventListener("click", () => fitTreeToScreen());
document.getElementById("treeFocusSelBtn").addEventListener("click", () => {
  if (state.selectedId) centerTreeOnNode(state.selectedId, 0.85);
  else fitTreeToScreen();
});
document.getElementById("treeClearBtn").addEventListener("click", () => {
  state.selectedId = null;
  state.preset = "all";
  document.getElementById("presetSelect").value = "all";
  updateVisuals();
  fitTreeToScreen();
});

// Pan & Wheel Zoom on #treeSvg
const tSvg = document.getElementById("treeSvg");
tSvg.addEventListener("mousedown", (e) => {
  if (e.target.closest("g.cursor-pointer")) return;
  treeState.dragging = true;
  treeState.dragX = e.clientX - treeState.tx;
  treeState.dragY = e.clientY - treeState.ty;
});
window.addEventListener("mousemove", (e) => {
  if (!treeState.dragging) return;
  treeState.tx = e.clientX - treeState.dragX;
  treeState.ty = e.clientY - treeState.dragY;
  updateTreeTransform();
});
window.addEventListener("mouseup", () => { treeState.dragging = false; });
tSvg.addEventListener("wheel", (e) => {
  e.preventDefault();
  const r = tSvg.getBoundingClientRect();
  const mx = e.clientX - r.left, my = e.clientY - r.top;
  const factor = e.deltaY < 0 ? 1.14 : 1 / 1.14;
  const ns = Math.max(0.06, Math.min(2.4, treeState.scale * factor));
  treeState.tx = mx - (mx - treeState.tx) * (ns / treeState.scale);
  treeState.ty = my - (my - treeState.ty) * (ns / treeState.scale);
  treeState.scale = ns;
  updateTreeTransform();
}, { passive: false });
