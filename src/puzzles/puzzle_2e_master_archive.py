"""Puzzle 2E: Master Archive - Nested Loops (Final Library Puzzle)"""

import sys
from io import StringIO
from .base_puzzle import BasePuzzle, PuzzleResult


class Puzzle2EMasterArchive(BasePuzzle):
    """
    Puzzle 2E: Master Archive Organization (FINAL LIBRARY PUZZLE)
    
    **Theme:** Nested Loops & Multiple Increments
    **Concept:** Both loop counters need proper increment operators
    **Bug:** Both row and col missing += (have just + 1)
    
    Player must apply all learned concepts to solve nested loops.
    """
    
    def __init__(self):
        """Initialize the Master Archive puzzle."""
        super().__init__(
            puzzle_id="2E",
            title="MASTER ARCHIVE SYSTEM",
            room="LIBRARY"
        )
        self.synopsis = "Organize the master archive by rows and columns.\\nThis is the final challenge to unlock the library exit!"
    
    def get_buggy_code(self) -> str:
        """Return the buggy code with both counters missing +=."""
        return '''row = 0
while row < 5:
    col = 0
    while col < 3:
        print(f"📚 Organizing book at [{row},{col}]")
        col + 1
    row + 1

print("🎉 Master archive organized! Library unlocked!")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''row = 0
while row < 5:
    col = 0
    while col < 3:
        print(f"📚 Organizing book at [{row},{col}]")
        col += 1  # FIXED: Both counters need +=
    row += 1      # FIXED: Outer loop also needs +=

print("🎉 Master archive organized! Library unlocked!")'''
    
    def get_bug_description(self) -> str:
        """Describe what the bug is."""
        return """The bug: BOTH Line 6 and Line 7 are missing =

❌ Bug Code:
    while row < 5:
        while col < 3:
            ...
            col + 1  # Missing =
        row + 1      # Missing =

✅ Fixed Code:
    while row < 5:
        while col < 3:
            ...
            col += 1  # Fixed inner loop
        row += 1      # Fixed outer loop

Why this matters:
- Nested loops have MULTIPLE counters
- EACH counter needs its own proper increment
- Forgetting either one causes infinite loops
- This is synthesis of all previous concepts!"""
    
    def get_alex_hint(self) -> str:
        """Return a helpful hint from Alex."""
        hints = [
            "💡 Alex: \"Two infinite loops! Both row AND col aren't incrementing properly!\"",
            "💡 Alex: \"This is a nested loop - we have TWO counters. Each one needs to increment correctly!\"",
            "💡 Alex: \"Check lines 6 and 7. BOTH are missing the = to make them proper increments!\"",
            "💡 Alex: \"Remember everything we learned: both row += 1 and col += 1 are needed for nested loops to work!\"",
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
        # Special check for infinite loop (missing increments)
        has_col_increment = "+=" in code or "col = col + 1" in code
        has_row_increment = "row += 1" in code or "row = row + 1" in code
        
        if not has_col_increment or not has_row_increment:
            error_msg = "Infinite Loop: "
            if not has_col_increment and not has_row_increment:
                error_msg += "BOTH row and col need += operators!"
            elif not has_col_increment:
                error_msg += "col needs += operator (inner loop won't exit)!"
            else:
                error_msg += "row needs += operator (outer loop won't exit)!"
            
            return PuzzleResult(
                success=False,
                output="",
                expected_output=self._get_expected_output(),
                error=error_msg,
                error_line=None
            )
        
        output, error = self._execute_code_internal(code)
        
        if error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output=self._get_expected_output(),
                error=error,
                error_line=None
            )
        
        expected_output = self._get_expected_output()
        success = output.strip() == expected_output.strip()
        
        return PuzzleResult(
            success=success,
            output=output,
            expected_output=expected_output,
            error=None,
            error_line=None
        )
    
    def _get_expected_output(self) -> str:
        """Generate the expected output for nested loops."""
        lines = []
        for row in range(5):
            for col in range(3):
                lines.append(f"📚 Organizing book at [{row},{col}]")
        lines.append("🎉 Master archive organized! Library unlocked!")
        return "\n".join(lines)
    
    def get_description(self) -> str:
        """Get full puzzle description."""
        return f"""
╔════════════════════════════════════════════════════════════════╗
║ PUZZLE {self.puzzle_id}: {self.title}                    ║
║ Location: {self.room:<50} ║
╚════════════════════════════════════════════════════════════════╝

📋 SCENARIO:
You and Alex stand before the massive Master Archive - a grid of ancient
books organized in 5 rows and 3 columns. The library's exit door glows
faintly, awaiting the completion of this final task.

"This is it!" Alex says nervously. "We need to organize all the books
in the grid. Two loops - one for rows, one for columns. But something's
wrong with BOTH counters!"

🎯 YOUR TASK:
Fix BOTH loop counters to properly organize all 15 books (5 rows × 3 cols).
This combines everything you've learned about loops and increments!

📊 EXPECTED OUTPUT:
📚 Organizing book at [0,0]
📚 Organizing book at [0,1]
📚 Organizing book at [0,2]
📚 Organizing book at [1,0]
... (continues for all 15 positions)
🎉 Master archive organized! Library unlocked!

🔑 CONCEPT BEING TAUGHT:
- Nested loops (loop within a loop)
- EACH loop needs its own proper counter increment
- Inner loop (col) must increment for each iteration
- Outer loop (row) must increment after inner loop completes
- Synthesis of all loop concepts learned in the library!

💡 HINT:
Two loops mean two counters. Both need the += operator to work!
Find BOTH missing increments.
"""
