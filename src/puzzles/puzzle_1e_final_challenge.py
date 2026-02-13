"""Puzzle 1E: Final Challenge - Combining All Concepts"""

from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely


class Puzzle1EFinalChallenge(BasePuzzle):
    """
    Puzzle 1E: Final Challenge
    
    **Theme:** Combining all Level 1 concepts
    **Concepts:** Lists, loops, conditionals, accumulators
    **Bugs:** Multiple bugs to find and fix!
    
    Player must combine all learned skills to escape.
    """
    
    def __init__(self):
        """Initialize the Final Challenge puzzle."""
        super().__init__(
            puzzle_id="1E",
            title="ESCAPE PROGRAM",
            room="DETENTION HALL"
        )
        self.synopsis = "The door's lock shows an escape program\nwith MULTIPLE bugs. Fix them all to escape!"
    
    def get_buggy_code(self) -> str:
        """Return the buggy code with multiple issues."""
        return '''# Unlock the door by solving all puzzles
puzzle_results = [
    ("Attendance", True),
    ("Loop Counter", True),
    ("Grade Checker", False),
    ("Score Calculator", True),
]

passed_puzzles = []
for name, result in puzzle_results:
    if result = True:
        passed_puzzles = name

total_passed = len(passed_puzzles)
total_needed = len(puzzle_results)

print(f"Puzzles solved: {total_passed}/{total_needed}")
if total_passed = total_needed:
    print("🔓 DOOR UNLOCKED! You may exit.")
else:
    print("🔒 Door locked. Solve all puzzles first.")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''# Unlock the door by solving all puzzles
puzzle_results = [
    ("Attendance", True),
    ("Loop Counter", True),
    ("Grade Checker", False),
    ("Score Calculator", True),
]

passed_puzzles = []
for name, result in puzzle_results:
    if result == True:  # FIXED: == for comparison
        passed_puzzles.append(name)  # FIXED: .append() to add

total_passed = len(passed_puzzles)
total_needed = len(puzzle_results)

print(f"Puzzles solved: {total_passed}/{total_needed}")
if total_passed == total_needed:  # FIXED: == for comparison
    print("🔓 DOOR UNLOCKED! You may exit.")
else:
    print("🔒 Door locked. Solve all puzzles first.")'''
    
    def get_bug_description(self) -> str:
        """Describe what the bugs are."""
        return """THREE bugs to find! Each one you learned about:

❌ Bug 1 (Line 10): Using = instead of ==
    if result = True:  # Wrong! This is assignment
    if result == True:  # Fixed! This is comparison

❌ Bug 2 (Line 11): Using = instead of .append()
    passed_puzzles = name  # Wrong! Replaces the list
    passed_puzzles.append(name)  # Fixed! Adds to list

❌ Bug 3 (Line 17): Using = instead of ==
    if total_passed = total_needed:  # Wrong! Assignment
    if total_passed == total_needed:  # Fixed! Comparison

These are the THREE most common bugs from puzzles 1A-1D!"""
    
    def get_alex_hint(self) -> str:
        """Return a helpful hint from Alex."""
        hints = [
            "💡 Alex: \"This is the final test! There are THREE bugs here - one from each puzzle type!\"",
            "💡 Alex: \"Hint 1: Look for = where you should use == (comparison, not assignment)\"",
            "💡 Alex: \"Hint 2: Look for = where you should use .append() (building a list)\"",
            "💡 Alex: \"All three bugs: Line 10 needs ==, Line 11 needs .append(), Line 17 needs ==\"",
        ]
        return hints[min(self.attempts, len(hints) - 1)]
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the code and return result."""
        result = execute_code_safely(code, timeout=3)
        
        if result.error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="Puzzles solved: 3/4\n🔒 Door locked. Solve all puzzles first.",
                error=result.error,
                error_line=None
            )
        
        expected_output = "Puzzles solved: 3/4\n🔒 Door locked. Solve all puzzles first."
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
The locked exit door displays a final program that checks
if you've solved all the previous puzzles. But there are 
THREE bugs preventing it from working correctly!

🎯 YOUR TASK:
Find and fix ALL THREE bugs. Each bug is a concept you learned
from the previous puzzles:
- Puzzle 1A: Assignment vs .append()
- Puzzle 1C: Assignment vs comparison (==)

📊 EXPECTED OUTPUT:
Puzzles solved: 3/4
🔒 Door locked. Solve all puzzles first.

🔑 CONCEPTS BEING TESTED:
✓ Lists: Building with .append()
✓ Conditionals: Comparing with ==
✓ Boolean logic: True/False evaluation
✓ Debugging multiple issues

💡 HINT:
Look carefully at lines 10, 11, and 17. Each has a bug
you've seen before. Fix all three to unlock the door!

This is your FINAL TEST before escaping Level 1! 🎓
"""
