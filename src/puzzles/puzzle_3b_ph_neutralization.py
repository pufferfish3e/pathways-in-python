"""Puzzle 3B: pH Neutralization - Accumulation Pattern"""

import sys
from io import StringIO
from .base_puzzle import BasePuzzle, PuzzleResult


class Puzzle3BPHNeutralization(BasePuzzle):
    """
    Puzzle 3B: pH Neutralization
    
    **Theme:** Numerical Operations & Calculations
    **Concept:** Accumulation with Dictionary Access
    **Bug:** Using = instead of += for summing values
    
    Player must fix the code to calculate average pH correctly.
    """
    
    def __init__(self):
        """Initialize the pH Neutralization puzzle."""
        super().__init__(
            puzzle_id="3B",
            title="pH NEUTRALIZATION",
            room="CHEMISTRY LAB"
        )
    
    def get_buggy_code(self) -> str:
        """Return the buggy code."""
        return '''beakers = [
    {"color": "red", "pH": 3},
    {"color": "yellow", "pH": 5},
    {"color": "blue", "pH": 9}
]

total_pH = 0
for beaker in beakers:
    total_pH = beaker["pH"]  # BUG: Should be +=

average = total_pH / 3
print(f"Total pH: {total_pH}")
print(f"Average pH: {average:.2f}")

if 5.0 <= average <= 6.0:
    print("✅ Mixture is stable!")
else:
    print("❌ Mixture is unstable!")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''beakers = [
    {"color": "red", "pH": 3},
    {"color": "yellow", "pH": 5},
    {"color": "blue", "pH": 9}
]

total_pH = 0
for beaker in beakers:
    total_pH += beaker["pH"]  # FIXED: Accumulate total

average = total_pH / 3
print(f"Total pH: {total_pH}")
print(f"Average pH: {average:.2f}")

if 5.0 <= average <= 6.0:
    print("✅ Mixture is stable!")
else:
    print("❌ Mixture is unstable!")'''
    
    def get_bug_description(self) -> str:
        """Describe the bug."""
        return """The bug: Line 9 uses = instead of +=
        
❌ Bug Code:
    total_pH = beaker["pH"]

✅ Fixed Code:
    total_pH += beaker["pH"]

Why this matters:
- = replaces the total with the CURRENT beaker's pH
- We need the SUM of ALL beakers to calculate the average
- With =, total_pH ends up being just the last beaker's pH (9)"""
    
    def get_alex_hint(self) -> str:
        """Return a hint."""
        hints = [
            "💡 Alex: \"The average looks wrong... it's just taking the last beaker's value!\"",
            "💡 Alex: \"We need to add up ALL the pH values, not just assign the current one.\"",
            "💡 Alex: \"Look at how we're updating 'total_pH'. Are we adding to it, or replacing it?\"",
            "💡 Alex: \"Use += to add the current beaker's pH to our running total!\"",
        ]
        return hints[min(self.attempts, len(hints) - 1)]
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the code and return result."""
        try:
            captured_output = StringIO()
            original_stdout = sys.stdout
            sys.stdout = captured_output
            
            namespace = {}
            exec(code, namespace)
            
            sys.stdout = original_stdout
            output = captured_output.getvalue()
            
            # Expected: 3+5+9 = 17, 17/3 = 5.67
            expected_output = "Total pH: 17\nAverage pH: 5.67\n✅ Mixture is stable!"
            
            # Allow for slight float formatting differences, but check key phrases
            success = "Mixture is stable" in output and "5.67" in output
            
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
                expected_output="Total pH: 17...",
                error=f"Runtime Error: {str(e)}"
            )
