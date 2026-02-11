"""Puzzle 3A: Element Counter - Accumulation Pattern"""

import sys
from io import StringIO
from .base_puzzle import BasePuzzle, PuzzleResult


class Puzzle3AElementCounter(BasePuzzle):
    """
    Puzzle 3A: Element Counter
    
    **Theme:** Numerical Operations & Calculations
    **Concept:** Accumulation (counting items matching a condition)
    **Bug:** Using = instead of += for accumulation
    
    Player must fix the code to count hydrogen atoms correctly.
    """
    
    def __init__(self):
        """Initialize the Element Counter puzzle."""
        super().__init__(
            puzzle_id="3A",
            title="ELEMENT COUNTER",
            room="CHEMISTRY LAB"
        )
    
    def get_buggy_code(self) -> str:
        """Return the buggy code."""
        return '''formula = ["H", "H", "O", "C", "H", "O", "N"]
hydrogen_count = 0

for element in formula:
    if element == "H":
        hydrogen_count = 1  # BUG: Should be += 1

print(f"Hydrogen atoms found: {hydrogen_count}")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''formula = ["H", "H", "O", "C", "H", "O", "N"]
hydrogen_count = 0

for element in formula:
    if element == "H":
        hydrogen_count += 1  # FIXED: Accumulate count

print(f"Hydrogen atoms found: {hydrogen_count}")'''
    
    def get_bug_description(self) -> str:
        """Describe the bug."""
        return """The bug: Line 6 uses = instead of +=
        
❌ Bug Code:
    hydrogen_count = 1

✅ Fixed Code:
    hydrogen_count += 1

Why this matters:
- = 1 resets the count to 1 every time we find an 'H'
- += 1 adds 1 to the existing total
- We want to COUNT them all, not just remember the last one!"""
    
    def get_alex_hint(self) -> str:
        """Return a hint."""
        hints = [
            "💡 Alex: \"The count isn't going up! It seems stuck at 1 no matter how many Hydrogen atoms there are.\"",
            "💡 Alex: \"We want to ADD to the count each time, not just set it to 1.\"",
            "💡 Alex: \"Remember the difference between = (assignment) and += (addition assignment)?\"",
            "💡 Alex: \"Change 'hydrogen_count = 1' to 'hydrogen_count += 1' to keep a running total!\"",
        ]
        return hints[min(self.attempts, len(hints) - 1)]
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the code and return result."""
        try:
            # Capture output
            captured_output = StringIO()
            original_stdout = sys.stdout
            sys.stdout = captured_output
            
            # Execute in safe namespace
            namespace = {}
            exec(code, namespace)
            
            sys.stdout = original_stdout
            output = captured_output.getvalue()
            
            # Check result
            expected_output = "Hydrogen atoms found: 3"
            success = output.strip() == expected_output.strip()
            
            return PuzzleResult(
                success=success,
                output=output,
                expected_output=expected_output,
                error=None
            )
            
        except Exception as e:
            sys.stdout = original_stdout
            return PuzzleResult(
                success=False,
                output="",
                expected_output="Hydrogen atoms found: 3",
                error=f"Runtime Error: {str(e)}"
            )
