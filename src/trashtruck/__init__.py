"""TrashTruck — Taking Out the Computational Trash.

A vendor-neutral optimization toolkit from the FoodTruck Python Tools
ecosystem. Define a problem, pick an algorithm, and get back a standardized,
transparent result.

Every themed name has a descriptive technical twin. Both point at the same
implementation:

=====================  =================================  =================
Themed                 Descriptive                        Convenience call
=====================  =================================  =================
``Dumpster``           ``BinaryOptimizationProblem``
``KnapsackDumpster``   ``KnapsackProblem``
``SludgeTank``         ``ContinuousOptimizationProblem``
``TrashBag``           ``BinaryCandidate``
``Sludge``             ``ContinuousCandidate``
``SortingStation``     ``ObjectiveEvaluator``
``WeighStation``       ``OptimizationResult``
``Recycler``           ``GeneticAlgorithm``               ``recycle()``
``DumpsterDiver``      ``RandomSearch``                   ``dive()``
``GarbagePicker``      ``GreedyKnapsack``                 ``pick()``
``TrashCompactor``     ``DynamicProgrammingKnapsack``     ``compact()``
``Landfill``           ``BruteForceKnapsack``             ``haul()``
``TrashPandas``        ``ParticleSwarmOptimization``      ``scavenge()``
=====================  =================================  =================
"""

import logging

from trashtruck.dumpster import (
    BinaryOptimizationProblem,
    Dumpster,
    KnapsackDumpster,
    KnapsackProblem,
)
from trashtruck.dumpster_diver import DumpsterDiver, RandomSearch, dive
from trashtruck.exceptions import (
    EvaluationBudgetExhausted,
    ObjectiveError,
    ProblemTooLarge,
    TrashTruckError,
)
from trashtruck.garbage_picker import GarbagePicker, GreedyKnapsack, pick
from trashtruck.landfill import BruteForceKnapsack, Landfill, haul
from trashtruck.recycler import GeneticAlgorithm, Recycler, recycle
from trashtruck.sludge_tank import (
    ContinuousCandidate,
    ContinuousOptimizationProblem,
    Sludge,
    SludgeTank,
)
from trashtruck.sorting_station import Evaluation, ObjectiveEvaluator, SortingStation
from trashtruck.trash_bag import BinaryCandidate, TrashBag
from trashtruck.trash_compactor import DynamicProgrammingKnapsack, TrashCompactor, compact
from trashtruck.trash_pandas import ParticleSwarmOptimization, TrashPandas, scavenge
from trashtruck.weigh_station import (
    OptimizationResult,
    Status,
    TerminationReason,
    WeighStation,
)

__version__ = "2026.12.3"

# A library must never configure the application's logging; this only keeps
# Python from printing "no handler" warnings for TrashTruck's debug messages.
logging.getLogger(__name__).addHandler(logging.NullHandler())

__all__ = [
    "__version__",
    # Problems
    "Dumpster",
    "BinaryOptimizationProblem",
    "KnapsackDumpster",
    "KnapsackProblem",
    "SludgeTank",
    "ContinuousOptimizationProblem",
    # Candidates and evaluation
    "TrashBag",
    "BinaryCandidate",
    "Sludge",
    "ContinuousCandidate",
    "SortingStation",
    "ObjectiveEvaluator",
    "Evaluation",
    # Results
    "WeighStation",
    "OptimizationResult",
    "Status",
    "TerminationReason",
    # Algorithms
    "Recycler",
    "GeneticAlgorithm",
    "recycle",
    "DumpsterDiver",
    "RandomSearch",
    "dive",
    "GarbagePicker",
    "GreedyKnapsack",
    "pick",
    "TrashCompactor",
    "DynamicProgrammingKnapsack",
    "compact",
    "Landfill",
    "BruteForceKnapsack",
    "haul",
    "TrashPandas",
    "ParticleSwarmOptimization",
    "scavenge",
    # Exceptions
    "TrashTruckError",
    "ObjectiveError",
    "EvaluationBudgetExhausted",
    "ProblemTooLarge",
]
