"""Puzzle 1: The Cursed Cleanup - Keywords: sort, reverse, loop"""

import random
from typing import List, Tuple, Dict
from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely


class Puzzle1CursedCleanup(BasePuzzle):
    """
    Puzzle 1: The Cursed Cleanup
    
    **Learning Goal:** Algorithmic Thinking (Greedy Strategy), Sorting
    **Concept:** Minimize sum of products by pairing smallest with largest.
    **Difficulty:** Medium - Logic focus
    """
    
    def __init__(self):
        """Initialize The Cursed Cleanup puzzle."""
        super().__init__(
            puzzle_id="1_CLEANUP",
            title="THE CURSED CLEANUP",
            room="DETENTION HALL",
            mode="free-coding"  # New mode for direct text input
        )
        self.synopsis = """COMMAND: Minimize magic friction! 
        Pair large runes with small erasers (or vice-versa) to prevent an explosion. 
        Sort the runes ascending and erasers descending for the best result.
        """
        
        # Generate random puzzle data
        self.num_items = 5
        self.runes = [random.randint(1, 50) for _ in range(self.num_items)]
        self.erasers = [random.randint(1, 20) for _ in range(self.num_items)]
        
        # Ensure solvable (avoid edge cases if any, though random ints are fine here)
        
    def get_keywords(self) -> List[str]:
        """Return keywords (none for free-coding, but kept for compatibility)."""
        return []
        
    def get_buggy_code(self) -> str:
        """Return the precise starter code for the user to fix/complete."""
        return f"""runes = {self.runes}
erasers = {self.erasers}

total_friction = 0

for i in range(len(runes)):
    total_friction += runes[i] * erasers[i]

print(f"Total Friction: {{total_friction}}")
"""

    def get_solution_code(self) -> str:
        """Return the correct solution code (for internal verification/hint generation)."""
        # Note: This isn't shown to the user directly, but used for expected output
        sorted_runes = sorted(self.runes)
        sorted_erasers = sorted(self.erasers, reverse=True)
        
        expected_friction = sum(r * e for r, e in zip(sorted_runes, sorted_erasers))
        
        return f"""
runes = {self.runes}
erasers = {self.erasers}

runes.sort()
erasers.sort(reverse=True)

total_friction = 0
for i in range(len(runes)):
    total_friction += runes[i] * erasers[i]
print(f"Total Friction: {{total_friction}}")
"""
    
    def get_bug_description(self) -> str:
        """Return the puzzle description."""
        return """
        Command the erasers to clean the runes!
        
        - **Runes**: Dark Energy (Dangerous!)
        - **Erasers**: Purification Power
        
        **Objective**: Minimize the Total Friction (Sum of Rune * Eraser).
        
        **Strategy**: You must realize that to get the smallest sum, you should multiply the **smallest** numbers in one list by the **largest** numbers in the other.
        """
    
    def get_success_explanation(self) -> str:
        """Explain the solution."""
        return """
        Excellent work! The chalk dust settles peacefully.
        
        By sorting the runes in ascending order (Small -> Large) and the erasers in descending order (Large -> Small), you ensured that the massive dark energy runes were neutralized by the smallest erasers, while the powerful erasers handled the weak runes.
        
        This is a classic "Greedy Algorithm" strategy!
        """
    
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the user's code and check if they minimized the friction."""
        
        # 1. Calculate the Target (Optimal) Friction Key
        # We need to know what the correct answer IS for the current random data.
        # Logic: Min sum of products = sum(min_a * max_b ...)
        sorted_runes_asc = sorted(self.runes)
        sorted_erasers_desc = sorted(self.erasers, reverse=True)
        optimal_friction = sum(r * e for r, e in zip(sorted_runes_asc, sorted_erasers_desc))
        
        # 2. Execute User Code
        # We inject the specific random values into the local scope so they can't hardcode it easily?
        # Actually, the code string provided by `get_buggy_code` effectively embeds the literals.
        # But if they change the literals, that's cheating.
        # We should verify they used "runes" and "erasers" variables, or just check the output.
        # Checking output is safer for "free-coding".
        
        result = execute_code_safely(code, timeout=2.0)
        
        if result.error:
            return PuzzleResult(
                success=False,
                output="",
                expected_output=f"Total Friction: {optimal_friction}",
                error=result.error
            )
            
        # 3. Check Output
        # We expect a specific print format or just the number?
        # The starter code prints "Total Friction: X". Let's look for that number.
        
        try:
            # Simple check: Does the output contain the optimal number?
            if str(optimal_friction) in result.output:
                return PuzzleResult(
                    success=True,
                    output=result.output,
                    expected_output=f"Total Friction: {optimal_friction}",
                    explanation=self.get_success_explanation()
                )
            else:
                # Calculate what they probably got (naive sum) for better feedback
                naive_friction = sum(r * e for r, e in zip(self.runes, self.erasers))
                if str(naive_friction) in result.output:
                     return PuzzleResult(
                        success=False,
                        output=result.output,
                        expected_output=f"Total Friction: {optimal_friction}",
                        error=f"Boom! The board exploded! Friction was {naive_friction}, but we need {optimal_friction}.\nDid you sort the lists to optimize the pairing?",
                    )
                
                return PuzzleResult(
                    success=False,
                    output=result.output,
                    expected_output=f"Total Friction: {optimal_friction}",
                    error=f"Incorrect friction value. Expected {optimal_friction}.",
                )
                
        except Exception as e:
             return PuzzleResult(
                success=False,
                output=result.output,
                expected_output=f"Total Friction: {optimal_friction}",
                error=f"Error checking result: {str(e)}"
            )

    def get_alex_hint(self) -> str:
        """Return hints based on attempts."""
        hints = [
            "Alex: Whoa, that looks unstable! We need to pair the big dark runes with... small erasers? Or big ones?",
            "Alex: Think about it! If we multiply two Huge numbers, we get a HUGE number. We want to avoid that.",
            "Alex: Try sorting one list going up (ascending) and the other going down (descending).",
            "Alex: Python's `.sort()` method sorts in place. Use `reverse=True` for descending order!",
        ]
        # Return a random hint or sequential? Sequential is better for progression.
        # We don't track attempts in this class instance persistently across reloads usually, 
        # but `attempts` is in BasePuzzle.
        import math
        idx = min(self.attempts, len(hints) - 1)
        return hints[idx]
