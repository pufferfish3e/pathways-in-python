"""Puzzle 2C: Bookshelf Retraction Mechanism - Decrement Operators"""

import sys
from io import StringIO
from .base_puzzle import BasePuzzle, PuzzleResult


class Puzzle2CBookshelf(BasePuzzle):
    """
    Puzzle 2C: Bookshelf Retraction Mechanism
    
    **Theme:** Decrement Operators & Loop Direction
    **Concept:** Using -= to decrement (opposite of +=)
    **Bug:** Using + 1 when should use -= 1
    
    Player must understand decrement to retract the bookshelf.
    """
    
    def __init__(self):
        """Initialize the Bookshelf puzzle."""
        super().__init__(
            puzzle_id="2C",
            title="BOOKSHELF MECHANISM",
            room="LIBRARY"
        )
        self.synopsis = "A hidden bookshelf must retract into the wall.\\nReverse the mechanism to reveal the secret!"
    
    def get_buggy_code(self) -> str:
        """Return the buggy code with wrong increment direction."""
        return '''position = 10
while position > 0:
    print(f"Retracting... position: {position}")
    position + 1

print("Bookshelf fully retracted!")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''position = 10
while position > 0:
    print(f"Retracting... position: {position}")
    position -= 1  # FIXED: Using -= to DECREASE

print("Bookshelf fully retracted!")'''
    
    def get_bug_description(self) -> str:
        """Describe what the bug is."""
        return """The bug: Line 4 uses + 1 when it should DECREASE the position

❌ Bug Code:
    position + 1  # Trying to increase (wrong direction!)

✅ Fixed Code:
    position -= 1  # Decrease to retract

Why this matters:
- The condition is position > 0, so we need to go DOWN
- position + 1 would increase forever (infinite loop going wrong way)
- position -= 1 decreases from 10 down to 0 (correct direction)
- -= is the opposite of +=, used for counting DOWN"""
    
    def get_alex_hint(self) -> str:
        """Return a helpful hint from Alex."""
        hints = [
            "💡 Alex: \"The bookshelf won't move! We need to COUNT DOWN from 10 to 0, not up!\"",
            "💡 Alex: \"Think about it - position starts at 10 and the loop runs while position > 0. We need to DECREASE!\"",
            "💡 Alex: \"Check line 4. We're incrementing when we should be DECREMENTING. There's an operator for that!\"",
            "💡 Alex: \"The -= operator is like += but backwards! position -= 1 means subtract 1 from position!\"",
        ]
        return hints[min(self.attempts, len(hints) - 1)]
    
    def _execute_code_internal(self, code: str) -> tuple[str, str]:
        """Internal method to execute code and get output.
        
        Returns:
            Tuple of (output, error_message)
        """
        try:
            # Capture output
            captured_output = StringIO()
            original_stdout = sys.stdout
            sys.stdout = captured_output
            
            # Execute the code
            namespace = {}
            exec(code, namespace)
            
            # Restore stdout
            sys.stdout = original_stdout
            output = captured_output.getvalue()
            
            return output, None
        
        except Exception as e:
            sys.stdout = original_stdout
            return "", f"Runtime Error: {str(e)}"
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the code and return result."""
        # Special check for infinite loop (wrong direction)
        if ("position + 1" in code or "position+1" in code) and "-=" not in code:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="Retracting... position: 10\nRetracting... position: 9\nRetracting... position: 8\nRetracting... position: 7\nRetracting... position: 6\nRetracting... position: 5\nRetracting... position: 4\nRetracting... position: 3\nRetracting... position: 2\nRetracting... position: 1\nBookshelf fully retracted!",
                error="Infinite Loop: position increases instead of decreases! Need to count DOWN, not up. Use -= instead!",
                error_line=4
            )
        
        output, error = self._execute_code_internal(code)
        
        if error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="Retracting... position: 10\nRetracting... position: 9\nRetracting... position: 8\nRetracting... position: 7\nRetracting... position: 6\nRetracting... position: 5\nRetracting... position: 4\nRetracting... position: 3\nRetracting... position: 2\nRetracting... position: 1\nBookshelf fully retracted!",
                error=error,
                error_line=None
            )
        
        # Get expected output
        expected_lines = [f"Retracting... position: {i}" for i in range(10, 0, -1)]
        expected_lines.append("Bookshelf fully retracted!")
        expected_output = "\n".join(expected_lines)
        
        success = output.strip() == expected_output.strip()
        
        return PuzzleResult(
            success=success,
            output=output,
            expected_output=expected_output,
            error=None,
            error_line=None
        )
    
    def get_description(self) -> str:
        """Get full puzzle description."""
        return f"""
╔════════════════════════════════════════════════════════════════╗
║ PUZZLE {self.puzzle_id}: {self.title}                       ║
║ Location: {self.room:<50} ║
╚════════════════════════════════════════════════════════════════╝

📋 SCENARIO:
You discover a mysterious bookshelf that seems to be on a mechanical track.
Alex examines a control panel: "This should retract the bookshelf from
position 10 back to 0... but the mechanism is broken!"

🎯 YOUR TASK:
Fix the code to make the bookshelf retract properly.
It should count DOWN from position 10 to position 1.

📊 EXPECTED OUTPUT:
Retracting... position: 10
Retracting... position: 9
Retracting... position: 8
... (continues down to 1)
Bookshelf fully retracted!

🔑 CONCEPT BEING TAUGHT:
- Decrement operators (opposite of increment)
- Using -= to count DOWN
- Understanding loop direction (increasing vs decreasing)
- The difference between += and -=

💡 HINT:
We need to go from 10 DOWN to 0. The += operator increases,
but there's another operator that decreases...
"""
