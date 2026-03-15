# backend/bigquery_tools.py

from google.cloud import bigquery
from google.api_core.exceptions import GoogleAPICallError
from backend.config import PROJECT_ID, BQ_DATASET

# Initialize BigQuery client
# We do not set the default_dataset on the client globally to allow flexibility,
# but we will enforce it in the query function.
client = bigquery.Client(project=PROJECT_ID)


def list_tables() -> list[str]:
    """
    List all tables in the configured BigQuery dataset.
    Returns a list of table IDs (names).
    """
    dataset_ref = f"{PROJECT_ID}.{BQ_DATASET}"
    try:
        tables = client.list_tables(dataset_ref)
        return [table.table_id for table in tables]
    except GoogleAPICallError as e:
        print(f"Error listing tables: {e}")
        return []


def describe_table(table_name: str) -> list[dict]:
    """
    Return schema details for a given table.
    """
    # Sanitize input slightly to prevent obvious path traversal, though BQ handles this well.
    safe_table_name = table_name.strip()
    
    table_ref = f"{PROJECT_ID}.{BQ_DATASET}.{safe_table_name}"
    
    try:
        table = client.get_table(table_ref)
        return [
            {
                "name": field.name,
                "type": field.field_type,
                "mode": field.mode,
                "description": field.description or ""
            }
            for field in table.schema
        ]
    except Exception as e:
        return [{"error": f"Could not fetch schema for table '{table_name}': {str(e)}"}]


def execute_sql_query(sql: str) -> list[dict] | dict:
    """
    Execute a SELECT-only SQL query against BigQuery.
    """
    if not sql or not sql.strip():
        return {"error": "SQL query cannot be empty"}

    normalized_sql = sql.strip().lower()

    # Basic safety check
    if not normalized_sql.startswith(("select", "with")):
        return {"error": "Only SELECT or WITH statements are allowed"}

    # Set the default dataset so the LLM can write "FROM table"
    job_config = bigquery.QueryJobConfig(
        default_dataset=f"{PROJECT_ID}.{BQ_DATASET}",
        maximum_bytes_billed=100000000  # Cap at 100MB per query for cost safety
    )

    try:
        query_job = client.query(sql, job_config=job_config)
        results = query_job.result()  # Waits for query to complete
        
        # Convert RowIterator to list of dicts
        return [dict(row) for row in results]
        
    except GoogleAPICallError as e:
        # Return the error message to the LLM so it can try to fix the SQL
        return {"error": f"SQL Execution Failed: {e.message}"}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}


def plan_itinerary(city_name: str, num_days: int) -> list[dict] | dict:
    """
    Return top-rated attractions for a city to support itinerary planning.
    Fetches (num_days * 3) attractions ordered by rating descending,
    with aggregated categories and ticket price ranges.
    """
    if not isinstance(num_days, int) or not (1 <= num_days <= 14):
        return {"error": "num_days must be an integer between 1 and 14 (inclusive)."}

    limit = num_days * 3

    sql = """
        SELECT
            a.attraction_name,
            a.description,
            a.rating,
            STRING_AGG(c.category_name, ', ' ORDER BY c.category_name) AS categories,
            MIN(tp.price_eur) AS min_price_eur,
            MAX(tp.price_eur) AS max_price_eur
        FROM attraction AS a
        JOIN city AS ci ON a.city_id = ci.city_id
        JOIN attraction_category AS ac ON a.attraction_id = ac.attraction_id
        JOIN category AS c ON ac.category_id = c.category_id
        LEFT JOIN ticket_price AS tp ON a.attraction_id = tp.attraction_id
        WHERE LOWER(ci.city_name) = LOWER(@city_name)
        GROUP BY a.attraction_id, a.attraction_name, a.description, a.rating
        ORDER BY a.rating DESC
        LIMIT @limit
    """

    job_config = bigquery.QueryJobConfig(
        default_dataset=f"{PROJECT_ID}.{BQ_DATASET}",
        maximum_bytes_billed=100_000_000,
        query_parameters=[
            bigquery.ScalarQueryParameter("city_name", "STRING", city_name),
            bigquery.ScalarQueryParameter("limit", "INT64", limit),
        ],
    )

    try:
        query_job = client.query(sql, job_config=job_config)
        results = query_job.result()
        rows = [dict(row) for row in results]
        if not rows:
            return {"error": f"No attractions found for city '{city_name}'."}
        return rows
    except GoogleAPICallError as e:
        return {"error": f"SQL Execution Failed: {e.message}"}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}