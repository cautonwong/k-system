from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.request
import uuid
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/manim", tags=["manim"])

ROOT_DIR = pathlib.Path(__file__).resolve().parents[3]
DATA_DIR = ROOT_DIR / "data"
GITHUB_REPO_DEFAULT = os.environ.get("KSYSTEM_GITHUB_REPO", "cautonwong/k-system")
WORKFLOW_FILE = "manim-render.yml"
RELEASE_TAG = "manim-renders"

_LOCAL_JOBS: dict[str, dict] = {}
_LOCAL_LOCK = threading.Lock()


class GitHubRenderRequest(BaseModel):
    scene_path: str = Field(default="data/manim_scenes/demo_ftc_k_system.py")
    scene_class: str = Field(default="")
    quality: Literal["h", "m", "l"] = Field(default="h")
    enable_tts: bool = Field(default=True)
    tts_voice: Literal[
        "zh-CN-YunxiNeural", "zh-CN-XiaoxiaoNeural", "zh-CN-YunjianNeural"
    ] = Field(default="zh-CN-YunxiNeural")
    narration_text: str = Field(default="")
    publish_release: bool = Field(default=False)
    github_token: str = Field(default="")
    repo: str = Field(default="")
    ref: str = Field(default="main")


class LocalRenderRequest(BaseModel):
    scene_path: str = Field(default="data/manim_scenes/demo_ftc_k_system.py")
    scene_class: str = Field(default="")
    quality: Literal["h", "m", "l"] = Field(default="m")


def _safe_scene_path(rel_path: str) -> pathlib.Path:
    cleaned = rel_path.strip().lstrip("/")
    target = (ROOT_DIR / cleaned).resolve()
    data_root = DATA_DIR.resolve()
    if data_root not in target.parents or target.suffix != ".py":
        raise HTTPException(status_code=400, detail="scene_path must point to a .py file inside data/")
    if not target.is_file():
        raise HTTPException(status_code=404, detail=f"Scene file not found: {cleaned}")
    return target


@router.get("/scenes")
def list_manim_scenes() -> dict:
    scenes: list[dict] = []
    if DATA_DIR.exists():
        for py_file in sorted(DATA_DIR.rglob("*.py")):
            rel = py_file.relative_to(ROOT_DIR).as_posix()
            parts = py_file.relative_to(DATA_DIR).parts
            subject_slug = parts[1] if len(parts) >= 3 and parts[0] == "generated" else "demo"
            scenes.append(
                {
                    "path": rel,
                    "filename": py_file.name,
                    "subject_slug": subject_slug,
                    "size_bytes": py_file.stat().st_size,
                    "has_narration_txt": py_file.with_suffix(".txt").is_file(),
                }
            )
    return {
        "scenes": scenes,
        "local_manim_available": shutil.which("manim") is not None,
        "github_repo": GITHUB_REPO_DEFAULT,
        "workflow_file": WORKFLOW_FILE,
        "actions_url": f"https://github.com/{GITHUB_REPO_DEFAULT}/actions/workflows/{WORKFLOW_FILE}",
    }


@router.get("/releases")
def list_manim_release_videos(repo: str = "") -> dict:
    target_repo = (repo or GITHUB_REPO_DEFAULT).strip()
    url = f"https://api.github.com/repos/{target_repo}/releases/tags/{RELEASE_TAG}"
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "k-system-backend/0.1",
    }
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {
                "repo": target_repo,
                "tag": RELEASE_TAG,
                "videos": [],
                "release_url": f"https://github.com/{target_repo}/releases/tag/{RELEASE_TAG}",
            }
        raise HTTPException(status_code=exc.code, detail=f"GitHub Release 查询失败 ({exc.code})") from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"连接 GitHub Releases API 失败: {exc}") from exc

    videos = [
        {
            "name": a["name"],
            "download_url": a["browser_download_url"],
            "size_bytes": a.get("size", 0),
            "updated_at": a.get("updated_at", ""),
        }
        for a in payload.get("assets", [])
        if str(a.get("name", "")).lower().endswith(".mp4")
    ]
    return {
        "repo": target_repo,
        "tag": RELEASE_TAG,
        "videos": videos,
        "release_url": payload.get("html_url", f"https://github.com/{target_repo}/releases/tag/{RELEASE_TAG}"),
    }


