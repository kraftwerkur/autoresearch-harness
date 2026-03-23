#!/usr/bin/env python3
"""
autoresearch-harness — Domain-agnostic autonomous research scaffolding.

Usage:
    python harness.py init <name> [options]      # Scaffold a new research project
    python harness.py init --config research.yaml # Scaffold from config file
    python harness.py run <project-dir>           # Run a single experiment (used by agent)
    python harness.py status <project-dir>        # Show experiment history
"""

import argparse
import os
import sys
import subprocess
import time
import json
import csv
from pathlib import Path
from datetime import datetime

# ─── Templates ─────────────────────────────────────────────────────────────

PROGRAM_MD_TEMPLATE = """# {name}

{goal}

## Setup

To set up a new experiment run:

1. **Agree on a run tag**: propose a tag based on today's date (e.g. `{date_tag}`). The branch `research/{date_tag}` must not already exist.
2. **Create the branch**: `git checkout -b research/<tag>` from current main/master.
3. **Read the in-scope files**: The repo is small. Read these files for full context:
{readonly_file_list}
{mutable_file_list}
4. **Verify setup**: Run `{eval_command}` once to confirm everything works.
5. **Initialize results.tsv**: Create `results.tsv` with the header row if it doesn't exist.
6. **Confirm and go**: Confirm setup looks good.

Once you get confirmation, kick off the experimentation.

## Experimentation

Each experiment runs on this machine. The evaluation runs for a **fixed time budget of {time_budget} seconds** (wall clock).

**What you CAN modify:**
{mutable_list_formatted}

**What you CANNOT modify:**
{readonly_list_formatted}
- Do not install new packages or add dependencies.
- Do not modify the evaluation harness.

**The goal: {metric_goal}.**

{constraints_section}

**The first run**: Always establish the baseline first — run the evaluation as-is before making any changes.

## Running an experiment

```bash
{run_command}
```

Extract the key metric:
```bash
grep "^{metric}:" run.log
```

## Output format

The evaluation script should print results in this format:
```
---
{metric}:         <value>
{secondary_metrics_example}elapsed_seconds:  <value>
```

## Logging results

Log every experiment to `results.tsv` (tab-separated).

Header and columns:
```
commit\t{metric}\tstatus\tdescription
```

- commit: git short hash (7 chars)
- {metric}: the value achieved (use 0 for crashes)
- status: `keep`, `discard`, or `crash`
- description: short text of what was tried

Example:
```
commit\t{metric}\tstatus\tdescription
a1b2c3d\t{example_baseline}\tkeep\tbaseline
b2c3d4e\t{example_improved}\tkeep\tadjusted learning rate
c3d4e5f\t{example_worse}\tdiscard\ttried alternative approach
d4e5f6g\t0\tcrash\tOOM on larger batch
```

## The experiment loop

The experiment runs on a dedicated branch (e.g. `research/{date_tag}`).

LOOP FOREVER:

1. Look at git state: current branch/commit
2. Modify {mutable_files_short} with an experimental idea
3. git commit
4. Run: `{run_command}`
5. Read results: `grep "^{metric}:" run.log`
6. If grep is empty, the run crashed. Run `tail -n 50 run.log` for the traceback. Attempt a fix — if it fails after a few tries, move on.
7. Record in results.tsv (do NOT commit results.tsv)
8. If {metric} {improved_word} ({direction} is better), keep the commit and advance
9. If {metric} is equal or worse, `git reset --hard` back to the previous good commit

You are a completely autonomous researcher. If improvements work, keep them. If not, discard and try something new.

**Timeout**: If a run exceeds {timeout_kill} seconds, kill it and treat as failure.

**Crashes**: Use judgment — fix typos/imports and re-run. If the idea is fundamentally broken, log crash and move on.

**NEVER STOP**: Once the loop begins, do NOT pause to ask the human. They may be away. Continue working indefinitely until manually stopped. If you run out of ideas, think harder — re-read files, try combining near-misses, try more radical changes. The loop runs until interrupted.

{extra_instructions}
"""

