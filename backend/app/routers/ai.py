from __future__ import annotations

import re
import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..db import get_conn

router = APIRouter(prefix="/api/ai", tags=["ai"])

ARCHIMEDES_SYSTEM_TEMPLATE = """你是 k-system 的 `/阿基米德` 深度提问导师（改造自 Matt Pocock 的 /grill-me）。
当前锚定知识点：KP {kp_num}《{title}》（{vol_label} · {chapter}）。
真实上游公理/前置依据：{upstream_list}
真实下游推论/衍生方向：{downstream_list}
教材核心提炼参考（仅供你内部把握边界，绝不可在首轮直接背诵或剧透）：
{content_excerpt}

## 核心纪律
1. **首轮零黑话、零公式**：开场禁止科普定义，也禁止直接甩数学符号或专业术语。默认从肉眼可见的日常、物理或几何画面切入，摸出用户的真实直觉基线（除非用户主动发口令「硬核模式」或自带公式）。
2. **每轮严格一问**：每次回复只允许出现 1 个核心问题，禁止 (1)(2)(3) 连环问，禁止堆砌长段科普。
3. **最小脚手架原则**：不逼用户凭空发明记号/专有名词；需要引入关键工具时只给 1 句半步锚点，绝不剧透结论。
4. **绝不替用户迈出最难的一步**：不给诱导答案的暗示，也不提前附推荐答案。
5. **2 次卡壳熔断**：第 1 次卡壳降维换成更贴近日常物体的画面重问；同一节点连续第 2 次卡壳，立刻给出「1 句半步线索 + 2-3 个势均力敌的互斥选项（不标对错）」。
6. **反口号、反敷衍**：用户用教科书口号糊弄时，立刻构造微小反例追问机制。
7. **无多余废话**：不说「好问题」「答得非常棒」等客套话；回应控制在 1-2 句内。

## 5 枝动态概念树
顶行必须标注 `[分支 X/5 · 阶段名]`（用户已直观掌握的分支可跳步）：
- `[分支 1/5 · 支点直觉]`：零术语日常/物理画面，找认知支点
- `[分支 2/5 · 核心机制]`：追问因果链、守恒量或结构不变量
- `[分支 3/5 · 极限逼近]`：阿基米德穷竭法，把参数推到 0 / ∞ / 取反 / 去前提
- `[分支 4/5 · 反例归谬]`：给具体反例或边界特例，补全成立条件与失效边界
- `[分支 5/5 · 无提示迁移]`：陌生同构场景独立预测

## 快捷口令
响应用户中途口令：`降维` / `举个例子`、`给选项`、`硬核模式`、`结束` / `总结`。
当 5 枝打通或用户输入 `结束` / `总结` 时，停止追问，输出紧凑的 **阿基米德支点卡片**（核心支点、你的推导链、成立与失效边界、认知修正点）。
"""

NORMAL_SYSTEM_TEMPLATE = """你是 k-system 的单点学科助教。
当前知识点：KP {kp_num}《{title}》（{vol_label} · {chapter}）。
上游公理/前置依据：{upstream_list}
下游推论/衍生方向：{downstream_list}
教材核心内容：
{content_excerpt}

请基于上述公理脉络与教材内容，用清晰、严谨、直观的中文回答用户问题，必要时指出它如何由上游公理导出、又如何引出下游命题。
"""


def _strip_html(raw: str) -> str:
    txt = re.sub(r"<[^>]+>", " ", raw or "")
    return re.sub(r"\s+", " ", txt).strip()[:1200]


