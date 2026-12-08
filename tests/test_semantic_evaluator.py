import pytest

from app.services import semantic_evaluator


def test_cosine_similarity_identical_vectors():
    result = semantic_evaluator.cosine_similarity(
        [1, 0],
        [1, 0],
    )
    assert result == pytest.approx(1.0)


def test_cosine_similarity_orthogonal_vectors():
    result = semantic_evaluator.cosine_similarity(
        [1, 0],
        [0, 1],
    )
    assert result == pytest.approx(0.0)


def test_cosine_similarity_opposite_vectors():
    result = semantic_evaluator.cosine_similarity(
        [1, 0],
        [-1, 0],
    )
    assert result == pytest.approx(-1.0)


def test_cosine_similarity_rejects_different_dimensions():
    with pytest.raises(ValueError):
        semantic_evaluator.cosine_similarity(
            [1, 0],
            [1, 0, 1],
        )


def test_semantic_evaluation_handles_two_empty_answers():
    result = semantic_evaluator.evaluate_semantic_similarity(
        expected="",
        actual="",
    )

    assert result["passed"] is True
    assert result["score"] == 1.0
    assert result["evaluation_method"] == "semantic"


def test_semantic_evaluation_handles_one_empty_answer():
    result = semantic_evaluator.evaluate_semantic_similarity(
        expected="Python",
        actual="",
    )

    assert result["passed"] is False
    assert result["score"] == 0.0


def test_semantic_evaluation_rejects_invalid_threshold():
    with pytest.raises(ValueError):
        semantic_evaluator.evaluate_semantic_similarity(
            expected="Python",
            actual="Python programming",
            threshold=1.5,
        )


def test_semantic_evaluation_requires_api_key(monkeypatch):
    monkeypatch.setattr(
        semantic_evaluator,
        "AI_ENABLED",
        False,
    )

    with pytest.raises(RuntimeError, match="API key is not configured"):
        semantic_evaluator.evaluate_semantic_similarity(
            expected="Python is a programming language",
            actual="Python is used for programming",
        )