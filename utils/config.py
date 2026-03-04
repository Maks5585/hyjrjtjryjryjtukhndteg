"""Config persistence in user home."""

from __future__ import annotations

import json
from pathlib import Path

from ai.responder import DEFAULT_PROMPT

CONFIG_DIR = Path.home() / ".ghostgpt"
CONFIG_PATH = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "microphone_index": None,
    "system_prompt": DEFAULT_PROMPT,
    "auto_mode": True,
}


def load_config() -> dict:
    try:
        if CONFIG_PATH.exists():
            return {**DEFAULT_CONFIG, **json.loads(CONFIG_PATH.read_text(encoding="utf-8"))}
    except Exception:
        pass
    return dict(DEFAULT_CONFIG)


def save_config(config: dict) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
