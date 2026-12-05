import math

import numpy as np
import pytest

from trashtruck import (
    ContinuousCandidate,
    ContinuousOptimizationProblem,
    Dumpster,
    Sludge,
    SludgeTank,
)
from trashtruck.exceptions import ObjectiveError


def sphere(x):
    return float((x**2).sum())


def make(**overrides):
    fields = dict(lower=[-1.0, -2.0, -3.0], upper=[1.0, 2.0, 3.0], objective=sphere, direction="minimize")
    fields.update(overrides)
    return SludgeTank(**fields)


class TestConstruction:
    def test_aliases(self):
        assert ContinuousOptimizationProblem is SludgeTank
        assert ContinuousCandidate is Sludge

    def test_basic_properties(self):
        tank = make()
        assert tank.dimensions == 3
        assert tank.direction == "minimize"
        assert tank.lower.tolist() == [-1.0, -2.0, -3.0]
        assert tank.upper.dtype == np.float64
        assert not tank.has_repair
        assert repr(tank) == "SludgeTank(dimensions=3, direction='minimize')"

    def test_not_a_binary_problem(self):
        assert not isinstance(make(), Dumpster)

    def test_integer_bounds_accepted(self):
        tank = make(lower=[0, 0], upper=[1, 10])
        assert tank.lower.dtype == np.float64 and tank.upper.tolist() == [1.0, 10.0]

    def test_bounds_are_read_only_copies(self):
        lower = np.array([0.0, 0.0])
        tank = make(lower=lower, upper=[1.0, 1.0])
        lower[0] = -5.0
        assert tank.lower[0] == 0.0
        with pytest.raises(ValueError):
            tank.lower[0] = 3.0

    @pytest.mark.parametrize(
        "lower, upper",
        [
            ([0.0, 0.0], [1.0]),  # length mismatch
            ([], []),  # empty
            ([1.0], [1.0]),  # equal bounds
            ([2.0], [1.0]),  # reversed
            ([-math.inf], [0.0]),
            ([0.0], [math.nan]),
            ([[0.0]], [[1.0]]),  # two-dimensional
            ([-1e308], [1e308]),  # width overflows
        ],
    )
    def test_invalid_bounds(self, lower, upper):
        with pytest.raises(ValueError):
            make(lower=lower, upper=upper)

    @pytest.mark.parametrize("bad", ["abc", [True, False], [1 + 2j], [None, 1.0], object(), [[0.0], [0.0, 1.0]]])
    def test_bounds_must_be_real_numbers(self, bad):
        with pytest.raises(TypeError):
            make(lower=bad, upper=[1.0, 1.0])

    @pytest.mark.parametrize(
        "overrides, error",
        [
            (dict(objective="sum"), TypeError),
            (dict(direction="up"), ValueError),
            (dict(direction=None), ValueError),
            (dict(feasibility=3), TypeError),
            (dict(repair="fix"), TypeError),
        ],
    )
    def test_invalid_functions(self, overrides, error):
        with pytest.raises(error):
            make(**overrides)


class TestValidation:
    def test_returns_float_copy(self):
        source = np.array([0, 1, 2])
        checked = make().validate(source)
        assert checked.dtype == np.float64 and checked.tolist() == [0.0, 1.0, 2.0]
        checked[0] = 0.5
        assert source[0] == 0

    def test_bounds_are_inclusive(self):
        assert make().validate([1.0, -2.0, 3.0]).tolist() == [1.0, -2.0, 3.0]

    @pytest.mark.parametrize(
        "candidate",
        [[0.0, 0.0], [0.0, 0.0, 0.0, 0.0], [1.5, 0.0, 0.0], [0.0, -2.1, 0.0], [math.nan, 0.0, 0.0], [[0.0, 0.0, 0.0]]],
    )
    def test_rejects_invalid_values(self, candidate):
        with pytest.raises(ValueError):
            make().validate(candidate)

    @pytest.mark.parametrize("candidate", ["abc", [True, False, True], [None, 0.0, 0.0]])
    def test_rejects_non_numbers(self, candidate):
        with pytest.raises(TypeError):
            make().validate(candidate)


class TestFunctions:
    def test_objective(self):
        assert make().objective([1.0, 1.0, 1.0]) == 3.0

    def test_objective_receives_read_only_float_array(self):
        seen = {}

        def spy(x):
            seen["dtype"] = x.dtype
            seen["writeable"] = x.flags.writeable
            return 0.0

        make(objective=spy).objective([0, 0, 0])
        assert seen == {"dtype": np.float64, "writeable": False}

    def test_feasibility(self):
        tank = make(feasibility=lambda x: x.sum() <= 1.0)
        assert tank.is_feasible([0.5, 0.5, 0.0])
        assert not tank.is_feasible([1.0, 1.0, 0.0])

    def test_without_feasibility_everything_in_bounds_is_feasible(self):
        assert make().is_feasible([1.0, 2.0, 3.0])

    def test_repair(self):
        tank = make(repair=lambda x: np.zeros_like(x))
        assert tank.has_repair
        assert tank.repair([1.0, 1.0, 1.0]).tolist() == [0.0, 0.0, 0.0]

    def test_repair_default_returns_copy(self):
        assert make().repair([0.5, 0.0, 0.0]).tolist() == [0.5, 0.0, 0.0]

    def test_repair_must_stay_in_bounds(self):
        tank = make(repair=lambda x: [5.0, 0.0, 0.0])
        with pytest.raises(ObjectiveError, match="invalid candidate"):
            tank.repair([0.0, 0.0, 0.0])

    @pytest.mark.parametrize("value", [math.nan, math.inf, "1", True, None])
    def test_objective_must_return_finite_real(self, value):
        with pytest.raises(ObjectiveError):
            make(objective=lambda x: value).objective([0.0, 0.0, 0.0])

    def test_objective_exception_is_wrapped(self):
        def broken(x):
            raise ZeroDivisionError("boom")

        with pytest.raises(ObjectiveError, match="boom") as info:
            make(objective=broken).objective([0.0, 0.0, 0.0])
        assert isinstance(info.value.__cause__, ZeroDivisionError)

    def test_feasibility_must_return_bool(self):
        with pytest.raises(ObjectiveError):
            make(feasibility=lambda x: 1).is_feasible([0.0, 0.0, 0.0])
