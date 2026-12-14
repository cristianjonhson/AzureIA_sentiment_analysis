from __future__ import annotations

import unittest
from unittest.mock import patch

from src.sentiment_analysis.client import create_client
from src.sentiment_analysis.config import Settings


class CreateClientTests(unittest.TestCase):
    @patch("src.sentiment_analysis.client.TextAnalyticsClient")
    def test_create_client_uses_settings(self, client_class) -> None:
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


if __name__ == "__main__":
    unittest.main()
