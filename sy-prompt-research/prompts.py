"""
Spread-Yeet LLM prompt templates — extracted and parameterized.
The autoresearch agent modifies these prompts to optimize quality_score.
"""


def archetype_classification(col_info_lines: list[str], row_count: int, user_desc: str = "") -> str:
    """Classify a dataset into one archetype: kanban/scorecard/directory/catalog/ledger/timeline/grid."""
    desc_line = f'User description: "{user_desc}"\n' if user_desc else ""
    return (
        f"Classify this dataset into exactly ONE archetype.\n\n"
        f"{desc_line}"
        f"Row count: {row_count}\n"
        f"Columns:\n" + "\n".join(col_info_lines) + "\n\n"
        f"Archetypes:\n"
        f"- kanban: task/project tracking with status/stage columns\n"
        f"- scorecard: KPIs/metrics dashboard, few rows, mostly numeric\n"
        f"- directory: people/contacts with names, emails, departments\n"
        f"- catalog: product/item listings with mixed attributes\n"
        f"- ledger: financial transactions with dates and amounts\n"
        f"- timeline: events with start/end dates\n"
        f"- grid: general tabular data (default)\n\n"
        f'Respond with ONLY a JSON object: {{"archetype": "one_of_the_above", "reason": "brief explanation"}}'
    )


def chart_selection(col_lines: list[str], user_desc: str = "") -> str:
    """Pick 2-3 most insightful charts for a business user given column profiles."""
    desc_line = f'User description of this data: "{user_desc}"\n\n' if user_desc else ""
    return (
        "You are analyzing a spreadsheet. Pick 2-3 MOST INSIGHTFUL charts for a business user.\n\n"
        f"{desc_line}"
        f"Columns:\n" + "\n".join(col_lines) + "\n\n"
        "Rules:\n"
        "- NEVER use ID, key, code, or UUID columns as a metric (y-axis)\n"
        "- For bar/line charts the y-axis must be a meaningful numeric metric (count, sum, size, score, etc.)\n"
        "- For time series use a date column as x-axis\n"
        "- For distributions use a low-cardinality category (<=20 unique values) as x-axis\n"
        "- Prefer columns with business meaning over technical identifiers\n\n"
        "Chart types: bar, line, doughnut\n"
        "Respond ONLY with a JSON array:\n"
        '[{"type":"bar","title":"...","xAxis":{"col":"exact_column_name"},"yAxis":{"col":"exact_column_name","aggregation":"sum|count|avg"}}]'
    )


def chart_narrative(chart_desc: str, col_summary: str) -> str:
    """Generate a brief narrative for a chart."""
    return (
        "You are a data analyst writing a brief narrative for a chart.\n\n"
        f"Chart config: {chart_desc}\n"
        f"Available columns: {col_summary}\n\n"
        "Write exactly 2-3 sentences covering:\n"
        "1. What this chart shows\n"
        "2. The key trend or insight a viewer should notice\n"
        "3. One actionable implication\n\n"
        "IMPORTANT: Keep your entire response under 450 characters and maximum 3 sentences. Be specific and concise. Write plain text, no markdown or bullet points."
    )


def table_enrichment(col_lines: list[str], user_desc: str = "") -> str:
    """Enrich a table with column labels, insights, executive summary, and anomaly flags."""
    desc_line = f'\nUser description of this data: "{user_desc}"\n' if user_desc else ""
    return (
        "You are an expert data analyst analyzing a spreadsheet dataset. "
        "For each column listed below, provide a human-readable label and a one-sentence insight about the data in that column.\n\n"
        f"{desc_line}"
        f"Columns:\n" + "\n".join(col_lines) + "\n\n"
        "Also write ONE paragraph executive summary of what this dataset is.\n"
        "Also flag any columns with suspicious/inconsistent data (return empty array [] if none found).\n\n"
        "You MUST respond with ONLY valid JSON. Do NOT wrap in ```json``` code fences. Do NOT include any text before or after the JSON. Use this exact structure:\n"
        '{"columns":[{"name":"exact_col_name","label":"Human Label","insight":"One sentence about this column"}],'
        '"summary":"One paragraph executive summary","anomalies":[{"col":"col_name","type":"issue_type","detail":"description"}]}\n'
        "If no anomalies exist, use an empty array: \"anomalies\":[]"
    )


def proactive_insights(col_summaries: list[str], summary_text: str, anomalies_text: str,
                        sample_rows_text: str = "", user_desc: str = "") -> str:
    """Generate 3-5 proactive data insights with severity levels."""
    desc_line = f'User description of this data: "{user_desc}"\n' if user_desc else ""
    return (
        "You are a data analyst reviewing a spreadsheet dataset. "
        "Analyze the column profiles and sample data below, then produce 3-5 proactive insights.\n\n"
        f"{desc_line}"
        f"Dataset summary: {summary_text}\n"
        f"Known anomalies: {anomalies_text}\n\n"
        f"Column profiles:\n" + "\n".join(col_summaries) + "\n"
        f"{sample_rows_text}\n\n"
        "Look for: anomalies, correlations, Pareto distributions (80/20), outliers, "
        "trends, missing data patterns, data quality issues, and anything surprising.\n\n"
        "Respond with ONLY valid JSON (no markdown fences, no text before/after):\n"
        '{"insights":[\n'
        '  {"icon":"<single emoji>","headline":"<short bold title>","detail":"<1-2 sentence explanation>","severity":"info|warning|critical"},\n'
        "  ...\n"
        "]}\n"
        "severity meanings: info=interesting observation, warning=potential issue, critical=serious data problem.\n"
        "Return 3-5 insights, most important first."
    )


def sql_generation(schema_str: str, message: str) -> str:
    """Convert a natural language question to a SQLite SELECT query."""
    return (
        f"SQLite schema:\n{schema_str}\n\n"
        f"Convert this question to a single valid SQLite SELECT query.\n"
        f'Question: "{message}"\n\n'
        "Rules:\n"
        "- Output ONLY the raw SQL — no markdown fences, no explanation, no comments\n"
        "- Use exact column names in double quotes\n"
        "- Use the exact table name in double quotes\n"
        "- LIMIT 50 unless asking for totals/counts/aggregates\n"
        "- For currency columns: CAST(REPLACE(REPLACE(\"col\",'$',''),',','') AS REAL)\n"
        "- Always use GROUP BY when aggregating\n"
        "- Use ORDER BY for ranking queries\n\n"
        "Example:\n"
        'Question: "What is total sales by category?"\n'
        'SELECT "Category", SUM(CAST(REPLACE(REPLACE("Sales",\'$\',\'\'),\',\',\'\') AS REAL)) AS total_sales FROM "orders" GROUP BY "Category" ORDER BY total_sales DESC\n\n'
        "SQL:"
    )


def chart_explanation(chart_title: str, chart_data: str, context: str = "") -> str:
    """Explain chart data for a healthcare executive."""
    ctx = f"Context: {context}\n" if context else ""
    return (
        f'A chart titled "{chart_title}" '
        f"shows this data: {chart_data}\n{ctx}"
        "Write exactly 2-3 short sentences for a healthcare executive explaining:\n"
        "1. What the data shows\n"
        "2. The key takeaway and what action it suggests\n\n"
        "Be concise — stay under 400 characters total. No bullet points, no markdown."
    )
