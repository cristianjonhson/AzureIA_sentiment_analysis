from __future__ import annotations

from azure.ai.textanalytics import TextAnalyticsClient
from azure.core.credentials import AzureKeyCredential

from .config import Settings


def create_client(settings: Settings) -> TextAnalyticsClient:
    """Construye el cliente de Azure AI Language desde la configuración validada."""
    return TextAnalyticsClient(
        endpoint=settings.endpoint,
        credential=AzureKeyCredential(settings.key),
    )
