from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace
from unittest.mock import patch

from src.sentiment_analysis.client import create_client
from src.sentiment_analysis.config import (
    Settings,
    load_settings,
    validate_endpoint,
    validate_language,
)
from src.sentiment_analysis.presentation import render_results
from src.sentiment_analysis.service import analyze_sentiment, build_documents


class ConfigurationTests(unittest.TestCase):
    def test_load_settings_reads_and_normalizes_environment(self) -> None:
        settings = load_settings(
            environ={
                "LANGUAGE_ENDPOINT": "'https://example.cognitiveservices.azure.com/'",
                "LANGUAGE_KEY": '"key-value"',
            }
        )

        self.assertEqual(
            settings.endpoint,
            "https://example.cognitiveservices.azure.com",
        )
        self.assertEqual(settings.key, "key-value")

    def test_load_settings_fails_when_required_values_are_missing(self) -> None:
        with self.assertRaises(ValueError) as context:
            load_settings(environ={})

        self.assertIn("Faltan las variables", str(context.exception))

    def test_validate_endpoint_rejects_project_endpoint(self) -> None:
        with self.assertRaises(ValueError) as context:
            validate_endpoint("https://example.test/api/projects/demo")

        self.assertIn("endpoint del proyecto Foundry", str(context.exception))

    def test_validate_endpoint_rejects_non_https_endpoint(self) -> None:
        with self.assertRaises(ValueError) as context:
            validate_endpoint("http://example.test")

        self.assertIn("debe comenzar con https://", str(context.exception))

    def test_validate_language_accepts_regional_code(self) -> None:
        self.assertEqual(validate_language(" zh-Hans "), "zh-Hans")

    def test_validate_language_rejects_invalid_code(self) -> None:
        with self.assertRaises(ValueError) as context:
            validate_language("español")

        self.assertIn("código", str(context.exception))


class ClientTests(unittest.TestCase):
    @patch("src.sentiment_analysis.client.TextAnalyticsClient")
    def test_create_client_uses_validated_settings(self, client_class) -> None:
        settings = Settings(
            endpoint="https://example.cognitiveservices.azure.com",
            key="key-value",
        )

        create_client(settings)

        client_class.assert_called_once()
        self.assertEqual(
            client_class.call_args.kwargs["endpoint"],
            settings.endpoint,
        )
        self.assertEqual(
            client_class.call_args.kwargs["credential"].key,
            settings.key,
        )


class ServiceTests(unittest.TestCase):
    def test_build_documents_returns_expected_payload(self) -> None:
        self.assertEqual(
            build_documents("Texto de prueba", "es"),
            [
                {
                    "id": "documento-1",
                    "language": "es",
                    "text": "Texto de prueba",
                }
            ],
        )

    def test_analyze_sentiment_injects_client_and_returns_results(self) -> None:
        expected_results = [object()]
        client = SimpleNamespace(
            analyze_sentiment=lambda **kwargs: (
                self.assertEqual(
                    kwargs,
                    {
                        "documents": build_documents("Texto", "es"),
                        "show_opinion_mining": True,
                    },
                ),
                expected_results,
            )[1]
        )

        results = analyze_sentiment(client, "Texto", "es")

        self.assertEqual(results, expected_results)

    def test_analyze_sentiment_rejects_invalid_language_before_calling_client(
        self,
    ) -> None:
        client = SimpleNamespace(analyze_sentiment=unittest.mock.Mock())

        with self.assertRaises(ValueError):
            analyze_sentiment(client, "Texto", "español")

        client.analyze_sentiment.assert_not_called()


class PresentationTests(unittest.TestCase):
    def test_render_results_reports_empty_response(self) -> None:
        output = io.StringIO()

        with redirect_stdout(output):
            render_results([])

        self.assertIn("No se recibieron resultados", output.getvalue())

    def test_render_results_reports_document_error(self) -> None:
        document = SimpleNamespace(
            is_error=True,
            error=SimpleNamespace(code="InvalidDocument", message="Texto inválido"),
        )
        output = io.StringIO()

        with redirect_stdout(output):
            render_results([document])

        self.assertIn("InvalidDocument", output.getvalue())
        self.assertIn("Texto inválido", output.getvalue())


if __name__ == "__main__":
    unittest.main()
