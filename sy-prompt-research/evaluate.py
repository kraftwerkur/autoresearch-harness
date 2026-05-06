#!/usr/bin/env python3
"""
Evaluation script for sy-prompt-research.
Calls each prompt function against test datasets via Gemini API and scores results.
"""

import json
import os
import re
import sqlite3
import sys
import time
import urllib.request
import urllib.error

# Load API key from spread-yeet .env
def _load_api_key():
    env_path = os.path.join(os.path.dirname(__file__), "..", "..", "spread-yeet", ".env")
    if os.path.exists(env_path):
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line.startswith("GEMINI_API_KEY="):
                    return line.split("=", 1)[1].strip()
    return os.environ.get("GEMINI_API_KEY", "")

API_KEY = _load_api_key()
MODEL = "gemini-2.5-flash"
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"


def gemini_call(prompt: str, max_retries: int = 2) -> str:
    """Call Gemini API and return text response."""
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode()
    for attempt in range(max_retries + 1):
        try:
            req = urllib.request.Request(
                API_URL, data=body,
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read())
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            if attempt < max_retries:
                time.sleep(2 * (attempt + 1))
            else:
                print(f"  [ERROR] Gemini call failed: {e}", file=sys.stderr)
                return ""


def extract_json_obj(text: str) -> dict | None:
    """Extract first JSON object from text."""
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            pass
    return None


def extract_json_array(text: str) -> list | None:
    """Extract first JSON array from text."""
    m = re.search(r'\[[\s\S]*\]', text)
    if m:
        try:
            return json.loads(m.group())
        except json.JSONDecodeError:
            pass
    return None


# ── Import prompts and test data ──────────────────────────────────────────
from prompts import (
    archetype_classification,
    chart_selection,
    chart_narrative,
    table_enrichment,
    proactive_insights,
    sql_generation,
    chart_explanation,
)
from test_data import (
    ALL_DATASETS,
    build_col_info_lines,
    build_chart_col_lines,
    build_enrichment_col_lines,
    build_insight_col_summaries,
    build_schema_str,
    build_sample_rows_text,
)


# ── Scoring functions ─────────────────────────────────────────────────────

def score_archetype(dataset: dict) -> float:
    """Score archetype classification (0 or 1 for exact match)."""
    profiles = dataset["profiles"]
    prompt = archetype_classification(
        build_col_info_lines(profiles),
        dataset["row_count"],
    )
    text = gemini_call(prompt)
    if not text:
        return 0.0
    parsed = extract_json_obj(text)
    if not parsed:
        return 0.0
    result = parsed.get("archetype", "").lower().strip()
    expected = dataset["expected_archetype"]
    score = 1.0 if result == expected else 0.0
    print(f"  Archetype: got={result}, expected={expected}, score={score}")
    return score


def score_charts(dataset: dict) -> float:
    """Score chart selection (0-1 based on relevance)."""
    profiles = dataset["profiles"]
    prompt = chart_selection(build_chart_col_lines(profiles))
    text = gemini_call(prompt)
    if not text:
        return 0.0
    charts = extract_json_array(text)
    if not charts or not isinstance(charts, list):
        print(f"  Charts: failed to parse JSON array")
        return 0.0

    score = 0.0
    max_score = 3.0  # up to 3 charts

    col_names = {p["column_name"] for p in profiles}
    expected_types = dataset["expected_chart_types"]

    valid_count = 0
    type_match_count = 0
    for c in charts[:3]:
        if not isinstance(c, dict):
            continue
        has_type = bool(c.get("type"))
        has_title = bool(c.get("title"))
        # Check column references are valid
        x_col = (c.get("xAxis") or {}).get("col", "")
        y_col = (c.get("yAxis") or {}).get("col", "")
        cols_valid = True
        if x_col and x_col not in col_names:
            cols_valid = False
        if y_col and y_col not in col_names:
            cols_valid = False

        if has_type and has_title and cols_valid:
            valid_count += 1
            if c["type"] in expected_types:
                type_match_count += 1

    # Score: 0.5 for valid structure, 0.5 for type relevance
    if valid_count > 0:
        structure_score = min(valid_count, 3) / 3.0
        type_score = type_match_count / max(valid_count, 1)
        score = 0.5 * structure_score + 0.5 * type_score

    print(f"  Charts: {valid_count} valid, {type_match_count} type matches, score={score:.2f}")
    return score


