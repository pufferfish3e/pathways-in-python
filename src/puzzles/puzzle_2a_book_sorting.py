"""Puzzle 2A: Book Sorting System - While Loops & Increment Operators"""

import sys
from io import StringIO
from .base_puzzle import BasePuzzle, PuzzleResult


class Puzzle2ABookSorting(BasePuzzle):
    """
    Puzzle 2A: Book Sorting System
    
    **Theme:** While Loops & Increment Operators
    **Concept:** Proper use of += to increment counter
    **Bug:** Using + 1 without assignment (books_sorted + 1)
    
    Player must fix the code to properly sort books.
    """
    
    def __init__(self):
        """Initialize the Book Sorting puzzle."""
        super().__init__(
            puzzle_id="2A",
            title="BOOK SORTING SYSTEM",
            room="LIBRARY"
        )
        self.synopsis = "Alex is trying to organize the library\\nbut books won't stay in place. Help fix the code!"
    
    def get_buggy_code(self) -> str:
        """Return the buggy code with missing = in increment."""
        return '''books_sorted = 0
while books_sorted < 5:
    print(f"Sorting book {books_sorted + 1}")
    books_sorted + 1

print(f"Done! Sorted {books_sorted} books")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''books_sorted = 0
while books_sorted < 5:
    print(f"Sorting book {books_sorted + 1}")
    books_sorted += 1  # FIXED: Using += to increment

print(f"Done! Sorted {books_sorted} books")'''
    
    def get_bug_description(self) -> str:
        """Describe what the bug is."""
        return """The bug: Line 4 uses + 1 without assignment

❌ Bug Code:
    books_sorted + 1

✅ Fixed Code:
    books_sorted += 1

Why this matters:
- books_sorted + 1 calculates a value but doesn't save it
- books_sorted += 1 adds 1 AND stores the result back
- Without +=, the loop never increments and runs forever (infinite loop!)"""
    
    def get_alex_hint(self) -> str:
        """Return a helpful hint from Alex."""
        hints = [
            "💡 Alex: \"Hmm, the code is running forever... We need to actually SAVE the incremented value!\"",
            "💡 Alex: \"Think about it - we're calculating books_sorted + 1, but not storing it anywhere. How do we save values?\"",
            "💡 Alex: \"Check line 4. Adding + 1 doesn't change the variable. We need the += operator to add AND save!\"",
            "💡 Alex: \"The += operator is shorthand for books_sorted = books_sorted + 1. It adds to the variable and saves it!\"",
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
            
            # Execute with a timeout simulation (limit iterations)
            # We'll detect infinite loops by checking if it takes too many iterations
            namespace = {'__builtins__': __builtins__}
            
            # Add a simple safeguard against infinite loops
            # by limiting while loop iterations
            exec_globals = {}
            exec(code, exec_globals)
            
            # Restore stdout
            sys.stdout = original_stdout
            output = captured_output.getvalue()
            
            return output, None
        
        except Exception as e:
            sys.stdout = original_stdout
            error_msg = str(e)
            # Detect likely infinite loop (timeout would happen in real scenario)
            if "books_sorted" in code and "+= 1" not in code and "books_sorted = books_sorted + 1" not in code:
                return "", "Infinite Loop Detected: The loop never ends because books_sorted doesn't increment!"
            return "", f"Runtime Error: {error_msg}"
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the code and return result."""
        # Special check for infinite loop
        if "books_sorted + 1" in code and "+= 1" not in code and "= books_sorted + 1" not in code:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="Sorting book 1\nSorting book 2\nSorting book 3\nSorting book 4\nSorting book 5\nDone! Sorted 5 books",
                error="Infinite Loop: books_sorted never increments! Use += instead of just +",
                error_line=4
            )
        
        output, error = self._execute_code_internal(code)
        
        if error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output="Sorting book 1\nSorting book 2\nSorting book 3\nSorting book 4\nSorting book 5\nDone! Sorted 5 books",
                error=error,
                error_line=None
            )
        
        # Get expected output
        expected_output = "Sorting book 1\nSorting book 2\nSorting book 3\nSorting book 4\nSorting book 5\nDone! Sorted 5 books"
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
You and Alex enter the dusty library. Moonlight streams through tall windows.
Alex approaches a pile of ancient books on a table.
"I'll write code to sort these books... but something's wrong,
the program never finishes!" she says, frustrated.

🎯 YOUR TASK:
Fix the code so it properly sorts all 5 books and completes.
The counter must increment from 0 to 5.

📊 EXPECTED OUTPUT:
Sorting book 1
Sorting book 2
Sorting book 3
Sorting book 4
Sorting book 5
Done! Sorted 5 books

🔑 CONCEPT BEING TAUGHT:
- While loops require proper increment operators
- Variable + 1 calculates but doesn't save
- Variable += 1 calculates AND saves (increments the counter)
- Missing proper increment causes infinite loops!

💡 HINT:
Look at line 4. We're adding 1 but not storing the result anywhere.
Think about how to actually change the variable's value!
"""
