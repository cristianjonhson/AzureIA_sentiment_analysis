from __future__ import annotations

import unittest
from unittest.mock import Mock

from src.sentiment_analysis.service import analyze_sentiment, build_documents


class BuildDocumentsTests(unittest.TestCase):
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


class AnalyzeSentimentTests(unittest.TestCase):
    def test_analyze_sentiment_injects_client_and_returns_results(self) -> None:
        expected_results = [object()]
        client = Mock()
        client.analyze_sentiment.return_value = expected_results

        results = analyze_sentiment(client, "Texto", "es")

        self.assertEqual(results, expected_results)
        client.analyze_sentiment.assert_called_once_with(
            documents=build_documents("Texto", "es"),
            show_opinion_mining=True,
        )

    def test_analyze_sentiment_rejects_invalid_language_before_calling_client(
        self,
    ) -> None:
        client = Mock()

        with self.assertRaises(ValueError):
            analyze_sentiment(client, "Texto", "español")

        client.analyze_sentiment.assert_not_called()


if __name__ == "__main__":
    unittest.main()
