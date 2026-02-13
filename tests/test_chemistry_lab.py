
import unittest
import sys
import os

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from puzzles.puzzle_3a_chemistry_lab import Puzzle3AChemistryLab

class TestChemistryLabPuzzle(unittest.TestCase):
    def setUp(self):
        self.puzzle = Puzzle3AChemistryLab()

    def test_initialization(self):
        self.assertEqual(self.puzzle.puzzle_id, "3A")
        self.assertEqual(self.puzzle.room, "CHEMISTRY LAB")
        self.assertEqual(self.puzzle.mode, "free-coding")

    def test_solution_logic(self):
        # We want to verify that the solution code actually works and produces the expected result
        # The expected result is finding V067 and printing the specific success message
        
        # This is the "Correct" logic derived from the prompt's expected output
        # matching against the target V067
        solution_code = self.puzzle.get_solution_code()
        
        result = self.puzzle.execute_code(solution_code)
        
        self.assertTrue(result.success, f"Solution failed with error: {result.error}")
        self.assertIn("CONTAMINATION SOURCE LOCATED: V067", result.output)
        self.assertIn("Search completed in", result.output)
        self.assertIn("pH reading: 4.8", result.output)

    def test_incorrect_logic(self):
        # Test with code that doesn't implement binary search or searches for wrong thing
        bad_code = """
import pandas as pd
vials = pd.DataFrame({'vial_id': ['V001'], 'pH': [7.0]})
print("Searching...")
"""
        result = self.puzzle.execute_code(bad_code)
        self.assertFalse(result.success)
        self.assertNotIn("CONTAMINATION SOURCE LOCATED: V067", result.output)

if __name__ == '__main__':
    unittest.main()
