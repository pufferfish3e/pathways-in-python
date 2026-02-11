"""Puzzle 3C: Molecular Weight - Dictionary Lookup & Accumulation"""

import sys
from io import StringIO
from .base_puzzle import BasePuzzle, PuzzleResult


class Puzzle3CMolecularWeight(BasePuzzle):
    """
    Puzzle 3C: Molecular Weight
    
    **Theme:** Numerical Operations & Calculations
    **Concept:** Dictionary Lookup + Accumulation
    **Bug:** Using = instead of +=
    
    Player must fix the code to calculate total molecular weight.
    """
    
    def __init__(self):
        """Initialize the Molecular Weight puzzle."""
        super().__init__(
            puzzle_id="3C",
            title="MOLECULAR WEIGHT",
            room="CHEMISTRY LAB"
        )
    
    def get_buggy_code(self) -> str:
        """Return the buggy code."""
        return '''molecule = ["H", "H", "O"]  # Water (H2O)
weights = {"H": 1, "O": 16, "N": 14, "C": 12}

total_weight = 0
for atom in molecule:
    total_weight = weights[atom]  # BUG: Should be +=

print(f"Molecule: {molecule}")
print(f"Total Weight: {total_weight}")

if total_weight == 18:
    print("✅ Vent unlocked!")
else:
    print("❌ Incorrect weight calculation")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''molecule = ["H", "H", "O"]  # Water (H2O)
weights = {"H": 1, "O": 16, "N": 14, "C": 12}

total_weight = 0
for atom in molecule:
    total_weight += weights[atom]  # FIXED: Accumulate weight

print(f"Molecule: {molecule}")
print(f"Total Weight: {total_weight}")

if total_weight == 18:
    print("✅ Vent unlocked!")
else:
    print("❌ Incorrect weight calculation")'''
    
    def get_bug_description(self) -> str:
        """Describe the bug."""
        return """The bug: Line 6 uses = instead of +=
        
❌ Bug Code:
    total_weight = weights[atom]

✅ Fixed Code:
    total_weight += weights[atom]

Why this matters:
- = keeps overwriting the total with the current atom's weight
- We want to SUM up the weights of H + H + O
- 1 + 1 + 16 = 18"""
    
    def get_alex_hint(self) -> str:
        """Return a hint."""
        hints = [
            "💡 Alex: \"The weight is wrong... it only shows the weight of the last atom (Oxygen).\"",
            "💡 Alex: \"We need to add up the weights of both Hydrogens AND the Oxygen.\"",
            "💡 Alex: \"Just like the other puzzles, we're overwriting our total instead of adding to it.\"",
            "💡 Alex: \"Change the = to += on line 6 to sum up the weights!\"",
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
            
            # Expected: 1+1+16 = 18
            expected_output = "Molecule: ['H', 'H', 'O']\nTotal Weight: 18\n✅ Vent unlocked!"
            
            success = "Vent unlocked" in output and "18" in output
            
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
                expected_output="Total Weight: 18...",
                error=f"Runtime Error: {str(e)}"
            )
