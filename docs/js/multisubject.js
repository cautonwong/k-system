(function initKSystemMultiSubjectAndManim() {
  const GH_REPO = "cautonwong/k-system";
  const GH_WORKFLOW = "manim-render.yml";
  const GH_PAT_KEY = "ksystem_gh_pat_v1";

  // --- 1. Multi-Subject Switcher ---
  const subjSelect = document.getElementById("subjectSelect");
  const subOverlay = document.getElementById("subjectExplorerOverlay");
  const subTitle = document.getElementById("subExpTitle");
  const subStats = document.getElementById("subExpStats");
  const subSvg = document.getElementById("subExpSvg");
  const subDetail = document.getElementById("subExpDetail");

  async function loadSubjectsList() {
    if (!subjSelect) return;
    let list = null;
    try {
      const res = await fetch("/api/subjects");
      if (res.ok) list = await res.json();
    } catch (_) {}
    if (!Array.isArray(list) || !list.length) {
      try {
        const res2 = await fetch("./subjects/index.json");
        if (res2.ok) list = await res2.json();
      } catch (_) {}
    }
    if (!Array.isArray(list) || !list.length) return;
    subjSelect.innerHTML = list.map(s => {
      const label = s.slug === "math-1981-exp"
        ? `学科: 数学·实验教材 (${s.node_count})`
        : `学科: ${s.name} (${s.node_count})`;
      return `<option value="${s.slug}">${label}</option>`;
    }).join("");
  }

  function renderImportedSubjectGraph(data) {
    const nodes = data.nodes || [];
    const edges = data.edges || [];
    subTitle.textContent = data.subject?.name || "学科图谱";
    subStats.textContent = `${nodes.length} 知识点 · ${edges.length} 条演绎边`;
    subDetail.innerHTML = "点击左侧任意知识点节点查看上下游演绎关系。";

    const cols = Math.max(2, Math.ceil(Math.sqrt(nodes.length || 1)));
    const w = Math.max(680, cols * 220 + 80);
    const rows = Math.ceil((nodes.length || 1) / cols);
    const h = Math.max(400, rows * 110 + 80);
    subSvg.setAttribute("viewBox", `0 0 ${w} ${h}`);

    const pos = {};
    nodes.forEach((n, i) => {
      const c = i % cols;
      const r = Math.floor(i / cols);
      pos[n.id] = { x: 110 + c * 220, y: 65 + r * 110 };
    });

    const edgeLines = edges.map(e => {
      const a = pos[e.source], b = pos[e.target];
      if (!a || !b) return "";
      return `<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="#94A3B8" stroke-width="1.6" stroke-dasharray="4 2" />`;
    }).join("");

    const nodeBoxes = nodes.map(n => {
      const p = pos[n.id];
      const shortTitle = (n.title || `KP ${n.id}`).slice(0, 14);
      return `<g class="cursor-pointer sub-node-g" data-id="${n.id}">
        <rect x="${p.x - 86}" y="${p.y - 24}" width="172" height="48" rx="8" fill="#FFFFFF" stroke="#4F46E5" stroke-width="1.6" />
        <text x="${p.x}" y="${p.y - 4}" text-anchor="middle" font-size="11" font-weight="700" fill="#4338CA">KP ${n.id}</text>
        <text x="${p.x}" y="${p.y + 14}" text-anchor="middle" font-size="11" fill="#1E293B">${shortTitle}</text>
      </g>`;
    }).join("");

    subSvg.innerHTML = edgeLines + nodeBoxes;
    subSvg.querySelectorAll(".sub-node-g").forEach(g => {
      g.addEventListener("click", () => {
        const nid = Number(g.getAttribute("data-id"));
        const node = nodes.find(x => x.id === nid);
        if (!node) return;
        const ups = edges.filter(e => e.target === nid).map(e => `KP ${e.source}`);
        const dns = edges.filter(e => e.source === nid).map(e => `KP ${e.target}`);
        subDetail.innerHTML = `
          <div class="font-bold text-sm text-indigo-800">KP ${node.id} · ${node.title}</div>
          <div class="text-slate-500">${node.vol_label || ""} ${node.chapter || ""}</div>
          <div class="pt-2"><b>上游依赖：</b>${ups.length ? ups.join(", ") : "无（根节点）"}</div>
          <div><b>下游推论：</b>${dns.length ? dns.join(", ") : "无"}</div>
        `;
      });
    });
  }

  subjSelect?.addEventListener("change", async () => {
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
  });

  document.getElementById("closeSubExpBtn")?.addEventListener("click", () => {
    subOverlay?.classList.add("hidden");
    if (subjSelect) subjSelect.value = "math-1981-exp";
  });

  loadSubjectsList();

  // --- 2. Manim Cloud & Local Render Modal ---
  const manimModal = document.getElementById("manimModal");
  const sceneSelect = document.getElementById("manimSceneSelect");
  const scenePathInput = document.getElementById("manimScenePath");
  const sceneClassInput = document.getElementById("manimSceneClass");
  const qualitySelect = document.getElementById("manimQualitySelect");
  const patInput = document.getElementById("manimGhPat");
  const publishCb = document.getElementById("manimPublishRelease");
  const statusBox = document.getElementById("manimStatusBox");

  function setManimStatus(htmlMsg, tone) {
    if (!statusBox) return;
    statusBox.className = "p-2.5 rounded-lg border text-xs leading-relaxed " + (
      tone === "ok"
        ? "bg-emerald-50 border-emerald-200 text-emerald-900"
        : tone === "err"
          ? "bg-rose-50 border-rose-200 text-rose-900"
          : "bg-sky-50 border-sky-200 text-sky-900"
    );
    statusBox.innerHTML = htmlMsg;
    statusBox.classList.remove("hidden");
  }

  async function refreshManimScenes() {
    try {
      const res = await fetch("/api/manim/scenes");
      if (!res.ok) return;
      const data = await res.json();
      if (Array.isArray(data.scenes) && data.scenes.length && sceneSelect) {
        sceneSelect.innerHTML = data.scenes.map(s =>
          `<option value="${s.path}">${s.subject_slug} / ${s.filename}</option>`
        ).join("");
        scenePathInput.value = data.scenes[0].path;
      }
    } catch (_) {
      // Static GitHub Pages mode: keep default demo scene
    }
  }

  document.getElementById("openManimBtn")?.addEventListener("click", () => {
    try {
      const savedPat = localStorage.getItem(GH_PAT_KEY);
      if (savedPat && patInput) patInput.value = savedPat;
    } catch (_) {}
    statusBox?.classList.add("hidden");
    refreshManimScenes();
    manimModal?.classList.remove("hidden");
  });

  document.getElementById("closeManimModalBtn")?.addEventListener("click", () => {
    manimModal?.classList.add("hidden");
  });

  sceneSelect?.addEventListener("change", () => {
    if (scenePathInput) scenePathInput.value = sceneSelect.value;
  });

  document.getElementById("triggerGhManimBtn")?.addEventListener("click", async () => {
    const scenePath = (scenePathInput?.value || "").trim() || "data/manim_scenes/demo_ftc_k_system.py";
    const sceneClass = (sceneClassInput?.value || "").trim();
    const quality = qualitySelect?.value || "h";
    const publishRelease = !!publishCb?.checked;
    const pat = (patInput?.value || "").trim();
    const actionsUrl = `https://github.com/${GH_REPO}/actions/workflows/${GH_WORKFLOW}`;

    if (pat) {
      try { localStorage.setItem(GH_PAT_KEY, pat); } catch (_) {}
      setManimStatus("正在向 GitHub Actions 发送云端渲染请求…", "info");
      try {
        const res = await fetch(`https://api.github.com/repos/${GH_REPO}/actions/workflows/${GH_WORKFLOW}/dispatches`, {
          method: "POST",
          headers: {
            "Accept": "application/vnd.github+json",
            "Authorization": `Bearer ${pat}`,
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            ref: "main",
            inputs: {
              scene_path: scenePath,
              scene_class: sceneClass,
              quality: quality,
              enable_tts: String(!!document.getElementById("manimEnableTts")?.checked),
              tts_voice: document.getElementById("manimTtsVoice")?.value || "zh-CN-YunxiNeural",
              narration_text: (document.getElementById("manimNarrationText")?.value || "").trim(),
              publish_release: String(publishRelease)
            }
          })
        });
        if (res.status === 204 || res.ok) {
          setManimStatus(
            `✓ 已成功触发 GitHub Actions 云端渲染！<br>脚本：<code>${scenePath}</code>（-q${quality}）<br>` +
            `<a href="${actionsUrl}" target="_blank" rel="noopener noreferrer" class="underline font-bold">点击查看实时渲染进度并下载 MP4 ↗</a>`,
            "ok"
          );
          return;
        }
        const errTxt = await res.text();
        setManimStatus(`GitHub API 返回 ${res.status}：${errTxt.slice(0, 220)}`, "err");
        return;
      } catch (err) {
        setManimStatus(`直连 GitHub API 失败：${err.message}`, "err");
        return;
      }
    }

    // Try Docker backend GITHUB_TOKEN if available, else open Actions page directly
    try {
      const r = await fetch("/api/manim/trigger-github", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scene_path: scenePath, scene_class: sceneClass, quality, enable_tts: !!document.getElementById("manimEnableTts")?.checked, tts_voice: document.getElementById("manimTtsVoice")?.value || "zh-CN-YunxiNeural", narration_text: (document.getElementById("manimNarrationText")?.value || "").trim(), publish_release: publishRelease })
      });
      if (r.ok) {
        setManimStatus(
          `✓ 已通过后端触发 GitHub Actions 云端渲染！<br>` +
          `<a href="${actionsUrl}" target="_blank" rel="noopener noreferrer" class="underline font-bold">查看进度与下载 MP4 ↗</a>`,
          "ok"
        );
        return;
      }
    } catch (_) {}

    window.open(actionsUrl, "_blank", "noopener,noreferrer");
    setManimStatus(
      `已为你打开 GitHub Actions 页面：点击右上角 <b>Run workflow</b> 即可免 Token 云端渲染 <code>${scenePath}</code>（-q${quality}）。` +
      ` 若想在页面内一键触发，可填入带 <code>actions:write</code> 权限的 PAT。`,
      "info"
    );
  });

  document.getElementById("triggerLocalManimBtn")?.addEventListener("click", async () => {
    const scenePath = (scenePathInput?.value || "").trim() || "data/manim_scenes/demo_ftc_k_system.py";
    const sceneClass = (sceneClassInput?.value || "").trim();
    const quality = qualitySelect?.value || "m";
    setManimStatus("正在请求 Docker 本地 Manim 渲染…", "info");
    try {
      const res = await fetch("/api/manim/render-local", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scene_path: scenePath, scene_class: sceneClass, quality })
      });
      const data = await res.json();
      if (!res.ok) {
        setManimStatus(`提示：${data.detail || "本地渲染不可用"}`, "err");
        return;
      }
      setManimStatus(`✓ 本地渲染任务已启动 (Job <code>${data.job_id}</code>)，完成后将保存在 <code>data/rendered/${data.job_id}/</code>。`, "ok");
    } catch (_) {
      setManimStatus("当前为 GitHub Pages 静态模式，无本地后端。请点击「🚀 触发 GitHub Actions 云端渲染」。", "info");
    }
  });

  // --- 3. Load GitHub Releases (manim-renders) MP4 library ---
  const relListEl = document.getElementById("manimReleaseList");
  const playerWrap = document.getElementById("manimPlayerWrap");
  const playerTitle = document.getElementById("manimPlayerTitle");
  const playerEl = document.getElementById("manimReleasePlayer");

  function renderReleaseVideos(videos) {
    if (!relListEl) return;
    if (!videos || !videos.length) {
      relListEl.innerHTML = `<div class="p-2 rounded bg-slate-50 border border-dashed border-slate-300 text-slate-500">
        暂无已发布的云端 MP4。勾选上方「同步发布到 GitHub Release」并触发一次渲染后，视频会自动出现在这里供直接播放。
      </div>`;
      return;
    }
    relListEl.innerHTML = videos.map((v, i) => {
      const mb = ((v.size_bytes || 0) / (1024 * 1024)).toFixed(2);
      return `<div class="flex items-center justify-between gap-2 p-2 rounded border border-slate-200 bg-slate-50/70">
        <div class="truncate font-mono text-slate-800" title="${v.name}">🎞️ ${v.name} <span class="text-slate-400">(${mb} MB)</span></div>
        <div class="flex items-center gap-1.5 shrink-0">
          <button class="manim-play-btn px-2 py-0.5 rounded bg-sky-600 hover:bg-sky-700 text-white text-[11px] font-medium" data-idx="${i}">▶ 播放</button>
          <a href="${v.download_url}" target="_blank" rel="noopener noreferrer" class="px-2 py-0.5 rounded border border-slate-300 bg-white hover:bg-slate-100 text-slate-700 text-[11px]">下载</a>
        </div>
      </div>`;
    }).join("");
    relListEl.querySelectorAll(".manim-play-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const v = videos[Number(btn.getAttribute("data-idx"))];
        if (!v || !playerEl) return;
        playerTitle.textContent = v.name;
        playerEl.src = v.download_url;
        playerWrap?.classList.remove("hidden");
        playerEl.play().catch(() => {});
      });
    });
  }

  async function refreshManimReleases() {
    if (!relListEl) return;
    relListEl.textContent = "正在读取 GitHub Releases (manim-renders)…";
    try {
      const r = await fetch("/api/manim/releases");
      if (r.ok) {
        const d = await r.json();
        renderReleaseVideos(d.videos || []);
        return;
      }
    } catch (_) {}
    try {
      const r = await fetch(`https://api.github.com/repos/${GH_REPO}/releases/tags/manim-renders`, {
        headers: { "Accept": "application/vnd.github+json" }
      });
      if (r.status === 404) {
        renderReleaseVideos([]);
        return;
      }
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const d = await r.json();
      const videos = (d.assets || [])
        .filter(a => String(a.name || "").toLowerCase().endsWith(".mp4"))
        .map(a => ({ name: a.name, download_url: a.browser_download_url, size_bytes: a.size || 0 }));
      renderReleaseVideos(videos);
    } catch (err) {
      relListEl.textContent = `暂无法读取云端视频列表（${err.message}）。`;
    }
  }

  document.getElementById("refreshManimRelBtn")?.addEventListener("click", refreshManimReleases);
  document.getElementById("openManimBtn")?.addEventListener("click", refreshManimReleases);

  document.getElementById("cloudIngestBtn")?.addEventListener("click", async () => {
    const bookUrl = (document.getElementById("cloudBookUrlInput")?.value || "").trim();
    const slug = (document.getElementById("cloudSubSlugInput")?.value || "").trim() || "custom-book";
    const name = (document.getElementById("cloudSubNameInput")?.value || "").trim() || slug;
    const st = document.getElementById("cloudIngestStatus");
    const wfUrl = `https://github.com/${GH_REPO}/actions/workflows/ingest-book.yml`;
    const pat = (localStorage.getItem(GH_PAT_KEY) || "").trim();

    if (!bookUrl) {
      if (st) {
        st.className = "p-2 rounded-md border text-[11px] bg-rose-50 border-rose-200 text-rose-800";
        st.textContent = "请先填入 PDF / EPUB 的下载链接（支持 Google Drive 分享链接）。";
        st.classList.remove("hidden");
      }
      return;
    }

    if (pat) {
      if (st) {
        st.className = "p-2 rounded-md border text-[11px] bg-sky-50 border-sky-200 text-sky-900";
        st.textContent = "正在触发 GitHub Actions 云端 6 阶段流水线…";
        st.classList.remove("hidden");
      }
      try {
        const res = await fetch(`https://api.github.com/repos/${GH_REPO}/actions/workflows/ingest-book.yml/dispatches`, {
          method: "POST",
          headers: {
            "Accept": "application/vnd.github+json",
            "Authorization": `Bearer ${pat}`,
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json"
          },
          body: JSON.stringify({
            ref: "main",
            inputs: { book_url: bookUrl, subject_slug: slug, subject_name: name, commit_to_pages: "true" }
          })
        });
        if (res.status === 204 || res.ok) {
          st.className = "p-2 rounded-md border text-[11px] bg-emerald-50 border-emerald-200 text-emerald-900";
          st.innerHTML = `✓ 已成功触发云端 6 阶段流水线！<a href="${wfUrl}" target="_blank" rel="noopener noreferrer" class="underline font-bold ml-1">查看实时进度 ↗</a>（完成后约 1 分钟刷新页面即可在顶部下拉框切换新学科）。`;
          return;
        }
        const err = await res.text();
        st.className = "p-2 rounded-md border text-[11px] bg-rose-50 border-rose-200 text-rose-900";
        st.textContent = `触发失败 (${res.status})：${err.slice(0, 180)}`;
        return;
      } catch (err) {
        st.className = "p-2 rounded-md border text-[11px] bg-rose-50 border-rose-200 text-rose-900";
        st.textContent = `请求失败：${err.message}`;
        return;
      }
    }

    window.open(wfUrl, "_blank", "noopener,noreferrer");
    if (st) {
      st.className = "p-2 rounded-md border text-[11px] bg-sky-50 border-sky-200 text-sky-900";
      st.innerHTML = `已打开 GitHub Actions 流水线页面，点击 <b>Run workflow</b> 粘贴链接即可免 Token 运行；若在「🎬 Manim」弹窗中填过带 <code>actions:write</code> 的 PAT，此处可直接一键触发。`;
      st.classList.remove("hidden");
    }
  });

})();

