from __future__ import annotations

import unittest

from src.sentiment_analysis.config import (
    load_settings,
    validate_endpoint,
    validate_language,
)


class LoadSettingsTests(unittest.TestCase):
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


class EndpointValidationTests(unittest.TestCase):
    def test_validate_endpoint_rejects_project_endpoint(self) -> None:
        with self.assertRaises(ValueError) as context:
            validate_endpoint("https://example.test/api/projects/demo")

        self.assertIn("endpoint del proyecto Foundry", str(context.exception))

    def test_validate_endpoint_rejects_non_https_endpoint(self) -> None:
        with self.assertRaises(ValueError) as context:
            validate_endpoint("http://example.test")

        self.assertIn("debe comenzar con https://", str(context.exception))


class LanguageValidationTests(unittest.TestCase):
    def test_validate_language_accepts_regional_code(self) -> None:
        self.assertEqual(validate_language(" zh-Hans "), "zh-Hans")

    def test_validate_language_rejects_invalid_code(self) -> None:
        with self.assertRaises(ValueError) as context:
            validate_language("español")

        self.assertIn("código", str(context.exception))


if __name__ == "__main__":
    unittest.main()