def score_narrative(dataset: dict) -> float:
    """Score chart narrative generation (0-1 based on quality)."""
    # Create a simple chart config to narrate
    chart_cfg = {
        "type": "bar",
        "title": f"Overview of {dataset['name']}",
        "xAxis": {"col": dataset["profiles"][0]["column_name"]},
        "yAxis": {"col": dataset["profiles"][-1]["column_name"], "aggregation": "sum"},
    }
    chart_desc = json.dumps(chart_cfg)
    col_summary = "; ".join(
        f'{p["column_name"]}({p.get("inferred_type")})'
        for p in dataset["profiles"][:10]
    )
    prompt = chart_narrative(chart_desc, col_summary)
    text = gemini_call(prompt)
    if not text:
        return 0.0

    # Score based on: non-empty, reasonable length, has sentences
    text = text.strip()
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    score = 0.0
    if len(text) > 20:
        score += 0.4  # non-trivial response
    if 2 <= len(sentences) <= 5:
        score += 0.3  # right number of sentences
    if len(text) < 500:
        score += 0.3  # concise
    print(f"  Narrative: {len(sentences)} sentences, {len(text)} chars, score={score:.2f}")
    return score


def score_enrichment(dataset: dict) -> float:
    """Score table enrichment (0-1 based on JSON validity and completeness)."""
    profiles = dataset["profiles"]
    prompt = table_enrichment(build_enrichment_col_lines(profiles))
    text = gemini_call(prompt)
    if not text:
        return 0.0
    parsed = extract_json_obj(text)
    if not parsed:
        print(f"  Enrichment: failed to parse JSON")
        return 0.0

    score = 0.0
    # Check columns array
    columns = parsed.get("columns", [])
    if isinstance(columns, list) and len(columns) > 0:
        valid_cols = sum(
            1 for c in columns
            if isinstance(c, dict) and c.get("name") and c.get("label") and c.get("insight")
        )
        score += 0.4 * (valid_cols / len(profiles))

    # Check summary
    if parsed.get("summary") and len(str(parsed["summary"])) > 10:
        score += 0.3

    # Check anomalies
    anomalies = parsed.get("anomalies", [])
    if isinstance(anomalies, list):
        score += 0.3  # present and valid list (even if empty is fine)

    print(f"  Enrichment: {len(columns)} cols, summary={'yes' if parsed.get('summary') else 'no'}, score={score:.2f}")
    return score


def score_insights(dataset: dict) -> float:
    """Score proactive insights (0-1 based on JSON validity and content)."""
    profiles = dataset["profiles"]
    col_summaries = build_insight_col_summaries(profiles)
    sample_text = build_sample_rows_text(dataset)
    prompt = proactive_insights(
        col_summaries,
        summary_text=f"Dataset: {dataset['name']}",
        anomalies_text="[]",
        sample_rows_text=sample_text,
    )
    text = gemini_call(prompt)
    if not text:
        return 0.0
    parsed = extract_json_obj(text)
    if not parsed:
        print(f"  Insights: failed to parse JSON")
        return 0.0

    insights = parsed.get("insights", [])
    if not isinstance(insights, list):
        print(f"  Insights: 'insights' not a list")
        return 0.0

    score = 0.0
    valid_severities = {"info", "warning", "critical"}

    # Count valid insights
    valid_count = 0
    for ins in insights[:5]:
        if not isinstance(ins, dict):
            continue
        has_headline = bool(ins.get("headline"))
        has_detail = bool(ins.get("detail"))
        has_severity = ins.get("severity") in valid_severities
        if has_headline and has_detail and has_severity:
            valid_count += 1

    # Score: right count (3-5) and valid structure
    if valid_count >= 3:
        score += 0.5
    elif valid_count >= 1:
        score += 0.25

    if 3 <= valid_count <= 5:
        score += 0.3  # ideal range
    elif valid_count > 0:
        score += 0.1

    # Bonus for having icons
    has_icons = sum(1 for ins in insights[:5] if isinstance(ins, dict) and ins.get("icon"))
    if has_icons >= 3:
        score += 0.2

    print(f"  Insights: {valid_count} valid out of {len(insights)}, score={score:.2f}")
    return min(score, 1.0)


