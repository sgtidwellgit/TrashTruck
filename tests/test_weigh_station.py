import json

import pytest

from trashtruck import OptimizationResult, Status, TerminationReason, WeighStation


def make(**overrides):
    fields = dict(
        algorithm="Genetic Algorithm",
        best_solution=(1, 0, 1),
        best_objective=4.0,
        is_feasible=True,
        status=Status.FEASIBLE,
        evaluations=100,
        iterations=10,
        execution_time=0.25,
        seed=42,
        termination_reason=TerminationReason.GENERATION_LIMIT,
    )
    fields.update(overrides)
    return WeighStation(**fields)


def no_solution(**overrides):
    fields = dict(best_solution=None, best_objective=None, is_feasible=False, status=Status.NO_SOLUTION)
    fields.update(overrides)
    return make(**fields)


def test_alias():
    assert OptimizationResult is WeighStation


def test_frozen():
    result = make()
    with pytest.raises(AttributeError):
        result.best_objective = 5.0


def test_enum_values_are_strings():
    assert str(Status.OPTIMAL) == "OPTIMAL" and Status.FEASIBLE == "FEASIBLE"
    assert str(TerminationReason.EVALUATION_BUDGET) == "EVALUATION_BUDGET"
    assert {status.value for status in Status} == {"OPTIMAL", "FEASIBLE", "NO_SOLUTION"}


def test_to_dict_is_json_compatible():
    data = make().to_dict()
    assert json.loads(json.dumps(data)) == data
    assert data["best_solution"] == [1, 0, 1]
    assert data["status"] == "FEASIBLE"
    assert data["termination_reason"] == "GENERATION_LIMIT"
    assert set(data) == {
        "algorithm", "best_solution", "best_objective", "is_feasible", "status",
        "evaluations", "iterations", "execution_time", "seed", "termination_reason",
    }


def test_unavailable_metrics_are_none():
    data = make(
        evaluations=None, iterations=None, seed=None, status=Status.OPTIMAL,
        termination_reason=TerminationReason.COMPLETED,
    ).to_dict()
    assert data["evaluations"] is None and data["iterations"] is None and data["seed"] is None
    assert json.loads(json.dumps(data)) == data


def test_missing_solution():
    result = no_solution()
    assert result.best_solution is None and not result.is_feasible
    data = result.to_dict()
    assert data["best_solution"] is None and data["best_objective"] is None
    assert data["status"] == "NO_SOLUTION"


@pytest.mark.parametrize(
    "overrides",
    [
        dict(best_objective=None),  # solution without objective
        dict(best_solution=None),  # objective without solution
        dict(is_feasible=False),  # solution but flagged infeasible
        dict(status=Status.NO_SOLUTION),  # solution but NO_SOLUTION
        dict(best_objective=float("nan")),
        dict(execution_time=-1.0),
        dict(evaluations=-1),
        dict(iterations=-5),
    ],
)
def test_inconsistent_results_rejected(overrides):
    with pytest.raises(ValueError):
        make(**overrides)


@pytest.mark.parametrize("status", [Status.FEASIBLE, Status.OPTIMAL])
def test_no_solution_requires_no_solution_status(status):
    with pytest.raises(ValueError):
        no_solution(status=status)


def test_no_solution_cannot_claim_feasible():
    with pytest.raises(ValueError):
        no_solution(is_feasible=True)


def test_status_and_reason_types_enforced():
    with pytest.raises(TypeError):
        make(status="FEASIBLE")
    with pytest.raises(TypeError):
        make(termination_reason="GENERATION_LIMIT")


def test_continuous_solution_round_trips_through_json():
    result = make(
        algorithm="Particle Swarm Optimization",
        best_solution=(0.25, -1.5),
        best_objective=2.3125,
        termination_reason=TerminationReason.ITERATION_LIMIT,
    )
    data = result.to_dict()
    assert json.loads(json.dumps(data)) == data
    assert data["best_solution"] == [0.25, -1.5]
    assert data["termination_reason"] == "ITERATION_LIMIT"


def test_termination_reasons():
    assert {reason.value for reason in TerminationReason} == {
        "COMPLETED", "GENERATION_LIMIT", "ITERATION_LIMIT", "EVALUATION_BUDGET",
    }
