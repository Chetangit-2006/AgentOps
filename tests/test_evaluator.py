
from app.services.evaluator import evaluate_answer


def test_identical_answers_pass():
    result = evaluate_answer("Hello World", "Hello World")
    assert result["passed"] is True
    assert result["score"] == 1.0


def test_case_differences_pass():
    result = evaluate_answer("Python", "PYTHON")
    assert result["passed"] is True


def test_leading_and_trailing_spaces_pass():
    result = evaluate_answer(" Python ", "Python")
    assert result["passed"] is True


def test_different_answers_fail():
    result = evaluate_answer("Python", "Java")
    assert result["passed"] is False
    assert result["score"] == 0.0


def test_empty_answers_match():
    result = evaluate_answer("", "")
    assert result["passed"] is True


def test_one_empty_answer_fails():
    result = evaluate_answer("Python", "")
    assert result["passed"] is False


def test_internal_whitespace_difference_fails():
    result = evaluate_answer("Hello World", "Hello  World")
    assert result["passed"] is False
