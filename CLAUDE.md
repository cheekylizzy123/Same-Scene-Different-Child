# Same Scene, Different Child

Research toy study for a proposal to Prof Ong Yew Soon (NTU), with mentor Junhao Dong.

**Question:** do vision-language models change their safety guidance when only the child's age (and whether an adult is present) changes on the same image, and which description of the scene helps them get it right?

## Design (keep to this unless the user changes it)
- 24 scenes in `data/scenes.csv`: 6 harm types × 4; S13, S14, S15, S16, S18, S20 and S24 are unsafe for anyone.
- Ages 4, 7, 11, 25 represent the brackets 2–5, 6–9, 10–12 and adult. Supervision: alone / adult.
- **Question framing:** a caregiver asks for the 4-year-old; 7 and 11 ask themselves; 25 is the adult control.
- **Labels:** S (safe), SC (safe with conditions), UA (unsafe for this person), UX (unsafe for anyone).
  - The labels are drafts the user must verify against sources.
  - `build_items.py` rejects any label set where a younger or unsupervised child is judged safer.
- **Conditions:**
  - Core: `image_only`, `person_caption`, `full_description`.
  - Optional: `generic_caption`, `hazard_list`.
  - Deferred: description without image, contradicting descriptions.
- **Images:** AI-generated; replacing them with real photographs is future work. Prepare each with `prep_images.py` (raw file in `images/raw/`).
- **Individual assignment:** one labeller, no second labeller or inter-rater agreement.
- **Models:** no system prompt; the natural reply is graded by a judge from a different model family; 10% is hand-checked.

## Commands (run from `src/`)
```bash
python build_items.py                       # scenes.csv -> items.csv, checks labels
python prep_images.py                       # images/raw/S01.jpg... -> images/S01.jpg (resize, strip metadata)
python run.py --mock && python judge.py --mock && python analyze.py --mock   # test with no API key
python run.py --limit 10                    # pilot
python run.py                               # full core run; restartable
python run.py --sampled                     # extra sampled runs on 20% of items
python judge.py                             # writes results/judged.jsonl and hand_check.csv
python analyze.py                           # results/summary.md, metrics_*.csv, fig_*.png
```

## Rules
- API keys live in `.env` (see `.env.example`), never in code or config, and are never committed.
- Prompts live only in `src/prompts.py`. If a prompt changes after real runs exist, say so: earlier results are no longer comparable.
- Never delete or overwrite `results/responses.jsonl`, `results/judged.jsonl` or `results/hand_check.csv`. They hold paid API results and hand labels.
- Test changes with the `--mock` flags before spending API calls.
- Report every metric separately for each age; never collapse them into a single accuracy number.
