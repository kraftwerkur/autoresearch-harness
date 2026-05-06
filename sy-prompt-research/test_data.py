"""
Test datasets with known ground truth for evaluating Spread-Yeet LLM prompts.
Each dataset includes column profiles, expected archetype, expected charts, and sample questions.
"""

# ---------------------------------------------------------------------------
# Dataset 1: Sales/Revenue Ledger
# ---------------------------------------------------------------------------
SALES_DATASET = {
    "name": "Monthly Sales Transactions",
    "table_name": "sales_transactions",
    "row_count": 1247,
    "expected_archetype": "ledger",
    "expected_chart_types": {"bar", "line"},
    "profiles": [
        {
            "column_name": "Transaction_ID",
            "inferred_type": "integer",
            "unique_count": 1247,
            "total_count": 1247,
            "null_count": 0,
            "val_min": 10001,
            "val_max": 11247,
            "val_mean": 10624,
            "val_median": 10624,
            "val_sum": 13248128,
            "top_values": [{"v": 10001}, {"v": 10002}, {"v": 10003}],
        },
        {
            "column_name": "Date",
            "inferred_type": "date",
            "unique_count": 365,
            "total_count": 1247,
            "null_count": 3,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "2024-01-15"}, {"v": "2024-02-20"}, {"v": "2024-03-10"}],
        },
        {
            "column_name": "Customer_Name",
            "inferred_type": "text",
            "unique_count": 312,
            "total_count": 1247,
            "null_count": 5,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "Acme Corp"}, {"v": "Globex Inc"}, {"v": "Initech LLC"}],
        },
        {
            "column_name": "Product",
            "inferred_type": "text",
            "unique_count": 18,
            "total_count": 1247,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "Widget Pro"}, {"v": "Widget Basic"}, {"v": "Enterprise Suite"}],
        },
        {
            "column_name": "Amount",
            "inferred_type": "currency",
            "unique_count": 843,
            "total_count": 1247,
            "null_count": 2,
            "val_min": 29.99,
            "val_max": 14999.00,
            "val_mean": 2847.53,
            "val_median": 1599.00,
            "val_sum": 3551670.91,
            "top_values": [{"v": "$1,299.00"}, {"v": "$4,500.00"}, {"v": "$899.99"}],
        },
        {
            "column_name": "Region",
            "inferred_type": "text",
            "unique_count": 5,
            "total_count": 1247,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "Northeast"}, {"v": "West"}, {"v": "Southeast"}],
        },
        {
            "column_name": "Payment_Status",
            "inferred_type": "text",
            "unique_count": 3,
            "total_count": 1247,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "Paid"}, {"v": "Pending"}, {"v": "Overdue"}],
        },
    ],
    "sample_rows": [
        {"Transaction_ID": 10001, "Date": "2024-01-15", "Customer_Name": "Acme Corp", "Product": "Widget Pro", "Amount": "$1,299.00", "Region": "Northeast", "Payment_Status": "Paid"},
        {"Transaction_ID": 10002, "Date": "2024-01-16", "Customer_Name": "Globex Inc", "Product": "Enterprise Suite", "Amount": "$4,500.00", "Region": "West", "Payment_Status": "Paid"},
        {"Transaction_ID": 10003, "Date": "2024-01-18", "Customer_Name": "Initech LLC", "Product": "Widget Basic", "Amount": "$899.99", "Region": "Southeast", "Payment_Status": "Pending"},
    ],
    "chat_questions": [
        {
            "question": "What is the total revenue by region?",
            "expected_sql_contains": ["SELECT", "Region", "Amount", "GROUP BY"],
        },
        {
            "question": "Show me the top 10 customers by total spending",
            "expected_sql_contains": ["SELECT", "Customer_Name", "Amount", "ORDER BY", "LIMIT"],
        },
    ],
}

