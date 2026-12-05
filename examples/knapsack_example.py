"""Fill a knapsack five ways and compare what each algorithm brings back.

Run with:  python examples/knapsack_example.py
"""

from trashtruck import KnapsackDumpster, compact, dive, haul, pick, recycle

dumpster = KnapsackDumpster(
    values=[60, 100, 120, 80, 30, 45, 70, 90],
    weights=[10, 20, 30, 15, 5, 10, 25, 20],
    capacity=60,
)

results = [
    recycle(dumpster, population_size=50, generations=100, seed=42),  # Genetic Algorithm
    dive(dumpster, max_evaluations=1000, seed=42),  # Random Search
    pick(dumpster),  # Greedy Knapsack
    compact(dumpster),  # Dynamic Programming (exact)
    haul(dumpster),  # Brute Force enumeration (exact)
]

print(f"{'Algorithm':<30} {'Value':>7} {'Weight':>7}  {'Status':<9} Items")
for result in results:
    items = dumpster.selected_items(result.best_solution)
    weight = dumpster.total_weight(result.best_solution)
    print(f"{result.algorithm:<30} {result.best_objective:>7.0f} {weight:>7}  {result.status.value:<9} {items}")
