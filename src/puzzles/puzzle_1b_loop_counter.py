"""Puzzle 1B: Loop Counter - Range and Iteration"""

from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely


class Puzzle1BLoopCounter(BasePuzzle):
    """
    Puzzle 1B: Loop Counter
    
    **Theme:** For loops and range()
    **Concept:** Understanding loop variables and iteration
    **Bug:** Using wrong range bounds (off-by-one error)
    
    Player must fix the code to count correctly.
    """
    
    def __init__(self):
        """Initialize the Loop Counter puzzle."""
        super().__init__(
            puzzle_id="1B",
            title="LOOP COUNTER",
            room="DETENTION HALL"
        )
        self.synopsis = "The whiteboard shows a counting program\nbut the numbers don't add up. Fix the loop!"
    
    def get_buggy_code(self) -> str:
        """Return the buggy code with wrong range bounds."""
        return '''# Count detention slips for each day
total_slips = 0
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

for i in range(5):
    total_slips += i
    print(f"Day {i}: {days[i]} - {i} slips")

print(f"\\nTotal slips this week: {total_slips}")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''# Count detention slips for each day
total_slips = 0
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

for i in range(1, 6):  # FIXED: Start at 1, go to 6 (exclusive)
    total_slips += i
    print(f"Day {i}: {days[i-1]} - {i} slips")

print(f"\\nTotal slips this week: {total_slips}")'''
    
    def get_bug_description(self) -> str:
        """Describe what the bug is."""
        return """The bug: range(5) gives 0-4, but we want 1-5 slips

❌ Bug Code:
    for i in range(5):  # gives 0, 1, 2, 3, 4

✅ Fixed Code:
    for i in range(1, 6):  # gives 1, 2, 3, 4, 5

Why this matters:
- range(5) starts at 0 by default
- We want to count 1, 2, 3, 4, 5 slips (not 0, 1, 2, 3, 4)
- range(1, 6) means start at 1, stop before 6
- Total should be 15, not 10!"""
    
    def get_alex_hint(self) -> str:
        """Return a helpful hint from Alex."""
        hints = [
            "💡 Alex: \"Wait, Day 0 doesn't make sense... and we're getting 10 total but it should be 15!\"",
            "💡 Alex: \"The range function can take TWO numbers: range(start, stop). What should start be?\"",
            "💡 Alex: \"We want to count 1+2+3+4+5 = 15 slips, not 0+1+2+3+4 = 10. Adjust the range!\"",
            "💡 Alex: \"Try range(1, 6) - it starts at 1 and stops before 6, giving you 1,2,3,4,5!\"",
        ]
        return hints[min(self.attempts, len(hints) - 1)]
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the code and return result."""
        result = execute_code_safely(code, timeout=3)
        
        if result.error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="Day 1: Monday - 1 slips\nDay 2: Tuesday - 2 slips\nDay 3: Wednesday - 3 slips\nDay 4: Thursday - 4 slips\nDay 5: Friday - 5 slips\n\nTotal slips this week: 15",
                error=result.error,
                error_line=None
            )
        
        expected_output = "Day 1: Monday - 1 slips\nDay 2: Tuesday - 2 slips\nDay 3: Wednesday - 3 slips\nDay 4: Thursday - 4 slips\nDay 5: Friday - 5 slips\n\nTotal slips this week: 15"
        success = result.output.strip() == expected_output.strip()
        
        return PuzzleResult(
            success=success,
            output=result.output,
            expected_output=expected_output,
            error=None,
            error_line=None
        )
    
    def get_description(self) -> str:
        """Get full puzzle description."""
        return f"""
╔════════════════════════════════════════════════════════════════╗
║ PUZZLE {self.puzzle_id}: {self.title}                     ║
║ Location: {self.room:<50} ║
╚════════════════════════════════════════════════════════════════╝

📋 SCENARIO:
The detention hall whiteboard shows a program counting detention slips
for each day of the week. But the numbers look wrong...

🎯 YOUR TASK:
Fix the loop so it counts 1, 2, 3, 4, 5 slips (not 0, 1, 2, 3, 4).
The total should be 15, not 10!

📊 EXPECTED OUTPUT:
Day 1: Monday - 1 slips
Day 2: Tuesday - 2 slips
Day 3: Wednesday - 3 slips
Day 4: Thursday - 4 slips
Day 5: Friday - 5 slips

Total slips this week: 15

🔑 CONCEPT BEING TAUGHT:
- range() function with start and stop parameters
- Off-by-one errors (common bug!)
- Loop iteration counting

💡 HINT:
range(5) gives 0,1,2,3,4. But you can use range(start, stop)
to control where it begins. What should start and stop be?
"""