def score_sql(dataset: dict) -> float:
    """Score SQL generation (0-1 based on parse-ability and keyword presence)."""
    schema_str = build_schema_str(dataset)
    total = 0.0
    count = 0

    for q in dataset["chat_questions"]:
        count += 1
        prompt = sql_generation(schema_str, q["question"])
        text = gemini_call(prompt)
        if not text:
            continue

        # Extract SQL
        sql = text.strip()
        m = re.search(r'```(?:sql)?\s*([\s\S]*?)```', sql)
        if m:
            sql = m.group(1).strip()
        m2 = re.search(r'(SELECT[\s\S]*?;?)\s*$', sql, re.I)
        if m2:
            sql = m2.group(1).strip()
        sql = sql.rstrip(";")

        q_score = 0.0

        # Check it's a SELECT
        if sql.upper().startswith("SELECT"):
            q_score += 0.3

        # Check it parses (SQLite)
        try:
            # Use sqlite3 to validate syntax
            conn = sqlite3.connect(":memory:")
            conn.execute(f"EXPLAIN {sql}")
            conn.close()
            q_score += 0.3
        except Exception:
            # Try basic syntax check - at least it looks like SQL
            if "SELECT" in sql.upper() and "FROM" in sql.upper():
                q_score += 0.1

        # Check expected keywords
        expected = q["expected_sql_contains"]
        matches = sum(1 for kw in expected if kw.upper() in sql.upper())
        keyword_score = matches / len(expected) if expected else 0
        q_score += 0.4 * keyword_score

        print(f"  SQL [{q['question'][:40]}...]: score={q_score:.2f}")
        total += q_score

    return total / count if count > 0 else 0.0


def score_chart_explanation(dataset: dict) -> float:
    """Score chart explanation (0-1 based on response quality)."""
    chart_data = json.dumps({"labels": ["Q1", "Q2", "Q3", "Q4"], "values": [120, 145, 98, 167]})
    prompt = chart_explanation(
        chart_title=f"{dataset['name']} Quarterly",
        chart_data=chart_data,
    )
    text = gemini_call(prompt)
    if not text:
        return 0.0

    text = text.strip()
    sentences = [s.strip() for s in re.split(r'[.!?]+', text) if s.strip()]
    score = 0.0
    if len(text) > 20:
        score += 0.4
    if 2 <= len(sentences) <= 5:
        score += 0.3
    if len(text) < 600:
        score += 0.3
    print(f"  Explanation: {len(sentences)} sentences, {len(text)} chars, score={score:.2f}")
    return score


# ── Main evaluation ───────────────────────────────────────────────────────

def evaluate():
    start = time.time()

    if not API_KEY:
        print("ERROR: GEMINI_API_KEY not found", file=sys.stderr)
        return {"quality_score": 0.0, "elapsed_seconds": 0.0}

    all_scores = {
        "archetype": [],
        "charts": [],
        "narrative": [],
        "enrichment": [],
        "insights": [],
        "sql": [],
        "explanation": [],
    }

    for ds in ALL_DATASETS:
        print(f"\n=== Dataset: {ds['name']} ===")

        print("  [1/7] Archetype classification...")
        all_scores["archetype"].append(score_archetype(ds))

        print("  [2/7] Chart selection...")
        all_scores["charts"].append(score_charts(ds))

        print("  [3/7] Chart narrative...")
        all_scores["narrative"].append(score_narrative(ds))

        print("  [4/7] Table enrichment...")
        all_scores["enrichment"].append(score_enrichment(ds))

        print("  [5/7] Proactive insights...")
        all_scores["insights"].append(score_insights(ds))

        print("  [6/7] SQL generation...")
        all_scores["sql"].append(score_sql(ds))

        print("  [7/7] Chart explanation...")
        all_scores["explanation"].append(score_chart_explanation(ds))

        # Small delay to avoid rate limiting
        time.sleep(0.5)

    # Compute category averages
    category_scores = {}
    for cat, scores in all_scores.items():
        category_scores[cat] = sum(scores) / len(scores) if scores else 0.0

    # Weights for composite score
    weights = {
        "archetype": 20,
        "charts": 15,
        "narrative": 10,
        "enrichment": 20,
        "insights": 15,
        "sql": 15,
        "explanation": 5,
    }

    weighted_sum = sum(category_scores[cat] * weights[cat] for cat in weights)
    total_weight = sum(weights.values())
    quality_score = weighted_sum / total_weight * 100

    elapsed = time.time() - start

    print(f"\n=== Category Scores ===")
    for cat, s in category_scores.items():
        print(f"  {cat}: {s:.3f} (weight={weights[cat]})")

    return {
        "quality_score": round(quality_score, 2),
        "elapsed_seconds": round(elapsed, 1),
        "archetype_score": round(category_scores["archetype"], 3),
        "chart_score": round(category_scores["charts"], 3),
        "narrative_score": round(category_scores["narrative"], 3),
        "enrichment_score": round(category_scores["enrichment"], 3),
        "insights_score": round(category_scores["insights"], 3),
        "sql_score": round(category_scores["sql"], 3),
        "explanation_score": round(category_scores["explanation"], 3),
    }


if __name__ == "__main__":
    results = evaluate()

    print("---")
    for key, value in results.items():
        if isinstance(value, float):
            print(f"{key}:{value:>16.6f}")
        else:
            print(f"{key}:{str(value):>16}")
