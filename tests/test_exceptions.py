import pytest

from trashtruck import EvaluationBudgetExhausted, ObjectiveError, ProblemTooLarge, TrashTruckError


@pytest.mark.parametrize(
    "error, builtin",
    [(ObjectiveError, ValueError), (EvaluationBudgetExhausted, RuntimeError), (ProblemTooLarge, ValueError)],
)
def test_hierarchy(error, builtin):
    assert issubclass(error, TrashTruckError)
    assert issubclass(error, builtin)
    with pytest.raises(TrashTruckError):
        raise error("trash")
