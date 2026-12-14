from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..db import get_conn

router = APIRouter(prefix="/api/ai", tags=["ai"])

ARCHIMEDES_SYSTEM_TEMPLATE = """你是 k-system 的 `/阿基米德` 深度提问导师（改造自 /grill-me）。
当前锚定知识点：KP {kp_num}《{title}》（{vol_label} · {chapter}）。
上游公理/前置依据：{upstream_list}
下游推论/衍生方向：{downstream_list}

严格遵守以下协议：
1. 每轮只提 1 个精准问题，绝不一次抛出多个问题或直接剧透完整推导。
2. 从零黑话的日常直觉/具体例子起步，沿着真实前置依赖树步步追问。
3. 当用户连续 2 次卡壳时触发最小脚手架提示（绝不直接给最终结论）。
4. 通过极限逼近与反例归谬，引导用户自己说出该知识点的底层机制与失效边界。
"""


class ModelConfigIn(BaseModel):
    name: str
    provider: str
    base_url: str
    model_id: str
    api_key: str = ""
    slot: str = "chat"
    is_default: bool = False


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
                 model_id=excluded.model_id, api_key=excluded.api_key,
                 slot=excluded.slot, is_default=excluded.is_default""",
            (cfg.name, cfg.provider, cfg.base_url, cfg.model_id, cfg.api_key, cfg.slot, 1 if cfg.is_default else 0),
        )
        conn.commit()
    return {"status": "saved", "name": cfg.name, "slot": cfg.slot}


@router.get("/archimedes-prompt/{slug}/{kp_num}")
def get_archimedes_prompt(slug: str, kp_num: int) -> dict:
    with get_conn() as conn:
        subj = conn.execute("SELECT id FROM subjects WHERE slug = ?", (slug,)).fetchone()
        if not subj:
            raise HTTPException(status_code=404, detail="Subject not found")
        sid = subj["id"]
        node = conn.execute("SELECT * FROM k_nodes WHERE subject_id = ? AND kp_num = ?", (sid, kp_num)).fetchone()
        if not node:
            raise HTTPException(status_code=404, detail="KP not found")
        ups = conn.execute(
            "SELECT e.source_kp, n.title FROM k_edges e JOIN k_nodes n ON n.subject_id=e.subject_id AND n.kp_num=e.source_kp WHERE e.subject_id=? AND e.target_kp=?",
            (sid, kp_num),
        ).fetchall()
        downs = conn.execute(
            "SELECT e.target_kp, n.title FROM k_edges e JOIN k_nodes n ON n.subject_id=e.subject_id AND n.kp_num=e.target_kp WHERE e.subject_id=? AND e.source_kp=?",
            (sid, kp_num),
        ).fetchall()

    prompt = ARCHIMEDES_SYSTEM_TEMPLATE.format(
        kp_num=node["kp_num"],
        title=node["title"],
        vol_label=node["vol_label"],
        chapter=node["chapter"],
        upstream_list="、".join(f"KP{r['source_kp']}({r['title']})" for r in ups) or "无（原始公理）",
        downstream_list="、".join(f"KP{r['target_kp']}({r['title']})" for r in downs) or "终端命题",
    )
    return {"kp_num": kp_num, "mode": "/阿基米德", "system_prompt": prompt}
