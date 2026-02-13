"""Base puzzle class for all puzzles."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Dict, Tuple


@dataclass
class PuzzleResult:
    """Result of a puzzle execution."""
    
    success: bool
    output: str
    expected_output: str
    error: str = None
    error_line: int = None
    explanation: str = None  # Success explanation


@dataclass
class CodeSlot:
    """A fillable slot in the code template."""
    
    name: str  # Display name (e.g., "loop_keyword", "variable")
    line: int  # Line number (0-indexed)
    position: int  # Character position in line
    accepted_keywords: List[str]  # Valid keywords for this slot
    description: str = ""  # Hint for this slot


class BasePuzzle(ABC):
    """Base class for all puzzles in Pathways in Python.
    
    Each puzzle can operate in two modes:
    1. Drag-drop mode: Collect keywords, fill slots (Puzzles 1-4)
    2. Free coding mode: Type solution manually (Puzzle 5)
    """
    
    def __init__(self, puzzle_id: str, title: str, room: str, mode: str = "drag-drop"):
        """Initialize the puzzle.
        
        Args:
            puzzle_id: Unique identifier (e.g., "1A")
            title: Human-readable title
            room: Room where puzzle is located (Detention Hall, Library, etc.)
            mode: "drag-drop" or "free-coding"
        """
        self.puzzle_id = puzzle_id
        self.title = title
        self.room = room
        self.mode = mode
        self.solved = False
        self.attempts = 0
    
    # New methods for drag-drop system
    def get_keywords(self) -> List[str]:
        """Return list of keywords to collect for this puzzle.
        
        Returns empty list for free-coding puzzles.
        """
        return []
    
    def get_slot_template(self) -> List[Tuple[str, List[str]]]:
        """Return code template with slots.
        
        Returns:
            List of (line_of_code_with_SLOT_markers, [slot_names]) tuples
            Example: [
                ("for SLOT1 in SLOT2:", ["loop_var", "iterable"]),
                ("    print(SLOT3)", ["value"])
            ]
        """
        return []
    
    def get_success_explanation(self) -> str:
        """Return explanation of what the code does (shown after success).
        
        This helps students understand WHY the solution works.
        """
        return "Great job!"
    
    def validate_solution(self, filled_slots: Dict[str, str]) -> PuzzleResult:
        """Validate a drag-drop solution.
        
        Args:
            filled_slots: Dict mapping slot names to filled keywords
            
        Returns:
            PuzzleResult with success status
        """
        # Build code from template and filled slots
        code_lines = []
        global_slot_index = 1
        for line_template, slot_names in self.get_slot_template():
            line = line_template
            for slot_name in slot_names:
                placeholder = f"SLOT{global_slot_index}"
                keyword = filled_slots.get(slot_name, placeholder)
                line = line.replace(placeholder, keyword)
                global_slot_index += 1
            code_lines.append(line)
        
        code = "\n".join(code_lines)
        return self.execute_code(code)
    
    # Original methods (kept for backward compatibility and free-coding mode)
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
