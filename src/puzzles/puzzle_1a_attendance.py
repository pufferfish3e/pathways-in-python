"""Puzzle 1A: Attendance System - Keywords: for, in, append"""

from typing import List, Tuple, Dict
from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely


class Puzzle1AAttendance(BasePuzzle):
    """
    Puzzle 1A: Building a List with a Loop
    
    **Learning Goal:** Use for...in loops with .append()
    **Keywords to collect:** for, in, student, students, .append, (, )
    **Difficulty:** Introduction - 8 keywords
    """
    
    def __init__(self):
        """Initialize the Attendance System puzzle."""
        super().__init__(
            puzzle_id="1A",
            title="ATTENDANCE TRACKER",
            room="DETENTION HALL",
            mode="free-coding"
        )
        self.synopsis = """COMMAND: Complete the attendance loop!
        Alex needs to add all students to the attendance list. 
        Fix the loop so it correctly appends each student name.
        """
    
    def get_keywords(self) -> List[str]:
        """Return keywords (held for compatibility)."""
        return []
    
    def get_slot_template(self) -> List[Tuple[str, List[str]]]:
        """Return empty template for free-coding."""
        return []
    
    def get_buggy_code(self) -> str:
        """Return the buggy code for the user to fix."""
        return '''students = ['Alice', 'Bob', 'Charlie']
attendance = []

for student in students
    attendance.appnd(student)

print(attendance)'''
    
    def get_bug_description(self) -> str:
        """Return description for this puzzle."""
        return """You've found all 8 code pieces scattered around the classroom! Now assemble them to create a for loop that tracks attendance."""
    
    def get_success_explanation(self) -> str:
        """Explain what the code does."""
        return """Perfect! You've successfully created an attendance tracking system!

        The for loop iterates through each student in the students list one by one. For each student, the .append() method adds their name to the attendance list. When the loop completes, you have a complete record of all students in attendance.

        You've mastered the fundamental pattern of loops and list building—two essential Python skills! Ready to tackle the next challenge?

        → Continue to Puzzle 1B
        """
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the code and check result."""
        result = execute_code_safely(code, timeout=3)
        
        expected = "['Alice', 'Bob', 'Charlie']"
        
        if result.error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output=expected,
                error=result.error,
                explanation=None
            )
        
        # Check if output contains the expected list
        success = expected in result.output
        
        return PuzzleResult(
            success=success,
            output=result.output,
            expected_output=expected,
            error=None if success else "Output doesn't match expected result",
            explanation=self.get_success_explanation() if success else None
        )
    
    def get_alex_hint(self) -> str:
        """Return helpful hints."""
        hints = [
            "Alex: We need a loop! Start with 'for' to go through each student.",
            "Alex: The pattern is: for [item] in [collection]: - what goes where?",
            "Alex: To add items to a list, use .append() - it's a method, so don't forget parentheses!",
            "Alex: Structure: for student in students: then attendance.append(student)",
        ]
        return hints[min(self.attempts, len(hints) - 1)]
