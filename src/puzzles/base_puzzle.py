"""Base puzzle class for all puzzles."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class PuzzleResult:
    """Result of a puzzle execution."""
    
    success: bool
    output: str
    expected_output: str
    error: str = None
    error_line: int = None


class BasePuzzle(ABC):
    """Base class for all puzzles in Pathways in Python.
    
    Each puzzle:
    - Has buggy code the player must fix
    - Teaches one core Python concept
    - Provides visual feedback when solved
    - Unlocks something in the game world
    """
    
    def __init__(self, puzzle_id: str, title: str, room: str):
        """Initialize the puzzle.
        
        Args:
            puzzle_id: Unique identifier (e.g., "1A")
            title: Human-readable title
            room: Room where puzzle is located (Detention Hall, Library, etc.)
        """
        self.puzzle_id = puzzle_id
        self.title = title
        self.room = room
        self.solved = False
        self.attempts = 0
    
    @abstractmethod
    def get_buggy_code(self) -> str:
        """Return the buggy code to display to player."""
        pass
    
    @abstractmethod
    def get_solution_code(self) -> str:
        """Return the corrected code."""
        pass
    
    @abstractmethod
    def get_bug_description(self) -> str:
        """Return description of what the bug is."""
        pass
    
    @abstractmethod
    def execute_code(self, code: str) -> PuzzleResult:
        """Execute user's code and return result.
        
        Args:
            code: Python code submitted by player
            
        Returns:
            PuzzleResult with success status and output
        """
        pass
    
    @abstractmethod
    def get_alex_hint(self) -> str:
        """Return helpful hint from Alex based on puzzle."""
        pass
    
    def get_description(self) -> str:
        """Return full puzzle description for display."""
        return f"PUZZLE {self.puzzle_id}: {self.title}"
    
    def get_expected_output(self) -> str:
        """Return what the correct output should be."""
        result = self.execute_code(self.get_solution_code())
        return result.output
    
    def mark_solved(self):
        """Mark this puzzle as solved."""
        self.solved = True
    
    def record_attempt(self):
        """Record a puzzle attempt."""
        self.attempts += 1
