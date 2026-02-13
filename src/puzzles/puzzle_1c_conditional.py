"""Puzzle 1C: Attendance Filter - Keywords: if, ==, else"""

from typing import List, Tuple, Dict
from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely


class Puzzle1CConditional(BasePuzzle):
    """
    Puzzle 1C: Conditional Attendance
    
    **Learning Goal:** Use if...else statements
    """
    
    def __init__(self):
        super().__init__(
            puzzle_id="1C",
            title="ATTENDANCE FILTER",
            room="DETENTION HALL",
            mode="free-coding"
        )
        self.synopsis = """COMMAND: Filter the list!
        Set is_present to True ONLY if the student is 'Alice'.
        Fix the comparison operator and syntax errors.
        """
    
    def get_keywords(self) -> List[str]:
        return []
    
    def get_slot_template(self) -> List[Tuple[str, List[str]]]:
        return []
    
    def get_buggy_code(self) -> str:
        return '''student = 'Alice'
is_present = False

if student = 'Alice'
    is_present = False
else
    is_present = True

print(is_present)'''
    
    def get_solution_code(self) -> str:
        return '''student = 'Alice'
is_present = False
if student == 'Alice':
    is_present = True
else:
    is_present = False
print(is_present)'''
    
    def execute_code(self, code: str) -> PuzzleResult:
        result = execute_code_safely(code, timeout=3)
        expected = "True"
        success = expected in result.output
        return PuzzleResult(
            success=success,
            output=result.output,
            expected_output=expected,
            error=result.error
        )
