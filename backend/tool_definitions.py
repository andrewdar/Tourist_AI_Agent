# backend/tool_definitions.py

from vertexai.generative_models import FunctionDeclaration, Tool

list_tables_tool = FunctionDeclaration(
    name="list_tables",
    description="List all tables in the BigQuery dataset",
    parameters={"type": "object", "properties": {}},
)

describe_table_tool = FunctionDeclaration(
    name="describe_table",
    description="Get schema of a specific table",
    parameters={
        "type": "object",
        "properties": {
            "table_name": {"type": "string"},
        },
        "required": ["table_name"],
    },
)

execute_sql_query_tool = FunctionDeclaration(
    name="execute_sql_query",
    description="Execute a SELECT SQL query against BigQuery",
    parameters={
        "type": "object",
        "properties": {
            "sql": {"type": "string"},
        },
        "required": ["sql"],
    },
)

plan_itinerary_tool = FunctionDeclaration(
    name="plan_itinerary",
    description=(
        "Fetch top-rated tourist attractions for a given city to help plan a multi-day itinerary. "
        "Returns attraction name, description, rating, categories, and ticket price range in EUR. "
        "Use this when the user asks to plan a trip or itinerary for a city."
    ),
    parameters={
        "type": "object",
        "properties": {
            "city_name": {
                "type": "string",
                "description": "The name of the city to plan the itinerary for.",
            },
            "num_days": {
                "type": "integer",
                "description": "Number of days for the itinerary (1-14). 3 attractions are selected per day.",
            },
        },
        "required": ["city_name", "num_days"],
    },
)

add_to_calendar_tool = FunctionDeclaration(
    name="add_to_calendar",
    description=(
        "Add a list of scheduled tourist activities to the user's Google Calendar. "
        "Use this right after planning an itinerary if the user indicates they want to save or schedule it."
    ),
    parameters={
        "type": "object",
        "properties": {
            "events": {
                "type": "array",
                "description": "List of event objects to add to the calendar.",
                "items": {
                    "type": "object",
                    "properties": {
                        "summary": {"type": "string", "description": "Title of the event (e.g., 'Visit Louvre Museum')."},
                        "start_time": {"type": "string", "description": "ISO 8601 formatted start time (e.g., '2023-10-25T10:00:00Z')."},
                        "end_time": {"type": "string", "description": "ISO 8601 formatted end time (e.g., '2023-10-25T12:00:00Z')."},
                        "description": {"type": "string", "description": "Optional details or notes about the activity."}
                    },
                    "required": ["summary", "start_time", "end_time"]
                }
            }
        },
        "required": ["events"],
    },
)

bigquery_tool = Tool(
    function_declarations=[
        list_tables_tool,
        describe_table_tool,
        execute_sql_query_tool,
        plan_itinerary_tool,
        add_to_calendar_tool,
    ]
)