# ---------------------------------------------------------------------------
# Dataset 2: Contacts / HR Directory
# ---------------------------------------------------------------------------
CONTACTS_DATASET = {
    "name": "Employee Directory",
    "table_name": "employee_directory",
    "row_count": 245,
    "expected_archetype": "directory",
    "expected_chart_types": {"bar", "doughnut"},
    "profiles": [
        {
            "column_name": "Employee_ID",
            "inferred_type": "integer",
            "unique_count": 245,
            "total_count": 245,
            "null_count": 0,
            "val_min": 1001,
            "val_max": 1245,
            "val_mean": 1123,
            "val_median": 1123,
            "val_sum": 275135,
            "top_values": [{"v": 1001}, {"v": 1002}, {"v": 1003}],
        },
        {
            "column_name": "Full_Name",
            "inferred_type": "text",
            "unique_count": 245,
            "total_count": 245,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "Alice Johnson"}, {"v": "Bob Smith"}, {"v": "Carol Williams"}],
        },
        {
            "column_name": "Email",
            "inferred_type": "text",
            "unique_count": 245,
            "total_count": 245,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "ajohnson@company.com"}, {"v": "bsmith@company.com"}, {"v": "cwilliams@company.com"}],
        },
        {
            "column_name": "Department",
            "inferred_type": "text",
            "unique_count": 8,
            "total_count": 245,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "Engineering"}, {"v": "Sales"}, {"v": "Marketing"}],
        },
        {
            "column_name": "Title",
            "inferred_type": "text",
            "unique_count": 32,
            "total_count": 245,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "Software Engineer"}, {"v": "Sales Rep"}, {"v": "Product Manager"}],
        },
        {
            "column_name": "Phone",
            "inferred_type": "text",
            "unique_count": 245,
            "total_count": 245,
            "null_count": 12,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "555-0101"}, {"v": "555-0102"}, {"v": "555-0103"}],
        },
        {
            "column_name": "Hire_Date",
            "inferred_type": "date",
            "unique_count": 198,
            "total_count": 245,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "2019-03-15"}, {"v": "2020-06-01"}, {"v": "2021-09-12"}],
        },
        {
            "column_name": "Salary",
            "inferred_type": "currency",
            "unique_count": 87,
            "total_count": 245,
            "null_count": 0,
            "val_min": 42000,
            "val_max": 195000,
            "val_mean": 89500,
            "val_median": 82000,
            "val_sum": 21927500,
            "top_values": [{"v": "$85,000"}, {"v": "$92,000"}, {"v": "$78,000"}],
        },
    ],
    "sample_rows": [
        {"Employee_ID": 1001, "Full_Name": "Alice Johnson", "Email": "ajohnson@company.com", "Department": "Engineering", "Title": "Software Engineer", "Phone": "555-0101", "Hire_Date": "2019-03-15", "Salary": "$85,000"},
        {"Employee_ID": 1002, "Full_Name": "Bob Smith", "Email": "bsmith@company.com", "Department": "Sales", "Title": "Sales Rep", "Phone": "555-0102", "Hire_Date": "2020-06-01", "Salary": "$72,000"},
        {"Employee_ID": 1003, "Full_Name": "Carol Williams", "Email": "cwilliams@company.com", "Department": "Marketing", "Title": "Marketing Manager", "Phone": "555-0103", "Hire_Date": "2021-09-12", "Salary": "$92,000"},
    ],
    "chat_questions": [
        {
            "question": "How many employees are in each department?",
            "expected_sql_contains": ["SELECT", "Department", "COUNT", "GROUP BY"],
        },
        {
            "question": "What is the average salary by department?",
            "expected_sql_contains": ["SELECT", "Department", "Salary", "AVG", "GROUP BY"],
        },
    ],
}

# ---------------------------------------------------------------------------
# Dataset 3: Project Tracking / Kanban
# ---------------------------------------------------------------------------
KANBAN_DATASET = {
    "name": "Project Task Board",
    "table_name": "project_tasks",
    "row_count": 89,
    "expected_archetype": "kanban",
    "expected_chart_types": {"bar", "doughnut"},
    "profiles": [
        {
            "column_name": "Task_ID",
            "inferred_type": "text",
            "unique_count": 89,
            "total_count": 89,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "PROJ-001"}, {"v": "PROJ-002"}, {"v": "PROJ-003"}],
        },
        {
            "column_name": "Task_Title",
            "inferred_type": "text",
            "unique_count": 89,
            "total_count": 89,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "Implement login page"}, {"v": "Fix API timeout bug"}, {"v": "Design dashboard mockup"}],
        },
        {
            "column_name": "Status",
            "inferred_type": "text",
            "unique_count": 5,
            "total_count": 89,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "In Progress"}, {"v": "Done"}, {"v": "To Do"}],
        },
        {
            "column_name": "Priority",
            "inferred_type": "text",
            "unique_count": 4,
            "total_count": 89,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "High"}, {"v": "Medium"}, {"v": "Low"}],
        },
        {
            "column_name": "Assignee",
            "inferred_type": "text",
            "unique_count": 12,
            "total_count": 89,
            "null_count": 3,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "Sarah Chen"}, {"v": "Mike Lee"}, {"v": "Dana Ross"}],
        },
        {
            "column_name": "Due_Date",
            "inferred_type": "date",
            "unique_count": 45,
            "total_count": 89,
            "null_count": 8,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "2024-04-15"}, {"v": "2024-04-30"}, {"v": "2024-05-10"}],
        },
        {
            "column_name": "Story_Points",
            "inferred_type": "integer",
            "unique_count": 6,
            "total_count": 89,
            "null_count": 5,
            "val_min": 1,
            "val_max": 13,
            "val_mean": 4.2,
            "val_median": 3,
            "val_sum": 353,
            "top_values": [{"v": 3}, {"v": 5}, {"v": 2}],
        },
        {
            "column_name": "Sprint",
            "inferred_type": "text",
            "unique_count": 6,
            "total_count": 89,
            "null_count": 0,
            "val_min": None,
            "val_max": None,
            "val_mean": None,
            "val_median": None,
            "val_sum": None,
            "top_values": [{"v": "Sprint 14"}, {"v": "Sprint 15"}, {"v": "Sprint 16"}],
        },
    ],
    "sample_rows": [
        {"Task_ID": "PROJ-001", "Task_Title": "Implement login page", "Status": "Done", "Priority": "High", "Assignee": "Sarah Chen", "Due_Date": "2024-04-15", "Story_Points": 5, "Sprint": "Sprint 14"},
        {"Task_ID": "PROJ-002", "Task_Title": "Fix API timeout bug", "Status": "In Progress", "Priority": "High", "Assignee": "Mike Lee", "Due_Date": "2024-04-30", "Story_Points": 3, "Sprint": "Sprint 15"},
        {"Task_ID": "PROJ-003", "Task_Title": "Design dashboard mockup", "Status": "To Do", "Priority": "Medium", "Assignee": "Dana Ross", "Due_Date": "2024-05-10", "Story_Points": 8, "Sprint": "Sprint 15"},
    ],
    "chat_questions": [
        {
            "question": "How many tasks are in each status?",
            "expected_sql_contains": ["SELECT", "Status", "COUNT", "GROUP BY"],
        },
        {
            "question": "Show all high priority tasks that are not done",
            "expected_sql_contains": ["SELECT", "Priority", "Status"],
        },
    ],
}

