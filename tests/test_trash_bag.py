import numpy as np
import pytest

from trashtruck.trash_bag import (
    copy_bag,
    empty_bag,
    random_bag,
    random_population,
    validate_bag,
)


class TestValidateBag:
    @pytest.mark.parametrize(
        "candidate",
        [[0, 1, 1], (1, 0, 0), [True, False, True], np.array([1, 0, 1], dtype=np.int64), [1.0, 0.0, 1.0]],
    )
    def test_accepts_binary_sequences(self, candidate):
        bag = validate_bag(candidate, 3)
        assert bag.dtype == np.int8
        assert bag.tolist() == [int(value) for value in candidate]

    def test_returns_a_copy(self):
        source = np.array([0, 1, 0], dtype=np.int8)
        bag = validate_bag(source)
        bag[0] = 1
        assert source[0] == 0

    @pytest.mark.parametrize("candidate", [[0, 2, 1], [-1, 0], [0.5, 1], [np.nan, 1]])
    def test_rejects_non_binary_values(self, candidate):
        with pytest.raises(ValueError, match="0 and 1"):
            validate_bag(candidate)

    def test_rejects_wrong_length(self):
        with pytest.raises(ValueError, match="expected 4"):
            validate_bag([0, 1, 1], 4)

    def test_rejects_empty(self):
        with pytest.raises(ValueError, match="empty"):
            validate_bag([])

    def test_rejects_two_dimensional(self):
        with pytest.raises(ValueError, match="one-dimensional"):
            validate_bag([[0, 1], [1, 0]])

    @pytest.mark.parametrize("candidate", [["a", "b"], [None, 1], "0101"])
    def test_rejects_non_numeric(self, candidate):
        with pytest.raises((TypeError, ValueError)):
            validate_bag(candidate)

    def test_rejects_ragged(self):
        with pytest.raises((TypeError, ValueError)):
            validate_bag([[0, 1], [1]])


class TestConstruction:
    def test_empty_bag(self):
        bag = empty_bag(5)
        assert bag.dtype == np.int8
        assert bag.tolist() == [0] * 5

    @pytest.mark.parametrize("length", [0, -3])
    def test_rejects_non_positive_length(self, length):
        with pytest.raises(ValueError):
            empty_bag(length)

    @pytest.mark.parametrize("length", [2.0, "3", True])
    def test_rejects_non_integer_length(self, length):
        with pytest.raises(TypeError):
            empty_bag(length)

    def test_copy_is_independent(self):
        bag = np.array([1, 0, 1], dtype=np.int8)
        duplicate = copy_bag(bag)
        duplicate[0] = 0
        assert bag[0] == 1 and duplicate.dtype == np.int8


class TestRandomGeneration:
    def test_random_bag_is_binary_with_right_length(self):
        bag = random_bag(50, np.random.default_rng(0))
        assert bag.shape == (50,) and bag.dtype == np.int8
        assert set(bag.tolist()) <= {0, 1}

    def test_seeded_generation_is_reproducible(self):
        first = random_bag(30, np.random.default_rng(7))
        second = random_bag(30, np.random.default_rng(7))
        assert np.array_equal(first, second)

    def test_different_seeds_differ(self):
        assert not np.array_equal(random_bag(64, np.random.default_rng(1)), random_bag(64, np.random.default_rng(2)))

    def test_random_population_shape(self):
        population = random_population(6, 4, np.random.default_rng(0))
        assert population.shape == (6, 4) and population.dtype == np.int8

    @pytest.mark.parametrize("size", [0, -1, True, 1.5])
    def test_random_population_rejects_bad_size(self, size):
        with pytest.raises(ValueError):
            random_population(size, 4, np.random.default_rng(0))

    def test_bits_are_roughly_balanced(self):
        bag = random_bag(10_000, np.random.default_rng(3))
        assert 0.45 < bag.mean() < 0.55
