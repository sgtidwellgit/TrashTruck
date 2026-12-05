"""Optimize your own binary problem with the Genetic Algorithm and Random Search.

Problem: pick a team from 16 candidates. Each person has a skill score, some
pairs work badly together, and the team may have at most 6 members.
Maximize total skill minus a penalty for each bad pairing.

Run with:  python examples/custom_binary_example.py
"""

from trashtruck import Dumpster, dive, recycle

skills = [7, 3, 9, 4, 6, 8, 2, 5, 9, 1, 6, 7, 3, 8, 4, 5]
bad_pairs = [(0, 2), (2, 5), (5, 8), (8, 13), (1, 11), (4, 10), (0, 13)]


def team_score(team):
    skill = sum(score for score, chosen in zip(skills, team) if chosen)
    clashes = sum(1 for first, second in bad_pairs if team[first] and team[second])
    return skill - 10 * clashes


def small_enough(team):
    return int(team.sum()) <= 6


dumpster = Dumpster(
    dimensions=len(skills),
    objective=team_score,
    direction="maximize",
    feasibility=small_enough,
)

genetic = recycle(dumpster, population_size=40, generations=60, seed=7)
random = dive(dumpster, max_evaluations=genetic.evaluations, seed=7)  # same budget, fair comparison

for result in (genetic, random):
    team = [index for index, chosen in enumerate(result.best_solution) if chosen]
    print(f"{result.algorithm:<18} score={result.best_objective:5.1f}  team={team}  "
          f"evaluations={result.evaluations}  status={result.status.value}")
