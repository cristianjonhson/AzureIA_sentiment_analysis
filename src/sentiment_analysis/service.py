from __future__ import annotations

from typing import Any, Protocol

from .config import validate_language

DEFAULT_TEXT = (
    "La atencion del personal fue excelente y resolvieron rapidamente "
    "mi solicitud. Sin embargo, la aplicacion presento varios errores "
    "y tardo demasiado en cargar."
)


class SentimentClient(Protocol):
    def analyze_sentiment(
        self,
        documents: list[dict[str, str]],
        show_opinion_mining: bool,
    ) -> Any:
        """Analiza documentos mediante Azure AI Language."""


def build_documents(text: str, language: str) -> list[dict[str, str]]:
    """Construye el payload que espera el SDK de Azure AI Language."""
    return [{"id": "documento-1", "language": language, "text": text}]


def analyze_sentiment(
    client: SentimentClient,
    text: str,
    language: str,
) -> list[Any]:
    """Ejecuta el caso de uso y devuelve los resultados sin presentarlos."""
    documents = build_documents(text=text, language=validate_language(language))
    return list(
        client.analyze_sentiment(
            documents=documents,
            show_opinion_mining=True,
        )
    )
