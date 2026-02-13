"""Puzzle 1D: Points Accumulator - Keywords: +=, sum"""

from typing import List, Tuple, Dict
from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely


class Puzzle1DAccumulator(BasePuzzle):
    """
    Puzzle 1D: Points Accumulator
    
    **Learning Goal:** Use accumulation in loops
    """
    
    def __init__(self):
        super().__init__(
            puzzle_id="1D",
            title="POINTS ACCUMULATOR",
            room="DETENTION HALL",
            mode="free-coding"
        )
        self.synopsis = """COMMAND: Accumulate total points!
        Loop through the point values and add them to the total.
        Fix the loop syntax and the increment operation.
        """

    def get_keywords(self) -> List[str]:
        return []

    def get_slot_template(self) -> List[Tuple[str, List[str]]]:
        return []

    def get_buggy_code(self) -> str:
        return '''points = [10, 20, 30, 40]
total = 0

for p in points
    total = p

print(total)'''

    def get_solution_code(self) -> str:
        return '''points = [10, 20, 30, 40]
total = 0
for p in points:
    total += p
print(total)'''

    def execute_code(self, code: str) -> PuzzleResult:
        result = execute_code_safely(code, timeout=3)
        expected = "100"
        success = expected in result.output
        return PuzzleResult(
            success=success,
            output=result.output,
            expected_output=expected,
            error=result.error
        )
