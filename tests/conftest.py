import pytest
import os
import sys
from unittest.mock import MagicMock

# Ensure project root is in path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

@pytest.fixture(autouse=True)
def mock_env_vars(monkeypatch):
    """Sets required environment variables for config.py before tests run."""
    monkeypatch.setenv("PROJECT_ID", "dummy-project")
    monkeypatch.setenv("REGION", "us-central1")
    monkeypatch.setenv("BQ_DATASET", "dummy_dataset")
    monkeypatch.setenv("GOOGLE_APPLICATION_CREDENTIALS", "dummy.json")

@pytest.fixture
def mock_bigquery_client(mocker):
    """Mocks the BigQuery client to avoid hitting the actual database during offline tests."""
    mock_client = mocker.patch("backend.bigquery_tools.bigquery.Client")
    mock_instance = MagicMock()
    mock_client.return_value = mock_instance
    return mock_instance

@pytest.fixture
def mock_calendar_service(mocker):
    """Mocks the Google Calendar service creation."""
    mock_build = mocker.patch("backend.google_calendar_tools.build")
    # Also mock the get_calendar_service so it doesn't try to read local credentials files
    mock_get_service = mocker.patch("backend.google_calendar_tools.get_calendar_service")
    
    mock_service = MagicMock()
    mock_build.return_value = mock_service
    mock_get_service.return_value = mock_service
    
    return mock_service

@pytest.fixture
def mock_vertex_generative_model(mocker):
    """Mocks the Vertex AI GenerativeModel to avoid live LLM calls."""
    mock_model_class = mocker.patch("backend.chatbot.GenerativeModel")
    # Also patch vertex_client initializer
    mocker.patch("backend.chatbot.init_vertex")
    
    mock_model_instance = MagicMock()
    mock_model_class.return_value = mock_model_instance
    
    mock_chat_session = MagicMock()
    mock_model_instance.start_chat.return_value = mock_chat_session
    
    return {
        "model_class": mock_model_class,
        "model_instance": mock_model_instance,
        "chat_session": mock_chat_session
    }
