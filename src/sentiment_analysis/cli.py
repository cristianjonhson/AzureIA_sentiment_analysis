from __future__ import annotations

import argparse
from collections.abc import Sequence

from azure.core.exceptions import AzureError

from .client import create_client
from .config import DEFAULT_LANGUAGE, load_settings
from .presentation import render_results
from .service import DEFAULT_TEXT, analyze_sentiment


def parse_args(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    """Parsea los argumentos opcionales de la línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Analiza sentimiento con Azure AI Language."
    )
    parser.add_argument("--text", default=DEFAULT_TEXT, help="Texto a analizar.")
    parser.add_argument(
        "--language",
        default=DEFAULT_LANGUAGE,
        help="Código de idioma del texto (ejemplo: es, en).",
    )
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Ejecuta el flujo CLI y devuelve un código de salida."""
    args = parse_args(arguments)

    try:
        settings = load_settings()
        client = create_client(settings)
        results = analyze_sentiment(
            client=client,
            text=args.text,
            language=args.language,
        )
        render_results(results)
    except (ValueError, AzureError) as error:
        print(f"Error: {error}")
        return 1

    return 0
