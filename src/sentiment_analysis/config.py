from __future__ import annotations

import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from os import PathLike
from urllib.parse import urlsplit

from dotenv import load_dotenv

DEFAULT_LANGUAGE = "es"
LANGUAGE_CODE_PATTERN = re.compile(r"^[a-z]{2,3}(?:-[A-Za-z]{2,4})?$")


@dataclass(frozen=True)
class Settings:
    """Configuración necesaria para conectarse con Azure AI Language."""

    endpoint: str
    key: str


def _remove_wrapping_quotes(value: str) -> str:
    return value.strip().strip("\"'“”")


def validate_endpoint(endpoint: str) -> str:
    """Valida y normaliza el endpoint del recurso Azure AI Language."""
    normalized_endpoint = _remove_wrapping_quotes(endpoint).rstrip("/")
    parsed_endpoint = urlsplit(normalized_endpoint)

    if parsed_endpoint.scheme != "https" or not parsed_endpoint.netloc:
        raise ValueError("LANGUAGE_ENDPOINT debe comenzar con https://")

    if "/api/projects/" in parsed_endpoint.path.lower():
        raise ValueError(
            "Se configuró el endpoint del proyecto Foundry. "
            "Utiliza el endpoint del recurso Azure AI Language."
        )

    return normalized_endpoint


def validate_language(language: str) -> str:
    """Valida y normaliza el código de idioma del documento."""
    normalized_language = language.strip()

    if not LANGUAGE_CODE_PATTERN.fullmatch(normalized_language):
        raise ValueError("El idioma debe usar un código como es, en o zh-Hans.")

    return normalized_language


def load_settings(
    environ: Mapping[str, str] | None = None,
    dotenv_path: str | PathLike[str] | None = None,
) -> Settings:
    """Carga la configuración desde el entorno y, opcionalmente, desde `.env`."""
    load_dotenv(dotenv_path=dotenv_path)
    source = os.environ if environ is None else environ
    endpoint = _remove_wrapping_quotes(source.get("LANGUAGE_ENDPOINT", ""))
    key = _remove_wrapping_quotes(source.get("LANGUAGE_KEY", ""))

    if not endpoint or not key:
        raise ValueError("Faltan las variables LANGUAGE_ENDPOINT o LANGUAGE_KEY.")

    return Settings(endpoint=validate_endpoint(endpoint), key=key)
