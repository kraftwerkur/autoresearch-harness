# sy-prompt-research

Improve the quality of Spread-Yeet LLM prompts for data enrichment, chart selection, insights, and SQL generation

## Setup

To set up a new experiment run:

1. **Agree on a run tag**: propose a tag based on today's date (e.g. `mar22`). The branch `research/mar22` must not already exist.
2. **Create the branch**: `git checkout -b research/<tag>` from current main/master.
3. **Read the in-scope files**: The repo is small. Read these files for full context:
   - `evaluate.py` — read-only, do not modify.
   - `prompts.py` — **the file you modify**.
4. **Verify setup**: Run `python evaluate.py` once to confirm everything works.
5. **Initialize results.tsv**: Create `results.tsv` with the header row if it doesn't exist.
6. **Confirm and go**: Confirm setup looks good.

Once you get confirmation, kick off the experimentation.

## Experimentation

Each experiment runs on this machine. The evaluation runs for a **fixed time budget of 120 seconds** (wall clock).

**What you CAN modify:**
- `prompts.py` — everything is fair game.

**What you CANNOT modify:**
- Do not modify `evaluate.py`.
- Do not install new packages or add dependencies.
- Do not modify the evaluation harness.

**The goal: Get the highest quality_score.**



**The first run**: Always establish the baseline first — run the evaluation as-is before making any changes.

## Running an experiment

```bash
python evaluate.py > run.log 2>&1
```

Extract the key metric:
```bash
grep "^quality_score:" run.log
```

## Output format

The evaluation script should print results in this format:
```
---
quality_score:         <value>
elapsed_seconds:  <value>
```

## Logging results

Log every experiment to `results.tsv` (tab-separated).

Header and columns:
```
commit	quality_score	status	description
```

- commit: git short hash (7 chars)
- quality_score: the value achieved (use 0 for crashes)
- status: `keep`, `discard`, or `crash`
- description: short text of what was tried

Example:
```
commit	quality_score	status	description
a1b2c3d	0.850000	keep	baseline
b2c3d4e	0.892000	keep	adjusted learning rate
c3d4e5f	0.830000	discard	tried alternative approach
d4e5f6g	0	crash	OOM on larger batch
```

## The experiment loop

The experiment runs on a dedicated branch (e.g. `research/mar22`).

LOOP FOREVER:

1. Look at git state: current branch/commit
2. Modify `prompts.py` with an experimental idea
3. git commit
4. Run: `python evaluate.py > run.log 2>&1`
5. Read results: `grep "^quality_score:" run.log`
6. If grep is empty, the run crashed. Run `tail -n 50 run.log` for the traceback. Attempt a fix — if it fails after a few tries, move on.
7. Record in results.tsv (do NOT commit results.tsv)
8. If quality_score improved (higher is better), keep the commit and advance
9. If quality_score is equal or worse, `git reset --hard` back to the previous good commit

You are a completely autonomous researcher. If improvements work, keep them. If not, discard and try something new.

**Timeout**: If a run exceeds 240 seconds, kill it and treat as failure.

**Crashes**: Use judgment — fix typos/imports and re-run. If the idea is fundamentally broken, log crash and move on.

**NEVER STOP**: Once the loop begins, do NOT pause to ask the human. They may be away. Continue working indefinitely until manually stopped. If you run out of ideas, think harder — re-read files, try combining near-misses, try more radical changes. The loop runs until interrupted.


