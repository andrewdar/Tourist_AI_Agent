# Tourist Attractions AI Assistant 🌍

## Project Overview
This project is an intelligent conversational agent designed to assist tourists with information about attractions, cities, and ticket prices. It utilizes **Google Vertex AI (Gemini 2.5 Flash)** for natural language understanding and **Google BigQuery** for accurate, real-time data retrieval.

## Key Features (Academic Requirements)
*   **Contextual Awareness:** The bot is primed with a System Message containing the database schema, ensuring it understands domain constraints (e.g., "Currency is EUR").
*   **Function Calling:** The solution utilizes native LLM Function Calling. It does not parse SQL from free-text; instead, the model invokes specific tools (`execute_sql_query`, `list_tables`) which the backend executes safely.
*   **No Hardcoded Logic:** The conversation flow is dynamic. The LLM decides when to query the database and when to answer directly.
*   **Data-Driven:** All answers regarding prices, ratings, and locations are fetched from a BigQuery dataset.

## Architecture
1.  **Frontend:** Streamlit (Python)
2.  **LLM Orchestrator:** Vertex AI SDK (Python)
3.  **Database:** Google BigQuery
4.  **Pattern:** ReAct / Tool-Use Loop

## Project Structure
```text
graduate_project/
├── backend/
│   ├── chatbot.py              # Core Logic: Function Calling Loop & State Management
│   ├── tool_definitions.py     # Vertex AI Tool Schemas
│   ├── bigquery_tools.py       # Database Interface (incl. plan_itinerary)
│   ├── google_calendar_tools.py# Google Calendar OAuth2 Integration
│   ├── config.py               # Environment & Path Management
│   ├── vertex_client.py        # Vertex AI SDK
│   └── system_prompt.txt       # System Instructions & Schema Definition
├── streamlit_app/
│   └── app.py                  # Frontend UI (streaming)
├── tests/
│   ├── conftest.py             # Shared pytest fixtures & mocks
│   ├── test_tools.py           # Unit tests for BigQuery & Calendar tools
│   ├── test_chatbot_routing.py # Unit tests for chatbot tool-routing logic
│   └── test_live.py            # Live integration tests
└── requirements.txt
```

---

## UPDATE TO AGENT — 2026-03-15

### 1. Google Calendar Integration (`backend/google_calendar_tools.py`)
A new module was added to connect the agent to the user's Google Calendar via OAuth 2.0.

-   **`get_calendar_service()`** — handles the full OAuth flow. On first run it opens a browser for user authorization and persists the token to `credentials/token.json` for future sessions. Expired tokens are refreshed automatically.
-   **`add_to_calendar(events)`** — accepts a list of event objects (`summary`, `start_time`, `end_time`, optional `description`) and creates them in the user's primary Google Calendar, returning links to each created event.

### 2. New Tools: `plan_itinerary` and `add_to_calendar`

**`bigquery_tools.plan_itinerary(city_name, num_days)`** — a new dedicated BigQuery function that fetches the top-rated attractions for a given city. It retrieves `num_days × 3` attractions ordered by rating, with aggregated categories and ticket price ranges (min/max EUR), using **parameterized queries** to prevent SQL injection.

Both tools were registered in `tool_definitions.py` and added to `chatbot.TOOLS_MAP`, giving the LLM two new capabilities it can invoke autonomously:

| Tool | Description |
|---|---|
| `plan_itinerary` | Fetch top-rated attractions for a city to build a multi-day trip plan |
| `add_to_calendar` | Save a planned itinerary directly into the user's Google Calendar |

### 3. Streaming Chat (`chatbot.chat_stream`)
A `chat_stream()` generator was added alongside the existing `chat()` function. It yields short italic status messages before each tool call (e.g., `*🔍 Calling \`plan_itinerary\`...*`) so the UI can show real-time progress, then yields the final LLM response as the last chunk. Only the last chunk is saved to conversation history.

### 4. Streamlit UI Improvements (`streamlit_app/app.py`)
-   Switched from `chat()` to `chat_stream()` for a streaming UX — the user sees tool execution status before the final answer.
-   Added a **sidebar** listing bot capabilities (attractions, prices, ratings, city info, itinerary planning).
-   Added targeted error handling for `ResourceExhausted` (quota) and `ServiceUnavailable` (Google Cloud outage) exceptions.

### 5. Test Infrastructure Overhaul (`tests/`)
The original `test_backend.py` was replaced with a proper pytest suite:

| File | What it tests |
|---|---|
| `conftest.py` | Shared fixtures: mocks for BigQuery client, Google Calendar service, and Vertex AI `GenerativeModel` / `init_vertex` |
| `test_tools.py` | Unit tests for `list_tables`, `describe_table`, `execute_sql_query`, and `add_to_calendar` — all run offline via mocks |
| `test_chatbot_routing.py` | Verifies the chatbot correctly routes tool calls, passes results back to the LLM, and handles unknown tool names gracefully |
| `test_live.py` | Live integration tests against real GCP services |