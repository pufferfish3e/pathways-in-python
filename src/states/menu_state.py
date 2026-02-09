"""Menu state implementation."""

import pygame
from .base_state import BaseState
from ..constants import *


class MenuState(BaseState):
    """Menu state for the game."""
    
    def __init__(self, game_app):
        """Initialize the menu state."""
        super().__init__(game_app)
        self.selected_menu_item = 0
        self.menu_items = ["Start Game", "Instructions", "Quit"]
        self.menu_bg = pygame.image.load("assets/menu_background.png") 
        
        # Fonts
        self.font_large = pygame.font.Font(FONT_PATH, FONT_SIZE_LARGE)
        self.font_small = pygame.font.Font(FONT_PATH, FONT_SIZE_SMALL)
    
    def handle_events(self, event):
        """Handle menu input events."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self.selected_menu_item = (self.selected_menu_item - 1) % len(self.menu_items)
            elif event.key == pygame.K_RIGHT:
                self.selected_menu_item = (self.selected_menu_item + 1) % len(self.menu_items)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                self.select_menu_item()
            elif event.key == pygame.K_ESCAPE:
                self.game_app.running = False
    
    def select_menu_item(self):
        """Handle menu item selection."""
        selected = self.menu_items[self.selected_menu_item]
        if selected == "Start Game":
            # Show cutscene on first play, then go directly to game
            if not self.game_app.has_played:
                self.game_app.change_state(GameStateEnum.CUTSCENE)
                self.game_app.has_played = True
            else:
                self.game_app.change_state(GameStateEnum.GAME)
            print("Starting game...")
        elif selected == "Instructions":
            print("Instructions: Use arrow keys to move, ESC to return to menu")
            print("Press SPACE for BeautifulSoup demo, L for LangChain demo")
        elif selected == "Quit":
            self.game_app.running = False
    
    def update(self):
        """Update menu logic."""
        pass
    
    def draw(self):
        """Draw the menu screen."""
        bg = pygame.transform.scale(self.menu_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(bg, (0, 0))
        
        # Title
        title_text = self.font_large.render("Exit 0", True, WHITE)
        title_rect = title_text.get_rect(center=(self.width // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Cover Image
        # (Placeholder rectangle for cover image)
        cover_rect = pygame.Rect((self.width // 2 - 350, 200), (700, 400))
        pygame.draw.rect(self.screen, BLUE, cover_rect)
        
        # Menu items in horizontal row
        total_items = len(self.menu_items)
        spacing = 300  # Space between items
        start_x = (self.width - (total_items - 1) * spacing) // 2
        y_position = 700
        
        for i, item in enumerate(self.menu_items):
            color = GREEN if i == self.selected_menu_item else WHITE
            prefix = "> " if i == self.selected_menu_item else "  "
            text = self.font_small.render(prefix + item, True, color)
            text_rect = text.get_rect(center=(start_x + i * spacing, y_position))
            self.screen.blit(text, text_rect)
        
        # Instructions at bottom
        help_text = self.font_small.render("Use LEFT/RIGHT arrows, ENTER to select", True, BLUE)
        help_rect = help_text.get_rect(center=(self.width // 2, self.height - 50))
        self.screen.blit(help_text, help_rect)