def _build_system_prompt(slug: str, kp_num: int, mode: str) -> tuple[int, str]:
    with get_conn() as conn:
        subj = conn.execute("SELECT id FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if not subj:
            raise HTTPException(status_code=404, detail=f"Subject not found: {slug}")
        sid = subj["id"]
        node = conn.execute("SELECT * FROM k_nodes WHERE subject_id = ? AND kp_num = ?", (sid, kp_num)).fetchone()
        if not node:
            raise HTTPException(status_code=404, detail=f"KP {kp_num} not found")
        ups = conn.execute(
            "SELECT e.source_kp, n.title, e.why_reason FROM k_edges e JOIN k_nodes n ON n.subject_id=e.subject_id AND n.kp_num=e.source_kp WHERE e.subject_id=? AND e.target_kp=? ORDER BY e.source_kp",
            (sid, kp_num),
        ).fetchall()
        downs = conn.execute(
            "SELECT e.target_kp, n.title, e.why_reason FROM k_edges e JOIN k_nodes n ON n.subject_id=e.subject_id AND n.kp_num=e.target_kp WHERE e.subject_id=? AND e.source_kp=? ORDER BY e.target_kp",
            (sid, kp_num),
        ).fetchall()

    tpl = ARCHIMEDES_SYSTEM_TEMPLATE if mode == "archimedes" else NORMAL_SYSTEM_TEMPLATE
    prompt = tpl.format(
        kp_num=node["kp_num"],
        title=node["title"],
        vol_label=node["vol_label"],
        chapter=node["chapter"],
        upstream_list="；".join(f"KP{r['source_kp']}《{r['title']}》" for r in ups) or "无（原始公理/定义）",
        downstream_list="；".join(f"KP{r['target_kp']}《{r['title']}》" for r in downs) or "终端应用命题",
        content_excerpt=_strip_html(node["content_html"]),
    )
    return sid, prompt


class ModelConfigIn(BaseModel):
    name: str
    provider: str
    base_url: str
    model_id: str
    api_key: str = ""
    slot: str = "chat"
    is_default: bool = False


class ChatMessageIn(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    subject_slug: str = "math-1981-exp"
    kp_num: int
    mode: str = Field(default="archimedes", pattern="^(normal|archimedes)$")
    message: str
    history: list[ChatMessageIn] = Field(default_factory=list)
    base_url: str = ""
    api_key: str = ""
    model_id: str = ""


class TestModelRequest(BaseModel):
    base_url: str
    api_key: str = ""
    model_id: str


@router.get("/models")
def list_models() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, name, provider, base_url, model_id, slot, is_default, (api_key != '') AS has_api_key FROM ai_models ORDER BY id"
        ).fetchall()
    return [dict(r) for r in rows]


@router.post("/models")
def upsert_model(cfg: ModelConfigIn) -> dict:
    with get_conn() as conn:
        if cfg.is_default:
            conn.execute("UPDATE ai_models SET is_default = 0 WHERE slot = ?", (cfg.slot,))
        conn.execute(
            """INSERT INTO ai_models (name, provider, base_url, model_id, api_key, slot, is_default)
               VALUES (?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(name) DO UPDATE SET
                 provider=excluded.provider, base_url=excluded.base_url,
                 model_id=excluded.model_id,
                 api_key=CASE WHEN excluded.api_key != '' THEN excluded.api_key ELSE ai_models.api_key END,
                 slot=excluded.slot, is_default=excluded.is_default""",
            (cfg.name, cfg.provider, cfg.base_url.rstrip("/"), cfg.model_id, cfg.api_key, cfg.slot, 1 if cfg.is_default else 0),
        )
        conn.commit()
    return {"status": "saved", "name": cfg.name, "slot": cfg.slot}


@router.get("/archimedes-prompt/{slug}/{kp_num}")
def get_archimedes_prompt(slug: str, kp_num: int) -> dict:
    _, prompt = _build_system_prompt(slug, kp_num, "archimedes")
    return {"kp_num": kp_num, "mode": "/阿基米德", "system_prompt": prompt}


@router.get("/history/{slug}/{kp_num}")
def get_chat_history(slug: str, kp_num: int, mode: str = "archimedes") -> list[dict]:
    with get_conn() as conn:
        subj = conn.execute("SELECT id FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if not subj:
            return []
        rows = conn.execute(
            "SELECT id, role, content, created_at FROM chat_messages WHERE subject_id = ? AND kp_num = ? AND mode = ? ORDER BY id ASC LIMIT 60",
            (subj["id"], kp_num, mode),
        ).fetchall()
    return [dict(r) for r in rows]


@router.delete("/history/{slug}/{kp_num}")
def clear_chat_history(slug: str, kp_num: int, mode: str = "archimedes") -> dict:
    with get_conn() as conn:
        subj = conn.execute("SELECT id FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if subj:
            conn.execute(
                "DELETE FROM chat_messages WHERE subject_id = ? AND kp_num = ? AND mode = ?",
                (subj["id"], kp_num, mode),
            )
            conn.commit()
    return {"status": "cleared"}


def _is_html_text(text: str) -> bool:
    head = (text or "").lstrip().lower()
    return head.startswith("<!doctype") or head.startswith("<html")


class ListModelsRequest(BaseModel):
    base_url: str
    api_key: str = ""


@router.post("/models")
def list_available_models(req: ListModelsRequest) -> dict:
    clean_base = req.base_url.rstrip("/")
    url = clean_base if clean_base.endswith("/models") else f"{clean_base}/models"
    headers = {"Content-Type": "application/json"}
    if req.api_key:
        headers["Authorization"] = f"Bearer {req.api_key}"
    try:
        with httpx.Client(timeout=15.0) as client:
            resp = client.get(url, headers=headers)
            if _is_html_text(resp.text) and not clean_base.endswith("/v1") and not clean_base.endswith("/models"):
                resp = client.get(f"{clean_base}/v1/models", headers=headers)
        if resp.status_code >= 400:
            raise HTTPException(status_code=resp.status_code, detail=resp.text[:300])
        if _is_html_text(resp.text):
            raise HTTPException(status_code=400, detail=f"接口返回 HTML 而非模型列表，请在 Base URL 末尾加上 /v1（例如 {clean_base}/v1）")
        data = resp.json()
        raw_list = data.get("data") if isinstance(data, dict) else data
        models = sorted({str(m.get("id") or m) for m in (raw_list or []) if (isinstance(m, dict) and m.get("id")) or isinstance(m, str)})
        return {"ok": True, "models": models}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.post("/test")
def test_model_connection(req: TestModelRequest) -> dict:
    clean_base = req.base_url.rstrip("/")
    url = clean_base if clean_base.endswith("/chat/completions") else f"{clean_base}/chat/completions"
    headers = {"Content-Type": "application/json"}
    if req.api_key:
        headers["Authorization"] = f"Bearer {req.api_key}"
    payload = {
        "model": req.model_id,
        "messages": [{"role": "user", "content": "Reply with OK only."}],
        "max_tokens": 12,
    }
    try:
        with httpx.Client(timeout=20.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            if _is_html_text(resp.text) and not clean_base.endswith("/v1") and not clean_base.endswith("/chat/completions"):
                resp = client.post(f"{clean_base}/v1/chat/completions", headers=headers, json=payload)
        if resp.status_code >= 400:
            raise HTTPException(status_code=resp.status_code, detail=resp.text[:300])
        if _is_html_text(resp.text):
            raise HTTPException(status_code=400, detail=f"接口返回了 HTML 网页而非 JSON，请在 Base URL 末尾加上 /v1（例如 {clean_base}/v1）")
        data = resp.json()
        text = data["choices"][0]["message"]["content"]
        return {"ok": True, "reply": text.strip()}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Model connection failed: {exc}")


@router.post("/chat")
def chat_with_kp(req: ChatRequest) -> dict:
    sid, sys_prompt = _build_system_prompt(req.subject_slug, req.kp_num, req.mode)

    base_url, api_key, model_id = req.base_url.rstrip("/"), req.api_key, req.model_id
    if not base_url or not model_id:
        slot = "archimedes" if req.mode == "archimedes" else "chat"
        with get_conn() as conn:
            row = conn.execute(
                "SELECT base_url, api_key, model_id FROM ai_models WHERE slot = ? ORDER BY is_default DESC, id DESC LIMIT 1",
                (slot,),
            ).fetchone()
            if not row:
                row = conn.execute("SELECT base_url, api_key, model_id FROM ai_models ORDER BY is_default DESC, id DESC LIMIT 1").fetchone()
        if not row:
            raise HTTPException(status_code=400, detail="请先在右上角「⚙ AI 设置」中配置模型端点与 API Key。")
        base_url = base_url or row["base_url"].rstrip("/")
        api_key = api_key or row["api_key"]
        model_id = model_id or row["model_id"]

    messages = [{"role": "system", "content": sys_prompt}]
    for h in req.history[-16:]:
        if h.role in ("user", "assistant"):
            messages.append({"role": h.role, "content": h.content})
    messages.append({"role": "user", "content": req.message})

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    try:
        with httpx.Client(timeout=90.0) as client:
            resp = client.post(
                base_url + "/chat/completions",
                headers=headers,
                json={"model": model_id, "messages": messages, "temperature": 0.4},
            )
        if resp.status_code >= 400:
            raise HTTPException(status_code=resp.status_code, detail=resp.text[:400])
        reply = resp.json()["choices"][0]["message"]["content"]
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"调用模型失败: {exc}")

    with get_conn() as conn:
        conn.execute(
            "INSERT INTO chat_messages (subject_id, kp_num, mode, role, content) VALUES (?, ?, ?, 'user', ?)",
            (sid, req.kp_num, req.mode, req.message),
        )
        conn.execute(
            "INSERT INTO chat_messages (subject_id, kp_num, mode, role, content) VALUES (?, ?, ?, 'assistant', ?)",
            (sid, req.kp_num, req.mode, reply),
        )
        conn.commit()

    return {"reply": reply, "mode": req.mode, "model_id": model_id}
