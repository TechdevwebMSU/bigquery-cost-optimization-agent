# BigQuery Cost Optimization Agent

AI-powered BigQuery query review agent built using Google Agent Development Kit (ADK) and Gemini.

## Problem

BigQuery charges based on the amount of data scanned. Poor SQL practices such as:

- SELECT *
- Missing partition filters
- DATE() on partition columns
- ORDER BY without LIMIT
- Inefficient JOINs

can significantly increase query cost and execution time.

## Solution

This AI agent reviews SQL queries and provides:

- Cost risk assessment
- Performance recommendations
- Query optimization suggestions
- BigQuery best practices
- Optimized SQL examples

## Tech Stack

- Python
- Google ADK
- Gemini 2.5 Flash Lite
- dotenv

## Example Input

```sql
SELECT *
FROM sales s
JOIN customers c
ON s.customer_id = c.customer_id
WHERE DATE(s.sales_date) = '2026-05-28'
ORDER BY s.sales_amount DESC
```

## Example Output

- Cost Risk: Medium
- SELECT * scans unnecessary columns
- DATE() prevents partition pruning
- ORDER BY without LIMIT increases cost

Recommended optimized query:

```sql
SELECT
    s.customer_id,
    c.customer_name,
    s.sales_amount,
    s.sales_date
FROM sales s
JOIN customers c
ON s.customer_id = c.customer_id
WHERE s.sales_date >= '2026-05-28'
AND s.sales_date < '2026-05-29'
ORDER BY s.sales_amount DESC
LIMIT 100
```

## Features

- Detects SELECT *
- Detects partition pruning issues
- Detects inefficient date filtering
- Detects expensive ORDER BY usage
- Reviews JOIN patterns
- Generates optimized SQL

## Future Enhancements

- Real BigQuery integration
- Query dry-run cost estimation
- Query history analysis
- Airflow integration
- Automated optimization reports

## Run Locally

```bash
conda activate adk311
adk run .
```

## Author

Neel Joshi

Data Engineer | Google Cloud Professional Data Engineer
