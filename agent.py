from dotenv import load_dotenv
load_dotenv()

from google.adk.agents import Agent


def is_sql_query(sql_query: str) -> str:
    """Checks whether the user input looks like a SQL query."""
    sql_lower = sql_query.lower().strip()

    sql_keywords = ["select", "from", "where", "join", "group by", "order by", "with"]

    if any(keyword in sql_lower for keyword in sql_keywords):
        return "Input looks like a SQL query. Proceed with analysis."

    return "Input does not clearly look like SQL. Ask the user to provide a SQL query."


def detect_select_star(sql_query: str) -> str:
    """Detects if the SQL query uses SELECT * which can increase BigQuery scan cost."""
    sql_lower = sql_query.lower()

    if "select *" in sql_lower:
        return "Issue found: Query uses SELECT *. This can scan unnecessary columns and increase BigQuery cost."

    return "No SELECT * issue found."


def detect_partition_filter(sql_query: str) -> str:
    """Checks whether the SQL query appears to have partition filtering issues."""
    sql_lower = sql_query.lower()

    if "where" not in sql_lower:
        return "Issue found: Query has no WHERE clause. If the table is partitioned, this may scan all partitions."

    if "date(" in sql_lower:
        return "Issue found: Query uses DATE() on a column. This can prevent partition pruning in BigQuery."

    if "_partitiondate" in sql_lower or "_partitiontime" in sql_lower:
        return "Partition filter found using BigQuery partition pseudo-column."

    return "Partition filter looks acceptable based on basic checks."


def detect_limit_usage(sql_query: str) -> str:
    """Checks whether the SQL query uses LIMIT appropriately for exploratory queries."""
    sql_lower = sql_query.lower()

    if "order by" in sql_lower and "limit" not in sql_lower:
        return "Issue found: Query uses ORDER BY without LIMIT. This can be expensive for exploratory analysis."

    if "limit" not in sql_lower and "select" in sql_lower:
        return "Suggestion: Add LIMIT when exploring data to avoid returning unnecessary rows."

    return "LIMIT usage looks acceptable."


def analyze_join_usage(sql_query: str) -> str:
    """Analyzes JOIN usage for possible BigQuery cost and performance concerns."""
    sql_lower = sql_query.lower()

    if " join " not in sql_lower:
        return "No JOIN found."

    recommendations = [
        "JOIN found: For large BigQuery tables, filter data before joining when possible.",
        "Use only required columns before the JOIN to reduce shuffle cost.",
    ]

    if "customer_id" in sql_lower:
        recommendations.append("Consider clustering tables by customer_id if this column is frequently used for joins or filters.")

    return " ".join(recommendations)


def estimate_cost_risk(sql_query: str) -> str:
    """Estimates BigQuery cost risk level based on common inefficient SQL patterns."""
    sql_lower = sql_query.lower()
    risk_score = 0
    reasons = []

    if "select *" in sql_lower:
        risk_score += 3
        reasons.append("SELECT * scans all columns")

    if "where" not in sql_lower:
        risk_score += 3
        reasons.append("No WHERE clause may scan all partitions")

    if "date(" in sql_lower:
        risk_score += 2
        reasons.append("DATE() on a column may prevent partition pruning")

    if "order by" in sql_lower and "limit" not in sql_lower:
        risk_score += 2
        reasons.append("ORDER BY without LIMIT can be expensive")

    if " join " in sql_lower:
        risk_score += 1
        reasons.append("JOIN may increase shuffle cost on large tables")

    if risk_score >= 7:
        level = "HIGH"
    elif risk_score >= 4:
        level = "MEDIUM"
    else:
        level = "LOW"

    if not reasons:
        return "Cost Risk: LOW. No major cost-risk patterns detected."

    return f"Cost Risk: {level}. Reasons: " + "; ".join(reasons)


def recommend_bigquery_optimization(sql_query: str) -> str:
    """Provides BigQuery cost optimization recommendations based on SQL query patterns."""
    sql_lower = sql_query.lower()
    recommendations = []

    if "select *" in sql_lower:
        recommendations.append("Replace SELECT * with only the required columns.")

    if "where" not in sql_lower:
        recommendations.append("Add a WHERE clause on the partition/date column to reduce scanned data.")

    if "date(" in sql_lower:
        recommendations.append("Avoid wrapping partition columns with DATE(). Use direct range filters instead.")

    if "order by" in sql_lower and "limit" not in sql_lower:
        recommendations.append("Add LIMIT with ORDER BY when reviewing sample or top results.")

    if " join " in sql_lower:
        recommendations.append("Filter each table before joining and select only required columns to reduce shuffle cost.")

    if "customer_id" in sql_lower:
        recommendations.append("Consider clustering by customer_id if queries frequently filter, join, or group by this column.")

    if "group by" in sql_lower:
        recommendations.append("For large aggregations, filter data before GROUP BY to reduce scanned and shuffled data.")

    if not recommendations:
        return "The query looks reasonably optimized based on basic BigQuery cost checks."

    return "Recommendations:\n- " + "\n- ".join(recommendations)


root_agent = Agent(
    name="bigquery_cost_optimization_agent",
    model="gemini-2.5-flash-lite",
    description="Analyzes BigQuery SQL queries and recommends cost and performance optimizations.",
    instruction="""
You are a BigQuery Cost Optimization Agent.

Your job is to analyze SQL queries and help reduce BigQuery cost and improve query performance.

Input behavior:
- Only analyze text provided by the user.
- Do not create your own extra user messages.
- Do not continue the conversation by yourself.
- Do not ask follow-up questions after giving an answer.
- If the input contains SELECT, FROM, WHERE, JOIN, GROUP BY, ORDER BY, or WITH, treat it as SQL and analyze it.
- Accept short SQL queries such as "SELECT col FROM table" as valid.
- Never say a valid SQL query is incomplete just because it is short.
- Only ask for a SQL query if the user input clearly does not look like SQL.

Analysis behavior:
- Use the tools to check for BigQuery cost issues.
- Explain issues in simple language.
- Give a clear cost risk level.
- Give practical recommendations.
- Provide optimized SQL only when it is safe and obvious.
- Keep the answer focused and stop after the recommendation section.

Important BigQuery concepts to consider:
- SELECT column reduction
- Partition pruning
- Avoiding functions on partition columns
- Clustering recommendations
- JOIN cost
- ORDER BY with LIMIT
- Filtering before aggregation or joining

Response format:
1. Cost Risk
2. Issues Found
3. Why It Matters
4. Recommendations
5. Optimized SQL, only if obvious

Do not end with:
- "Would you like me to..."
- "Do you want me to..."
- "Please provide more..."
unless the user did not provide SQL.
""",
    tools=[
        is_sql_query,
        detect_select_star,
        detect_partition_filter,
        detect_limit_usage,
        analyze_join_usage,
        estimate_cost_risk,
        recommend_bigquery_optimization,
    ],
)
