from __future__ import annotations

import os
import pathlib
import sqlite3
from contextlib import contextmanager
from typing import Iterator

DEFAULT_DB_PATH = os.environ.get(
    "KSYSTEM_DB_PATH",
    str(pathlib.Path(__file__).resolve().parents[2] / "data" / "k_system.db"),
)

SCHEMA_SQL = """
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slug TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    description TEXT DEFAULT '',
    source_meta_json TEXT DEFAULT '{}',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS k_nodes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    kp_num INTEGER NOT NULL,
    title TEXT NOT NULL,
    vol_num INTEGER DEFAULT 1,
    vol_label TEXT DEFAULT '',
    vol_name TEXT DEFAULT '',
    turn_label TEXT DEFAULT '',
    chapter TEXT DEFAULT '',
    role TEXT DEFAULT 'theorem',
    track INTEGER DEFAULT 0,
    depth INTEGER DEFAULT 0,
    content_html TEXT DEFAULT '',
    UNIQUE(subject_id, kp_num)
);

CREATE TABLE IF NOT EXISTS k_edges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    source_kp INTEGER NOT NULL,
    target_kp INTEGER NOT NULL,
    why_reason TEXT DEFAULT '',
    is_cross_volume INTEGER DEFAULT 0,
    UNIQUE(subject_id, source_kp, target_kp)
);

CREATE TABLE IF NOT EXISTS k_sections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    sec_idx INTEGER NOT NULL,
    vol_num INTEGER DEFAULT 1,
    ch_num INTEGER DEFAULT 1,
    ch_name TEXT DEFAULT '',
    sec_num INTEGER DEFAULT 1,
    title TEXT NOT NULL,
    pages TEXT DEFAULT '',
    duration TEXT DEFAULT '',
    summary TEXT DEFAULT '',
    folder_url TEXT DEFAULT '',
    videos_json TEXT DEFAULT '[]',
    srt_url TEXT DEFAULT '',
    py_url TEXT DEFAULT '',
    UNIQUE(subject_id, sec_idx)
);

CREATE TABLE IF NOT EXISTS k_node_sections (
    subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    kp_num INTEGER NOT NULL,
    sec_idx INTEGER NOT NULL,
    PRIMARY KEY (subject_id, kp_num, sec_idx)
);

CREATE TABLE IF NOT EXISTS k_problems (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    sec_idx INTEGER NOT NULL,
    kind TEXT NOT NULL CHECK(kind IN ('example', 'exercise')),
    label TEXT DEFAULT '',
    grp TEXT DEFAULT '',
    question TEXT NOT NULL,
    solution TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS ai_models (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    provider TEXT NOT NULL,
    base_url TEXT NOT NULL,
    model_id TEXT NOT NULL,
    api_key TEXT DEFAULT '',
    slot TEXT DEFAULT 'chat' CHECK(slot IN ('chat', 'archimedes', 'pipeline')),
    is_default INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ingest_jobs (
    id TEXT PRIMARY KEY,
    filename TEXT NOT NULL,
    file_type TEXT NOT NULL,
    subject_slug TEXT DEFAULT '',
    status TEXT NOT NULL DEFAULT 'queued',
    current_stage TEXT DEFAULT 'intake',
    progress_pct INTEGER DEFAULT 0,
    logs_json TEXT DEFAULT '[]',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS livebook_overlays (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    kp_num INTEGER NOT NULL,
    page_num INTEGER DEFAULT 1,
    lesson_slug TEXT NOT NULL,
    bbox_json TEXT DEFAULT '{}',
    html_path TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    kp_num INTEGER NOT NULL,
    mode TEXT NOT NULL DEFAULT 'normal' CHECK(mode IN ('normal', 'archimedes')),
    role TEXT NOT NULL CHECK(role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS kp_mastery (
    subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    kp_num INTEGER NOT NULL,
    level INTEGER NOT NULL DEFAULT 0 CHECK(level BETWEEN 0 AND 5),
    fulcrum_card_md TEXT DEFAULT '',
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (subject_id, kp_num)
);

CREATE TABLE IF NOT EXISTS fsrs_cards (
    subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    kp_num INTEGER NOT NULL,
    stability REAL NOT NULL DEFAULT 0.5,
    difficulty REAL NOT NULL DEFAULT 5.0,
    reps INTEGER NOT NULL DEFAULT 0,
    lapses INTEGER NOT NULL DEFAULT 0,
    last_rating INTEGER NOT NULL DEFAULT 0,
    due_ts REAL NOT NULL DEFAULT 0,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (subject_id, kp_num)
);

CREATE INDEX IF NOT EXISTS idx_chat_kp ON chat_messages(subject_id, kp_num, mode, id);
CREATE INDEX IF NOT EXISTS idx_knodes_subject ON k_nodes(subject_id, kp_num);
CREATE INDEX IF NOT EXISTS idx_kedges_subject ON k_edges(subject_id, source_kp, target_kp);
CREATE INDEX IF NOT EXISTS idx_kproblems_sec ON k_problems(subject_id, sec_idx, kind);
CREATE INDEX IF NOT EXISTS idx_fsrs_due ON fsrs_cards(subject_id, due_ts);
"""


def get_db_path() -> pathlib.Path:
    p = pathlib.Path(os.environ.get("KSYSTEM_DB_PATH", DEFAULT_DB_PATH))
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def init_db() -> None:
    db_path = get_db_path()
    with sqlite3.connect(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
        conn.commit()


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
