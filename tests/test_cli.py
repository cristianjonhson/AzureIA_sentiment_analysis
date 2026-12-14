from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import Mock, patch

from src.sentiment_analysis.cli import main, parse_args
from src.sentiment_analysis.config import Settings


class ParseArgsTests(unittest.TestCase):
    def test_parse_args_reads_text_and_language(self) -> None:
        args = parse_args(["--text", "Texto", "--language", "en"])

        self.assertEqual(args.text, "Texto")
        self.assertEqual(args.language, "en")


class MainTests(unittest.TestCase):
    @patch("src.sentiment_analysis.cli.render_results")
    @patch("src.sentiment_analysis.cli.analyze_sentiment")
    @patch("src.sentiment_analysis.cli.create_client")
    @patch("src.sentiment_analysis.cli.load_settings")
    def test_main_orchestrates_successful_flow(
        self,
        load_settings_mock,
        create_client_mock,
        analyze_sentiment_mock,
        render_results_mock,
    ) -> None:
        settings = Settings("https://example.test", "key")
        client = Mock()
        results = [object()]
        load_settings_mock.return_value = settings
        create_client_mock.return_value = client
        analyze_sentiment_mock.return_value = results

        exit_code = main(["--text", "Texto", "--language", "es"])

        self.assertEqual(exit_code, 0)
        load_settings_mock.assert_called_once_with()
        create_client_mock.assert_called_once_with(settings)
        analyze_sentiment_mock.assert_called_once_with(
            client=client,
            text="Texto",
            language="es",
        )
        render_results_mock.assert_called_once_with(results)

    @patch("src.sentiment_analysis.cli.load_settings")
    def test_main_returns_error_code_for_invalid_configuration(
        self,
        load_settings_mock,
    ) -> None:
        load_settings_mock.side_effect = ValueError("Configuración inválida")

        with redirect_stdout(io.StringIO()):
            exit_code = main([])

        self.assertEqual(exit_code, 1)


if __name__ == "__main__":
    unittest.main()