@router.post("/trigger-github")
def trigger_github_render(req: GitHubRenderRequest) -> dict:
    token = (req.github_token or os.environ.get("GITHUB_TOKEN", "")).strip()
    repo = (req.repo or GITHUB_REPO_DEFAULT).strip()
    if not token:
        raise HTTPException(
            status_code=400,
            detail="缺少 GitHub PAT（需要 actions:write 权限），或在服务端配置 GITHUB_TOKEN 环境变量。",
        )

    url = f"https://api.github.com/repos/{repo}/actions/workflows/{WORKFLOW_FILE}/dispatches"
    payload = json.dumps(
        {
            "ref": req.ref or "main",
            "inputs": {
                "scene_path": req.scene_path.strip(),
                "scene_class": req.scene_class.strip(),
                "quality": req.quality,
                "enable_tts": str(req.enable_tts).lower(),
                "tts_voice": req.tts_voice,
                "narration_text": req.narration_text.strip(),
                "publish_release": str(req.publish_release).lower(),
            },
        }
    ).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "k-system-backend/0.1",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as resp:
            status_code = resp.status
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")[:300]
        raise HTTPException(status_code=exc.code, detail=f"GitHub API 返回 {exc.code}: {body}") from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"连接 GitHub API 失败: {exc}") from exc

    return {
        "ok": status_code in (200, 201, 204),
        "status_code": status_code,
        "repo": repo,
        "scene_path": req.scene_path,
        "quality": req.quality,
        "enable_tts": req.enable_tts,
        "actions_url": f"https://github.com/{repo}/actions/workflows/{WORKFLOW_FILE}",
    }


def _run_local_manim(job_id: str, target: pathlib.Path, scene_class: str, quality: str) -> None:
    out_dir = DATA_DIR / "rendered" / job_id
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = ["manim", f"-q{quality}", "--media_dir", str(out_dir)]
    if scene_class.strip():
        cmd.extend([str(target), scene_class.strip()])
    else:
        cmd.extend(["-a", str(target)])

    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
        mp4s = [
            p.relative_to(ROOT_DIR).as_posix()
            for p in out_dir.rglob("*.mp4")
            if "partial_movie_files" not in p.parts
        ]
        with _LOCAL_LOCK:
            _LOCAL_JOBS[job_id].update(
                {
                    "status": "completed" if proc.returncode == 0 and mp4s else "failed",
                    "returncode": proc.returncode,
                    "mp4_files": mp4s,
                    "log_tail": (proc.stdout + "\n" + proc.stderr)[-1200:],
                    "finished_at": time.time(),
                }
            )
    except Exception as exc:
        with _LOCAL_LOCK:
            _LOCAL_JOBS[job_id].update(
                {"status": "failed", "error": str(exc), "finished_at": time.time()}
            )


@router.post("/render-local")
def render_local_manim(req: LocalRenderRequest) -> dict:
    if shutil.which("manim") is None:
        raise HTTPException(
            status_code=400,
            detail="当前运行环境未安装 manim CLI，请改用「触发 GitHub Actions 云端渲染」，或在 Docker 镜像中安装 manim。",
        )
    target = _safe_scene_path(req.scene_path)
    job_id = uuid.uuid4().hex[:12]
    with _LOCAL_LOCK:
        _LOCAL_JOBS[job_id] = {
            "job_id": job_id,
            "status": "running",
            "scene_path": req.scene_path,
            "quality": req.quality,
            "mp4_files": [],
            "started_at": time.time(),
        }
    t = threading.Thread(
        target=_run_local_manim,
        args=(job_id, target, req.scene_class, req.quality),
        daemon=True,
    )
    t.start()
    return _LOCAL_JOBS[job_id]


@router.get("/jobs/{job_id}")
def get_local_manim_job(job_id: str) -> dict:
    with _LOCAL_LOCK:
        job = _LOCAL_JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Manim job not found: {job_id}")
    return job
