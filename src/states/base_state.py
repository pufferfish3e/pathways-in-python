"""Base state class for all game states."""

from abc import ABC, abstractmethod
import pygame


class BaseState(ABC):
    """Abstract base class for all game states."""
    
    def __init__(self, game_app):
        """Initialize the state.
        
        Args:
            game_app: Reference to the main GameApp instance
        """
        self.game_app = game_app
        self.screen = game_app.screen
        self.width = game_app.width
        self.height = game_app.height
    
    @abstractmethod
    def handle_events(self, event):
        """Handle pygame events for this state.
        
        Args:
            event: pygame event object
        """
        pass
    
    @abstractmethod
    def update(self):
        """Update state logic."""
        pass
    
    @abstractmethod
    def draw(self):
        """Draw the state to the screen."""
        pass
    
    def enter(self):
        """Called when entering this state."""
        pass
    
    def exit(self):
        """Called when exiting this state."""
        pass
