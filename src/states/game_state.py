"""Game state implementation."""

import pygame
from bs4 import BeautifulSoup
from langchain_core.messages import HumanMessage, SystemMessage
from .base_state import BaseState
from ..constants import *


class GameState(BaseState):
    """Main game state."""
    
    def __init__(self, game_app):
        """Initialize the game state."""
        super().__init__(game_app)
        
        # Fonts
        self.font_small = pygame.font.Font(FONT_PATH, FONT_SIZE_SMALL)
        
        # Player variables
        self.player_x = self.width // 2
        self.player_y = self.height // 2
        self.player_speed = PLAYER_SPEED
    
    def handle_events(self, event):
        """Handle game input events."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game_app.change_state(GameStateEnum.MENU)
            elif event.key == pygame.K_SPACE:
                self.demo_bs4()
            elif event.key == pygame.K_l:
                self.demo_langchain()
    
    def update(self):
        """Update game logic."""
        # Get pressed keys for smooth movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player_x -= self.player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player_x += self.player_speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.player_y -= self.player_speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.player_y += self.player_speed
        
        # Keep player within bounds
        self.player_x = max(PLAYER_SIZE, min(self.width - PLAYER_SIZE, self.player_x))
        self.player_y = max(PLAYER_SIZE, min(self.height - PLAYER_SIZE, self.player_y))
    
    def draw(self):
        """Draw the game screen."""
        self.screen.fill(BLACK)
        
        # Title
        title_text = self.font_small.render("Game Mode", True, WHITE)
        title_rect = title_text.get_rect(center=(self.width // 2, 30))
        self.screen.blit(title_text, title_rect)
        
        # Player (simple circle)
        pygame.draw.circle(self.screen, GREEN, (int(self.player_x), int(self.player_y)), PLAYER_SIZE)
        
        # Instructions
        instructions = [
            "Arrow keys / WASD to move",
            "SPACE: BeautifulSoup demo",
            "L: LangChain demo",
            "ESC: Back to menu",
        ]
        
        y_offset = self.height - 150
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, BLUE)
            text_rect = text.get_rect(center=(self.width // 2, y_offset + i * 35))
            self.screen.blit(text, text_rect)
    
    def demo_bs4(self):
        """Demonstrate BeautifulSoup functionality."""
        html_content = """
        <html>
            <body>
                <h1>Welcome to Pathways in Python</h1>
                <p>This is a pygame application with web scraping capabilities.</p>
            </body>
        </html>
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        title = soup.find('h1').text
        print(f"Parsed title: {title}")
    
    def demo_langchain(self):
        """Demonstrate LangChain functionality."""
        messages = [
            SystemMessage(content="You are a helpful assistant for a pygame application."),
            HumanMessage(content="How can I improve my pygame application?"),
        ]
        print(f"LangChain messages created: {len(messages)} messages")
        print("Note: To use LangChain with actual LLMs, configure API keys in .env file")
    
    def enter(self):
        """Reset player position when entering game state."""
        self.player_x = self.width // 2
        self.player_y = self.height // 2
