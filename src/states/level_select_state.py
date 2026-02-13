"""Level selection state - choose which level to play."""

import pygame
from .base_state import BaseState
from ..constants import *
from ..puzzles import (
    Puzzle1AAttendance,
    Puzzle2ABookSorting,
    Puzzle3AChemistryLab,
)


class LevelSelectState(BaseState):
    """Level selection menu state."""
    
    # Level metadata
    LEVELS = {
        1: {
            'name': 'DETENTION HALL',
            'concept': 'Lists & Comparison',
            'puzzles': 1,  # Will be 5 when all detention puzzles are added
            'first_puzzle': Puzzle1AAttendance,
        },
        2: {
            'name': 'LIBRARY',
            'concept': 'Loops & Iteration',
            'puzzles': 5,
            'first_puzzle': Puzzle2ABookSorting,
        },
        3: {
            'name': 'SCIENCE LAB',
            'concept': 'Binary Search',
            'puzzles': 5,
            'first_puzzle': Puzzle3AChemistryLab,
        },
        4: {
            'name': 'MUSIC ROOM',
            'concept': 'Arrays & Indexing',
            'puzzles': 5,
            'first_puzzle': None,  # Not implemented yet
        },
        5: {
            'name': 'COMPUTER LAB',
            'concept': 'Synthesis',
            'puzzles': 6,  # Final boss level
            'first_puzzle': None,  # Not implemented yet
        },
    }
    
    def __init__(self, game_app):
        """Initialize level selection state."""
        super().__init__(game_app)
        
        # Fonts
        self.font_title = pygame.font.Font(FONT_PATH, FONT_SIZE_LEVEL_TITLE)
        self.font_card = pygame.font.Font(FONT_PATH, FONT_SIZE_LEVEL_CARD)
        self.font_info = pygame.font.Font(FONT_UI_PATH, FONT_SIZE_LEVEL_INFO)
        self.font_small = pygame.font.Font(FONT_UI_PATH, 16)
        self.font_emoji_small = pygame.font.SysFont("segoe-ui-emoji", 20)  # Fallback for emojis
        
        # Selection state
        self.selected_level = 1
        
        # Save manager reference
        self.save_manager = game_app.save_manager
    
    def handle_events(self, event):
        """Handle level selection input."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game_app.change_state(GameStateEnum.MENU)
            
            elif event.key == pygame.K_LEFT:
                # Move selection left
                if self.selected_level > 1:
                    self.selected_level -= 1
            
            elif event.key == pygame.K_RIGHT:
                # Move selection right
                if self.selected_level < 5:
                    self.selected_level += 1
            
            elif event.key == pygame.K_UP:
                # Move selection up (wrap around)
                if self.selected_level > 2:
                    self.selected_level -= 2
            
            elif event.key == pygame.K_DOWN:
                # Move selection down (wrap around)
                if self.selected_level < 4:
                    self.selected_level += 2
            
            elif event.key == pygame.K_RETURN:
                # Try to start selected level
                self._start_level(self.selected_level)
    
    def _start_level(self, level_num: int):
        """Start a level if it's unlocked.
        
        Args:
            level_num: Level number to start
        """
        if not self.save_manager.is_level_unlocked(level_num):
            # Level is locked - play error sound or show message
            print(f"Level {level_num} is locked! Complete previous levels first.")
            return
        
        # Check if level is implemented
        level_data = self.LEVELS.get(level_num)
        if not level_data or level_data['first_puzzle'] is None:
            print(f"Level {level_num} is not implemented yet!")
            return
        
        # Start the level with its first puzzle
        puzzle = level_data['first_puzzle']()
        self.game_app.start_puzzle(puzzle)
    
    def update(self):
        """Update level selection state."""
        pass  # No animations for now
    
    def draw(self):
        """Draw the level selection screen."""
        self.screen.fill(BLACK)
        
        # Title
        title = self.font_title.render("SELECT LEVEL", True, WHITE)
        title_rect = title.get_rect(center=(self.width // 2, 60))
        self.screen.blit(title, title_rect)
        
        # Instructions
        instructions = self.font_small.render("Arrow keys to navigate | ENTER to select | ESC for menu", True, BLUE)
        inst_rect = instructions.get_rect(center=(self.width // 2, self.height - 40))
        self.screen.blit(instructions, inst_rect)
        
        # Draw level cards in 2x3 grid (top row: 1-2, bottom row: 3-4-5)
        self._draw_level_grid()
        
        # Draw info panel for selected level
        self._draw_info_panel()
    
    def _draw_level_grid(self):
        """Draw the grid of level cards."""
        card_width = 220
        card_height = 180
        padding = 30
        
        # Calculate starting positions for centered grid
        # Top row: 2 cards, Bottom row: 3 cards
        top_row_start_x = self.width // 2 - (card_width + padding // 2)
        bottom_row_start_x = self.width // 2 - (card_width * 1.5 + padding)
        start_y = 150
        
        for level_num in range(1, 6):
            # Determine position
            if level_num <= 2:
                # Top row
                x = top_row_start_x + (level_num - 1) * (card_width + padding)
                y = start_y
            else:
                # Bottom row
                x = bottom_row_start_x + (level_num - 3) * (card_width + padding)
                y = start_y + card_height + padding
            
            self._draw_level_card(level_num, x, y, card_width, card_height)
    
    def _draw_level_card(self, level_num: int, x: int, y: int, width: int, height: int):
        """Draw a single level card.
        
        Args:
            level_num: Level number
            x, y: Position
            width, height: Card dimensions
        """
        is_selected = (level_num == self.selected_level)
        is_unlocked = self.save_manager.is_level_unlocked(level_num)
        is_completed = self.save_manager.is_level_completed(level_num)
        
        # Determine card color
        if is_completed:
            card_color = LEVEL_COMPLETED
            status_icon = "✅"
        elif is_unlocked:
            card_color = LEVEL_UNLOCKED
            status_icon = "🔓"
        else:
            card_color = LEVEL_LOCKED
            status_icon = "🔒"
        
        # Draw card background
        card_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(self.screen, card_color, card_rect)
        pygame.draw.rect(self.screen, BLACK, card_rect, 3)
        
        # Highlight if selected
        if is_selected:
            pygame.draw.rect(self.screen, LEVEL_SELECTED, card_rect, 6)
        
        # Darken if locked
        if not is_unlocked:
            overlay = pygame.Surface((width, height), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            self.screen.blit(overlay, (x, y))
        
        # Draw level number
        level_text = self.font_card.render(f"LEVEL {level_num}", True, BLACK if not is_unlocked else (150, 150, 150))
        level_rect = level_text.get_rect(center=(x + width // 2, y + 40))
        self.screen.blit(level_text, level_rect)
        
        # Draw status icon
        icon_text = self.font_card.render(status_icon, True, WHITE)
        icon_rect = icon_text.get_rect(center=(x + width // 2, y + height // 2))
        self.screen.blit(icon_text, icon_rect)
        
        # Draw level name
        level_data = self.LEVELS.get(level_num, {})
        name_color = WHITE if is_unlocked else (100, 100, 100)
        name_text = self.font_info.render(level_data.get('name', 'Unknown'), True, name_color)
        name_rect = name_text.get_rect(center=(x + width // 2, y + height - 30))
        self.screen.blit(name_text, name_rect)
    
    def _draw_info_panel(self):
        """Draw information panel for selected level."""
        level_data = self.LEVELS.get(self.selected_level, {})
        is_unlocked = self.save_manager.is_level_unlocked(self.selected_level)
        is_completed = self.save_manager.is_level_completed(self.selected_level)
        
        # Info panel at bottom
        panel_y = self.height - 150
        
        # Level name
        name = self.font_card.render(level_data.get('name', 'Unknown'), True, CYAN)
        name_rect = name.get_rect(center=(self.width // 2, panel_y))
        self.screen.blit(name, name_rect)
        
        # Concept
        concept = self.font_info.render(f"Concept: {level_data.get('concept', 'Unknown')}", True, WHITE)
        concept_rect = concept.get_rect(center=(self.width // 2, panel_y + 40))
        self.screen.blit(concept, concept_rect)
        
        # Puzzle count
        puzzles = self.font_info.render(f"Puzzles: {level_data.get('puzzles', 0)}", True, WHITE)
        puzzles_rect = puzzles.get_rect(center=(self.width // 2, panel_y + 65))
        self.screen.blit(puzzles, puzzles_rect)
        
        # Status
        if is_completed:
            status_text = "✅ COMPLETED"
            status_color = LEVEL_COMPLETED
        elif is_unlocked:
            status_text = "🔓 UNLOCKED - Press ENTER to play"
            status_color = LEVEL_UNLOCKED
        else:
            status_text = "🔒 LOCKED - Complete previous levels"
            status_color = LEVEL_LOCKED
        
        status = self.font_info.render(status_text, True, status_color)
        status_rect = status.get_rect(center=(self.width // 2, panel_y + 95))
        self.screen.blit(status, status_rect)
        
        status = self.font_emoji_small.render(status_text, True, status_color)
        status_rect = status.get_rect(center=(self.width // 2, panel_y + 95))
        self.screen.blit(status, status_rect)
