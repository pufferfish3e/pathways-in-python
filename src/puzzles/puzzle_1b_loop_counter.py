"""Puzzle 1B: Graffiti Cleaner - Keywords: for, in, range"""

from typing import List, Tuple, Dict
from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely


class Puzzle1BLoopCounter(BasePuzzle):
    """
    Puzzle 1B: Cleaning Graffiti with a Loop
    
    **Learning Goal:** Use for...in loops with range()
    **Keywords to collect:** for, in, range, ( , ) , :
    **Difficulty:** Introduction - 6 keywords
    """
    
    def __init__(self):
        """Initialize the Graffiti Cleaner puzzle."""
        super().__init__(
            puzzle_id="1B",
            title="GRAFFITI CLEANER",
            room="DETENTION HALL",
            mode="free-coding"
        )
        self.synopsis = """COMMAND: Scrub the graffiti!
        The walls are covered in layers of ink. 
        Create a loop that prints 'Scrubbing layer' for each layer from 0 to 4.
        """
    
    def get_keywords(self) -> List[str]:
        """Return keywords (held for compatibility)."""
        return []
    
    def get_slot_template(self) -> List[Tuple[str, List[str]]]:
        """Return empty template for free-coding."""
        return []
    
    def get_buggy_code(self) -> str:
        """Return the buggy code for the user to fix."""
        return '''for i in range(5)
    print("Scrubbing layer", i)'''
    
    def get_bug_description(self) -> str:
        """Return description for this puzzle."""
        return """The graffiti is persistent! We need to scrub it 5 times. Build a loop that counts from 0 to 4."""
    
    def get_success_explanation(self) -> str:
        """Explain what the code does."""
        return """Great job! The walls are sparkling clean now.

        The range(5) function creates a sequence of numbers from 0 to 4. The for loop then iterates through this sequence, executing the scrub command for each number. This is the most common way to repeat an action a specific number of times in Python!

        Ready to move on?
        """
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the code and check result."""
        result = execute_code_safely(code, timeout=3)
        
        expected_lines = ["Scrubbing layer 0", "Scrubbing layer 1", "Scrubbing layer 2", "Scrubbing layer 3", "Scrubbing layer 4"]
        
        if result.error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="\n".join(expected_lines),
                error=result.error,
                explanation=None
            )
        
        # Check if output contains all expected lines
        success = all(line in result.output for line in expected_lines)
        
        return PuzzleResult(
            success=success,
            output=result.output,
            expected_output="\n".join(expected_lines),
            error=None if success else "Output doesn't match expected scrubbing layers",
            explanation=self.get_success_explanation() if success else None
        )
    
    def get_alex_hint(self) -> str:
        """Return helpful hints."""
        hints = [
            "Alex: We need to repeat an action! 'for' is the keyword for loops.",
            "Alex: To count a specific number of times, use range(n).",
            "Alex: Don't forget the colon (:) at the end of the for line!",
            "Alex: Structure: for i in range(5): then indent the next line!",
        ]
        return hints[min(self.attempts, len(hints) - 1)]
