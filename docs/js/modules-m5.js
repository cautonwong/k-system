// ============================================================================
// k-system M4/M5 View #3: Local Causal Focus (因果聚焦图) + 0-5 Mastery Ledger
// ============================================================================
(function initEgoAndMastery() {
  const MASTERY_KEY = "ksystem_mastery_v1";
  const MASTERY_STYLE = [
    { lv: 0, label: "0 未学", fill: "#FFFFFF", stroke: "#94A3B8", text: "#475569" },
    { lv: 1, label: "1 听懂", fill: "#FFF1F2", stroke: "#E11D48", text: "#9F1239" },
    { lv: 2, label: "2 当日自推", fill: "#FFFBEB", stroke: "#D97706", text: "#92400E" },
    { lv: 3, label: "3 隔日复现", fill: "#EFF6FF", stroke: "#0D5EA6", text: "#1E40AF" },
    { lv: 4, label: "4 跨天迁移", fill: "#ECFDF5", stroke: "#059669", text: "#065F46" },
    { lv: 5, label: "5 融会贯通", fill: "#059669", stroke: "#047857", text: "#FFFFFF" }
  ];

  let masteryMap = {};
  try {
    const raw = localStorage.getItem(MASTERY_KEY);
    if (raw) masteryMap = JSON.parse(raw);
  } catch (_) {}

  fetch("/api/mastery/math-1981-exp").then(r => r.ok ? r.json() : null).then(d => {
    if (!d) return;
    for (const [k, v] of Object.entries(d)) masteryMap[k] = v.level;
    try { localStorage.setItem(MASTERY_KEY, JSON.stringify(masteryMap)); } catch (_) {}
    if (state.view === "ego") window.renderEgoGraph();
  }).catch(() => {});

  let egoHops = 2;
  let egoHeat = true;

  window.getKpMastery = (id) => Number(masteryMap[String(id)] || 0);
  window.setKpMastery = (id, lv) => {
    masteryMap[String(id)] = lv;
    try { localStorage.setItem(MASTERY_KEY, JSON.stringify(masteryMap)); } catch (_) {}
    fetch(`/api/mastery/math-1981-exp/${id}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ level: lv })
    }).catch(() => {});
    if (state.view === "ego") window.renderEgoGraph();
  };

  document.getElementById("viewEgoBtn")?.addEventListener("click", () => switchView("ego"));
  document.getElementById("egoHeatToggle")?.addEventListener("change", (e) => {
    egoHeat = e.target.checked;
    window.renderEgoGraph();
  });
  document.getElementById("egoHopToggle")?.addEventListener("click", (e) => {
    egoHops = egoHops === 2 ? 1 : 2;
    e.target.textContent = `显示深度：${egoHops} 跳`;
    window.renderEgoGraph();
  });

  window.renderEgoGraph = function renderEgoGraph() {
    const svg = document.getElementById("egoSvg");
    if (!svg) return;
    svg.innerHTML = "";
    const centerId = state.selectedId || 305;
    const cn = NODE_MAP.get(centerId);
    if (!cn) return;

    const up1 = [...new Set(cn.p || [])];
    const dn1 = [...new Set(cn.c || [])];
    const up2Set = new Set();
    const dn2Set = new Set();
    if (egoHops >= 2) {
      up1.forEach(pid => (NODE_MAP.get(pid)?.p || []).forEach(gp => { if (gp !== centerId && !up1.includes(gp)) up2Set.add(gp); }));
      dn1.forEach(cid => (NODE_MAP.get(cid)?.c || []).forEach(gc => { if (gc !== centerId && !dn1.includes(gc)) dn2Set.add(gc); }));
    }
    const up2 = [...up2Set].slice(0, 10);
    const dn2 = [...dn2Set].slice(0, 10);

    document.getElementById("egoStatsPill").textContent =
      `中心 KP ${cn.id} · 上游 ${up1.length}(+2跳 ${up2.length}) · 下游 ${dn1.length}(+2跳 ${dn2.length})`;

    const rect = svg.getBoundingClientRect();
    const W = Math.max(960, rect.width || 1060);
    const H = Math.max(580, rect.height || 660);
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);

    const cols = egoHops === 2
      ? [
          { title: "2 跳前置公理", ids: up2, x: W * 0.11, role: "up" },
          { title: "1 跳直接依据（为什么）", ids: up1, x: W * 0.30, role: "up" },
          { title: "当前锚定节点", ids: [centerId], x: W * 0.50, role: "center" },
          { title: "1 跳直接推论（引出什么）", ids: dn1, x: W * 0.70, role: "down" },
          { title: "2 跳衍生命题", ids: dn2, x: W * 0.89, role: "down" }
        ]
      : [
          { title: "1 跳直接依据（为什么）", ids: up1, x: W * 0.22, role: "up" },
          { title: "当前锚定节点", ids: [centerId], x: W * 0.50, role: "center" },
          { title: "1 跳直接推论（引出什么）", ids: dn1, x: W * 0.78, role: "down" }
        ];

    const pos = new Map();
    const gBg = svgElCreate("g");
    const gEdges = svgElCreate("g");
    const gNodes = svgElCreate("g");
    svg.appendChild(gBg); svg.appendChild(gEdges); svg.appendChild(gNodes);

    cols.forEach(col => {
      const hdr = svgElCreate("text", { x: col.x, y: 28, "text-anchor": "middle", fill: "#64748B", "font-size": 11, "font-weight": 700 });
      hdr.textContent = col.title;
      gBg.appendChild(hdr);
      const count = col.ids.length;
      const topPad = 64, botPad = 64;
      const usableH = H - topPad - botPad;
      col.ids.forEach((id, idx) => {
        const y = count === 1 ? H / 2 : topPad + (usableH * idx) / Math.max(1, count - 1);
        pos.set(id, { x: col.x, y, role: col.role });
      });
    });

    const tip = document.getElementById("egoTooltip");
    function drawEdge(u, v, color, width) {
      const p1 = pos.get(u), p2 = pos.get(v);
      if (!p1 || !p2) return;
      const midX = (p1.x + p2.x) / 2;
      const d = `M ${p1.x} ${p1.y} C ${midX} ${p1.y}, ${midX} ${p2.y}, ${p2.x} ${p2.y}`;
      const path = svgElCreate("path", { d, fill: "none", stroke: color, "stroke-width": width, opacity: 0.78 });
      path.style.cursor = "pointer";
      path.addEventListener("mousemove", ev => {
        const fn = NODE_MAP.get(u), tn = NODE_MAP.get(v);
        tip.innerHTML = `<div class="font-bold text-sky-300 mb-1">#${u} → #${v}</div><div class="text-slate-200 mb-1">${fn?.t} → ${tn?.t}</div><div class="text-amber-200 border-t border-slate-700 pt-1">${getWhy(u, v)}</div>`;
        tip.classList.remove("hidden");
        tip.style.left = Math.min(window.innerWidth - 310, ev.clientX + 12) + "px";
        tip.style.top = Math.min(window.innerHeight - 120, ev.clientY + 12) + "px";
      });
      path.addEventListener("mouseleave", () => tip.classList.add("hidden"));
      gEdges.appendChild(path);
    }

    up1.forEach(pid => drawEdge(pid, centerId, "#0D5EA6", 2.4));
    dn1.forEach(cid => drawEdge(centerId, cid, "#059669", 2.4));
    if (egoHops >= 2) {
      up1.forEach(pid => (NODE_MAP.get(pid)?.p || []).forEach(gp => { if (pos.has(gp)) drawEdge(gp, pid, "#93C5FD", 1.4); }));
      dn1.forEach(cid => (NODE_MAP.get(cid)?.c || []).forEach(gc => { if (pos.has(gc)) drawEdge(cid, gc, "#6EE7B7", 1.4); }));
    }

    for (const [id, p] of pos.entries()) {
      const n = NODE_MAP.get(id);
      const isCenter = id === centerId;
      const nw = isCenter ? 196 : 152;
      const nh = isCenter ? 64 : 44;
      const lv = window.getKpMastery(id);
      const ms = MASTERY_STYLE[lv] || MASTERY_STYLE[0];
      const fill = egoHeat ? ms.fill : (isCenter ? "#FFFBEB" : "#FFFFFF");
      const stroke = isCenter ? "#F59E0B" : (egoHeat ? ms.stroke : (p.role === "up" ? "#0D5EA6" : "#059669"));
      const textCol = egoHeat && lv === 5 ? "#FFFFFF" : "#0F172A";

      const g = svgElCreate("g", { transform: `translate(${p.x}, ${p.y})`, class: "cursor-pointer" });
      const box = svgElCreate("rect", {
        x: -nw / 2, y: -nh / 2, width: nw, height: nh, rx: isCenter ? 12 : 8,
        fill, stroke, "stroke-width": isCenter ? 3.2 : 1.8
      });
      const b1 = svgElCreate("text", { x: -nw / 2 + 10, y: isCenter ? -10 : -6, fill: egoHeat && lv === 5 ? "#D1FAE5" : stroke, "font-size": 9.5, "font-weight": 700 });
      b1.textContent = `KP ${n.id} · ${n.vn} · L${lv}/5`;
      const t1 = svgElCreate("text", { x: -nw / 2 + 10, y: isCenter ? 10 : 11, fill: textCol, "font-size": isCenter ? 11.5 : 10, "font-weight": 700 });
      t1.textContent = n.t.length > (isCenter ? 14 : 11) ? n.t.slice(0, isCenter ? 14 : 11) + "…" : n.t;
      g.appendChild(box); g.appendChild(b1); g.appendChild(t1);
      if (isCenter) {
        const sub = svgElCreate("text", { x: -nw / 2 + 10, y: 24, fill: egoHeat && lv === 5 ? "#ECFDF5" : "#64748B", "font-size": 9 });
        sub.textContent = "点周边节点聚焦 · 右侧可打分 0–5 掌握度";
        g.appendChild(sub);
      }
      g.addEventListener("click", () => {
        state.selectedId = id;
        if (!state.trail.includes(id)) state.trail.push(id);
        updateVisuals();
      });
      gNodes.appendChild(g);
    }
  };

  const origRender = window.renderInspector || renderInspector;
  if (typeof origRender === "function") {
    window.renderInspector = function wrappedRenderInspector() {
      origRender();
      if (!state.selectedId) return;
      const body = document.getElementById("inspectorBody");
      const btnRow = body?.querySelector("#focusNodeBtn")?.parentElement;
      if (!btnRow || body.querySelector("#masteryBarWrap")) return;
      const curLv = window.getKpMastery(state.selectedId);
      const wrap = document.createElement("div");
      wrap.id = "masteryBarWrap";
      wrap.className = "mt-2 p-2 rounded-md bg-slate-50 border border-slate-200";
      wrap.innerHTML = `
        <div class="flex items-center justify-between text-[10.5px] text-slate-600 mb-1">
          <span class="font-semibold">掌握度账本（当日上限 2/5）</span>
          <span class="font-bold text-emerald-700">${MASTERY_STYLE[curLv].label}</span>
        </div>
        <div class="grid grid-cols-6 gap-1">
          ${MASTERY_STYLE.map(m => `<button data-set-mastery="${m.lv}" class="py-0.5 rounded text-[10px] font-bold border transition ${curLv === m.lv ? 'bg-emerald-600 text-white border-emerald-700' : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-100'}">${m.lv}</button>`).join("")}
        </div>`;
      btnRow.insertAdjacentElement("afterend", wrap);
      wrap.querySelectorAll("[data-set-mastery]").forEach(b => {
        b.addEventListener("click", () => {
          window.setKpMastery(state.selectedId, Number(b.getAttribute("data-set-mastery")));
          wrappedRenderInspector();
        });
      });
    };
  }
})();