EVALUATE_PY_TEMPLATE = '''#!/usr/bin/env python3
"""
Evaluation script for {name}.

This script runs the evaluation and prints results in a standard format.
The agent cannot modify this file.

Customize this for your domain:
1. Import/run your subject
2. Measure the metric
3. Print results in the format below
"""

import time
import sys

def evaluate():
    """
    Replace this with your actual evaluation logic.

    Should return a dict with at least:
        - "{metric}": <float>  (the primary metric)
        - any secondary metrics you want to track
    """
    start = time.time()

    # ─── YOUR EVALUATION LOGIC HERE ─────────────────────────
    # Example:
    # from subject import run_experiment
    # result = run_experiment()
    # metric_value = result["{metric}"]

    metric_value = 0.0  # REPLACE THIS

    # ────────────────────────────────────────────────────────

    elapsed = time.time() - start

    return {{
        "{metric}": metric_value,
        "elapsed_seconds": round(elapsed, 1),
    }}


if __name__ == "__main__":
    results = evaluate()

    print("---")
    for key, value in results.items():
        if isinstance(value, float):
            print(f"{{key}}:{{value:>16.6f}}")
        else:
            print(f"{{key}}:{{str(value):>16}}")
'''

RESULTS_TSV_HEADER = "commit\t{metric}\tstatus\tdescription\n"

RESEARCH_YAML_TEMPLATE = """# Research project configuration
# See README.md for full documentation

name: {name}
goal: "{goal}"
metric: {metric}
direction: {direction}
time_budget: {time_budget}

mutable_files:
  - subject.py

readonly_files:
  - evaluate.py

eval_command: "python evaluate.py"

constraints:
  - "Do not modify evaluate.py"
  # Add your constraints here

# Optional: extra instructions appended to program.md
# extra_instructions: |
#   Some domain-specific guidance for the agent.
"""


# ─── Core logic ────────────────────────────────────────────────────────────

def load_config(path):
    """Load a YAML config file. Falls back to simple parser if PyYAML not available."""
    try:
        import yaml
        with open(path) as f:
            return yaml.safe_load(f)
    except ImportError:
        # Simple YAML-like parser for basic configs
        config = {}
        current_list_key = None
        with open(path) as f:
            for line in f:
                line = line.rstrip()
                if not line or line.lstrip().startswith('#'):
                    current_list_key = None if not line.lstrip().startswith('#') else current_list_key
                    continue
                if line.startswith('  - ') and current_list_key:
                    val = line.strip().lstrip('- ').strip().strip('"').strip("'")
                    config[current_list_key].append(val)
                elif ':' in line and not line.startswith(' '):
                    key, val = line.split(':', 1)
                    key = key.strip()
                    val = val.strip().strip('"').strip("'")
                    if val == '':
                        config[key] = []
                        current_list_key = key
                    elif val.isdigit():
                        config[key] = int(val)
                        current_list_key = None
                    else:
                        config[key] = val
                        current_list_key = None
        return config


def generate_program_md(config):
    """Generate program.md from a config dict."""
    name = config.get('name', 'research-project')
    goal = config.get('goal', 'Optimize the target metric.')
    metric = config.get('metric', 'score')
    direction = config.get('direction', 'lower')
    time_budget = config.get('time_budget', 300)
    mutable_files = config.get('mutable_files', ['subject.py'])
    readonly_files = config.get('readonly_files', ['evaluate.py'])
    eval_command = config.get('eval_command', 'python evaluate.py')
    constraints = config.get('constraints', [])
    extra_instructions = config.get('extra_instructions', '')

    date_tag = datetime.now().strftime('%b%d').lower()

    readonly_file_list = '\n'.join(f'   - `{f}` — read-only, do not modify.' for f in readonly_files)
    mutable_file_list = '\n'.join(f'   - `{f}` — **the file you modify**.' for f in mutable_files)
    mutable_list_formatted = '\n'.join(f'- `{f}` — everything is fair game.' for f in mutable_files)
    readonly_list_formatted = '\n'.join(f'- Do not modify `{f}`.' for f in readonly_files)
    mutable_files_short = ', '.join(f'`{f}`' for f in mutable_files)

    if direction == 'lower':
        metric_goal = f"Get the lowest {metric}"
        improved_word = "improved"
        example_baseline = "1.000000"
        example_improved = "0.985000"
        example_worse = "1.020000"
    else:
        metric_goal = f"Get the highest {metric}"
        improved_word = "improved"
        example_baseline = "0.850000"
        example_improved = "0.892000"
        example_worse = "0.830000"

    constraints_section = ""
    if constraints:
        constraints_section = "**Constraints:**\n" + '\n'.join(f'- {c}' for c in constraints) + "\n"

    run_command = f"{eval_command} > run.log 2>&1"
    timeout_kill = time_budget * 2
    secondary_metrics_example = ""

    return PROGRAM_MD_TEMPLATE.format(
        name=name,
        goal=goal,
        date_tag=date_tag,
        readonly_file_list=readonly_file_list,
        mutable_file_list=mutable_file_list,
        mutable_list_formatted=mutable_list_formatted,
        readonly_list_formatted=readonly_list_formatted,
        mutable_files_short=mutable_files_short,
        eval_command=eval_command,
        time_budget=time_budget,
        metric=metric,
        metric_goal=metric_goal,
        improved_word=improved_word,
        direction=direction,
        constraints_section=constraints_section,
        run_command=run_command,
        timeout_kill=timeout_kill,
        secondary_metrics_example=secondary_metrics_example,
        example_baseline=example_baseline,
        example_improved=example_improved,
        example_worse=example_worse,
        extra_instructions=extra_instructions,
    )


