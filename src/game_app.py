"""Main game application orchestrator."""

import pygame
import sys
from .constants import *
from .states import MenuState, CutsceneState, GameState, PuzzleState, LevelSelectState
from .puzzles import Puzzle1AAttendance
from .save_manager import SaveManager


class GameApp:
    """Main game application class."""
    
    def __init__(self, width=SCREEN_WIDTH, height=SCREEN_HEIGHT):
        """Initialize the game."""
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Pathways in Python")
        self.clock = pygame.time.Clock()
        self.running = True
        self.fps = FPS
        
        # Initialize save manager
        self.save_manager = SaveManager()
        
        # Track if player has played before (first time cutscene)
        self.has_played = False
        
        # Initialize states
        self.states = {
            GameStateEnum.MENU: MenuState(self),
            GameStateEnum.CUTSCENE: CutsceneState(self),
            GameStateEnum.GAME: GameState(self),
            GameStateEnum.LEVEL_SELECT: LevelSelectState(self),
        }
        
        # Set initial state
        self.current_state_enum = GameStateEnum.MENU
        self.current_state = self.states[self.current_state_enum]
        self.current_state.enter()
    
    def change_state(self, new_state_enum):
        """Change the current game state.
        
        Args:
            new_state_enum: GameStateEnum value for the new state
        """
        if new_state_enum in self.states:
            self.current_state.exit()
            self.current_state_enum = new_state_enum
            self.current_state = self.states[new_state_enum]
            self.current_state.enter()
    
    def start_puzzle(self, puzzle):
        """Start a puzzle state.
        
        Args:
            puzzle: The puzzle object to display
        """
        self.current_state.exit()
        self.current_state_enum = GameStateEnum.PUZZLE
        self.current_state = PuzzleState(self, puzzle)
        self.current_state.enter()
    
    def handle_events(self):
        """Handle pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            else:
                self.current_state.handle_events(event)
    
    def update(self):
        """Update game state."""
        self.current_state.update()
    
    def draw(self):
        """Draw the game screen."""
        self.current_state.draw()
        pygame.display.flip()
    
    def run(self):
        """Main game loop."""
        print("Starting Pathways in Python...")
        print("Navigate menu with UP/DOWN arrows, ENTER to select")
        print("In game: Arrow keys/WASD to move, ESC to return to menu")
        
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.fps)
        
        pygame.quit()
        sys.exit()