(function initKSystemFsrs() {
  const FSRS_KEY = "ksystem_fsrs_v1";
  const MASTERY_KEY = "ksystem_mastery_v1";
  const RATING_TO_MASTERY = { 1: 1, 2: 2, 3: 4, 4: 5 };

  const modal = document.getElementById("fsrsModal");
  const volFilter = document.getElementById("fsrsVolFilter");
  const statsBadge = document.getElementById("fsrsStatsBadge");
  const kpIdEl = document.getElementById("fsrsKpId");
  const kpMetaEl = document.getElementById("fsrsKpMeta");
  const cardStateEl = document.getElementById("fsrsCardState");
  const kpTitleEl = document.getElementById("fsrsKpTitle");
  const kpPrereqsEl = document.getElementById("fsrsKpPrereqs");
  const revealWrap = document.getElementById("fsrsRevealWrap");
  const backBox = document.getElementById("fsrsBackBox");
  const contentBody = document.getElementById("fsrsContentBody");

  let store = {};
  try { store = JSON.parse(localStorage.getItem(FSRS_KEY) || "{}"); } catch (_) { store = {}; }
  let currentKp = null;

  function saveStore() {
    try { localStorage.setItem(FSRS_KEY, JSON.stringify(store)); } catch (_) {}
  }

  function scheduleFsrs(card, rating) {
    const s0 = card?.s ?? 0.5;
    const d0 = card?.d ?? 5.0;
    const reps0 = card?.reps ?? 0;
    const lapses0 = card?.lapses ?? 0;
    if (reps0 === 0) {
      const initS = { 1: 0.25, 2: 0.8, 3: 2.4, 4: 5.5 }[rating];
      const initD = { 1: 7.2, 2: 6.1, 3: 5.0, 4: 3.6 }[rating];
      return { s: initS, d: initD, reps: 1, lapses: rating === 1 ? 1 : 0, ivl: initS };
    }
    const d = Math.min(10, Math.max(1, d0 + { 1: 0.9, 2: 0.35, 3: -0.15, 4: -0.55 }[rating]));
    if (rating === 1) {
      const s = Math.max(0.25, s0 * 0.35);
      return { s, d, reps: reps0 + 1, lapses: lapses0 + 1, ivl: s };
    }
    const factor = { 2: 1.2, 3: 2.15, 4: 3.1 }[rating] * (1.25 - (d - 1) * 0.04);
    const s = Math.min(365, Math.max(0.5, s0 * Math.max(1.1, factor)));
    return { s, d, reps: reps0 + 1, lapses: lapses0, ivl: s };
  }

  function fmtIvl(days) {
    if (days < 1) return `${Math.max(1, Math.round(days * 24))}h`;
    return `${days.toFixed(days < 10 ? 1 : 0)}d`;
  }

  function pickNextCard() {
    if (typeof NODES === "undefined" || !Array.isArray(NODES)) return null;
    const vol = Number(volFilter?.value || 0);
    const now = Date.now();
    const pool = vol ? NODES.filter(n => n.v === vol) : NODES;
    const dueReviewed = [];
    const unseen = [];
    for (const n of pool) {
      const rec = store[String(n.id)];
      if (!rec) unseen.push(n);
      else if ((rec.dueAt || 0) <= now) dueReviewed.push({ n, dueAt: rec.dueAt || 0 });
    }
    dueReviewed.sort((a, b) => a.dueAt - b.dueAt);
    const reviewedCount = pool.length - unseen.length;
    if (statsBadge) {
      statsBadge.textContent = `到期 ${dueReviewed.length} · 未学 ${unseen.length} · 已复习 ${reviewedCount}/${pool.length}`;
    }
    if (dueReviewed.length) return dueReviewed[0].n;
    if (unseen.length) return unseen[0];
    // All caught up: show the earliest upcoming card
    return pool.slice().sort((a, b) => (store[String(a.id)]?.dueAt || 0) - (store[String(b.id)]?.dueAt || 0))[0] || null;
  }

  function renderCard() {
    currentKp = pickNextCard();
    if (!currentKp) return;
    const rec = store[String(currentKp.id)];
    kpIdEl.textContent = `KP ${currentKp.id}`;
    kpMetaEl.textContent = `${currentKp.vn || ""} · ${currentKp.ch || ""}`;
    cardStateEl.textContent = rec
      ? `复习 ${rec.reps} 次 · 稳定度 ${rec.s.toFixed(1)}d · 难度 ${rec.d.toFixed(1)}`
      : "新卡片";
    kpTitleEl.textContent = currentKp.t || "";

    const prereqNames = (currentKp.p || []).slice(0, 6).map(pid => {
      const pn = NODES.find(x => x.id === pid);
      return pn ? `KP ${pid} ${pn.t}` : `KP ${pid}`;
    });
    kpPrereqsEl.innerHTML = prereqNames.length
      ? `<b>前置依赖：</b>${prereqNames.join(" → ")}`
      : `<b>前置依赖：</b>起点公理 / 基础定义`;

    const rawContent = (typeof KP_BODIES !== "undefined" && KP_BODIES[String(currentKp.id)]) || "";
    contentBody.innerHTML = rawContent
      ? rawContent
      : `<div class="text-slate-500">该节点暂无额外精要正文，可结合上方标题与前置依赖自测，或点击下方「/阿基米德」展开深度对话。</div>`;

    [1, 2, 3, 4].forEach(r => {
      const next = scheduleFsrs(rec, r);
      const el = modal?.querySelector(`.fsrs-ivl-${r}`);
      if (el) el.textContent = fmtIvl(next.ivl);
    });

    revealWrap?.classList.remove("hidden");
    backBox?.classList.add("hidden");
  }

  function applyRating(rating) {
    if (!currentKp) return;
    const key = String(currentKp.id);
    const next = scheduleFsrs(store[key], rating);
    store[key] = {
      s: next.s,
      d: next.d,
      reps: next.reps,
      lapses: next.lapses,
      lastRating: rating,
      dueAt: Date.now() + next.ivl * 86400 * 1000
    };
    saveStore();

    // Sync mastery 0-5 into localStorage so Ego Graph heatmap updates immediately
    try {
      const mStore = JSON.parse(localStorage.getItem(MASTERY_KEY) || "{}");
      mStore[key] = RATING_TO_MASTERY[rating];
      localStorage.setItem(MASTERY_KEY, JSON.stringify(mStore));
    } catch (_) {}

    // Best-effort sync to Docker FastAPI backend
    fetch(`/api/fsrs/math-1981-exp/${currentKp.id}/review`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ rating })
    }).catch(() => {});

    renderCard();
  }

  document.getElementById("openFsrsBtn")?.addEventListener("click", () => {
    renderCard();
    modal?.classList.remove("hidden");
  });
  document.getElementById("closeFsrsModalBtn")?.addEventListener("click", () => {
    modal?.classList.add("hidden");
  });
  volFilter?.addEventListener("change", renderCard);

  document.getElementById("fsrsRevealBtn")?.addEventListener("click", () => {
    revealWrap?.classList.add("hidden");
    backBox?.classList.remove("hidden");
  });

  modal?.querySelectorAll(".fsrs-rate-btn").forEach(btn => {
    btn.addEventListener("click", () => applyRating(Number(btn.getAttribute("data-rating"))));
  });

  document.getElementById("fsrsJumpArchBtn")?.addEventListener("click", () => {
    if (!currentKp) return;
    modal?.classList.add("hidden");
    if (typeof selectNode === "function") selectNode(currentKp.id);
    document.getElementById("tabAiBtn")?.click();
  });
})();

