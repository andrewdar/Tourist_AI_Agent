import pytest
from unittest.mock import MagicMock
from backend import chatbot

def test_chatbot_routing_to_tool(mock_vertex_generative_model, mocker):
    """
    Test that the chatbot correctly extracts a tool name and calls it,
    then returns the tool result to the LLM.
    """
    # 1. Setup the mock chat session
    mock_chat_session = mock_vertex_generative_model["chat_session"]
    
    # Create a fake response that mimics an LLM requesting a tool call
    mock_tool_call_response = MagicMock()
    mock_part = MagicMock()
    mock_part.function_call.name = "list_tables"
    mock_part.function_call.args = {}
    mock_tool_call_response.candidates = [MagicMock(content=MagicMock(parts=[mock_part]))]
    
    # Create the final text response after the tool result is provided
    mock_final_response = MagicMock()
    # Remove function_call from the final response candidate part
    mock_final_part = MagicMock()
    del mock_final_part.function_call 
    mock_final_response.candidates = [MagicMock(content=MagicMock(parts=[mock_final_part]))]
    mock_final_response.text = "Here are your tables."

    # Instruct the mock chat session to return the tool call first, then the final text
    mock_chat_session.send_message.side_effect = [mock_tool_call_response, mock_final_response]

    # 2. Mock the actual tool implementation to ensure it gets hit
    mock_list_tables = mocker.patch("backend.bigquery_tools.list_tables")
    mock_list_tables.return_value = ["table1", "table2"]

    # 3. Call the logic
    # In chat(), TOOLS_MAP is evaluated at module load, so we'll mock the internal map
    # Temporarily override the map for safety, though mocker.patch works too
    original_map = chatbot.TOOLS_MAP.copy()
    chatbot.TOOLS_MAP["list_tables"] = mock_list_tables
    
    try:
        response_text = chatbot.chat("What tables do you have?")
        
        # 4. Assertions
        assert response_text == "Here are your tables."
        mock_list_tables.assert_called_once()
        
        # Ensure send_message was called twice: once for user prompt, once with func response
        assert mock_chat_session.send_message.call_count == 2
        
    finally:
        chatbot.TOOLS_MAP = original_map
        
def test_chatbot_unknown_tool(mock_vertex_generative_model):
     # Setup a fake tool call for a tool that doesn't exist
    mock_chat_session = mock_vertex_generative_model["chat_session"]
    
    mock_tool_call_response = MagicMock()
    mock_part = MagicMock()
    mock_part.function_call.name = "made_up_tool"
    mock_part.function_call.args = {}
    mock_tool_call_response.candidates = [MagicMock(content=MagicMock(parts=[mock_part]))]
    
    mock_final_response = MagicMock()
    mock_final_part = MagicMock()
    del mock_final_part.function_call 
    mock_final_response.candidates = [MagicMock(content=MagicMock(parts=[mock_final_part]))]
    mock_final_response.text = "I'm sorry, that tool failed."

    mock_chat_session.send_message.side_effect = [mock_tool_call_response, mock_final_response]
    
    response_text = chatbot.chat("Use a fake tool")
    
    assert response_text == "I'm sorry, that tool failed."
    # We verify that send_message was called the second time, meaning it handled the error internally and sent the error JSON back to the model.
    assert mock_chat_session.send_message.call_count == 2
