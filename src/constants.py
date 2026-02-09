"""Game constants and configuration."""

from enum import Enum

# Screen dimensions
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 900
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (0, 100, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
CYAN = (0, 200, 200)

# Font paths
FONT_PATH = 'fonts/youmurdererbb_reg.ttf'
FONT_SIZE_LARGE = 156
FONT_SIZE_SMALL = 84

# Game settings
PLAYER_SPEED = 5
PLAYER_SIZE = 20


class GameStateEnum(Enum):
    """Enumeration for different game states."""
    MENU = 1
    CUTSCENE = 2
    GAME = 3
    PAUSED = 4
    PUZZLE = 5