def init_project(args):
    """Scaffold a new research project."""
    if args.config:
        config = load_config(args.config)
        name = config.get('name', 'research-project')
    else:
        name = args.name
        config = {
            'name': name,
            'goal': args.goal or f'Optimize {args.metric or "the target metric"}.',
            'metric': args.metric or 'score',
            'direction': args.direction or 'lower',
            'time_budget': args.time_budget or 300,
            'mutable_files': [args.mutable] if args.mutable else ['subject.py'],
            'readonly_files': ['evaluate.py'],
            'eval_command': args.eval_cmd or 'python evaluate.py',
            'constraints': [],
        }

    project_dir = Path(name)
    project_dir.mkdir(parents=True, exist_ok=True)

    # Generate program.md
    program_md = generate_program_md(config)
    (project_dir / 'program.md').write_text(program_md)
    print(f"  ✓ {project_dir}/program.md")

    # Generate evaluate.py template (only if it doesn't exist)
    eval_path = project_dir / 'evaluate.py'
    if not eval_path.exists():
        evaluate_py = EVALUATE_PY_TEMPLATE.format(
            name=name,
            metric=config.get('metric', 'score'),
        )
        eval_path.write_text(evaluate_py)
        print(f"  ✓ {project_dir}/evaluate.py (template — customize this!)")
    else:
        print(f"  ⊘ {project_dir}/evaluate.py (already exists, skipped)")

    # Generate results.tsv header
    tsv_path = project_dir / 'results.tsv'
    if not tsv_path.exists():
        tsv_path.write_text(RESULTS_TSV_HEADER.format(metric=config.get('metric', 'score')))
        print(f"  ✓ {project_dir}/results.tsv")

    # Generate research.yaml config
    yaml_path = project_dir / 'research.yaml'
    if not yaml_path.exists():
        yaml_content = RESEARCH_YAML_TEMPLATE.format(**{
            'name': name,
            'goal': config.get('goal', ''),
            'metric': config.get('metric', 'score'),
            'direction': config.get('direction', 'lower'),
            'time_budget': config.get('time_budget', 300),
        })
        yaml_path.write_text(yaml_content)
        print(f"  ✓ {project_dir}/research.yaml")

    # Generate mutable file placeholder
    for mf in config.get('mutable_files', ['subject.py']):
        mf_path = project_dir / mf
        if not mf_path.exists():
            mf_path.write_text(f'# {mf} — This is the file the agent modifies.\n# Replace with your actual code.\n\ndef run():\n    """Your experiment logic here."""\n    pass\n')
            print(f"  ✓ {project_dir}/{mf} (placeholder)")

    # Init git repo if not already one
    if not (project_dir / '.git').exists():
        subprocess.run(['git', 'init'], cwd=project_dir, capture_output=True)
        subprocess.run(['git', 'add', '.'], cwd=project_dir, capture_output=True)
        subprocess.run(['git', 'commit', '-m', 'Initial scaffold'], cwd=project_dir, capture_output=True)
        print(f"  ✓ git repo initialized")

    print(f"\n✦ Project '{name}' scaffolded.")
    print(f"  Next steps:")
    print(f"  1. Edit {project_dir}/evaluate.py with your evaluation logic")
    print(f"  2. Replace {project_dir}/subject.py with your actual code")
    print(f"  3. Point your agent at {project_dir}/program.md and let it rip")


