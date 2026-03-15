# backend/chatbot.py

import os
from vertexai.generative_models import (
    GenerativeModel,
    Content,
    Part,
)
from backend.vertex_client import init_vertex
from backend.tool_definitions import bigquery_tool
from backend import bigquery_tools
from backend.google_calendar_tools import add_to_calendar

# Load System Prompt
PROMPT_PATH = os.path.join(os.path.dirname(__file__), "system_prompt.txt")

try:
    with open(PROMPT_PATH, "r", encoding="utf-8") as f:
        SYSTEM_INSTRUCTION = f.read()
except FileNotFoundError:
    SYSTEM_INSTRUCTION = "You are a helpful assistant. Use the database tools provided."
    print(f"WARNING: System prompt file not found at {PROMPT_PATH}")

# Tool Mapping
TOOLS_MAP = {
    "list_tables": bigquery_tools.list_tables,
    "describe_table": bigquery_tools.describe_table,
    "execute_sql_query": bigquery_tools.execute_sql_query,
    "plan_itinerary": bigquery_tools.plan_itinerary,
    "add_to_calendar": add_to_calendar,
}

# Helper: Convert Chat History to Vertex AI Format
def _convert_history_to_vertex(chat_history: list[dict]) -> list[Content]:
    """
    Converts a list of {"role": "user"|"assistant", "content": "..."} 
    into Vertex AI Content objects.
    """
    vertex_history = []
    if not chat_history:
        return vertex_history

    for msg in chat_history:
        # Map 'assistant' to 'model' for Vertex AI
        role = "model" if msg["role"] == "assistant" else "user"
        vertex_history.append(
            Content(role=role, parts=[Part.from_text(msg["content"])])
        )
    return vertex_history


# Main Chat Logic
def chat(user_message: str, chat_history: list[dict] | None = None) -> str:
    """
    Handles the chat interaction loop.
    """
    
    # Ensure Vertex AI is initialized (project/region)
    base_model = init_vertex()
    
    # Initialize the specific model instance with System Instructions and Tools
    # We do this here to ensure every session gets the fresh prompt and tools
    model = GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=[SYSTEM_INSTRUCTION],
        tools=[bigquery_tool], 
    )

    vertex_history = _convert_history_to_vertex(chat_history or [])
    
    # Start the chat session with history
    chat_session = model.start_chat(history=vertex_history)

    # Send User Message
    response = chat_session.send_message(user_message)

    # Tool Execution Loop
    max_turns = 5
    current_turn = 0

    while current_turn < max_turns:
        # Extract function call from the first candidate part
        try:
            part = response.candidates[0].content.parts[0]
            function_call = part.function_call
        except (IndexError, AttributeError):
            function_call = None

        # If no function call, we have the final text response
        if not function_call:
            return response.text

        # Handle Function Call (Dynamic Tool Execution)
        fn_name = function_call.name
        fn_args = dict(function_call.args)
        
        # Debug Logging
        print(f"🤖 Model requests tool: {fn_name}")

        if fn_name not in TOOLS_MAP:
            tool_output = {"error": f"Unknown tool: {fn_name}"}
        else:
            try:
                tool_output = TOOLS_MAP[fn_name](**fn_args)
            except Exception as e:
                tool_output = {"error": str(e)}

        # Send Result Back to Model
        # Provide the result back to the model so it can generate the next response
        response = chat_session.send_message(
            Part.from_function_response(
                name=fn_name,
                response={"result": tool_output}
            )
        )
        
        current_turn += 1

    return "⚠️ The conversation loop exceeded the limit."


# Streaming Chat Logic
def chat_stream(user_message: str, chat_history: list[dict] | None = None):
    """
    Generator version of chat().
    Yields a short italic status string before each tool call, then yields
    the final LLM response text as the last chunk.
    Callers should save only chunks[-1] to conversation history.
    """
    init_vertex()

    model = GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=[SYSTEM_INSTRUCTION],
        tools=[bigquery_tool],
    )

    vertex_history = _convert_history_to_vertex(chat_history or [])
    chat_session = model.start_chat(history=vertex_history)

    response = chat_session.send_message(user_message)

    max_turns = 5
    current_turn = 0

    while current_turn < max_turns:
        try:
            part = response.candidates[0].content.parts[0]
            function_call = part.function_call
        except (IndexError, AttributeError):
            function_call = None

        if not function_call:
            yield response.text
            return

        fn_name = function_call.name
        fn_args = dict(function_call.args)

        print(f"🤖 Model requests tool: {fn_name}")
        yield f"*🔍 Calling `{fn_name}`...*\n\n"

        if fn_name not in TOOLS_MAP:
            tool_output = {"error": f"Unknown tool: {fn_name}"}
        else:
            try:
                tool_output = TOOLS_MAP[fn_name](**fn_args)
            except Exception as e:
                tool_output = {"error": str(e)}

        response = chat_session.send_message(
            Part.from_function_response(
                name=fn_name,
                response={"result": tool_output},
            )
        )

        current_turn += 1

    yield "⚠️ The conversation loop exceeded the limit."
