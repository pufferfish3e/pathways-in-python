"""Puzzle 1D: Accumulator Pattern - Sum and += Operator"""

from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely


class Puzzle1DAccumulator(BasePuzzle):
    """
    Puzzle 1D: Accumulator Pattern
    
    **Theme:** Accumulator pattern (sum/total)
    **Concept:** Using += to accumulate values
    **Bug:** Forgetting to initialize accumulator
    
    Player must fix the code to properly sum values.
    """
    
    def __init__(self):
        """Initialize the Accumulator Pattern puzzle."""
        super().__init__(
            puzzle_id="1D",
            title="SCORE CALCULATOR",
            room="DETENTION HALL"
        )
        self.synopsis = "Alex's desk has a program to calculate\ntotal quiz scores but it crashes. Debug it!"
    
    def get_buggy_code(self) -> str:
        """Return the buggy code with uninitialized variable."""
        return '''# Calculate total quiz scores for the week
quiz_scores = [85, 92, 78, 88, 95]

# Calculate total
for score in quiz_scores:
    total_score += score

average = total_score / len(quiz_scores)

print(f"Total: {total_score}")
print(f"Average: {average:.1f}")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''# Calculate total quiz scores for the week
quiz_scores = [85, 92, 78, 88, 95]

# Calculate total
total_score = 0  # FIXED: Initialize accumulator to 0
for score in quiz_scores:
    total_score += score

average = total_score / len(quiz_scores)

print(f"Total: {total_score}")
print(f"Average: {average:.1f}")'''
    
    def get_bug_description(self) -> str:
        """Describe what the bug is."""
        return """The bug: Using total_score before defining it!

❌ Bug Code:
    for score in quiz_scores:
        total_score += score  # ERROR! total_score doesn't exist yet

✅ Fixed Code:
    total_score = 0  # Initialize first!
    for score in quiz_scores:
        total_score += score  # Now this works

Why this matters:
- total_score += score means: total_score = total_score + score
- But if total_score doesn't exist, Python can't read it!
- Always initialize accumulators to 0 before using +=
- This is called the "accumulator pattern" - super common!"""
    
    def get_alex_hint(self) -> str:
        """Return a helpful hint from Alex."""
        hints = [
            "💡 Alex: \"Hmm, Python says 'total_score' is not defined. We're trying to use it before creating it!\"",
            "💡 Alex: \"When you use +=, Python reads the old value first. But there IS no old value yet!\"",
            "💡 Alex: \"The accumulator pattern: Start at 0, then add each value. You're missing the 'start at 0' part!\"",
            "💡 Alex: \"Add this line BEFORE the loop: total_score = 0\"",
        ]
        return hints[min(self.attempts, len(hints) - 1)]
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the code and return result."""
        result = execute_code_safely(code, timeout=3)
        
        if result.error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="Total: 438\nAverage: 87.6",
                error=result.error,
                error_line=None
            )
        
        expected_output = "Total: 438\nAverage: 87.6"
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
║ PUZZLE {self.puzzle_id}: {self.title}                ║
║ Location: {self.room:<50} ║
╚════════════════════════════════════════════════════════════════╝

📋 SCENARIO:
Alex's desk has a terminal showing a quiz score calculator.
When you run it, Python crashes with "NameError: name 'total_score' 
is not defined". Can you fix it?

🎯 YOUR TASK:
Fix the code so it properly calculates the total and average
of all quiz scores. The scores are: 85, 92, 78, 88, 95.

📊 EXPECTED OUTPUT:
Total: 438
Average: 87.6

🔑 CONCEPT BEING TAUGHT:
- Accumulator pattern: start at 0, add each value
- Variable initialization (create before use!)
- The += operator (shorthand for adding)
- Common Python error: using undefined variables

💡 HINT:
Before you can use total_score += score, you need to
create total_score first. What should it start at?
"""
