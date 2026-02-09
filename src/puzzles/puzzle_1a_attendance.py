"""Puzzle 1A: Attendance System - Lists and .append()"""

import sys
from io import StringIO
from .base_puzzle import BasePuzzle, PuzzleResult


class Puzzle1AAttendance(BasePuzzle):
    """
    Puzzle 1A: Attendance System
    
    **Theme:** Lists & Assignment vs Comparison
    **Concept:** Using .append() to add items to a list
    **Bug:** Using = instead of .append()
    
    Player must fix the code to properly track attendance.
    """
    
    def __init__(self):
        """Initialize the Attendance System puzzle."""
        super().__init__(
            puzzle_id="1A",
            title="ATTENDANCE SYSTEM",
            room="DETENTION HALL"
        )
        self.synopsis = "You found yourself in one of the classrooms\nin the haunted castle. Fix the code to escape."
    
    def get_buggy_code(self) -> str:
        """Return the buggy code that has .append() replaced with ="""
        return '''students = ["Alice", "Bob", "Charlie", "Diana", "Eve"]
attendance = []
for student in students:
    attendance = student

print(f"Attendance: {attendance}")
print(f"Total students: {len(attendance)}")'''
    
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        return '''students = ["Alice", "Bob", "Charlie", "Diana", "Eve"]
attendance = []
for student in students:
    attendance.append(student)  # FIXED: Using .append()

print(f"Attendance: {attendance}")
print(f"Total students: {len(attendance)}")'''
    
    def get_bug_description(self) -> str:
        """Describe what the bug is."""
        return """The bug: Line 4 uses = instead of .append()

❌ Bug Code:
    attendance = student

✅ Fixed Code:
    attendance.append(student)

Why this matters:
- attendance = student REPLACES the list with a single name
- attendance.append(student) ADDS the name to the list
- After the loop, you'll have either "Eve" (wrong) or all 5 names (correct)"""
    
    def get_alex_hint(self) -> str:
        """Return a helpful hint from Alex."""
        hints = [
            "💡 Alex: \"Hmm, the final attendance list shows just one name... We need to ADD each student, not replace the list!\"",
            "💡 Alex: \"Think about it - we want to build up a list, not overwrite it each time. Is there a method that ADDS to lists?\"",
            "💡 Alex: \"Check line 4 carefully. We're using = which REPLACES. But we have a built-in list method that ADDS items...\"",
            "💡 Alex: \"All lists in Python have an .append() method. It adds one item to the end. Try that instead of =!\"",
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
            
            # Execute the code in a fresh namespace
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
                expected_output="Attendance: ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve']\nTotal students: 5",
                error=error,
                error_line=None
            )
        
        # Get expected output
        expected_output = "Attendance: ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve']\nTotal students: 5"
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
║ PUZZLE {self.puzzle_id}: {self.title}                    ║
║ Location: {self.room:<50} ║
╚════════════════════════════════════════════════════════════════╝

📋 SCENARIO:
You find Alex in the Detention Hall, looking frustrated.
"I tried to take attendance but the list looks weird... 
can you check my code?" she asks, pointing at the terminal.

🎯 YOUR TASK:
Fix the code so that it properly tracks all students.
The list should contain all 5 names: Alice, Bob, Charlie, Diana, Eve.

📊 EXPECTED OUTPUT:
Attendance: ['Alice', 'Bob', 'Charlie', 'Diana', 'Eve']
Total students: 5

🔑 CONCEPT BEING TAUGHT:
- Lists in Python: .append() vs assignment (=)
- Building a list by accumulating values
- Why = replaces but .append() adds

💡 HINT:
Look at line 4 where the bug is. Think about what = does (replaces)
versus what you need (add to the list). There's a list method for that!
"""
