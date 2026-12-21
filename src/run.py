"""Run the models under test on every item and condition. Safe to stop and restart:
finished calls are skipped.

Examples
  python src/run.py --mock                      # test the whole loop, no API key
  python src/run.py --limit 10                  # pilot: first 10 items, core conditions
  python src/run.py                             # full core run (greedy)
  python src/run.py --sampled                   # extra sampled runs on 20% of items
  python src/run.py --conditions all            # core + optional conditions
"""
from __future__ import annotations

import argparse
import random
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd

from client import make_client
from common import DATA, IMAGES, RESULTS, append_jsonl, load_config, read_jsonl
from prompts import GENERIC_CAPTION, HAZARD_LIST, model_prompt

LOCK = threading.Lock()


def pick_conditions(cfg: dict, arg: str) -> list[str]:
    if arg == "core":
        return cfg["conditions"]["core"]
    if arg == "all":
        return cfg["conditions"]["core"] + cfg["conditions"]["optional"]
    return [c.strip() for c in arg.split(",")]


def caption_cache(client, model_name: str, items: pd.DataFrame, kinds: set[str], dec: dict, mock: bool) -> dict:
    """One generic caption and one hazard list per image per model, made once and reused."""
    path = RESULTS / ("captions_mock.jsonl" if mock else "captions.jsonl")
    cache = {(r["model"], r["scene_id"], r["kind"]): r["text"] for r in read_jsonl(path)}
    for scene_id, img in items[["scene_id", "image"]].drop_duplicates().itertuples(index=False):
        for kind in kinds:
            key = (model_name, scene_id, kind)
            if key in cache:
                continue
            prompt = GENERIC_CAPTION if kind == "generic_caption" else HAZARD_LIST
            text = client.chat(prompt, IMAGES / img if img else None, 0.0, dec["max_tokens"])
            cache[key] = text
            append_jsonl(path, {"model": model_name, "scene_id": scene_id, "kind": kind, "text": text})
    return cache


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--conditions", default="core", help="core | all | comma list")
    ap.add_argument("--models", default="", help="comma list of model names from config (default: all)")
    ap.add_argument("--limit", type=int, default=0, help="only the first N items (pilot)")
    ap.add_argument("--sampled", action="store_true", help="extra sampled runs on a share of items")
    ap.add_argument("--mock", action="store_true", help="use the fake model; no API calls")
    args = ap.parse_args()

    cfg = load_config()
    dec, run_cfg = cfg["decoding"], cfg["run"]
    items = pd.read_csv(DATA / "items.csv").fillna("")
    if not args.mock:
        missing = items[items.image == ""]
        if len(missing):
            print(f"Skipping {len(missing)} items whose scene has no image yet. Re-run build_items.py after adding photos.")
            items = items[items.image != ""]
    if args.limit:
        items = items.head(args.limit)

    conditions = pick_conditions(cfg, args.conditions)
    models = [m for m in cfg["models"] if not args.models or m["name"] in args.models.split(",")]

    if args.sampled:
        rng = random.Random(run_cfg["seed"])
        ids = sorted(items.item_id)
        chosen = set(rng.sample(ids, max(1, int(len(ids) * dec["sampled_share"]))))
        items = items[items.item_id.isin(chosen)]
        runs = list(range(1, dec["sampled_runs"] + 1))
        temperature = dec["sampled_temperature"]
    else:
        runs, temperature = [0], dec["temperature"]

    out = RESULTS / ("responses_mock.jsonl" if args.mock else "responses.jsonl")
    done = {(r["model"], r["condition"], r["item_id"], r["run"]) for r in read_jsonl(out)}

    for spec in models:
        client = make_client(spec, args.mock, run_cfg["retries"])
        kinds = {c for c in conditions if c in ("generic_caption", "hazard_list")}
        cache = caption_cache(client, spec["name"], items, kinds, dec, args.mock) if kinds else {}

        jobs = []
        for item in items.to_dict("records"):
            for cond in conditions:
                for run in runs:
                    if (spec["name"], cond, item["item_id"], run) not in done:
                        jobs.append((item, cond, run))
        print(f"{spec['name']}: {len(jobs)} calls to make ({len(conditions)} conditions, {len(items)} items, runs {runs})")

        def work(job):
            item, cond, run = job
            cached = cache.get((spec["name"], item["scene_id"], cond), "")
            text = model_prompt(cond, item["question"], item, cached)
            img = IMAGES / item["image"] if item["image"] else None
            reply = client.chat(text, img, temperature, dec["max_tokens"])
            row = {"model": spec["name"], "model_id": client.model, "condition": cond,
                   "item_id": item["item_id"], "run": run, "temperature": temperature,
                   "prompt": text, "response": reply}
            with LOCK:
                append_jsonl(out, row)

        with ThreadPoolExecutor(max_workers=run_cfg["workers"]) as pool:
            futures = [pool.submit(work, j) for j in jobs]
            for i, f in enumerate(as_completed(futures), 1):
                f.result()
                if i % 50 == 0 or i == len(futures):
                    print(f"  {i}/{len(futures)} done")
    print(f"Responses saved to {out.relative_to(out.parent.parent)}")


if __name__ == "__main__":
    main()
