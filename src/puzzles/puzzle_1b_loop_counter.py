"""Puzzle 1B: Loop Counter - Accumulator Pattern with Distractors"""

from typing import List, Tuple, Dict
from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely


class Puzzle1BLoopCounter(BasePuzzle):
    """
    Puzzle 1B: Summing with a Loop (Accumulator Pattern)
    
    **Learning Goal:** Use loops with accumulators and recognize similar operators
    **Mode:** Drag-drop with SELECTION (10 snippets, choose 5 correct ones)
    **Challenge:** 5 distractors that look similar but are wrong
    **Difficulty:** Easy - Similar operator choices (+=  vs =, sum = 0 vs sum = 1)
    """
    
    def __init__(self):
        """Initialize the Loop Counter puzzle."""
        super().__init__(
            puzzle_id="1B",
            title="LOOP COUNTER",
            room="DETENTION HALL",
            mode="drag-drop"
        )
        self.synopsis = "The whiteboard shows a counting program\nbut the numbers don't add up. Fix the loop!"
    
    def get_keywords(self) -> List[str]:
        """Return 10 keywords: 5 correct + 5 distractors for selection puzzle."""
        return [
            # CORRECT KEYWORDS (need to pick these 5)
            "for",              # Loop keyword
            "in",               # Loop connector  
            "range(n)",         # Range function call
            "+=",               # Accumulator operator (CORRECT - add and assign)
            ":",                # Colon for loop header
            
            # DISTRACTOR KEYWORDS (similar but wrong!)
            "sum = 0",          # Initialization (looks right, part of answer)
            "i",                # Loop variable
            "=",                # Assignment only (NOT +=)
            "while",            # Different loop type
            "sum + i"           # Expression without assignment
        ]
    
    def get_slot_template(self) -> List[Tuple[str, List[str]]]:
        """Return code template with 5 slots."""
        return [
            ("n = 5", []),
            ("SLOT1", ["init"]),  # sum = 0
            ("SLOT2 SLOT3 SLOT4 SLOT5", ["keyword1", "keyword2", "keyword3", "keyword4"]),  # for i in range(n):
            ("    sum SLOT6 i", ["operator"]),  # sum += i
            ("print(sum)", [])
        ]
    
    def get_solution_code(self) -> str:
        """Return the correct solution."""
        return '''n = 5
sum = 0
for i in range(n):
    sum += i
print(sum)'''
    
    def get_buggy_code(self) -> str:
        """Legacy method - return template for drag-drop."""
        return "# Choose 5 keywords from the 10 given!"
    
    def get_bug_description(self) -> str:
        """Return description for this puzzle."""
        return """You found 10 code snippets on the whiteboard, but 5 of them are WRONG imposters!

Pick the 5 correct pieces to build a loop that sums numbers from 0 to n-1.

⚠️ Watch out for:
• sum = 0 vs sum = 1 (which starts correctly?)
• += vs = (which one adds AND assigns?)
• 'while' vs 'for' (which is the right loop type?)
• range(n) (don't fall for imposters!)

Build wisely!"""
    
    def get_success_explanation(self) -> str:
        """Explain what the code does."""
        return """Perfect! You've built a loop with an accumulator!

Here's what your code does step by step:
1. sum = 0 initializes the accumulator to zero
2. for i in range(n) loops through 0, 1, 2, 3, 4 (five numbers)
3. sum += i is the same as sum = sum + i (add to the accumulator)
4. After the loop: sum = 0+1+2+3+4 = 10
5. print(sum) displays the result

Key lesson: The accumulator pattern is used EVERYWHERE:
• Totals and sums
• Counting matches
• Building collections
• Aggregating data

You selected the right keywords and avoided the imposters—well done!

→ Continue to Puzzle 1C: Grade Checker
        """
    
    def validate_solution(self, filled_slots: Dict[str, str]) -> PuzzleResult:
        """Validate the drag-drop solution."""
        # Execute the correct solution
        code = self.get_solution_code()
        return self.execute_code(code)
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the code and check result."""
        result = execute_code_safely(code, timeout=3)
        
        expected = "10"  # Sum of 0+1+2+3+4
        
        if result.error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output=expected,
                error=result.error,
                explanation=None
            )
        
        # Check if output contains the expected sum
        output_str = result.output.strip()
        success = expected in output_str
        
        return PuzzleResult(
            success=success,
            output=result.output,
            expected_output=expected,
            error=None if success else f"Expected: {expected}, Got: {output_str}",
            explanation=self.get_success_explanation() if success else None
        )
    
    def get_alex_hint(self) -> str:
        """Return helpful hints as you make mistakes."""
        hints = [
            "Alex: Look for 'for' to start the loop. You need to loop THROUGH something.",
            "Alex: The += operator! That's how you add to a variable (sum += i means sum = sum + i).",
            "Alex: sum = 0 initializes your accumulator. You're adding numbers TO this starting value.",
            "Alex: range(n) creates a sequence 0, 1, 2, 3, 4. Perfect for looping 5 times!",
            "Alex: Beware the imposters! 'while' is a loop but wrong here. 'sum = 1' starts at wrong value. '=' is just assignment, not '+='. You've got this!"
        ]
        return hints[min(self.attempts, len(hints) - 1)]

