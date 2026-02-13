from src.puzzles.puzzle_3a_contamination import Puzzle3AContamination

p = Puzzle3AContamination()
solution = p.get_solution_code()

print("=== EXECUTING SOLUTION CODE ===")
exec(solution)
