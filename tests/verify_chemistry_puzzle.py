import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from puzzles.puzzle_3a_contamination import Puzzle3AContamination

def test_chemistry_puzzle():
    puzzle = Puzzle3AContamination()
    with open("verification_result.txt", "w", encoding="utf-8") as f:
        f.write(f"Testing Puzzle: {puzzle.title}\n")
        
        # Test 1: Buggy Code
        f.write("\n--- Testing Buggy Code (Expected Failure) ---\n")
        buggy_code = puzzle.get_buggy_code()
        try:
            result = puzzle.execute_code(buggy_code)
            f.write(f"Success: {result.success}\n")
            if not result.success:
                f.write("✅ Buggy code failed as expected.\n")
            else:
                f.write("❌ Buggy code unexpectedly succeeded.\n")
        except Exception as e:
            f.write(f"Exception executing buggy code: {e}\n")
            
        # Test 2: Solution Code
        f.write("\n--- Testing Solution Code (Expected Success) ---\n")
        solution_code = puzzle.get_solution_code()
        try:
            result = puzzle.execute_code(solution_code)
            f.write(f"Success: {result.success}\n")
            if result.success:
                f.write("✅ Solution code passed as expected.\n")
                f.write(f"Output snippet: {result.output[:200]}...\n")
            else:
                f.write("❌ Solution code failed.\n")
                f.write(f"Error: {result.error}\n")
                f.write(f"Output: {result.output}\n")
        except Exception as e:
            f.write(f"Exception executing solution code: {e}\n")

if __name__ == "__main__":
    test_chemistry_puzzle()
