"""Puzzle 1E: Final Room Challenge"""

from typing import List, Tuple, Dict
from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely


class Puzzle1EFinalChallenge(BasePuzzle):
    """
    Puzzle 1E: Final Room Challenge
    """
    
    def __init__(self):
        super().__init__(
            puzzle_id="1E",
            title="FINAL CHALLENGE",
            room="DETENTION HALL",
            mode="free-coding"
        )
        self.synopsis = """COMMAND: The Ultimate Test!
        Alex needs to categorize numbers as 'Even' or 'Odd' using a loop and if statement.
        Fix all syntax and logic errors in the code.
        """

    def get_keywords(self) -> List[str]:
        return []

    def get_slot_template(self) -> List[Tuple[str, List[str]]]:
        return []

    def get_buggy_code(self) -> str:
        return '''numbers = [1, 2, 3, 4]

for num in numbers
    if num % 2 = 0
        print(num, "is Even")
    else
        print(num, "is Odd")'''

    def get_solution_code(self) -> str:
        return '''numbers = [1, 2, 3, 4]
for num in numbers:
    if num % 2 == 0:
        print(num, "is Even")
    else:
        print(num, "is Odd")'''

    def execute_code(self, code: str) -> PuzzleResult:
        result = execute_code_safely(code, timeout=3)
        expected = "1 is Odd\n2 is Even\n3 is Odd\n4 is Even"
        
        # Check if all expected lines are in output
        success = all(line.strip() in result.output for line in expected.split('\n'))
        
        return PuzzleResult(
            success=success,
            output=result.output,
            expected_output=expected,
            error=result.error
        )
