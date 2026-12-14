from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace

from src.sentiment_analysis.presentation import render_results


class RenderResultsTests(unittest.TestCase):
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

    def test_render_results_prints_sentiment_and_opinion(self) -> None:
        scores = SimpleNamespace(positive=0.8, neutral=0.1, negative=0.1)
        assessment = SimpleNamespace(text="excelente", sentiment="positive")
        opinion = SimpleNamespace(
            target=SimpleNamespace(text="servicio", sentiment="positive"),
            assessments=[assessment],
        )
        sentence = SimpleNamespace(
            text="El servicio fue excelente.",
            sentiment="positive",
            confidence_scores=scores,
            mined_opinions=[opinion],
        )
        document = SimpleNamespace(
            is_error=False,
            sentiment="positive",
            confidence_scores=scores,
            sentences=[sentence],
        )
        output = io.StringIO()

        with redirect_stdout(output):
            render_results([document])

        rendered = output.getvalue()
        self.assertIn("Sentimiento: positive", rendered)
        self.assertIn("Elemento evaluado: 'servicio'", rendered)
        self.assertIn("Valoración: 'excelente'", rendered)


if __name__ == "__main__":
    unittest.main()
