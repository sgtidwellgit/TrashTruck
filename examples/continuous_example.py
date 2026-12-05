"""Optimize a continuous problem with Particle Swarm Optimization.

Problem: choose where to build a recycling depot on a 10 km x 10 km map.
Each neighborhood produces a different amount of waste per week, and every
tonne has to be driven to the depot. Minimize the total tonne-kilometres
driven (the straight-line distance from each neighborhood, weighted by its
waste). The depot may not be built inside the nature reserve, a circle of
radius 1.5 km around (5, 5).

Run with:  python examples/continuous_example.py
"""

import numpy as np

from trashtruck import SludgeTank, scavenge

neighborhoods = np.array([[1.0, 2.0], [3.5, 8.0], [6.0, 5.5], [8.5, 1.5], [9.0, 9.0], [4.5, 4.0]])
tonnes_per_week = np.array([12.0, 30.0, 18.0, 9.0, 25.0, 15.0])
reserve_center, reserve_radius = np.array([5.0, 5.0]), 1.5


def tonne_kilometres(depot):
    distances = np.linalg.norm(neighborhoods - depot, axis=1)
    return float(tonnes_per_week @ distances)


def outside_reserve(depot):
    return bool(np.linalg.norm(depot - reserve_center) >= reserve_radius)


tank = SludgeTank(
    lower=[0.0, 0.0],
    upper=[10.0, 10.0],
    objective=tonne_kilometres,
    direction="minimize",
    feasibility=outside_reserve,
)

result = scavenge(tank, swarm_size=30, iterations=150, seed=7)

x, y = result.best_solution
print(f"{result.algorithm}: build the depot at ({x:.2f} km, {y:.2f} km)")
print(f"  weekly haul   {result.best_objective:.1f} tonne-km")
print(f"  evaluations   {result.evaluations}   iterations {result.iterations}")
print(f"  status        {result.status.value}   seed {result.seed}")
print(f"  outside the reserve: {outside_reserve(np.array(result.best_solution))}")
