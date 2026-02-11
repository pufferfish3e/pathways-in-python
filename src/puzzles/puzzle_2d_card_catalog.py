"""Puzzle 2D: Card Catalog Search - Accumulation vs Reassignment"""

import sys
from io import StringIO
from .base_puzzle import BasePuzzle, PuzzleResult


class Puzzle2DCardCatalog(BasePuzzle):
    """
    Puzzle 2D: Card Catalog Search
    
    **Theme:** Accumulation vs Reassignment
    **Concept:** Understanding the difference between = and +=
    **Bug:** Using cards_checked = 1 instead of cards_checked += 1
    
    Player must understand accumulation to avoid infinite loops.
    """
    
    def __init__(self):
        """Initialize the Card Catalog puzzle."""
        super().__init__(
            puzzle_id="2D",
            title="CARD CATALOG SEARCH",
            room="LIBRARY"
        )
        self.synopsis = "Search through the ancient card catalog\\nto find the hidden archive location."
    
    def get_buggy_code(self) -> str:
        """Return the buggy code with reassignment instead of accumulation."""
        return '''cards_checked = 0
while cards_checked < 20:
    print(f"📇 Checking card #{cards_checked + 1}")
    cards_checked = 1

print("✅ Found the archive index card!")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''cards_checked = 0
while cards_checked < 20:
    print(f"📇 Checking card #{cards_checked + 1}")
    cards_checked += 1  # FIXED: Add to current value, don't replace!

print("✅ Found the archive index card!")'''
    
    def get_bug_description(self) -> str:
        """Describe what the bug is."""
        return """The bug: Line 4 REPLACES the value instead of ADDING to it

❌ Bug Code:
    cards_checked = 1  # Sets it to 1 every time!

✅ Fixed Code:
    cards_checked += 1  # Adds 1 to current value

Why this matters:
- cards_checked = 1 REPLACES the value with 1 (always resets to 1)
- cards_checked += 1 ADDS 1 to the current value (accumulates)
- Setting it to 1 creates infinite loop: 0→1→1→1... never reaches 20!
- Adding 1 creates correct progression: 0→1→2→3... eventually reaches 20"""
    
    def get_alex_hint(self) -> str:
        """Return a helpful hint from Alex."""
        hints = [
            "💡 Alex: \"We're stuck in an infinite loop! cards_checked keeps resetting to 1 instead of increasing!\"",
            "💡 Alex: \"Think about what = does versus +=. One REPLACES the value, one ADDS to it!\"",
            "💡 Alex: \"Check line 4. We're setting it to 1 every time. But we want to ADD 1 to whatever it currently is!\"",
            "💡 Alex: \"Remember: = assigns a value (replacement), += adds to existing value (accumulation)!\"",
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
        # Special check for infinite loop (reassignment instead of accumulation)
        if "cards_checked = 1" in code and "+=" not in code:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="📇 Checking card #1\n📇 Checking card #2\n📇 Checking card #3\n📇 Checking card #4\n📇 Checking card #5\n📇 Checking card #6\n📇 Checking card #7\n📇 Checking card #8\n📇 Checking card #9\n📇 Checking card #10\n📇 Checking card #11\n📇 Checking card #12\n📇 Checking card #13\n📇 Checking card #14\n📇 Checking card #15\n📇 Checking card #16\n📇 Checking card #17\n📇 Checking card #18\n📇 Checking card #19\n📇 Checking card #20\n✅ Found the archive index card!",
                error="Infinite Loop: cards_checked = 1 REPLACES the value instead of ADDING! Use += to accumulate!",
                error_line=4
            )
        
        output, error = self._execute_code_internal(code)
        
        if error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="📇 Checking card #1\n📇 Checking card #2\n📇 Checking card #3\n📇 Checking card #4\n📇 Checking card #5\n📇 Checking card #6\n📇 Checking card #7\n📇 Checking card #8\n📇 Checking card #9\n📇 Checking card #10\n📇 Checking card #11\n📇 Checking card #12\n📇 Checking card #13\n📇 Checking card #14\n📇 Checking card #15\n📇 Checking card #16\n📇 Checking card #17\n📇 Checking card #18\n📇 Checking card #19\n📇 Checking card #20\n✅ Found the archive index card!",
                error=error,
                error_line=None
            )
        
        # Get expected output
        expected_lines = [f"📇 Checking card #{i}" for i in range(1, 21)]
        expected_lines.append("✅ Found the archive index card!")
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
║ PUZZLE {self.puzzle_id}: {self.title}                         ║
║ Location: {self.room:<50} ║
╚════════════════════════════════════════════════════════════════╝

📋 SCENARIO:
In the corner of the library sits an ancient wooden card catalog.
Alex pulls out a drawer filled with index cards.
"We need to search through 20 cards to find the archive location...
but my code is stuck!" she says, watching the screen flash endlessly.

🎯 YOUR TASK:
Fix the code so it properly searches through all 20 catalog cards.
The counter should increase from 1 to 20, not get stuck.

📊 EXPECTED OUTPUT:
📇 Checking card #1
📇 Checking card #2
... (continues to #20)
✅ Found the archive index card!

🔑 CONCEPT BEING TAUGHT:
- Difference between = (assignment/replacement) and += (accumulation)
- cards_checked = 1 replaces the value (creates infinite loop)
- cards_checked += 1 adds to the value (proper increment)
- Understanding why reassignment breaks loop counters

💡 HINT:
Every time through the loop, we're setting cards_checked to 1.
Think: should we REPLACE the value, or ADD to it?
"""
