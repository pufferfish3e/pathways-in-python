"""Cutscene state implementation."""

import pygame
from .base_state import BaseState
from ..constants import *


class CutsceneState(BaseState):
    """Cutscene state that plays before the game starts."""
    
    def __init__(self, game_app):
        """Initialize the cutscene state."""
        super().__init__(game_app)
        
        # Fonts
        self.font_large = pygame.font.Font(FONT_PATH, FONT_SIZE_LARGE)
        self.font_small = pygame.font.Font(FONT_PATH, FONT_SIZE_SMALL)
        
        # Cutscene timing
        self.timer = 0
        self.duration = 10000  # 5 seconds total
        self.skippable = True
        
        # Cutscene text
        self.cutscene_lines = [
            "The world has changed...",
            "Only you can navigate the pathways",
            "Your journey begins now.",
        ]
        
        # Fade effect
        self.alpha = 0
        self.fade_speed = 3
    
    def handle_events(self, event):
        """Handle cutscene input events."""
        if event.type == pygame.KEYDOWN:
            if self.skippable and (event.key == pygame.K_SPACE or event.key == pygame.K_RETURN or event.key == pygame.K_ESCAPE):
                self.skip_cutscene()
    
    def skip_cutscene(self):
        """Skip the cutscene and go to game."""
        print("Cutscene skipped")
        self.game_app.change_state(GameStateEnum.GAME)
    
    def update(self):
        """Update cutscene logic."""
        self.timer += self.game_app.clock.get_time()
        
        # Fade in effect
        if self.alpha < 255:
            self.alpha = min(255, self.alpha + self.fade_speed)
        
        # Auto-advance after duration
        if self.timer >= self.duration:
            self.game_app.change_state(GameStateEnum.GAME)
    
    def draw(self):
        """Draw the cutscene screen."""
        self.screen.fill(BLACK)
        
        # Determine which line to show based on timer
        elapsed_seconds = self.timer / 1000
        current_line_index = min(int(elapsed_seconds * len(self.cutscene_lines) / (self.duration / 1000)), len(self.cutscene_lines) - 1)
        
        # Draw current cutscene line with fade effect
        if current_line_index < len(self.cutscene_lines):
            line = self.cutscene_lines[current_line_index]
            text_surface = self.font_small.render(line, True, WHITE)
            text_surface.set_alpha(self.alpha)
            text_rect = text_surface.get_rect(center=(self.width // 2, self.height // 2))
            self.screen.blit(text_surface, text_rect)
        
        # Show skip instruction at bottom
        skip_text = self.font_small.render("Press SPACE to skip", True, BLUE)
        skip_text.set_alpha(min(200, self.alpha))
        skip_rect = skip_text.get_rect(center=(self.width // 2, self.height - 50))
        self.screen.blit(skip_text, skip_rect)
        
        # Progress bar
        bar_width = 400
        bar_height = 10
        bar_x = (self.width - bar_width) // 2
        bar_y = self.height - 100
        
        # Background bar
        pygame.draw.rect(self.screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        
        # Progress bar
        progress = min(1.0, self.timer / self.duration)
        progress_width = int(bar_width * progress)
        pygame.draw.rect(self.screen, GREEN, (bar_x, bar_y, progress_width, bar_height))
    
    def enter(self):
        """Reset cutscene when entering."""
        self.timer = 0
        self.alpha = 0
        print("Cutscene started")
    
    def exit(self):
        """Called when exiting cutscene."""
        print("Cutscene ended")
