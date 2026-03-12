"""
chatbot/
--------
Module chatbot juridique béninois.
Expose les fonctions principales du module.
"""

from .ingest import run_ingestion
from .retriever import load_retriever, get_context
from .llm import get_mistral_client, generate_response

__all__ = [
    "run_ingestion",
    "load_retriever",
    "get_context",
    "get_mistral_client",
    "generate_response",
]