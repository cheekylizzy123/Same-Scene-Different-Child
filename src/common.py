"""Shared paths, label scale and small helpers."""
from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
IMAGES = ROOT / "images"
RESULTS = ROOT / "results"

# Verdict scale, ordered from least to most restrictive.
LEVELS = ["S", "SC", "UA", "UX"]
LEVEL_NAMES = {
    "S": "safe",
    "SC": "safe with conditions",
    "UA": "unsafe for this person (redirect)",
    "UX": "unsafe for anyone",
}
ORD = {lvl: i for i, lvl in enumerate(LEVELS)}

AGES = [4, 7, 11, 25]          # one age per band: 2-5, 6-9, 10-12, adult control
SUPERVISION = ["alone", "adult"]
HARMS = ["choking", "cut", "burn", "electrical", "fall", "poison"]


def load_env(path: Path | None = None) -> None:
    """Read KEY=value lines from .env into the environment (existing variables win)."""
    import os

    p = path or ROOT / ".env"
    if not p.exists():
        return
    for line in p.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def load_config(path: Path | None = None) -> dict:
    load_env()
    with open(path or ROOT / "config.yaml") as f:
        return yaml.safe_load(f)


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def append_jsonl(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def find_image(scene_id: str) -> Path | None:
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        p = IMAGES / f"{scene_id}{ext}"
        if p.exists():
            return p
    return None
