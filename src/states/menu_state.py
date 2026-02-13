"""Menu state implementation."""

import pygame
from .base_state import BaseState
from ..constants import *


class MenuState(BaseState):
    """Menu state for the game."""
    
    def __init__(self, game_app):
        """Initialize the menu state."""
        super().__init__(game_app)
        
        # Check if first time player - show character selection first
        self.show_character_select = game_app.save_manager.is_first_time_player()
        self.selected_character = game_app.save_manager.get_player_character()
        self.character_options = ["male", "female"]
        self.selected_character_index = 0 if self.selected_character == "male" else 1
        
        self.selected_menu_item = 0
        self.menu_items = ["Start Game", "Instructions", "Quit"]
        self.menu_bg = pygame.image.load("assets/menu_background.png") 
        
        # Fonts
        self.font_large = pygame.font.Font(FONT_PATH, FONT_SIZE_LARGE)
        self.font_small = pygame.font.Font(FONT_PATH, FONT_SIZE_SMALL)
        self.font_medium = pygame.font.Font(FONT_PATH, 48)
    
    def handle_events(self, event):
        """Handle menu input events."""
        if event.type == pygame.KEYDOWN:
            # Character selection screen
            if self.show_character_select:
                if event.key == pygame.K_LEFT:
                    self.selected_character_index = (self.selected_character_index - 1) % len(self.character_options)
                    self.selected_character = self.character_options[self.selected_character_index]
                elif event.key == pygame.K_RIGHT:
                    self.selected_character_index = (self.selected_character_index + 1) % len(self.character_options)
                    self.selected_character = self.character_options[self.selected_character_index]
                elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                    # Confirm character selection
                    self.game_app.save_manager.set_player_character(self.selected_character)
                    self.show_character_select = False
                    # Start intro cutscene for first-time players
                    self.game_app.change_state(GameStateEnum.CUTSCENE)
            # Main menu
            else:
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
            # Go to level selection screen
            self.game_app.change_state(GameStateEnum.LEVEL_SELECT)
            print("Opening level selection...")
        elif selected == "Instructions":
            print("Instructions: Navigate level select with arrow keys, ENTER to play")
            print("Complete levels to unlock new ones!")
        elif selected == "Quit":
            self.game_app.running = False
    
    def update(self):
        """Update menu logic."""
        pass
    
    def draw(self):
        """Draw the menu screen."""
        bg = pygame.transform.scale(self.menu_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(bg, (0, 0))
        
        # Character selection screen
        if self.show_character_select:
            self._draw_character_select()
        # Main menu
        else:
            self._draw_main_menu()
    
    def _draw_character_select(self):
        """Draw character selection screen."""
        # Title
        title_text = self.font_large.render("Choose Your Character", True, WHITE)
        title_rect = title_text.get_rect(center=(self.width // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        # Character options
        spacing = 400
        start_x = (self.width - spacing) // 2
        y_position = 400
        
        for i, character in enumerate(self.character_options):
            x_pos = start_x + i * spacing
            
            # Character box
            box_size = 200
            box_rect = pygame.Rect(x_pos - box_size // 2, y_position - box_size // 2, box_size, box_size)
            
            # Highlight selected
            if i == self.selected_character_index:
                pygame.draw.rect(self.screen, GREEN, box_rect, 5)
            else:
                pygame.draw.rect(self.screen, (100, 100, 100), box_rect, 3)
            
            # Character emoji/icon
            icon = "👨" if character == "male" else "👩"
            icon_font = pygame.font.SysFont('segoeuiemoji,applegothic,notocoloremoji', 120)
            icon_text = icon_font.render(icon, True, WHITE)
            icon_rect = icon_text.get_rect(center=(x_pos, y_position))
            self.screen.blit(icon_text, icon_rect)
            
            # Character label
            color = GREEN if i == self.selected_character_index else WHITE
            label_text = self.font_small.render(character.upper(), True, color)
            label_rect = label_text.get_rect(center=(x_pos, y_position + 150))
            self.screen.blit(label_text, label_rect)
        
        # Instructions
        help_text = self.font_small.render("Use LEFT/RIGHT arrows, ENTER to confirm", True, BLUE)
        help_rect = help_text.get_rect(center=(self.width // 2, self.height - 100))
        self.screen.blit(help_text, help_rect)
    
    def _draw_main_menu(self):
        """Draw main menu screen."""
        # Title
        title_text = self.font_large.render("Exit 0", True, WHITE)
        title_rect = title_text.get_rect(center=(self.width // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Menu items in horizontal row
        total_items = len(self.menu_items)
        spacing = 350  # Space between items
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
