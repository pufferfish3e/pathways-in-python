"""Puzzle 1C: Conditional Check - If/Else Logic"""

from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely


class Puzzle1CConditional(BasePuzzle):
    """
    Puzzle 1C: Conditional Check
    
    **Theme:** Conditional logic (if/else)
    **Concept:** Boolean comparisons and decision making
    **Bug:** Using assignment (=) instead of comparison (==)
    
    Player must fix the code to check conditions correctly.
    """
    
    def __init__(self):
        """Initialize the Conditional Check puzzle."""
        super().__init__(
            puzzle_id="1C",
            title="GRADE CHECKER",
            room="DETENTION HALL"
        )
        self.synopsis = "The cabinet terminal shows a grade checker\nbut ALL students pass! Something's wrong..."
    
    def get_buggy_code(self) -> str:
        """Return the buggy code using = instead of ==."""
        return '''# Check if students passed or failed
students = [
    ("Alice", 95),
    ("Bob", 72),
    ("Charlie", 45),
    ("Diana", 88)
]

for name, score in students:
    if score = 60:
        print(f"{name}: PASS ({score})")
    else:
        print(f"{name}: FAIL ({score})")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''# Check if students passed or failed
students = [
    ("Alice", 95),
    ("Bob", 72),
    ("Charlie", 45),
    ("Diana", 88)
]

for name, score in students:
    if score >= 60:  # FIXED: Using >= for comparison
        print(f"{name}: PASS ({score})")
    else:
        print(f"{name}: FAIL ({score})")'''
    
    def get_bug_description(self) -> str:
        """Describe what the bug is."""
        return """The bug: Using = (assignment) instead of >= (comparison)

❌ Bug Code:
    if score = 60:  # This is ASSIGNMENT, not comparison!

✅ Fixed Code:
    if score >= 60:  # This COMPARES: is score at least 60?

Why this matters:
- score = 60 CHANGES score to 60 (assignment)
- score >= 60 CHECKS if score is at least 60 (comparison)
- Python will give a syntax error for = in conditions
- Charlie scored 45, so should FAIL, not pass!"""
    
    def get_alex_hint(self) -> str:
        """Return a helpful hint from Alex."""
        hints = [
            "💡 Alex: \"Hold on... Charlie got 45 but the code says he passed? That can't be right!\"",
            "💡 Alex: \"Look at the if statement. The = symbol is for ASSIGNMENT. We need COMPARISON!\"",
            "💡 Alex: \"Comparison operators: == (equals), != (not equals), > (greater), >= (greater or equal)...\"",
            "💡 Alex: \"Use >= to check if score is at least 60. That's the comparison operator you need!\"",
        ]
        return hints[min(self.attempts, len(hints) - 1)]
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the code and return result."""
        result = execute_code_safely(code, timeout=3)
        
        if result.error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="Alice: PASS (95)\nBob: PASS (72)\nCharlie: FAIL (45)\nDiana: PASS (88)",
                error=result.error,
                error_line=None
            )
        
        expected_output = "Alice: PASS (95)\nBob: PASS (72)\nCharlie: FAIL (45)\nDiana: PASS (88)"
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
║ PUZZLE {self.puzzle_id}: {self.title}                   ║
║ Location: {self.room:<50} ║
╚════════════════════════════════════════════════════════════════╝

📋 SCENARIO:
The filing cabinet displays a grade checking program.
But wait... Charlie scored 45 and it says he PASSED? 
Something's definitely broken here!

🎯 YOUR TASK:
Fix the conditional check so students with scores >= 60 pass,
and students below 60 fail. Charlie (45) should FAIL!

📊 EXPECTED OUTPUT:
Alice: PASS (95)
Bob: PASS (72)
Charlie: FAIL (45)
Diana: PASS (88)

🔑 CONCEPT BEING TAUGHT:
- Comparison operators: ==, !=, <, >, <=, >=
- if/else conditional logic
- Assignment (=) vs Comparison (==, >=, etc.)
- Boolean conditions (True/False)

💡 HINT:
The = sign is for ASSIGNMENT (changing a value).
You need a COMPARISON operator to check if score is at least 60!
"""