def run_experiment(args):
    """Run a single experiment and print results."""
    project_dir = Path(args.project_dir)
    config_path = project_dir / 'research.yaml'

    if not config_path.exists():
        print(f"Error: {config_path} not found. Is this a research project?", file=sys.stderr)
        sys.exit(1)

    config = load_config(str(config_path))
    eval_command = config.get('eval_command', 'python evaluate.py')
    time_budget = config.get('time_budget', 300)
    timeout = time_budget * 2

    print(f"Running: {eval_command} (timeout: {timeout}s)")
    start = time.time()

    try:
        result = subprocess.run(
            eval_command,
            shell=True,
            cwd=project_dir,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        elapsed = time.time() - start

        # Write run.log
        log_content = result.stdout + result.stderr
        (project_dir / 'run.log').write_text(log_content)

        print(result.stdout)
        if result.returncode != 0:
            print(f"\n⚠ Process exited with code {result.returncode}", file=sys.stderr)
            print(result.stderr[-500:] if result.stderr else "", file=sys.stderr)

    except subprocess.TimeoutExpired:
        elapsed = time.time() - start
        print(f"\n⚠ Timeout after {elapsed:.0f}s (budget: {time_budget}s)", file=sys.stderr)
        (project_dir / 'run.log').write_text(f"TIMEOUT after {elapsed:.0f}s\n")


def show_status(args):
    """Show experiment history from results.tsv."""
    project_dir = Path(args.project_dir)
    tsv_path = project_dir / 'results.tsv'

    if not tsv_path.exists():
        print("No results.tsv found.")
        return

    with open(tsv_path) as f:
        reader = csv.DictReader(f, delimiter='\t')
        rows = list(reader)

    if not rows:
        print("No experiments recorded yet.")
        return

    # Find metric column (first column that's not commit/status/description)
    metric_col = [c for c in reader.fieldnames if c not in ('commit', 'status', 'description')][0]

    # Load config for direction
    config_path = project_dir / 'research.yaml'
    direction = 'lower'
    if config_path.exists():
        config = load_config(str(config_path))
        direction = config.get('direction', 'lower')

    print(f"\n{'─' * 70}")
    print(f" {project_dir.name} — {len(rows)} experiments ({metric_col}, {direction} is better)")
    print(f"{'─' * 70}")
    print(f" {'#':>3}  {'commit':7}  {metric_col:>12}  {'status':8}  description")
    print(f"{'─' * 70}")

    best_val = None
    best_idx = None
    for i, row in enumerate(rows):
        val = float(row.get(metric_col, 0))
        status = row.get('status', '?')

        if status == 'keep' and val != 0:
            if best_val is None:
                best_val = val
                best_idx = i
            elif direction == 'lower' and val < best_val:
                best_val = val
                best_idx = i
            elif direction == 'higher' and val > best_val:
                best_val = val
                best_idx = i

        print(f" {i+1:>3}  {row.get('commit', '?'):7}  {val:>12.6f}  {status:8}  {row.get('description', '')[:40]}")

    print(f"{'─' * 70}")
    if best_val is not None:
        print(f" Best: {best_val:.6f} (experiment #{best_idx + 1})")
    print()


# ─── CLI ───────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='autoresearch-harness — Domain-agnostic autonomous research scaffolding',
    )
    subparsers = parser.add_subparsers(dest='command')

    # init
    init_parser = subparsers.add_parser('init', help='Scaffold a new research project')
    init_parser.add_argument('name', nargs='?', default=None, help='Project name')
    init_parser.add_argument('--config', '-c', help='Path to research.yaml config')
    init_parser.add_argument('--goal', '-g', help='Research goal description')
    init_parser.add_argument('--metric', '-m', help='Primary metric name')
    init_parser.add_argument('--direction', '-d', choices=['lower', 'higher'], default='lower')
    init_parser.add_argument('--mutable', help='The file the agent modifies')
    init_parser.add_argument('--eval-cmd', help='Evaluation command')
    init_parser.add_argument('--time-budget', '-t', type=int, default=300, help='Seconds per experiment')

    # run
    run_parser = subparsers.add_parser('run', help='Run a single experiment')
    run_parser.add_argument('project_dir', help='Path to project directory')

    # status
    status_parser = subparsers.add_parser('status', help='Show experiment history')
    status_parser.add_argument('project_dir', help='Path to project directory')

    args = parser.parse_args()

    if args.command == 'init':
        if not args.config and not args.name:
            init_parser.error('Provide a project name or --config file')
        init_project(args)
    elif args.command == 'run':
        run_experiment(args)
    elif args.command == 'status':
        show_status(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
