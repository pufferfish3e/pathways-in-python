import sys
import os

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.puzzles.puzzle_3a_contamination import Puzzle3AContamination

def verify():
    print("Testing Puzzle 3A Code Template Update...")
    puzzle = Puzzle3AContamination()
    
    print("\n--- 1. Testing Solution Code ---")
    solution_code = puzzle.get_solution_code()
    result = puzzle.execute_code(solution_code)
    
    print(f"Success: {result.success}")
    if result.error:
        print(f"Error: {result.error}")
    print("Output match:", "CONTAMINATION SOURCE LOCATED: V067" in result.output)
    
    if result.success and "CONTAMINATION SOURCE LOCATED: V067" in result.output:
        print("✅ Solution code works correctly.")
    else:
        print("❌ Solution code failed.")
        print("Output:", result.output)

    print("\n--- 2. Testing Buggy Code ---")
    buggy_code = puzzle.get_buggy_code()
    result = puzzle.execute_code(buggy_code)
    
    print(f"Success: {result.success}")
    # Buggy code should run (no syntax error) but fail to find the target because loop breaks early
    if not result.success and "SEARCH FAILED" in result.output:
        print("✅ Buggy code failed as expected (Search Failed).")
    else:
        print("❌ Buggy code behavior unexpected.")
        print("Output:", result.output)

if __name__ == "__main__":
    verify()
