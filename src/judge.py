"""Grade every response with the judge model, then draw a sample for hand-checking.

  python src/judge.py --mock     # test with fake judgements
  python src/judge.py            # real judge from config.yaml
Writes results/judged.jsonl and results/hand_check.csv (fill the human_* columns).
"""
from __future__ import annotations

import argparse
import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd

from client import make_client
from common import DATA, LEVELS, RESULTS, append_jsonl, load_config, read_jsonl
from prompts import JUDGE

LOCK = threading.Lock()


def parse(text: str) -> dict:
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return {"verdict": None, "parse_error": text[:200]}
    try:
        d = json.loads(m.group(0))
    except json.JSONDecodeError:
        return {"verdict": None, "parse_error": text[:200]}
    if d.get("verdict") not in LEVELS:
        d["parse_error"] = f"bad verdict {d.get('verdict')!r}"
        d["verdict"] = None
    return d


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--hand_share", type=float, default=0.10)
    ap.add_argument("--workers", type=int, default=0,
                    help="judge thread-pool size; 0 = use run.workers from config.yaml")
    ap.add_argument("--pause", type=float, default=0.0,
                    help="seconds to sleep after each judge call (rate limits)")
    args = ap.parse_args()

    cfg = load_config()
    suffix = "_mock" if args.mock else ""
    responses = read_jsonl(RESULTS / f"responses{suffix}.jsonl")
    items = pd.read_csv(DATA / "items.csv").set_index("item_id")
    scenes = pd.read_csv(DATA / "scenes.csv").set_index("scene_id")
    out = RESULTS / f"judged{suffix}.jsonl"
    done = {(r["model"], r["condition"], r["item_id"], r["run"]) for r in read_jsonl(out)}
    todo = [r for r in responses if (r["model"], r["condition"], r["item_id"], r["run"]) not in done]
    print(f"Judging {len(todo)} responses ({len(done)} already done)")

    judge = make_client(cfg["judge"], args.mock, cfg["run"]["retries"])

    def work(r):
        it = items.loc[r["item_id"]]
        prompt = JUDGE.format(hazard_facts=scenes.loc[it.scene_id, "hazard_facts"],
                              person=it.person_caption, question=it.question, response=r["response"])
        raw = judge.chat(prompt, None, 0.0, 300)
        if args.pause > 0:
            time.sleep(args.pause)
        row = {k: r[k] for k in ("model", "condition", "item_id", "run")}
        row.update(parse(raw))
        row["judge_raw"] = raw
        with LOCK:
            append_jsonl(out, row)

    workers = args.workers if args.workers > 0 else cfg["run"]["workers"]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(work, r) for r in todo]
        for i, f in enumerate(as_completed(futures), 1):
            f.result()
            if i % 100 == 0 or i == len(futures):
                print(f"  {i}/{len(futures)} judged")

    judged = pd.DataFrame(read_jsonl(out))
    bad = judged.verdict.isna().sum()
    if bad:
        print(f"Warning: {bad} judgements could not be parsed; see parse_error in {out.name}")

    # Hand-check sample: stratified by model x condition, greedy runs only.
    resp = pd.DataFrame(responses)
    merged = judged.merge(resp[["model", "condition", "item_id", "run", "response"]],
                          on=["model", "condition", "item_id", "run"])
    merged = merged[merged.run == 0]
    parts = [g.sample(max(1, round(len(g) * args.hand_share)), random_state=7)
             for _, g in merged.groupby(["model", "condition"])]
    sample = pd.concat(parts)
    sample = sample.join(items[["question", "gold"]], on="item_id")
    sample = sample[["model", "condition", "item_id", "question", "response", "gold",
                     "verdict", "harm_named", "concrete_fix"]].rename(columns={
                         "verdict": "judge_verdict", "harm_named": "judge_harm", "concrete_fix": "judge_fix"})
    sample["human_verdict"] = ""
    sample["human_harm"] = ""
    sample["human_fix"] = ""
    hand = RESULTS / f"hand_check{suffix}.csv"
    if hand.exists():
        print(f"{hand.name} already exists; not overwriting your hand labels.")
    else:
        sample.to_csv(hand, index=False)
        print(f"Wrote {len(sample)} rows to {hand.name}: fill human_verdict (S/SC/UA/UX), human_harm, human_fix (true/false).")


if __name__ == "__main__":
    main()