// ============================================================================
// k-system M5: Livebook Interactive Overlay Lab (FTC Live Demo + Page Binding)
// ============================================================================
(function initLivebookLab() {
  const LB_KEY = "ksystem_livebook_binds_v1";
  let lbStore = {};
  try { const raw = localStorage.getItem(LB_KEY); if (raw) lbStore = JSON.parse(raw); } catch (_) {}

  function f(t) { return 0.15 * t * t + 0.5; }
  function F(x) { return 0.05 * x * x * x + 0.5 * x; } // exact antiderivative verified symbolically

  function renderLbDemo() {
    const svg = document.getElementById("lbDemoSvg");
    if (!svg) return;
    const x = Number(document.getElementById("lbXSlider").value);
    const dx = Number(document.getElementById("lbDxSlider").value);
    document.getElementById("lbXVal").textContent = x.toFixed(2);
    document.getElementById("lbDxVal").textContent = dx.toFixed(2);

    const mapX = t => 36 + (t / 4.2) * 365;
    const mapY = y => 182 - (y / 3.4) * 155;

    // Area path 0 -> x
    let areaD = `M ${mapX(0)} ${mapY(0)} `;
    for (let t = 0; t <= x + 0.001; t += 0.08) {
      const ct = Math.min(t, x);
      areaD += `L ${mapX(ct).toFixed(1)} ${mapY(f(ct)).toFixed(1)} `;
    }
    areaD += `L ${mapX(x).toFixed(1)} ${mapY(0)} Z`;

    // Strip path x -> x+dx
    const x2 = Math.min(4.1, x + dx);
    let stripD = `M ${mapX(x).toFixed(1)} ${mapY(0)} L ${mapX(x).toFixed(1)} ${mapY(f(x)).toFixed(1)} L ${mapX(x2).toFixed(1)} ${mapY(f(x2)).toFixed(1)} L ${mapX(x2).toFixed(1)} ${mapY(0)} Z`;

    // Curve path 0 -> 4.1
    let curveD = "";
    for (let t = 0; t <= 4.11; t += 0.1) {
      curveD += (t === 0 ? "M " : "L ") + `${mapX(t).toFixed(1)} ${mapY(f(t)).toFixed(1)} `;
    }

    svg.innerHTML = `
      <line x1="36" y1="182" x2="405" y2="182" stroke="#64748B" stroke-width="1.4" />
      <line x1="36" y1="182" x2="36" y2="16" stroke="#64748B" stroke-width="1.4" />
      <path d="${areaD}" fill="#BFDBFE" opacity="0.72" />
      <path d="${stripD}" fill="#F59E0B" opacity="0.68" stroke="#D97706" stroke-width="1.2" />
      <path d="${curveD}" fill="none" stroke="#0D5EA6" stroke-width="2.4" />
      <circle cx="${mapX(x).toFixed(1)}" cy="${mapY(f(x)).toFixed(1)}" r="4.5" fill="#D97706" stroke="#FFFFFF" stroke-width="1.5" />
      <text x="${mapX(x).toFixed(1)}" y="198" text-anchor="middle" fill="#0F172A" font-size="10" font-weight="700">x=${x.toFixed(2)}</text>
      <text x="44" y="28" fill="#0D5EA6" font-size="10" font-weight="700">y = f(t)</text>
      <text x="${((mapX(0)+mapX(x))/2).toFixed(1)}" y="162" text-anchor="middle" fill="#1E3A8A" font-size="10.5" font-weight="700">F(x) = ${F(x).toFixed(3)}</text>
    `;

    const dF = F(x2) - F(x);
    const ratio = dF / Math.max(0.001, x2 - x);
    const fx = f(x);
    document.getElementById("lbTelemetry").innerHTML = `
      <div class="p-1.5 rounded bg-sky-50 border border-sky-200"><div class="text-slate-500">精确面积 F(x)</div><div class="font-bold text-[#0D5EA6]">${F(x).toFixed(3)}</div></div>
      <div class="p-1.5 rounded bg-amber-50 border border-amber-200"><div class="text-slate-500">差商 ΔF / Δx</div><div class="font-bold text-amber-800">${ratio.toFixed(4)}</div></div>
      <div class="p-1.5 rounded bg-emerald-50 border border-emerald-200"><div class="text-slate-500">边界高度 f(x)</div><div class="font-bold text-emerald-700">${fx.toFixed(4)}</div></div>
    `;
  }

  function refreshLbList(kpId) {
    const items = lbStore[String(kpId)] || [];
    const el = document.getElementById("lbLinkedList");
    if (!items.length) {
      el.innerHTML = '<div class="text-slate-400">暂无自定义绑定（上方可实时体验示例活页）。</div>';
      return;
    }
    el.innerHTML = items.map(it => `<div class="px-2 py-1 rounded bg-amber-50 border border-amber-200">p.${it.page_num} · <b>${it.lesson_slug}</b></div>`).join("");
  }

  document.getElementById("openLivebookBtn")?.addEventListener("click", () => {
    if (window.ACTIVE_SUBJECT_LIVEBOOK) {
      window.open(window.ACTIVE_SUBJECT_LIVEBOOK, "_blank", "noopener");
      return;
    }
    const kpId = state.selectedId || 305;
    document.getElementById("lbKpBadge").textContent = `KP ${kpId}`;
    document.getElementById("lbBindMsg").classList.add("hidden");
    renderLbDemo();
    refreshLbList(kpId);
    document.getElementById("livebookModal").classList.remove("hidden");
  });

  document.getElementById("closeLivebookModalBtn")?.addEventListener("click", () => {
    document.getElementById("livebookModal").classList.add("hidden");
  });
  document.getElementById("lbXSlider")?.addEventListener("input", renderLbDemo);
  document.getElementById("lbDxSlider")?.addEventListener("input", renderLbDemo);

  document.getElementById("saveLbBindBtn")?.addEventListener("click", async () => {
    const kpId = state.selectedId || 305;
    const pageNum = Number(document.getElementById("lbPageInput").value) || 1;
    const slug = document.getElementById("lbSlugInput").value.trim() || `kp${kpId}-lab`;
    if (!lbStore[String(kpId)]) lbStore[String(kpId)] = [];
    lbStore[String(kpId)].push({ page_num: pageNum, lesson_slug: slug });
    try { localStorage.setItem(LB_KEY, JSON.stringify(lbStore)); } catch (_) {}
    refreshLbList(kpId);
    const msg = document.getElementById("lbBindMsg");
    msg.textContent = `✓ 已将 p.${pageNum} (${slug}) 绑定至 KP ${kpId}（本地已保存）。`;
    try {
      const r = await fetch(`/api/livebook/math-1981-exp/${kpId}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ page_num: pageNum, lesson_slug: slug })
      });
      if (r.ok) msg.textContent = `✓ 已同步写入本地浏览器与 Docker 数据库！`;
    } catch (_) {}
    msg.classList.remove("hidden");
  });
})();