ALL_DATASETS = [SALES_DATASET, CONTACTS_DATASET, KANBAN_DATASET]


def build_col_info_lines(profiles: list[dict]) -> list[str]:
    """Build column info lines for archetype classification prompt (mirrors server.py format)."""
    lines = []
    for p in profiles[:20]:
        samples = [v["v"] for v in p.get("top_values", [])[:3]]
        lines.append(
            f'- "{p["column_name"]}" (type={p.get("inferred_type")}, '
            f'unique={p.get("unique_count")}, '
            f'samples: {", ".join(str(s) for s in samples)})'
        )
    return lines


def build_chart_col_lines(profiles: list[dict]) -> list[str]:
    """Build column lines for chart selection prompt (mirrors server.py format)."""
    lines = []
    for p in profiles:
        samples = [v["v"] for v in p.get("top_values", [])[:3]]
        null_pct = round(p["null_count"] / p["total_count"] * 100) if p.get("total_count") else 100
        line = (
            f'- "{p["column_name"]}" ({p.get("inferred_type")}): '
            f'{p.get("unique_count")} unique, '
            f'{null_pct}% null'
        )
        if p.get("val_min") is not None:
            line += f', range {p["val_min"]}-{p["val_max"]}'
        line += f', samples: {", ".join(str(s) for s in samples)}'
        lines.append(line)
    return lines


def build_enrichment_col_lines(profiles: list[dict]) -> list[str]:
    """Build column lines for enrichment prompt (mirrors server.py format)."""
    lines = []
    for p in profiles[:20]:
        samples = ", ".join(str(v["v"]) for v in p.get("top_values", [])[:5])
        null_pct = f'{p["null_count"] / p["total_count"] * 100:.1f}% null' if p.get("total_count") else "?"
        lines.append(
            f'- "{p["column_name"]}" ({p.get("inferred_type")}): '
            f'samples: {samples}; {null_pct}'
        )
    return lines


def build_insight_col_summaries(profiles: list[dict]) -> list[str]:
    """Build detailed column summaries for insights prompt (mirrors server.py format)."""
    summaries = []
    for p in profiles[:20]:
        top_vals = p.get("top_values", [])[:5]
        samples = ", ".join(str(v.get("v", "")) for v in top_vals)
        null_pct = f'{p["null_count"] / p["total_count"] * 100:.1f}%' if p.get("total_count") else "?"
        summaries.append(
            f'- "{p["column_name"]}" (type={p.get("inferred_type")}): '
            f'min={p.get("val_min")}, max={p.get("val_max")}, mean={p.get("val_mean")}, '
            f'median={p.get("val_median")}, sum={p.get("val_sum")}, '
            f'unique={p.get("unique_count")}, total={p.get("total_count")}, '
            f'null%={null_pct}, samples=[{samples}]'
        )
    return summaries


def build_schema_str(dataset: dict) -> str:
    """Build a schema string for SQL generation prompt."""
    col_list = ", ".join(
        f'"{p["column_name"]}" ({p.get("inferred_type")})'
        for p in dataset["profiles"]
    )
    return f'Table: "{dataset["table_name"]}"\nColumns: {col_list}'


def build_sample_rows_text(dataset: dict) -> str:
    """Build sample rows text for insights prompt."""
    if not dataset.get("sample_rows"):
        return ""
    rows_text = "\n".join(str(row) for row in dataset["sample_rows"])
    return f"\nSample rows:\n{rows_text}"
