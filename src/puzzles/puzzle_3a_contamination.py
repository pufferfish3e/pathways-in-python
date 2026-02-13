"""Puzzle 3A: Chemistry Lab - Binary Search"""

import pandas as pd
from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely

class Puzzle3AContamination(BasePuzzle):
    """
    Puzzle 3A: The Contamination Trace
    
    **Theme:** Binary Search Algorithm
    **Concept:** Efficiently searching a sorted dataset
    **Goal:** Find the contaminated vial (pH < 6.0) in fewer than 10 iterations
    """
    
    def __init__(self):
        """Initialize the Contamination Trace puzzle."""
        super().__init__(
            puzzle_id="3A",
            title="THE CONTAMINATION TRACE",
            room="CHEMISTRY LAB",
            mode="free-coding"  # Show code in terminal editor
        )
        self.synopsis = "A toxic spill has contaminated one vial! The ventilation is failing. Locate the source before it's too late!"
        
    def get_buggy_code(self) -> str:
        """Return the incomplete binary search code."""
        return '''import pandas as pd

# Lab vial inventory (100 vials, sorted by ID)
vials = pd.DataFrame({
    'vial_id': [f'V{str(i).zfill(3)}' for i in range(1, 101)],
    'pH': [7.0] * 66 + [4.8] + [7.0] * 33,  # V067 is contaminated
})

print("🚨 CONTAMINATION ALERT 🚨")
print("Searching 100 vials using binary search...")
print("-" * 60)

# Step 1: Initialize search boundaries
low = 0
high = len(vials) - 1
iteration = 0
found = False

# Step 2: Binary search loop - COMPLETE THIS!
while low <= high:
    iteration += 1
    
    # TODO: Calculate middle index
    # Hint: Use integer division to find midpoint
    mid = 0  # FIX THIS!
    
    # TODO: Get the middle vial's data
    mid_vial_id = vials.iloc[mid]['vial_id']
    mid_pH = vials.iloc[mid]['pH']
    
    print(f"Iteration {iteration}: Checking {mid_vial_id} (pH: {mid_pH})")
    
    # TODO: Check if THIS vial is contaminated
    # Contaminated = vial_id >= 'V067' AND pH < 6.0
    if False:  # FIX THIS!
        found = True
        break
    
    # TODO: Decide which half to search next
    # If mid_vial_id < 'V067': search upper half
    # Otherwise: search lower half
    if False:  # FIX THIS!
        low = 0  # FIX THIS!
    else:
        high = 0  # FIX THIS!
    
    # Safety break to prevent infinite loop
    if iteration > 100:
        break

# Step 3: Display results
if found:
    print(f"\\n✓ CONTAMINATION SOURCE LOCATED: {mid_vial_id}")
    print(f"✓ Search completed in {iteration} iterations")
    print(f"✓ pH reading: {mid_pH}")
    print("🔓 DOOR UNLOCKING...")
else:
    print("\\n✗ SEARCH FAILED!")'''

    def get_solution_code(self) -> str:
        """Return the complete solution code."""
        return '''import pandas as pd

# Lab vial inventory (100 vials, sorted by ID)
vials = pd.DataFrame({
    'vial_id': [f'V{str(i).zfill(3)}' for i in range(1, 101)],
    'pH': [7.0] * 66 + [4.8] + [7.0] * 33,  # V067 is contaminated
})

print("🚨 CONTAMINATION ALERT 🚨")
print("Searching 100 vials using binary search...")
print("-" * 60)

# Step 1: Initialize search boundaries
low = 0
high = len(vials) - 1
iteration = 0
found = False

# Step 2: Binary search loop
while low <= high:
    iteration += 1
    
    mid = (low + high) // 2
    
    mid_vial_id = vials.iloc[mid]['vial_id']
    mid_pH = vials.iloc[mid]['pH']
    
    print(f"Iteration {iteration}: Checking {mid_vial_id} (pH: {mid_pH})")
    
    if mid_vial_id >= 'V067' and mid_pH < 6.0:
        found = True
        break
    
    if mid_vial_id < 'V067':
        low = mid + 1
    else:
        high = mid - 1

# Step 3: Display results
if found:
    print(f"\\n✓ CONTAMINATION SOURCE LOCATED: {mid_vial_id}")
    print(f"✓ Search completed in {iteration} iterations")
    print(f"✓ pH reading: {mid_pH}")
    print("🔓 DOOR UNLOCKING...")
else:
    print("\\n✗ SEARCH FAILED!")'''

    def get_description(self) -> str:
        """Return the puzzle description for the blackboard."""
        return '''==============================================
🚨 CONTAMINATION ALERT 🚨
==============================================

EMERGENCY PROTOCOL ACTIVATED

A dangerous chemical spill has contaminated ONE vial 
in the lab's reagent inventory (V001 - V100).

SENSOR DETECTION REPORT:
- Contaminated vial ID: >= V067
- Contaminated vial pH: < 6.0
- All vials are sorted by ID number

VENTILATION SYSTEM FAILING
Search must complete in ≤10 iterations or 
toxic fumes will seal the lab permanently.

TASK: Fix the binary search code to locate the 
contaminated vial.
=============================================='''

    def get_bug_description(self) -> str:
        """Return description of the bug."""
        return '''The bug: The binary search loop is incomplete and missing key logic.
        
1. Midpoint calculation is missing.
2. Contamination check condition is missing.
3. Search interval update logic is missing.
        '''

    def get_alex_hint(self) -> str:
        """Return hints for the puzzle."""
        hints = [
            "Alex: \"The vials are sorted! We don't need to check them one by one.\"",
            "Alex: \"If we check a vial and it's ID is too small (< V042), the target must be in the upper half!\"",
            "Alex: \"Remember, binary search eliminates half the possibilities each time.\"",
            "Alex: \"Midpoint formula is (low + high) // 2. Integer division!\""
        ]
        # Return hint based on attempts, cycle if needed or clamp
        return hints[min(self.attempts, len(hints) - 1)]

    def execute_code(self, code: str) -> PuzzleResult:
        """Execute the user's code and validate result."""
        # Execute the code
        result = execute_code_safely(code, timeout=3)
        
        expected_output_fragment = "CONTAMINATION SOURCE LOCATED: V067"
        
        if result.error:
            return PuzzleResult(
                success=False,
                output=result.output,
                expected_output="... CONTAMINATION SOURCE LOCATED: V067 ...", 
                error=result.error,
                explanation=None
            )
            
        success = expected_output_fragment in result.output
        
        return PuzzleResult(
            success=success,
            output=result.output,
            expected_output="... CONTAMINATION SOURCE LOCATED: V067 ...",
            error=None if success else "Did not find the contaminated vial or output format is incorrect.",
            explanation="Excellent work! You've used binary search to find the needle in the haystack efficiently." if success else None
        )
