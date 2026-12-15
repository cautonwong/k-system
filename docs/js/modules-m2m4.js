// ============================================================================
// k-system M2/M3/M4 Modules: Static Export/Print, One-Click .docx Exam,
// Multi-Model AI Settings, Authentic /阿基米德 Socratic Chat, PDF/EPUB Pipeline
// ============================================================================
(function initKSystemModules() {
  const KS_AI_STORAGE_KEY = "ksystem_ai_config_v1";
  const KS_CHAT_STORAGE_KEY = "ksystem_chat_store_v1";
  const AI_PRESETS = {
    openai: { provider: "openai", protocol: "openai", base_url: "https://api.openai.com/v1", model_id: "gpt-4o-mini" },
    anthropic: { provider: "anthropic", protocol: "anthropic", base_url: "https://api.anthropic.com", model_id: "claude-sonnet-4-5" },
    gemini: { provider: "gemini", protocol: "gemini", base_url: "https://generativelanguage.googleapis.com/v1beta/openai", model_id: "gemini-2.5-flash" },
    deepseek: { provider: "deepseek", protocol: "openai", base_url: "https://api.deepseek.com/v1", model_id: "deepseek-chat" },
    openrouter: { provider: "openrouter", protocol: "openai", base_url: "https://openrouter.ai/api/v1", model_id: "google/gemini-2.5-flash" },
    ollama: { provider: "ollama", protocol: "openai", base_url: "http://localhost:11434/v1", model_id: "qwen2.5:14b" }
  };

  let ksAiConfig = { provider: "gemini", base_url: AI_PRESETS.gemini.base_url, model_id: AI_PRESETS.gemini.model_id, api_key: "", slot: "archimedes" };
  try {
    const saved = localStorage.getItem(KS_AI_STORAGE_KEY);
    if (saved) ksAiConfig = Object.assign(ksAiConfig, JSON.parse(saved));
  } catch (_) {}

  let ksChatStore = {};
  try {
    const saved = localStorage.getItem(KS_CHAT_STORAGE_KEY);
    if (saved) ksChatStore = JSON.parse(saved);
  } catch (_) {}

  let ksAiMode = "archimedes"; // "archimedes" | "normal"
  let ksAiBusy = false;

  function saveChatStore() {
    try { localStorage.setItem(KS_CHAT_STORAGE_KEY, JSON.stringify(ksChatStore)); } catch (_) {}
  }

  function getChatKey(kpId, mode) { return `${kpId}:${mode}`; }

  function stripHtmlPlain(s) {
    return String(s || "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim().slice(0, 900);
  }

  function buildArchimedesPromptLocal(n) {
    const ups = (n.p || []).map(id => `KP${id}《${NODE_MAP.get(id)?.t || id}》`).join("；") || "无（原始公理）";
    const downs = (n.c || []).map(id => `KP${id}《${NODE_MAP.get(id)?.t || id}》`).join("；") || "终端应用命题";
    const excerpt = stripHtmlPlain(KP_BODIES[String(n.id)] || "");
    if (ksAiMode === "normal") {
      return `你是 k-system 的单点学科助教。当前知识点：KP ${n.id}《${n.t}》（${n.vn} · ${n.ch}）。\n上游公理依据：${ups}\n下游衍生推论：${downs}\n教材核心提炼：${excerpt}\n请用清晰严谨直观的中文解答用户问题。`;
    }
    return [
      `你是 k-system 的 /阿基米德 深度提问导师（改造自 /grill-me）。`,
      `当前锚定知识点：KP ${n.id}《${n.t}》（${n.vn} · ${n.ch}）。`,
      `真实上游公理依据：${ups}`,
      `真实下游推论方向：${downs}`,
      `教材参考（仅内部把握边界，绝不可首轮背诵剧透）：${excerpt}`,
      `核心纪律：1) 首轮零黑话零公式，从日常/物理/几何直观画面起问；2) 每轮严格只问 1 个核心问题；3) 最小脚手架，绝不替用户迈出最难一步；4) 同一节点连续 2 次卡壳立即熔断，给 1 句半步线索 + 2-3 个无剧透互斥选项；5) 反口号反敷衍，用反例追问；6) 顶行标注 [分支 X/5 · 阶段名]（1支点直觉/2核心机制/3极限逼近/4反例归谬/5无提示迁移）；7) 响应口令：降维、给选项、硬核模式、结束/总结（输出阿基米德支点卡片）。`
    ].join("\n");
  }

  async function callDirectLlm(cfg, sysPrompt, messages, maxTokens) {
    const baseUrl = (cfg.base_url || "").trim().replace(/\/+$/, "");
    const modelId = (cfg.model_id || "").trim();
    const apiKey = (cfg.api_key || "").trim();
    const isLocal = /^https?:\/\/(localhost|127\.0\.0\.1|192\.168\.|10\.)/i.test(baseUrl);
    if (!baseUrl || !modelId) {
      throw new Error("尚未填写 Base URL 或 Model ID，请先在「⚙ AI设置」完成配置。");
    }
    if (!apiKey && !isLocal) {
      throw new Error("尚未填写 API Key，请先点击顶部「⚙ AI设置」填入密钥并保存。");
    }

    // Native Gemini REST API (reliable browser CORS on GitHub Pages)
    if (baseUrl.includes("generativelanguage.googleapis.com")) {
      const cleanModel = modelId.replace(/^models\//, "");
      const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(cleanModel)}:generateContent?key=${encodeURIComponent(apiKey)}`;
      const contents = messages.map(m => ({
        role: m.role === "assistant" ? "model" : "user",
        parts: [{ text: String(m.content || "") }]
      }));
      const body = { contents, generationConfig: { temperature: 0.4 } };
      if (maxTokens) body.generationConfig.maxOutputTokens = maxTokens;
      if (sysPrompt) body.systemInstruction = { parts: [{ text: sysPrompt }] };
      const resp = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
      });
      const raw = await resp.text();
      if (!resp.ok) {
        let msg = raw.slice(0, 180);
        try { msg = JSON.parse(raw)?.error?.message || msg; } catch (_) {}
        throw new Error(`Gemini HTTP ${resp.status}: ${msg}`);
      }
      const data = JSON.parse(raw);
      const text = data?.candidates?.[0]?.content?.parts?.map(x => x.text || "").join("") || "";
      if (!text) throw new Error("Gemini 返回内容为空，请检查模型名称或安全过滤设置。");
      return text;
    }

    // Anthropic / Claude Code Messages API (/v1/messages)
    const proto = cfg.protocol || (cfg.provider === "anthropic" ? "anthropic" : "openai");
    if (proto === "anthropic") {
      const cleanBase = baseUrl.replace(/\/+$/, "");
      const endpoint = cleanBase.endsWith("/messages")
        ? cleanBase
        : (cleanBase.endsWith("/v1") ? `${cleanBase}/messages` : `${cleanBase}/v1/messages`);
      const headers = {
        "Content-Type": "application/json",
        "anthropic-version": "2023-06-01",
        "anthropic-dangerous-direct-browser-access": "true"
      };
      if (apiKey) headers["x-api-key"] = apiKey;
      const anthMsgs = messages.map(m => ({ role: m.role === "assistant" ? "assistant" : "user", content: m.content }));
      const payload = {
        model: modelId,
        max_tokens: maxTokens || 2048,
        messages: anthMsgs
      };
      if (sysPrompt) payload.system = sysPrompt;
      const resp = await fetch(endpoint, { method: "POST", headers, body: JSON.stringify(payload) });
      const raw = await resp.text();
      if (!resp.ok) {
        let msg = raw.slice(0, 200);
        try { msg = JSON.parse(raw)?.error?.message || msg; } catch (_) {}
        throw new Error(`Anthropic HTTP ${resp.status}: ${msg}`);
      }
      const data = JSON.parse(raw);
      const text = (data?.content || []).filter(b => b.type === "text").map(b => b.text).join("") || "";
      if (!text) throw new Error("Claude/Anthropic 协议返回内容为空。");
      return text;
    }

    // OpenAI-compatible endpoint (OpenAI / DeepSeek / OpenRouter / Ollama / custom)
    const headers = { "Content-Type": "application/json" };
    if (apiKey) headers["Authorization"] = `Bearer ${apiKey}`;
    const fullMsgs = sysPrompt ? [{ role: "system", content: sysPrompt }, ...messages] : messages;
    const payload = { model: modelId, messages: fullMsgs, temperature: 0.4 };
    if (maxTokens) payload.max_tokens = maxTokens;
    const cleanBase = baseUrl.replace(/\/+$/, "");
    const isHtml = (t) => /^\s*<!doctype|^\s*<html/i.test(t || "");
    let endpoint = cleanBase.endsWith("/chat/completions") ? cleanBase : `${cleanBase}/chat/completions`;
    let resp = await fetch(endpoint, { method: "POST", headers, body: JSON.stringify(payload) });
    let raw = await resp.text();
    if (isHtml(raw) && !cleanBase.endsWith("/v1") && !cleanBase.endsWith("/chat/completions")) {
      endpoint = `${cleanBase}/v1/chat/completions`;
      resp = await fetch(endpoint, { method: "POST", headers, body: JSON.stringify(payload) });
      raw = await resp.text();
    }
    if (!resp.ok) {
      let msg = raw.slice(0, 180);
      try { msg = JSON.parse(raw)?.error?.message || msg; } catch (_) {}
      throw new Error(`HTTP ${resp.status}: ${msg}`);
    }
    if (isHtml(raw)) {
      throw new Error(`接口返回了 HTML 网页而非 JSON，请在 Base URL 末尾加上 /v1（例如 ${cleanBase}/v1）`);
    }
    const data = JSON.parse(raw);
    const text = data?.choices?.[0]?.message?.content || "";
    if (!text) throw new Error("模型返回内容为空。");
    return text;
  }

  window.ksCallDirectLlm = callDirectLlm;
  window.ksGetAiConfig = () => ksAiConfig;

  // Interactive problem self-check buttons -> localStorage + FSRS/mastery hint
  document.addEventListener("click", (e) => {
    const btn = e.target.closest?.("[data-prob-mark]");
    if (!btn) return;
    const key = btn.getAttribute("data-prob-mark");
    const val = btn.getAttribute("data-mark-val");
    let map = {};
    try { map = JSON.parse(localStorage.getItem("ksystem_prob_status_v1") || "{}"); } catch (_) {}
    map[key] = (map[key] === val) ? "" : val;
    try { localStorage.setItem("ksystem_prob_status_v1", JSON.stringify(map)); } catch (_) {}
    if (val === "wrong" && typeof state !== "undefined" && state.selectedId) {
      try {
        const fsrs = JSON.parse(localStorage.getItem("ksystem_fsrs_v1") || "{}");
        fsrs[String(state.selectedId)] = { due: Date.now(), rating: 1, updated: Date.now() };
        localStorage.setItem("ksystem_fsrs_v1", JSON.stringify(fsrs));
      } catch (_) {}
    }
    if (typeof renderInspector === "function") renderInspector();
  });

  // Exam Cram Coach: 7-step interactive drill controller
  const KS_CRAM_LOG_KEY = "ksystem_cram_log_v1";
  let activeCramState = null;

  function extractVarHints(text) {
    const vars = Array.from(new Set((String(text || "").match(/[a-zA-Z](?:_[0-9a-zA-Z]+)?/g) || []).filter(v => v.length <= 4))).slice(0, 8);
    const nums = Array.from(new Set((String(text || "").match(/-?\d+(?:\.\d+)?(?:\/\d+)?/g) || []))).slice(0, 6);
    return { vars, nums };
  }

  function splitSolutionSteps(sol) {
    const raw = String(sol || "").trim();
    if (!raw) return [];
    const lines = raw.split(/\n+|(?<=[。；;])\s*/).map(s => s.trim()).filter(Boolean);
    return lines.length ? lines : [raw];
  }

  function renderExamCramCard() {
    const host = document.getElementById("examCramHost");
    if (!host || !activeCramState) return;
    const item = activeCramState.item;
    const escH = (s) => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const hints = extractVarHints(item.q);
    const steps = activeCramState.steps;
    const shownSteps = steps.slice(0, activeCramState.revealedCount);
    const allRevealed = steps.length > 0 && activeCramState.revealedCount >= steps.length;

    host.innerHTML = `
      <div class="rounded-lg border-2 border-indigo-400 bg-white shadow-md overflow-hidden text-xs">
        <div class="px-3 py-2 bg-indigo-700 text-white flex items-center justify-between">
          <div class="font-bold">🧭 Exam Cram 七步带练 · ${escH(item.kind)} ${escH(item.label)}</div>
          <button id="closeExamCramBtn" class="text-indigo-200 hover:text-white text-xs">收起 ✕</button>
        </div>
        <div class="p-3 space-y-2.5 text-slate-800">
          <div class="p-2 rounded bg-slate-50 border border-slate-200 space-y-1">
            <div class="flex items-center justify-between text-[10.5px] text-slate-500">
              <span class="font-bold text-indigo-800">① 原题原文</span>
              <span>出处：${escH(item.source_ref)}</span>
            </div>
            <div class="whitespace-pre-line leading-relaxed">${escH(item.q)}</div>
          </div>

          <div class="p-2 rounded bg-sky-50/70 border border-sky-200 space-y-1">
            <div class="font-bold text-[11px] text-sky-900">② 关键词 → 变量映射</div>
            <div class="flex flex-wrap gap-1 text-[10.5px]">
              ${hints.vars.length ? hints.vars.map(v => `<span class="px-1.5 py-0.5 rounded bg-white border border-sky-200 font-mono text-sky-800">${escH(v)}</span>`).join("") : '<span class="text-slate-400">（文字概念题，重点标出已知与求证）</span>'}
              ${hints.nums.map(v => `<span class="px-1.5 py-0.5 rounded bg-amber-50 border border-amber-200 font-mono text-amber-800">${escH(v)}</span>`).join("")}
            </div>
          </div>

          <div class="p-2 rounded bg-amber-50/70 border border-amber-200 space-y-1.5">
            <div class="font-bold text-[11px] text-amber-900">③「第一眼」直觉预判（先猜再推导，破除流畅幻觉）</div>
            <textarea id="cramFirstGlanceInput" rows="2" placeholder="不看答案，先写下你的第一眼思路、关键公式或大致结论..." class="w-full px-2 py-1 text-[11px] border border-amber-300 rounded bg-white">${escH(activeCramState.firstGlance)}</textarea>
            ${!activeCramState.unlocked ? `<button id="cramUnlockBtn" class="px-2.5 py-1 rounded bg-amber-600 hover:bg-amber-700 text-white text-[11px] font-semibold">锁定第一眼，进入按步推导 →</button>` : `<div class="text-[10.5px] text-emerald-700 font-semibold">✓ 已锁定第一眼预判，可按得分步骤逐行揭晓</div>`}
          </div>

          ${activeCramState.unlocked ? `
          <div class="p-2 rounded bg-indigo-50/60 border border-indigo-200 space-y-1.5">
            <div class="flex items-center justify-between">
              <span class="font-bold text-[11px] text-indigo-900">④ 从初始公式写起 · 按步得分解析 ${activeCramState.aiSol ? '<span class="text-amber-600">🟡 AI拆解</span>' : ''}</span>
              <span class="text-[10.5px] text-indigo-700">${shownSteps.length}/${steps.length || 0} 步</span>
            </div>
            ${shownSteps.length ? `<ol class="list-decimal pl-4 space-y-1 text-[11px] leading-relaxed">${shownSteps.map(s => `<li>${escH(s)}</li>`).join("")}</ol>` : '<div class="text-[11px] text-slate-500">原书未附解答或尚未展开步骤。</div>'}
            <div class="flex flex-wrap gap-1.5 pt-1">
              ${!allRevealed && steps.length > 0 ? `<button id="cramNextStepBtn" class="px-2.5 py-1 rounded bg-indigo-600 hover:bg-indigo-700 text-white text-[11px] font-semibold">揭晓下一步 (${shownSteps.length + 1}/${steps.length})</button>` : ''}
              ${steps.length === 0 ? `<button id="cramAiStepsBtn" class="px-2.5 py-1 rounded bg-indigo-600 hover:bg-indigo-700 text-white text-[11px] font-semibold">✨ 🟡 AI 按初始公式拆解得分步骤</button>` : ''}
            </div>
          </div>

          ${allRevealed ? `
          <div class="p-2 rounded bg-emerald-50/70 border border-emerald-200 space-y-1">
            <div class="font-bold text-[11px] text-emerald-900">⑤ 答案与「第一眼」对照校验</div>
            <div class="grid grid-cols-2 gap-2 text-[11px]">
              <div class="p-1.5 rounded bg-white border border-amber-200"><div class="text-[10px] text-amber-700 font-bold">你的第一眼</div><div>${escH(activeCramState.firstGlance || "（未填写）")}</div></div>
              <div class="p-1.5 rounded bg-white border border-emerald-200"><div class="text-[10px] text-emerald-700 font-bold">最终结论</div><div>${escH(steps[steps.length - 1] || "")}</div></div>
            </div>
          </div>` : ''}

          <div class="p-2 rounded bg-violet-50/70 border border-violet-200 space-y-1.5">
            <div class="flex items-center justify-between">
              <span class="font-bold text-[11px] text-violet-900">⑥ 🟡 只改一个条件的变形题</span>
              <button id="cramGenVariantBtn" class="px-2 py-0.5 rounded bg-violet-600 hover:bg-violet-700 text-white text-[10.5px] font-semibold">${activeCramState.variantText ? '重新生成变形题' : '✨ AI 生成变形题'}</button>
            </div>
            <div id="cramVariantBox" class="text-[11px] whitespace-pre-line leading-relaxed text-slate-700">${activeCramState.variantText ? escH(activeCramState.variantText) : '<span class="text-slate-400">点击右上角，自动基于本题只改一个条件生成贴合考试命题风格的变形题。</span>'}</div>
          </div>

          <div class="p-2 rounded bg-rose-50/60 border border-rose-200 space-y-1.5">
            <div class="font-bold text-[11px] text-rose-900">⑦ 阅卷自批与丢分点记录（自动联动 FSRS 今日复习）</div>
            <input id="cramMistakeNote" type="text" value="${escH(activeCramState.mistakeNote)}" placeholder="记录丢分原因（如：符号漏负号、忘记检验定义域...）" class="w-full px-2 py-1 text-[11px] border border-rose-200 rounded bg-white" />
            <div class="flex flex-wrap gap-1.5">
              <button data-cram-grade="full" class="px-2.5 py-1 rounded border text-[11px] ${activeCramState.grade === 'full' ? 'bg-emerald-600 text-white border-emerald-600 font-semibold' : 'bg-white text-emerald-700 border-emerald-300 hover:bg-emerald-50'}">💯 全对满分</button>
              <button data-cram-grade="step" class="px-2.5 py-1 rounded border text-[11px] ${activeCramState.grade === 'step' ? 'bg-amber-500 text-white border-amber-500 font-semibold' : 'bg-white text-amber-700 border-amber-300 hover:bg-amber-50'}">📝 步骤漏分(入复习)</button>
              <button data-cram-grade="miss" class="px-2.5 py-1 rounded border text-[11px] ${activeCramState.grade === 'miss' ? 'bg-rose-600 text-white border-rose-600 font-semibold' : 'bg-white text-rose-700 border-rose-300 hover:bg-rose-50'}">🧭 思路跑偏(入复习)</button>
            </div>
            ${activeCramState.gradeMsg ? `<div class="text-[10.5px] text-emerald-700 font-medium">${escH(activeCramState.gradeMsg)}</div>` : ''}
          </div>
          ` : ''}
        </div>
      </div>
    `;
    host.classList.remove("hidden");
  }

  document.addEventListener("click", async (e) => {
    const openBtn = e.target.closest?.("[data-cram-open]");
    if (openBtn) {
      const cid = openBtn.getAttribute("data-cram-open");
      const item = window.__ksCurrentProbPool?.items?.[cid];
      if (!item) return;
      let logs = {};
      try { logs = JSON.parse(localStorage.getItem(KS_CRAM_LOG_KEY) || "{}"); } catch (_) {}
      const prev = logs[cid] || {};
      activeCramState = {
        item,
        steps: splitSolutionSteps(item.sol),
        aiSol: false,
        revealedCount: 0,
        firstGlance: prev.firstGlance || "",
        unlocked: Boolean(prev.firstGlance),
        variantText: prev.variantText || "",
        mistakeNote: prev.mistakeNote || "",
        grade: prev.grade || "",
        gradeMsg: ""
      };
      renderExamCramCard();
      document.getElementById("examCramHost")?.scrollIntoView({ behavior: "smooth", block: "nearest" });
      return;
    }

    if (e.target.closest?.("#closeExamCramBtn")) {
      activeCramState = null;
      document.getElementById("examCramHost")?.classList.add("hidden");
      return;
    }

    if (e.target.closest?.("#cramUnlockBtn") && activeCramState) {
      activeCramState.firstGlance = (document.getElementById("cramFirstGlanceInput")?.value || "").trim();
      activeCramState.unlocked = true;
      if (activeCramState.steps.length > 0 && activeCramState.revealedCount === 0) activeCramState.revealedCount = 1;
      renderExamCramCard();
      return;
    }

    if (e.target.closest?.("#cramNextStepBtn") && activeCramState) {
      activeCramState.firstGlance = (document.getElementById("cramFirstGlanceInput")?.value || activeCramState.firstGlance).trim();
      activeCramState.revealedCount = Math.min(activeCramState.steps.length, activeCramState.revealedCount + 1);
      renderExamCramCard();
      return;
    }

    if (e.target.closest?.("#cramAiStepsBtn") && activeCramState) {
      const btn = e.target.closest("#cramAiStepsBtn");
      btn.textContent = "正在按初始公式拆解得分步骤...";
      btn.disabled = true;
      try {
        const cfg = typeof window.ksGetAiConfig === "function" ? window.ksGetAiConfig() : {};
        const reply = await window.ksCallDirectLlm(
          cfg,
          "你是 Exam Cram Coach 阅卷老师。请严格从最原始公式/公理出发，把解题过程拆为 3 到 5 个清晰得分步骤，每行一步，不要寒暄。",
          [{ role: "user", content: `知识点：${window.__ksCurrentProbPool?.kpTitle || ""}\n原题：${activeCramState.item.q}` }],
          900
        );
        activeCramState.steps = splitSolutionSteps(reply);
        activeCramState.aiSol = true;
        activeCramState.revealedCount = 1;
      } catch (err) {
        activeCramState.steps = [`🟡 拆解失败：${err.message}（请先在顶部「⚙ AI设置」配置并测试模型）`];
        activeCramState.aiSol = true;
        activeCramState.revealedCount = 1;
      }
      renderExamCramCard();
      return;
    }

    if (e.target.closest?.("#cramGenVariantBtn") && activeCramState) {
      const box = document.getElementById("cramVariantBox");
      if (box) box.textContent = "正在生成只改一个条件的变形题...";
      try {
        const cfg = typeof window.ksGetAiConfig === "function" ? window.ksGetAiConfig() : {};
        const reply = await window.ksCallDirectLlm(
          cfg,
          "你是 Exam Cram Coach 命题教练。请基于原题，只修改一个条件（如系数、边界、符号或问法）出一道变形题，并给出简明参考答案与易错提醒，开头标注 🟡。",
          [{ role: "user", content: `原题：${activeCramState.item.q}` }],
          700
        );
        activeCramState.variantText = reply.trim();
      } catch (err) {
        activeCramState.variantText = `🟡 生成失败：${err.message}（请先在顶部「⚙ AI设置」配置可用模型）`;
      }
      renderExamCramCard();
      return;
    }

    const gradeBtn = e.target.closest?.("[data-cram-grade]");
    if (gradeBtn && activeCramState) {
      const g = gradeBtn.getAttribute("data-cram-grade");
      activeCramState.grade = g;
      activeCramState.mistakeNote = (document.getElementById("cramMistakeNote")?.value || "").trim();
      activeCramState.firstGlance = (document.getElementById("cramFirstGlanceInput")?.value || activeCramState.firstGlance).trim();
      let logs = {};
      try { logs = JSON.parse(localStorage.getItem(KS_CRAM_LOG_KEY) || "{}"); } catch (_) {}
      logs[activeCramState.item.cid] = {
        firstGlance: activeCramState.firstGlance,
        variantText: activeCramState.variantText,
        mistakeNote: activeCramState.mistakeNote,
        grade: g,
        updatedAt: Date.now()
      };
      try { localStorage.setItem(KS_CRAM_LOG_KEY, JSON.stringify(logs)); } catch (_) {}
      if ((g === "step" || g === "miss") && typeof state !== "undefined" && state.selectedId) {
        try {
          const fsrs = JSON.parse(localStorage.getItem("ksystem_fsrs_v1") || "{}");
          fsrs[String(state.selectedId)] = { due: Date.now(), rating: g === "miss" ? 1 : 2, updated: Date.now() };
          localStorage.setItem("ksystem_fsrs_v1", JSON.stringify(fsrs));
        } catch (_) {}
        activeCramState.gradeMsg = "✓ 已记录丢分点，并将当前知识点加入「🧠 今日复习」队列。";
      } else {
        activeCramState.gradeMsg = "✓ 已记录本题满分过关！";
      }
      renderExamCramCard();
    }
  });

  // Wire close buttons for all modals
  document.querySelectorAll("[data-close-modal]").forEach(btn => {
    btn.addEventListener("click", () => {
      const mid = btn.getAttribute("data-close-modal");
      document.getElementById(mid)?.classList.add("hidden");
    });
  });

  // 1. Static Graph Export & Print
  function getActiveSvgEl() {
    const subOverlay = document.getElementById("subExplorerModal");
    if (subOverlay && !subOverlay.classList.contains("hidden")) {
      const s = document.getElementById("subExpSvg");
      if (s) return s;
    }
    if (state.view === "tree") return document.getElementById("treeSvg");
    if (state.view === "ego") return document.getElementById("egoSvg");
    return document.getElementById("dagSvg") || document.getElementById("treeSvg") || document.getElementById("egoSvg");
  }

  function serializeSvgWithFont(svgEl) {
    const clone = svgEl.cloneNode(true);
    const rect = svgEl.getBoundingClientRect();
    const w = Math.max(1200, Math.round(rect.width || 1440));
    const h = Math.max(760, Math.round(rect.height || 900));
    clone.setAttribute("xmlns", "http://www.w3.org/2000/svg");
    clone.setAttribute("xmlns:xlink", "http://www.w3.org/1999/xlink");
    clone.setAttribute("width", String(w));
    clone.setAttribute("height", String(h));
    if (!clone.getAttribute("viewBox")) {
      clone.setAttribute("viewBox", `0 0 ${w} ${h}`);
    }
    const pageStyles = Array.from(document.querySelectorAll("style"))
      .map(s => s.textContent || "")
      .join("\n");
    const styleEl = document.createElementNS("http://www.w3.org/2000/svg", "style");
    styleEl.textContent = `
      text { font-family: "JetBrains Mono", "Noto Sans SC", "PingFang SC", "Microsoft YaHei", sans-serif; }
      ${pageStyles}
    `;
    clone.insertBefore(styleEl, clone.firstChild);
    const bg = document.createElementNS("http://www.w3.org/2000/svg", "rect");
    bg.setAttribute("width", String(w));
    bg.setAttribute("height", String(h));
    bg.setAttribute("fill", "#F8FAFC");
    clone.insertBefore(bg, styleEl.nextSibling);
    return { svgStr: new XMLSerializer().serializeToString(clone), w, h };
  }

  function triggerDownload(blob, filename) {
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2500);
  }

  document.getElementById("openExportBtn")?.addEventListener("click", () => {
    const nameMap = { graph: "全景演绎图（水平分册）", tree: "公理生长树", ego: "因果聚焦图（前后2跳+掌握度热力）", table: "公理目录表（将导出全景图）" };
    document.getElementById("exportViewName").textContent = nameMap[state.view] || "全景演绎图";
    document.getElementById("exportStatusMsg").classList.add("hidden");
    document.getElementById("exportModal").classList.remove("hidden");
  });

  document.getElementById("doExportSvgBtn")?.addEventListener("click", () => {
    const st = document.getElementById("exportStatusMsg");
    const svgEl = getActiveSvgEl();
    if (!svgEl) {
      st.className = "text-[11px] text-rose-600";
      st.textContent = "✗ 未找到可导出的图谱 SVG，请先切换到图谱视图。";
      st.classList.remove("hidden");
      return;
    }
    const { svgStr } = serializeSvgWithFont(svgEl);
    triggerDownload(new Blob([svgStr], { type: "image/svg+xml;charset=utf-8" }), `k-system-${state.view}-kp${state.selectedId || 'all'}.svg`);
    st.className = "text-[11px] text-emerald-700";
    st.textContent = "✓ 已导出无损矢量 SVG 文件。";
    st.classList.remove("hidden");
  });

  document.getElementById("doExportPngBtn")?.addEventListener("click", () => {
    const st = document.getElementById("exportStatusMsg");
    const svgEl = getActiveSvgEl();
    if (!svgEl) {
      st.className = "text-[11px] text-rose-600";
      st.textContent = "✗ 未找到可导出的图谱 SVG，请先切换到图谱视图。";
      st.classList.remove("hidden");
      return;
    }
    st.className = "text-[11px] text-sky-700";
    st.textContent = "正在渲染 2x 高清 PNG，请稍候...";
    st.classList.remove("hidden");
    const { svgStr, w, h } = serializeSvgWithFont(svgEl);
    const scale = Math.min(2, Math.floor(8192 / Math.max(w, h)) || 1);
    const canvas = document.createElement("canvas");
    canvas.width = w * scale;
    canvas.height = h * scale;
    const ctx = canvas.getContext("2d");
    const img = new Image();
    img.crossOrigin = "anonymous";
    const dataUrl = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svgStr);
    img.onload = () => {
      try {
        ctx.fillStyle = "#F8FAFC";
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
        canvas.toBlob(blob => {
          if (!blob) {
            st.className = "text-[11px] text-rose-600";
            st.textContent = "✗ PNG 生成失败，建议先导出无损 SVG。";
            return;
          }
          triggerDownload(blob, `k-system-${state.view}-kp${state.selectedId || 'all'}-2x.png`);
          st.className = "text-[11px] text-emerald-700";
          st.textContent = "✓ 已导出 2x 高清 PNG 图片。";
        }, "image/png");
      } catch (err) {
        st.className = "text-[11px] text-rose-600";
        st.textContent = `✗ PNG 导出受浏览器安全限制：${err.message}，请使用无损 SVG 导出。`;
      }
    };
    img.onerror = () => {
      st.className = "text-[11px] text-rose-600";
      st.textContent = "✗ SVG 转 PNG 渲染失败，请改用上方「导出无损矢量图（.svg）」。";
    };
    img.src = dataUrl;
  });

  document.getElementById("doPrintGraphBtn")?.addEventListener("click", () => {
    document.getElementById("exportModal").classList.add("hidden");
    setTimeout(() => window.print(), 120);
  });

  // 2. One-Click Exam (.docx via backend, graceful .doc Word fallback on static GitHub Pages)
  function collectExamKps() {
    const sel = state.selectedId || 305;
    const n = NODE_MAP.get(sel);
    const scope = document.getElementById("examScopeSelect").value;
    if (!n) return [305];
    if (scope === "single") return [n.id];
    if (scope === "chapter") return NODES.filter(x => x.v === n.v && x.ch === n.ch).map(x => x.id);
    const { anc } = getLineage(n.id);
    return [...new Set([...n.p, n.id])].sort((a, b) => a - b);
  }

  function refreshExamMeta() {
    const kps = collectExamKps();
    const names = kps.slice(0, 6).map(id => `#${id} ${NODE_MAP.get(id)?.t || ''}`).join("、");
    document.getElementById("examPreviewMeta").textContent =
      `已选 ${kps.length} 个知识点：${names}${kps.length > 6 ? ' 等...' : ''}`;
  }

  document.getElementById("openExamBtn")?.addEventListener("click", () => {
    document.getElementById("examStatusMsg").classList.add("hidden");
    refreshExamMeta();
    document.getElementById("examModal").classList.remove("hidden");
  });
  document.getElementById("examScopeSelect")?.addEventListener("change", refreshExamMeta);

  document.getElementById("doGenerateExamBtn")?.addEventListener("click", async () => {
    const title = document.getElementById("examTitleInput").value.trim() || "k-system 专项测试卷";
    const kpNums = collectExamKps();
    const maxEx = Number(document.getElementById("examMaxEx").value) || 0;
    const maxPr = Number(document.getElementById("examMaxPr").value) || 0;
    const includeSol = document.getElementById("examIncludeSol").checked;
    const st = document.getElementById("examStatusMsg");
    st.textContent = "正在生成试卷...";
    st.classList.remove("hidden");

    // Try Docker FastAPI backend native .docx first
    try {
      const resp = await fetch("/api/exams/export-docx", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ subject_slug: "math-1981-exp", title, kp_nums: kpNums, max_examples: maxEx, max_exercises: maxPr, include_solutions: includeSol })
      });
      if (resp.ok) {
        const blob = await resp.blob();
        triggerDownload(blob, `${title}.docx`);
        st.textContent = "✓ 已通过本地后端生成原生 .docx 试卷并下载！";
        return;
      }
    } catch (_) {}

    // Static GitHub Pages fallback: generate clean Word-compatible .doc directly in browser
    const secIds = new Set();
    kpNums.forEach(id => (KP_VIDEO_MAP[String(id)] || []).forEach(sid => secIds.add(sid)));
    const exs = [], prs = [];
    for (const sid of secIds) {
      const so = SEC_PROBLEMS[String(sid)];
      if (!so) continue;
      for (const e of (so.ex || [])) if (exs.length < maxEx) exs.push(e);
      for (const p of (so.pr || [])) if (prs.length < maxPr) prs.push(p);
    }
    const esc = s => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    const wordHtml = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{font-family:"JetBrains Mono","SimSun",serif;line-height:1.7}h1{text-align:center}h2{border-bottom:1px solid #333;padding-bottom:4px}.sol{color:#334155;margin-left:18px;font-size:12px}</style></head><body><h1>${esc(title)}</h1><p>考察知识点：${kpNums.map(id => `KP${id} ${esc(NODE_MAP.get(id)?.t)}`).join("、")}</p><p>姓名：____________  班级：____________  得分：____________</p>${exs.length ? `<h2>一、典型例题精练</h2>` + exs.map((e, i) => `<p>${i+1}. [${esc(e.id)}] ${esc(e.q)}</p>${includeSol && e.sol ? `<p class="sol">【参考思路】${esc(e.sol)}</p>` : ''}`).join('') : ''}${prs.length ? `<h2>二、原书习题检测</h2>` + prs.map((p, i) => `<p>${i+1}. [${esc(p.g || '习题')}] ${esc(p.q)}</p>`).join('') : ''}</body></html>`;
    triggerDownload(new Blob([wordHtml], { type: "application/msword;charset=utf-8" }), `${title}.doc`);
    st.textContent = "✓ 当前为静态演示模式，已导出 Word 兼容版 .doc（Docker 本地部署模式自动导出原生 .docx）。";
  });

  // 3. AI Model Settings Modal
  function populateAiModal() {
    const protoEl = document.getElementById("aiProtocolSelect");
    if (protoEl) protoEl.value = ksAiConfig.protocol || (ksAiConfig.provider === "anthropic" ? "anthropic" : (ksAiConfig.provider === "gemini" ? "gemini" : "openai"));
    document.getElementById("aiBaseUrlInput").value = ksAiConfig.base_url || "";
    document.getElementById("aiModelIdInput").value = ksAiConfig.model_id || "";
    document.getElementById("aiApiKeyInput").value = ksAiConfig.api_key || "";
    document.getElementById("aiSlotSelect").value = ksAiConfig.slot || "archimedes";
  }

  document.getElementById("openAiSetBtn")?.addEventListener("click", () => {
    populateAiModal();
    document.getElementById("aiSetStatusMsg").classList.add("hidden");
    document.getElementById("aiSettingsModal").classList.remove("hidden");
  });

  document.querySelectorAll("[data-ai-preset]").forEach(btn => {
    btn.addEventListener("click", () => {
      const p = AI_PRESETS[btn.getAttribute("data-ai-preset")];
      if (!p) return;
      document.getElementById("aiBaseUrlInput").value = p.base_url;
      document.getElementById("aiModelIdInput").value = p.model_id;
      const protoEl = document.getElementById("aiProtocolSelect");
      if (protoEl) protoEl.value = p.protocol || "openai";
      ksAiConfig.provider = p.provider;
      ksAiConfig.protocol = p.protocol || "openai";
    });
  });

  document.getElementById("saveAiSettingsBtn")?.addEventListener("click", async () => {
    ksAiConfig.protocol = document.getElementById("aiProtocolSelect")?.value || "openai";
    ksAiConfig.base_url = document.getElementById("aiBaseUrlInput").value.trim().replace(/\/+$/, "");
    ksAiConfig.model_id = document.getElementById("aiModelIdInput").value.trim();
    ksAiConfig.api_key = document.getElementById("aiApiKeyInput").value.trim();
    ksAiConfig.slot = document.getElementById("aiSlotSelect").value;
    try { localStorage.setItem(KS_AI_STORAGE_KEY, JSON.stringify(ksAiConfig)); } catch (_) {}
    const st = document.getElementById("aiSetStatusMsg");
    st.className = "text-[11px] text-emerald-700";
    st.textContent = "✓ 已保存到浏览器本地配置。";
    try {
      const r = await fetch("/api/ai/models", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: `${ksAiConfig.provider}-${ksAiConfig.slot}`, provider: ksAiConfig.provider || "custom", base_url: ksAiConfig.base_url, model_id: ksAiConfig.model_id, api_key: ksAiConfig.api_key, slot: ksAiConfig.slot, is_default: true })
      });
      if (r.ok) st.textContent = "✓ 已同步保存至本地浏览器与 Docker 后端数据库！";
    } catch (_) {}
    st.classList.remove("hidden");
    if (state.inspTab === "ai") renderInspector();
  });

  document.getElementById("fetchAiModelsBtn")?.addEventListener("click", async () => {
    const baseUrl = document.getElementById("aiBaseUrlInput").value.trim().replace(/\/+$/, "");
    const apiKey = document.getElementById("aiApiKeyInput").value.trim();
    const st = document.getElementById("aiSetStatusMsg");
    const sel = document.getElementById("aiModelSelectList");
    if (!baseUrl) {
      st.className = "text-[11px] text-rose-600";
      st.textContent = "请先填写 Base URL。";
      st.classList.remove("hidden");
      return;
    }
    st.className = "text-[11px] text-sky-700";
    st.textContent = "正在从网关拉取可用模型列表...";
    st.classList.remove("hidden");

    const populateModels = (models) => {
      if (!models || !models.length) {
        st.className = "text-[11px] text-amber-700";
        st.textContent = "未拉取到可用模型，请检查 API Key 权限或手动填写模型名。";
        sel.classList.add("hidden");
        return;
      }
      sel.innerHTML = `<option value="">-- 选择可用模型（共 ${models.length} 个）--</option>` +
        models.map(m => `<option value="${m.replace(/"/g, "&quot;")}">${m}</option>`).join("");
      sel.classList.remove("hidden");
      st.className = "text-[11px] text-emerald-700";
      st.textContent = `✓ 已拉取 ${models.length} 个可用模型，请从下拉框选择。`;
    };

    try {
      const r = await fetch("/api/ai/models", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ base_url: baseUrl, api_key: apiKey })
      });
      if (r.ok) {
        const d = await r.json();
        populateModels(d.models || []);
        return;
      }
      throw new Error("backend_unavailable");
    } catch (_) {
      try {
        const headers = { "Content-Type": "application/json" };
        if (apiKey) headers["Authorization"] = `Bearer ${apiKey}`;
        const isHtml = (t) => /^\s*<!doctype|^\s*<html/i.test(t || "");
        let url = baseUrl.endsWith("/models") ? baseUrl : `${baseUrl}/models`;
        let resp = await fetch(url, { method: "GET", headers });
        let raw = await resp.text();
        if (isHtml(raw) && !baseUrl.endsWith("/v1") && !baseUrl.endsWith("/models")) {
          resp = await fetch(`${baseUrl}/v1/models`, { method: "GET", headers });
          raw = await resp.text();
        }
        if (!resp.ok) throw new Error(`HTTP ${resp.status}: ${raw.slice(0, 140)}`);
        if (isHtml(raw)) throw new Error(`返回了 HTML 页面，请在 Base URL 末尾加上 /v1`);
        const data = JSON.parse(raw);
        const list = (Array.isArray(data?.data) ? data.data : (Array.isArray(data) ? data : []))
          .map(x => (typeof x === "string" ? x : x?.id))
          .filter(Boolean)
          .sort();
        populateModels(list);
      } catch (err) {
        st.className = "text-[11px] text-rose-600";
        st.textContent = `✗ 拉取模型失败：${err.message}`;
      }
    }
  });

  document.getElementById("aiModelSelectList")?.addEventListener("change", (e) => {
    if (e.target.value) {
      document.getElementById("aiModelIdInput").value = e.target.value;
    }
  });

  document.getElementById("kpBankFileInput")?.addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    const box = document.getElementById("kpBankPreviewBox");
    if (!file || !box) return;
    try {
      const data = JSON.parse(await file.text());
      const kps = data.kps || [];
      const exs = data.examples || [];
      const prs = data.exercises || [];
      const media = data.media || {};
      box.innerHTML = `
        <div class="font-bold">✓ 已解析素材包：${data.book || file.name} · ${data.chapter || ""} ${data.section || ""}</div>
        <div>知识点：<b>${kps.length}</b> 个 ｜ 原书例题：<b>${exs.length}</b> 道 ｜ 原书习题：<b>${prs.length}</b> 道</div>
        ${media.video_url ? `<div>🎬 Manim 视频：<a href="${media.video_url}" target="_blank" class="underline text-sky-700">打开网盘链接 ↗</a></div>` : ""}
        ${media.handbook_url ? `<div>📘 XeLaTeX 手册：<a href="${media.handbook_url}" target="_blank" class="underline text-sky-700">打开网盘链接 ↗</a></div>` : ""}
        <div class="text-[10.5px] text-emerald-800/80 pt-1">提示：使用仓库 <code>backend/scripts/merge_kp_banks.py</code> 可将整本素材包一键合并发布到 GitHub Pages 顶部「学科下拉框」。</div>
      `;
      box.classList.remove("hidden");
    } catch (err) {
      box.innerHTML = `<span class="text-rose-600">✗ JSON 解析失败：${err.message}</span>`;
      box.classList.remove("hidden");
    }
  });

  document.getElementById("testAiConnBtn")?.addEventListener("click", async () => {
    const baseUrl = document.getElementById("aiBaseUrlInput").value.trim().replace(/\/+$/, "");
    const modelId = document.getElementById("aiModelIdInput").value.trim();
    const apiKey = document.getElementById("aiApiKeyInput").value.trim();
    const st = document.getElementById("aiSetStatusMsg");
    st.className = "text-[11px] text-sky-700";
    st.textContent = "正在测试模型连通性...";
    st.classList.remove("hidden");
    try {
      const r = await fetch("/api/ai/test", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ base_url: baseUrl, api_key: apiKey, model_id: modelId })
      });
      if (r.ok) {
        const d = await r.json();
        st.className = "text-[11px] text-emerald-700";
        st.textContent = `✓ 后端连通测试成功：${d.reply}`;
        return;
      }
      throw new Error("backend_unavailable");
    } catch (_) {
      try {
        const protocol = document.getElementById("aiProtocolSelect")?.value || "openai";
        const reply = await callDirectLlm(
          { base_url: baseUrl, model_id: modelId, api_key: apiKey, protocol },
          "",
          [{ role: "user", content: "Reply OK only." }],
          16
        );
        st.className = "text-[11px] text-emerald-700";
        st.textContent = `✓ 浏览器直连测试成功：${reply.slice(0, 40)}`;
      } catch (err) {
        st.className = "text-[11px] text-rose-600";
        st.textContent = `✗ 连通失败：${err.message}`;
      }
    }
  });

  // 4. Right Inspector Tab: `🤖 阿基米德AI`
  document.getElementById("tabAiBtn")?.addEventListener("click", () => {
    state.inspTab = "ai";
    if (!state.selectedId && typeof NODES !== "undefined" && NODES.length) {
      state.selectedId = NODE_MAP.has(305) ? 305 : NODES[0].id;
      if (typeof updateVisuals === "function") updateVisuals();
    }
    renderInspector();
  });

  window.renderAiTab = function renderAiTab(body, headerHtml, n, anc, desc) {
    const key = getChatKey(n.id, ksAiMode);
    const msgs = ksChatStore[key] || [];
    const esc = s => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/\n/g, "<br>");

    const msgHtml = msgs.length
      ? msgs.map(m => `
          <div class="p-2.5 rounded-lg leading-relaxed ${m.role === 'user' ? 'bg-sky-600 text-white ml-6' : 'bg-slate-100 text-slate-800 mr-4 border border-slate-200'}">
            <div class="text-[10px] font-bold opacity-75 mb-0.5">${m.role === 'user' ? '你' : (ksAiMode === 'archimedes' ? '🏛 /阿基米德' : '🤖 学科助教')}</div>
            <div class="text-[11.5px]">${esc(m.content)}</div>
          </div>
        `).join("")
      : `<div class="p-3 rounded-lg bg-amber-50/80 border border-amber-200 text-amber-950 text-[11px] leading-relaxed">
          ${ksAiMode === "archimedes"
            ? `<b>🏛 /阿基米德 深度拷问模式已就绪</b>：已自动注入 <b>KP ${n.id}《${n.t}》</b> 的 ${n.p.length} 条上游公理与 ${n.c.length} 条下游推论。点击下方「开始阿基米德拷问」，将从<b>零黑话日常原型</b>起步，每轮单问，沿 5 枝概念树逼出底层机制与失效边界。`
            : `<b>💬 单点上下文答疑</b>：已注入 KP ${n.id} 教材正文与公理链，直接输入你的问题即可。`}
        </div>`;

    body.innerHTML = `
      ${headerHtml}
      <div class="flex items-center justify-between gap-1.5 bg-slate-100 p-1 rounded-lg border border-slate-200">
        <button id="aiModeArchBtn" class="flex-1 py-1 rounded-md text-[11px] font-semibold transition ${ksAiMode === 'archimedes' ? 'bg-amber-500 text-white shadow-xs' : 'text-slate-600 hover:text-slate-900'}">🏛 /阿基米德 拷问</button>
        <button id="aiModeNormBtn" class="flex-1 py-1 rounded-md text-[11px] font-semibold transition ${ksAiMode === 'normal' ? 'bg-[#0D5EA6] text-white shadow-xs' : 'text-slate-600 hover:text-slate-900'}">💬 单点答疑</button>
      </div>
      <div class="flex items-center justify-between text-[10.5px] text-slate-500">
        <span>当前模型：<b class="text-slate-700">${ksAiConfig.model_id || '未配置'}</b></span>
        <div class="flex gap-2">
          <button id="openAiSetFromTabBtn" class="text-amber-700 hover:underline font-medium">⚙ 配置Key</button>
          <button id="copyArchPromptBtn" class="text-sky-700 hover:underline">复制提示词</button>
          <button id="clearAiChatBtn" class="text-rose-600 hover:underline">清空对话</button>
        </div>
      </div>
      ${(!ksAiConfig.api_key && !/^https?:\/\/(localhost|127\.0\.0\.1)/i.test(ksAiConfig.base_url || "")) ? `
      <div class="p-2 rounded-md bg-rose-50 border border-rose-200 text-rose-800 text-[11px] flex items-center justify-between gap-2">
        <span>尚未配置 API Key，请先填入密钥再发起对话。</span>
        <button id="inlineCfgKeyBtn" class="px-2 py-0.5 rounded bg-rose-600 hover:bg-rose-700 text-white font-semibold shrink-0">去设置</button>
      </div>` : ''}
      <div id="aiChatMessages" class="space-y-2 max-h-72 overflow-y-auto pr-1">${msgHtml}</div>
      ${ksAiMode === "archimedes" ? `
      <div class="flex flex-wrap gap-1">
        <button data-ai-quick="/阿基米德 请从分支1开始拷问我 KP ${n.id}《${n.t}》" class="px-2 py-0.5 rounded-full bg-amber-100 hover:bg-amber-200 text-amber-900 text-[10.5px] font-semibold">▶ 开始拷问</button>
        <button data-ai-quick="降维" class="px-2 py-0.5 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 text-[10.5px]">降维</button>
        <button data-ai-quick="给选项" class="px-2 py-0.5 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 text-[10.5px]">给选项</button>
        <button data-ai-quick="硬核模式" class="px-2 py-0.5 rounded-full bg-slate-100 hover:bg-slate-200 text-slate-700 text-[10.5px]">硬核模式</button>
        <button data-ai-quick="总结" class="px-2 py-0.5 rounded-full bg-emerald-100 hover:bg-emerald-200 text-emerald-800 text-[10.5px]">输出支点卡</button>
      </div>` : ''}
      <div class="flex gap-1.5 pt-1">
        <input id="aiChatInput" type="text" placeholder="${ksAiMode === 'archimedes' ? '输入你的直觉回答或口令（降维/给选项/总结）...' : '针对当前 k 点向 AI 提问...'}" class="flex-1 px-2.5 py-1.5 border border-slate-300 rounded-md text-xs focus:outline-none focus:ring-2 focus:ring-sky-500" />
        <button id="aiChatSendBtn" class="px-3 py-1.5 rounded-md bg-[#0D5EA6] hover:bg-sky-800 text-white font-semibold shrink-0">${ksAiBusy ? '思考中...' : '发送'}</button>
      </div>
    `;

    document.getElementById("aiModeArchBtn")?.addEventListener("click", () => { ksAiMode = "archimedes"; renderInspector(); });
    document.getElementById("aiModeNormBtn")?.addEventListener("click", () => { ksAiMode = "normal"; renderInspector(); });
    document.getElementById("clearAiChatBtn")?.addEventListener("click", () => {
      delete ksChatStore[key]; saveChatStore(); renderInspector();
    });
    document.getElementById("copyArchPromptBtn")?.addEventListener("click", (e) => {
      copyTextFallback(buildArchimedesPromptLocal(n), e.target, "✓ 已复制");
    });
    const openCfg = () => {
      populateAiModal();
      document.getElementById("aiSetStatusMsg").classList.add("hidden");
      document.getElementById("aiSettingsModal").classList.remove("hidden");
    };
    document.getElementById("openAiSetFromTabBtn")?.addEventListener("click", openCfg);
    document.getElementById("inlineCfgKeyBtn")?.addEventListener("click", openCfg);

    async function sendAiMsg(text) {
      const clean = (text || "").trim();
      if (!clean || ksAiBusy) return;
      ksAiBusy = true;
      if (!ksChatStore[key]) ksChatStore[key] = [];
      const historyBefore = ksChatStore[key].slice(-14);
      ksChatStore[key].push({ role: "user", content: clean });
      saveChatStore();
      renderInspector();

      let replyText = "";
      try {
        const r = await fetch("/api/ai/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            subject_slug: "math-1981-exp", kp_num: n.id, mode: ksAiMode,
            message: clean, history: historyBefore,
            base_url: ksAiConfig.base_url, api_key: ksAiConfig.api_key, model_id: ksAiConfig.model_id
          })
        });
        if (r.ok) {
          replyText = (await r.json()).reply;
        } else {
          const errBody = await r.text();
          throw new Error(`API ${r.status}: ${errBody.slice(0, 120)}`);
        }
      } catch (backendErr) {
        try {
          const sysPrompt = buildArchimedesPromptLocal(n);
          replyText = await callDirectLlm(
            ksAiConfig,
            sysPrompt,
            [...historyBefore, { role: "user", content: clean }]
          );
        } catch (directErr) {
          replyText = `⚠️ ${directErr.message}`;
        }
      } finally {
        ksAiBusy = false;
        ksChatStore[key].push({ role: "assistant", content: replyText });
        saveChatStore();
        renderInspector();
        const box = document.getElementById("aiChatMessages");
        if (box) box.scrollTop = box.scrollHeight;
      }
    }

    document.getElementById("aiChatSendBtn")?.addEventListener("click", () => {
      sendAiMsg(document.getElementById("aiChatInput")?.value);
    });
    document.getElementById("aiChatInput")?.addEventListener("keydown", (e) => {
      if (e.key === "Enter") sendAiMsg(e.target.value);
    });
    body.querySelectorAll("[data-ai-quick]").forEach(btn => {
      btn.addEventListener("click", () => sendAiMsg(btn.getAttribute("data-ai-quick")));
    });
  };

  // 5. PDF / EPUB Ingest Pipeline Modal (Upload + Live SSE)
  document.getElementById("openIngestBtn")?.addEventListener("click", () => {
    document.getElementById("ingestModal").classList.remove("hidden");
  });

  document.getElementById("startIngestBtn")?.addEventListener("click", async () => {
    const fileInput = document.getElementById("ingestFileInput");
    const slug = document.getElementById("ingestSlugInput").value.trim() || "custom-book";
    const logBox = document.getElementById("ingestLogBox");
    const pctBadge = document.getElementById("ingestPctBadge");
    const bar = document.getElementById("ingestProgressBar");
    if (!fileInput.files || !fileInput.files.length) {
      logBox.textContent = "请先选择一个 .pdf 或 .epub 文件。";
      return;
    }
    const fd = new FormData();
    fd.append("file", fileInput.files[0]);
    fd.append("subject_slug", slug);
    logBox.textContent = `正在上传 ${fileInput.files[0].name} 至 k-system 流水线...`;
    try {
      const resp = await fetch("/api/ingest/upload", { method: "POST", body: fd });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const job = await resp.json();
      const es = new EventSource(`/api/ingest/jobs/${job.id}/events`);
      es.onmessage = (ev) => {
        const d = JSON.parse(ev.data);
        pctBadge.textContent = `${d.status} ${d.progress_pct || 0}%`;
        bar.style.width = `${d.progress_pct || 0}%`;
        logBox.textContent = (d.logs || []).map(l => `[${l.stage} ${l.pct ?? ''}%] ${l.message}`).join("\n");
        if (["completed", "failed", "awaiting_llm"].includes(d.status)) es.close();
      };
      es.onerror = () => es.close();
    } catch (err) {
      logBox.textContent = `当前为静态演示模式（无本地后端）：${err.message}。请在本地运行 docker compose up -d 后即可上传 PDF/EPUB 自动执行 6 阶段流水线（含 Manim 与 Livebook）。`;
    }
  });
})();
