"""Save manager for tracking game progression and level completion."""

import json
import os
from typing import Dict, List, Set


class SaveManager:
    """Manages save/load of game progression state."""
    
    def __init__(self, save_file: str = "save_data.json"):
        """Initialize the save manager.
        
        Args:
            save_file: Path to the save file
        """
        # Make save file path relative to this module's directory
        if not os.path.isabs(save_file):
            module_dir = os.path.dirname(os.path.abspath(__file__))
            save_file = os.path.join(module_dir, save_file)
        
        self.save_file = save_file
        self.completed_levels: Set[int] = set()
        self.unlocked_levels: Set[int] = {1}  # Level 1 always unlocked
        self.puzzles_solved: Dict[str, bool] = {}
        self.viewed_cutscenes: Set[str] = set()  # Track which cutscenes/intros have been played
        self.player_character: str = "male"  # "male" or "female"
        self.first_time_player: bool = True  # Track if first time playing
        self.collected_snippets: List[str] = []  # List of collected snippet IDs
        
        # Load existing progress
        self.load_progress()
    
    def load_progress(self):
        """Load progress from save file."""
        if not os.path.exists(self.save_file):
            # No save file - fresh start
            self.completed_levels = set()
            self.unlocked_levels = {1}  # Only Level 1 unlocked
            self.puzzles_solved = {}
            self.viewed_cutscenes = set()
            self.player_character = "male"
            self.first_time_player = True
            print("No save file found. Starting fresh.")
            return
        
        try:
            with open(self.save_file, 'r') as f:
                data = json.load(f)
                self.completed_levels = set(data.get('completed_levels', []))
                self.unlocked_levels = set(data.get('unlocked_levels', [1]))
                self.puzzles_solved = data.get('puzzles_solved', {})
                self.viewed_cutscenes = set(data.get('viewed_cutscenes', []))
                self.player_character = data.get('player_character', 'male')
                self.first_time_player = data.get('first_time_player', True)
                self.collected_snippets = data.get('collected_snippets', [])
                
                # Ensure Level 1 is always unlocked
                self.unlocked_levels.add(1)
        except (json.JSONDecodeError, ValueError) as e:
            print(f"Warning: Corrupted save file. Starting fresh. Error: {e}")
            self.completed_levels = set()
            self.unlocked_levels = {1}
            self.puzzles_solved = {}
            self.viewed_cutscenes = set()
            self.player_character = "male"
            self.first_time_player = True
            self.collected_snippets = []
    
    def save_progress(self):
        """Save current progress to file."""
        data = {
            'completed_levels': list(self.completed_levels),
            'unlocked_levels': list(self.unlocked_levels),
            'puzzles_solved': self.puzzles_solved,
            'viewed_cutscenes': list(self.viewed_cutscenes),
            'player_character': self.player_character,
            'first_time_player': self.first_time_player,
            'collected_snippets': self.collected_snippets
        }
        
        try:
            with open(self.save_file, 'w') as f:
                json.dump(data, f, indent=2)
        except IOError as e:
            print(f"Error: Could not save progress. {e}")
    
    def is_level_unlocked(self, level_num: int) -> bool:
        """Check if a level is unlocked.
        
        Args:
            level_num: Level number (1-5)
            
        Returns:
            True if level is unlocked
        """
        return level_num in self.unlocked_levels
    
    def is_level_completed(self, level_num: int) -> bool:
        """Check if a level is completed.
        
        Args:
            level_num: Level number (1-5)
            
        Returns:
            True if level is completed
        """
        return level_num in self.completed_levels
    
    def complete_level(self, level_num: int):
        """Mark a level as completed and unlock the next level.
        
        Args:
            level_num: Level number that was completed
        """
        self.completed_levels.add(level_num)
        
        # Unlock next level (if it exists)
        next_level = level_num + 1
        if next_level <= 5:  # We have 5 levels total
            self.unlocked_levels.add(next_level)
        
        self.save_progress()
        print(f"Level {level_num} completed! Level {next_level} unlocked!")
    
    def mark_puzzle_solved(self, puzzle_id: str):
        """Mark a specific puzzle as solved.
        
        Args:
            puzzle_id: Puzzle identifier (e.g., "1A", "2B")
        """
        self.puzzles_solved[puzzle_id] = True
        self.save_progress()
    
    def is_puzzle_solved(self, puzzle_id: str) -> bool:
        """Check if a puzzle is solved.
        
        Args:
            puzzle_id: Puzzle identifier
            
        Returns:
            True if puzzle is solved
        """
        return self.puzzles_solved.get(puzzle_id, False)
    
    def get_unlocked_levels(self) -> List[int]:
        """Get list of unlocked levels in order.
        
        Returns:
            Sorted list of unlocked level numbers
        """
        return sorted(list(self.unlocked_levels))
    
    def get_completed_levels(self) -> List[int]:
        """Get list of completed levels in order.
        
        Returns:
            Sorted list of completed level numbers
        """
        return sorted(list(self.completed_levels))
    
    def reset_progress(self):
        """Reset all progress (for testing/debugging)."""
        self.completed_levels = set()
        self.unlocked_levels = {1}
        self.puzzles_solved = {}
        self.viewed_cutscenes = set()
        self.player_character = "male"
        self.first_time_player = True
        self.save_progress()
        print("Progress reset! Only Level 1 is unlocked.")
    
    def mark_cutscene_viewed(self, cutscene_id: str):
        """Mark a cutscene/intro as viewed.
        
        Args:
            cutscene_id: Cutscene identifier (e.g., "level_1_intro", "level_2_intro")
        """
        self.viewed_cutscenes.add(cutscene_id)
        self.save_progress()
    
    def has_viewed_cutscene(self, cutscene_id: str) -> bool:
        """Check if a cutscene has been viewed.
        
        Args:
            cutscene_id: Cutscene identifier
            
        Returns:
            True if cutscene has been viewed
        """
        return cutscene_id in self.viewed_cutscenes
    
    def set_player_character(self, character: str):
        """Set the player's character choice.
        
        Args:
            character: "male" or "female"
        """
        if character in ["male", "female"]:
            self.player_character = character
            self.save_progress()
    
    def get_player_character(self) -> str:
        """Get the player's character choice.
        
        Returns:
            "male" or "female"
        """
        return self.player_character
    
    def mark_not_first_time(self):
        """Mark that the player has played before (cutscene viewed)."""
        self.first_time_player = False
        self.save_progress()
    
    def is_first_time_player(self) -> bool:
        """Check if this is the player's first time.
        
        Returns:
            True if first time playing
        """
        return self.first_time_player
    
    def save_inventory(self, snippet_ids: List[str]):
        """Save collected snippet inventory.
        
        Args:
            snippet_ids: List of snippet IDs collected by player
        """
        self.collected_snippets = snippet_ids
        self.save_progress()
    
    def load_inventory(self) -> List[str]:
        """Load collected snippet inventory.
        
        Returns:
            List of collected snippet IDs
        """
        return self.collected_snippets.copy()
    
    def add_snippet_to_inventory(self, snippet_id: str):
        """Add a single snippet to inventory and save.
        
        Args:
            snippet_id: Snippet ID to add
        """
        if snippet_id not in self.collected_snippets:
            self.collected_snippets.append(snippet_id)
            self.save_progress()