(function initKSystemLivebookStudio() {
  const GEN_STORE_KEY = "ksystem_livebook_gen_v1";
  let genStore = {};
  try { genStore = JSON.parse(localStorage.getItem(GEN_STORE_KEY) || "{}"); } catch (_) { genStore = {}; }

  const panes = {
    ftc: document.getElementById("lbPaneFtc"),
    ellipse: document.getElementById("lbPaneEllipse"),
    vector: document.getElementById("lbPaneVector"),
    studio: document.getElementById("lbPaneStudio")
  };

  function switchLbTab(tabKey) {
    Object.entries(panes).forEach(([k, el]) => {
      if (el) el.classList.toggle("hidden", k !== tabKey);
    });
    document.querySelectorAll(".lb-tab-btn").forEach(btn => {
      const active = btn.getAttribute("data-lb-tab") === tabKey;
      btn.className = "lb-tab-btn px-2 py-1 rounded text-[11px] font-semibold transition " + (
        active
          ? (tabKey === "studio" ? "bg-indigo-600 text-white" : "bg-amber-600 text-white")
          : "text-slate-600 hover:text-slate-900"
      );
    });
    if (tabKey === "ellipse") renderEllipseLab();
    if (tabKey === "vector") renderVectorLab();
    if (tabKey === "studio") loadSavedStudioLab();
  }

  document.querySelectorAll(".lb-tab-btn").forEach(btn => {
    btn.addEventListener("click", () => switchLbTab(btn.getAttribute("data-lb-tab")));
  });

  // --- Lab 2: Ellipse Focus & Eccentricity ---
  function renderEllipseLab() {
    const svg = document.getElementById("lbEllipseSvg");
    if (!svg) return;
    let a = Number(document.getElementById("lbEllA")?.value || 140);
    let b = Number(document.getElementById("lbEllB")?.value || 82);
    if (b >= a) b = a - 6;
    const deg = Number(document.getElementById("lbEllT")?.value || 48);
    const rad = deg * Math.PI / 180;
    const cx = 210, cy = 105;
    const c = Math.sqrt(Math.max(0, a * a - b * b));
    const px = cx + a * Math.cos(rad);
    const py = cy - b * Math.sin(rad);
    const f1x = cx - c, f2x = cx + c;
    const d1 = Math.hypot(px - f1x, py - cy);
    const d2 = Math.hypot(px - f2x, py - cy);
    const e = c / a;

    document.getElementById("lbEllAVal").textContent = String(a);
    document.getElementById("lbEllBVal").textContent = String(b);
    document.getElementById("lbEllTVal").textContent = `${deg}°`;

    svg.innerHTML = `
      <line x1="20" y1="${cy}" x2="400" y2="${cy}" stroke="#CBD5E1" stroke-width="1" />
      <line x1="${cx}" y1="12" x2="${cx}" y2="198" stroke="#CBD5E1" stroke-width="1" />
      <ellipse cx="${cx}" cy="${cy}" rx="${a}" ry="${b}" fill="#EEF2FF" fill-opacity="0.45" stroke="#4F46E5" stroke-width="2.2" />
      <line x1="${f1x}" y1="${cy}" x2="${px}" y2="${py}" stroke="#D97706" stroke-width="2" />
      <line x1="${f2x}" y1="${cy}" x2="${px}" y2="${py}" stroke="#059669" stroke-width="2" />
      <circle cx="${f1x}" cy="${cy}" r="4.5" fill="#D97706" />
      <circle cx="${f2x}" cy="${cy}" r="4.5" fill="#059669" />
      <circle cx="${px}" cy="${py}" r="5.5" fill="#1E293B" />
      <text x="${f1x - 10}" y="${cy + 16}" font-size="11" fill="#B45309" font-weight="bold">F₁</text>
      <text x="${f2x - 4}" y="${cy + 16}" font-size="11" fill="#047857" font-weight="bold">F₂</text>
      <text x="${px + 8}" y="${py - 6}" font-size="11" fill="#0F172A" font-weight="bold">P</text>
    `;
    document.getElementById("lbEllipseTelemetry").innerHTML = `
      <div class="p-1.5 rounded bg-amber-50 border border-amber-200">|PF₁|+|PF₂|<br><b class="text-amber-900">${(d1 + d2).toFixed(1)} = 2a (${(2 * a).toFixed(1)})</b></div>
      <div class="p-1.5 rounded bg-indigo-50 border border-indigo-200">离心率 e = c/a<br><b class="text-indigo-900">${e.toFixed(3)}</b></div>
      <div class="p-1.5 rounded bg-emerald-50 border border-emerald-200">焦距 2c<br><b class="text-emerald-900">${(2 * c).toFixed(1)}</b></div>
    `;
  }
  ["lbEllA", "lbEllB", "lbEllT"].forEach(id => document.getElementById(id)?.addEventListener("input", renderEllipseLab));

  // --- Lab 3: Vector Dot Product & Projection ---
  function renderVectorLab() {
    const svg = document.getElementById("lbVectorSvg");
    if (!svg) return;
    const lenA = Number(document.getElementById("lbVecA")?.value || 4.0);
    const lenB = Number(document.getElementById("lbVecB")?.value || 3.2);
    const deg = Number(document.getElementById("lbVecT")?.value || 42);
    const rad = deg * Math.PI / 180;
    const ox = 150, oy = 155, scale = 42;
    const ax = ox + lenA * scale, ay = oy;
    const bx = ox + lenB * scale * Math.cos(rad), by = oy - lenB * scale * Math.sin(rad);
    const proj = lenB * Math.cos(rad);
    const px = ox + proj * scale;
    const dot = lenA * lenB * Math.cos(rad);

    document.getElementById("lbVecAVal").textContent = lenA.toFixed(1);
    document.getElementById("lbVecBVal").textContent = lenB.toFixed(1);
    document.getElementById("lbVecTVal").textContent = `${deg}°`;

    svg.innerHTML = `
      <line x1="20" y1="${oy}" x2="400" y2="${oy}" stroke="#CBD5E1" stroke-width="1" />
      <line x1="${ox}" y1="15" x2="${ox}" y2="195" stroke="#CBD5E1" stroke-width="1" />
      <line x1="${ox}" y1="${oy}" x2="${px}" y2="${oy}" stroke="#059669" stroke-width="5" stroke-opacity="0.5" />
      <line x1="${bx}" y1="${by}" x2="${px}" y2="${oy}" stroke="#64748B" stroke-width="1.5" stroke-dasharray="4 3" />
      <line x1="${ox}" y1="${oy}" x2="${ax}" y2="${ay}" stroke="#0284C7" stroke-width="3" />
      <line x1="${ox}" y1="${oy}" x2="${bx}" y2="${by}" stroke="#E11D48" stroke-width="3" />
      <circle cx="${ax}" cy="${ay}" r="4" fill="#0284C7" />
      <circle cx="${bx}" cy="${by}" r="4" fill="#E11D48" />
      <text x="${ax + 6}" y="${ay + 4}" font-size="11" fill="#0369A1" font-weight="bold">a</text>
      <text x="${bx + 6}" y="${by - 4}" font-size="11" fill="#BE123C" font-weight="bold">b</text>
      <text x="${(ox + px) / 2}" y="${oy + 16}" font-size="10.5" fill="#047857" text-anchor="middle">投影 ${proj.toFixed(2)}</text>
    `;
    document.getElementById("lbVectorTelemetry").innerHTML = `
      <div class="p-1.5 rounded bg-sky-50 border border-sky-200">数量积 a·b<br><b class="text-sky-900">${dot.toFixed(2)}</b></div>
      <div class="p-1.5 rounded bg-emerald-50 border border-emerald-200">b 在 a 上投影<br><b class="text-emerald-900">${proj.toFixed(2)}</b></div>
      <div class="p-1.5 rounded bg-amber-50 border border-amber-200">夹角判定<br><b class="text-amber-900">${deg === 90 ? "正交 (⊥)" : (dot > 0 ? "锐角 (>0)" : "钝角 (<0)")}</b></div>
    `;
  }
  ["lbVecA", "lbVecB", "lbVecT"].forEach(id => document.getElementById(id)?.addEventListener("input", renderVectorLab));

  // --- Lab 4: Live Studio AI Interactive Lab Generator ---
  const frameEl = document.getElementById("lbAiSandboxFrame");
  const statusEl = document.getElementById("lbStudioStatus");
  const exportBtn = document.getElementById("lbStudioExportBtn");

  function setStudioStatus(msg, tone) {
    if (!statusEl) return;
    statusEl.className = "p-2 rounded border text-[11px] " + (
      tone === "ok" ? "bg-emerald-50 border-emerald-200 text-emerald-900"
      : tone === "err" ? "bg-rose-50 border-rose-200 text-rose-900"
      : "bg-indigo-50 border-indigo-200 text-indigo-900"
    );
    statusEl.textContent = msg;
    statusEl.classList.remove("hidden");
  }

  function loadSavedStudioLab() {
    const kpId = String(state.selectedId || 305);
    const saved = genStore[kpId];
    if (saved && frameEl) {
      frameEl.srcdoc = saved;
      exportBtn?.classList.remove("hidden");
      setStudioStatus(`已加载本机缓存的 KP ${kpId} 交互实验页（可直接操作或点击「✨ 生成实验」重新生成）。`, "ok");
    } else if (frameEl) {
      frameEl.srcdoc = `<!DOCTYPE html><html><body style="font-family:system-ui,sans-serif;padding:24px;color:#475569;background:#F8FAFC;text-align:center;">
        <h3 style="color:#1E293B;margin-bottom:8px;">✨ edu-live-studio 浏览器端实验沙箱</h3>
        <p style="font-size:13px;">点击上方 <b>「✨ 生成实验」</b>，将使用你在「⚙ AI设置」中配置的模型，针对当前 <b>KP ${kpId}</b> 现场生成一个可拖动滑块的单文件交互实验并直接在此运行。</p>
      </body></html>`;
      exportBtn?.classList.add("hidden");
      statusEl?.classList.add("hidden");
    }
  }

  document.getElementById("lbStudioGenBtn")?.addEventListener("click", async () => {
    const kpId = state.selectedId || 305;
    const node = (typeof NODE_MAP !== "undefined" && NODE_MAP.get(kpId)) || { id: kpId, t: `KP ${kpId}`, vn: "", ch: "" };
    const track = document.getElementById("lbStudioTrack")?.value || "2d";
    const extra = (document.getElementById("lbStudioPrompt")?.value || "").trim();
    const cfg = typeof window.ksGetAiConfig === "function" ? window.ksGetAiConfig() : {};

    setStudioStatus(`正在按 edu-live-studio 规范为 KP ${kpId}《${node.t}》生成交互实验页…`, "info");
    const sysPrompt = [
      "你是 edu-live-studio 交互教学网页生成器。",
      "请只输出一个完整的、可直接运行的单文件 HTML（以 <!DOCTYPE html> 开头，以 </html> 结束），不要输出任何额外解释文字。",
      "要求：1) 画面清爽现代（浅色实验纸风格 #FAF7F0 + 深蓝/琥珀高亮）；2) 必须包含至少 2 个真实联动的 <input type='range'> 滑块或交互控件与实时数值读数；3) 所有公式/几何数值计算精确无误；4) 适配窄屏 iframe 高度（240px-300px 内核心图形完整可见）。",
      track === "3d" ? "轨道要求：使用 Three.js (https://unpkg.com/three@0.160.0/build/three.min.js) 构建可拖拽旋转的 3D 教学模型。" :
      track === "quiz" ? "轨道要求：构建反流畅幻觉概念预测卡（先猜再揭晓答案 + 可调参数验证）。" :
      "轨道要求：使用纯 SVG 或 HTML5 Canvas 绘制高清 2D 动态几何/函数画板。"
    ].join("\n");

    const userPrompt = `知识点：KP ${node.id}《${node.t}》（${node.vn} ${node.ch}）。${extra ? "补充要求：" + extra : ""}`;
    try {
      if (typeof window.ksCallDirectLlm !== "function") throw new Error("AI 模块未就绪");
      const raw = await window.ksCallDirectLlm(cfg, sysPrompt, [{ role: "user", content: userPrompt }]);
      let htmlOut = raw.trim();
      const fence = htmlOut.match(/```(?:html)?\s*([\s\S]*?)```/i);
      if (fence) htmlOut = fence[1].trim();
      if (!htmlOut.toLowerCase().includes("<html") && !htmlOut.toLowerCase().includes("<body") && !htmlOut.toLowerCase().includes("<svg")) {
        throw new Error("模型未返回有效的 HTML 代码，请重试。");
      }
      genStore[String(kpId)] = htmlOut;
      try { localStorage.setItem(GEN_STORE_KEY, JSON.stringify(genStore)); } catch (_) {}
      if (frameEl) frameEl.srcdoc = htmlOut;
      exportBtn?.classList.remove("hidden");
      setStudioStatus(`✓ 已为 KP ${kpId} 生成并加载交互实验！可直接在下方操作或点击「💾 导出HTML」。`, "ok");
    } catch (err) {
      setStudioStatus(`✗ 生成失败：${err.message}`, "err");
    }
  });

  document.getElementById("lbStudioExportBtn")?.addEventListener("click", () => {
    const kpId = String(state.selectedId || 305);
    const saved = genStore[kpId];
    if (!saved) return;
    const blob = new Blob([saved], { type: "text/html;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `k-system-livebook-kp${kpId}.html`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
  });

  // Smart auto-select best lab when opening Livebook
  document.getElementById("openLivebookBtn")?.addEventListener("click", () => {
    const kpId = state.selectedId || 305;
    const node = typeof NODE_MAP !== "undefined" ? NODE_MAP.get(kpId) : null;
    const text = `${node?.t || ""} ${node?.ch || ""}`;
    if (genStore[String(kpId)]) {
      switchLbTab("studio");
    } else if (/椭圆|双曲线|抛物线|圆锥曲线|焦点/.test(text)) {
      switchLbTab("ellipse");
    } else if (/向量|数量积|内积|投影/.test(text)) {
      switchLbTab("vector");
    } else {
      switchLbTab("ftc");
    }
  });
})();
