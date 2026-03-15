# backend/vertex_client.py

import vertexai
from vertexai.generative_models import GenerativeModel
from backend.config import PROJECT_ID, REGION

_model = None


def init_vertex():
    """
    Initialize Vertex AI and return a singleton Gemini model instance.
    """
    global _model

    if _model is None:
        vertexai.init(
            project=PROJECT_ID,
            location=REGION,
        )
        _model = GenerativeModel("gemini-2.5-flash")

    return _model