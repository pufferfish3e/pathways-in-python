"""Puzzle 2B: Candle Lighting Sequence - For Loops"""

import sys
from io import StringIO
from .base_puzzle import BasePuzzle, PuzzleResult


class Puzzle2BCandleLighting(BasePuzzle):
    """
    Puzzle 2B: Candle Lighting Sequence
    
    **Theme:** For Loops vs While Loops
    **Concept:** range() auto-increments, manual increment unnecessary
    **Bug:** Unnecessary i + 1 increment in for loop
    
    Player must understand that for loops handle incrementing automatically.
    """
    
    def __init__(self):
        """Initialize the Candle Lighting puzzle."""
        super().__init__(
            puzzle_id="2B",
            title="CANDLE LIGHTING CEREMONY",
            room="LIBRARY"
        )
        self.synopsis = "Light the ancient candelabras to illuminate\\nthe library's hidden passages."
    
    def get_buggy_code(self) -> str:
        """Return the buggy code with unnecessary increment."""
        return '''candles_lit = 0
for i in range(10):
    print(f"🕯️ Lighting candle {i + 1}")
    candles_lit += 1
    i + 1

print(f"Total candles lit: {candles_lit}")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''candles_lit = 0
for i in range(10):
    print(f"🕯️ Lighting candle {i + 1}")
    candles_lit += 1
    # REMOVED: i + 1 (range() auto-increments i for us!)

print(f"Total candles lit: {candles_lit}")'''
    
    def get_bug_description(self) -> str:
        """Describe what the bug is."""
        return """The bug: Line 5 has unnecessary i + 1

❌ Bug Code:
    for i in range(10):
        ...
        i + 1  # Unnecessary!

✅ Fixed Code:
    for i in range(10):
        ...
    # No manual increment needed!

Why this matters:
- for loops with range() automatically increment i
- We don't manually increment in for loops (unlike while loops)
- The extra i + 1 does nothing and is redundant"""
    
    def get_alex_hint(self) -> str:
        """Return a helpful hint from Alex."""
        hints = [
            "💡 Alex: \"The candles are lighting, but there's unnecessary code here. For loops handle i automatically!\"",
            "💡 Alex: \"Think about it - range() already increments i from 0 to 9. Do we really need to increment it ourselves?\"",
            "💡 Alex: \"Check line 5. That i + 1 doesn't actually do anything because for loops auto-increment. We can remove it!\"",
            "💡 Alex: \"For loops are different from while loops! range() manages the counter, so we never manually increment i!\"",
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
        output, error = self._execute_code_internal(code)
        
        if error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="🕯️ Lighting candle 1\n🕯️ Lighting candle 2\n🕯️ Lighting candle 3\n🕯️ Lighting candle 4\n🕯️ Lighting candle 5\n🕯️ Lighting candle 6\n🕯️ Lighting candle 7\n🕯️ Lighting candle 8\n🕯️ Lighting candle 9\n🕯️ Lighting candle 10\nTotal candles lit: 10",
                error=error,
                error_line=None
            )
        
        # Get expected output
        expected_lines = [f"🕯️ Lighting candle {i + 1}" for i in range(10)]
        expected_lines.append("Total candles lit: 10")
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
║ PUZZLE {self.puzzle_id}: {self.title}                  ║
║ Location: {self.room:<50} ║
╚════════════════════════════════════════════════════════════════╝

📋 SCENARIO:
In the dim library, you spot a grand candelabra with 10 unlit candles.
Alex writes code to light them in sequence.
"Wait... I'm used to while loops. Do for loops work the same way?" 
she wonders, looking at her code with confusion.

🎯 YOUR TASK:
Fix the code to properly light all 10 candles.
Remove any unnecessary code that doesn't belong in a for loop.

📊 EXPECTED OUTPUT:
🕯️ Lighting candle 1
🕯️ Lighting candle 2
... (continues to 10)
Total candles lit: 10

🔑 CONCEPT BEING TAUGHT:
- For loops with range() auto-increment the loop variable
- Unlike while loops, we DON'T manually increment in for loops
- Understanding the difference between for and while loop syntax
- Removing redundant code

💡 HINT:
For loops are different from while loops! The range() function
automatically increments i, so manual increment is unnecessary.
"""
