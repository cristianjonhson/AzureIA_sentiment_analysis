from __future__ import annotations

from collections.abc import Sequence
from typing import Any, Protocol


class ConfidenceScoresLike(Protocol):
    positive: float
    neutral: float
    negative: float


def show_scores(title: str, scores: ConfidenceScoresLike) -> None:
    """Muestra puntuaciones de confianza como porcentajes."""
    print(title)
    print(f"  Positivo: {scores.positive * 100:.2f} %")
    print(f"  Neutral:  {scores.neutral * 100:.2f} %")
    print(f"  Negativo: {scores.negative * 100:.2f} %")


def render_results(results: Sequence[Any]) -> None:
    """Presenta en consola los resultados del análisis."""
    if not results:
        print("No se recibieron resultados del servicio.")
        return

    document = results[0]

    if document.is_error:
        print(f"Error del documento: {document.error.code}")
        print(document.error.message)
        return

    print("\n=== RESULTADO GENERAL ===")
    print(f"Sentimiento: {document.sentiment}")
    show_scores("Puntuaciones generales:", document.confidence_scores)

    print("\n=== RESULTADO POR ORACIÓN ===")
    for number, sentence in enumerate(document.sentences, start=1):
        print(f"\nOración {number}: {sentence.text}")
        print(f"Sentimiento: {sentence.sentiment}")
        show_scores("Puntuaciones:", sentence.confidence_scores)

        if sentence.mined_opinions:
            print("Opiniones identificadas:")

        for opinion in sentence.mined_opinions:
            target = opinion.target
            print(
                f"  Elemento evaluado: '{target.text}' "
                f"({target.sentiment})"
            )

            for assessment in opinion.assessments:
                print(
                    f"    Valoración: '{assessment.text}' "
                    f"({assessment.sentiment})"
                )
