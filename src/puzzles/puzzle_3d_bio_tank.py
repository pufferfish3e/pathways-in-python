"""Puzzle 3D: Bio-Containment Tank - Loop Accumulation Bug"""

import sys
from io import StringIO
from .base_puzzle import BasePuzzle, PuzzleResult


class Puzzle3DBioContainment(BasePuzzle):
    """
    Puzzle 3D: Bio-Containment Tank
    
    **Theme:** Bio-Hazard Safety
    **Concept:** Loop Accumulation
    **Bug:** resetting variable inside loop (total = reading)
    
    Player must fix the code to sum up bacteria readings correctly.
    """
    
    def __init__(self):
        """Initialize the Bio-Containment puzzle."""
        super().__init__(
            puzzle_id="3D",
            title="BIO-CONTAINMENT TANK",
            room="CHEMISTRY LAB"
        )
    
    def get_buggy_code(self) -> str:
        """Return the buggy code."""
        return '''sensors = [120, 45, 300, 80, 210]
total_bacteria = 0

for reading in sensors:
    total_bacteria = reading  # BUG: Resets total every time!

print(f"Readings: {sensors}")
print(f"Total Bacteria Count: {total_bacteria}")

if total_bacteria > 500:
    print("⚠️ DANGER: Containment Breach Imminent!")
    print("   Initiating Purge Protocol...")
else:
    print("✅ Levels Normal")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''sensors = [120, 45, 300, 80, 210]
total_bacteria = 0

for reading in sensors:
    total_bacteria += reading  # FIXED: Accumulate total

print(f"Readings: {sensors}")
print(f"Total Bacteria Count: {total_bacteria}")

if total_bacteria > 500:
    print("⚠️ DANGER: Containment Breach Imminent!")
    print("   Initiating Purge Protocol...")
else:
    print("✅ Levels Normal")'''
    
    def get_bug_description(self) -> str:
        """Describe the bug."""
        return """The bug: Line 5 uses = instead of +=
        
❌ Bug Code:
    total_bacteria = reading

✅ Fixed Code:
    total_bacteria += reading

Why this matters:
- We need the SUM of all sensor readings to detect the breach.
- Using '=' just keeps the last reading (210), which is 'safe'.
- The real total is 755, which is DANGEROUS!"""
    
    def get_alex_hint(self) -> str:
        """Return a hint."""
        hints = [
            "💡 Alex: \"That total looks way too low! It's declaring 'safe' when it shouldn't be.\"",
            "💡 Alex: \"It's only remembering the very last sensor reading.\"",
            "💡 Alex: \"We need to add API sensor readings together. Use '+=' instead of '='.\"",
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
            
            # Expected total: 755
            # We look for the danger message which proves they calculated the high total
            success = "DANGER" in output and "755" in output
            
            return PuzzleResult(
                success=success,
                output=output,
                expected_output="Total Bacteria Count: 755\n⚠️ DANGER: Containment Breach Imminent!",
                error=None
            )
            
        except Exception as e:
            sys.stdout = original_stdout
            return PuzzleResult(
                success=False,
                output="",
                expected_output="Total Bacteria Count: 755...",
                error=f"Runtime Error: {str(e)}"
            )
