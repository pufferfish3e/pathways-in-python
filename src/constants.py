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

# Syntax highlighting colors
SYNTAX_KEYWORD = (255, 100, 180)  # Pink for keywords
SYNTAX_STRING = (255, 200, 100)   # Orange for strings
SYNTAX_COMMENT = (100, 150, 100)  # Gray-green for comments
SYNTAX_NUMBER = (100, 200, 255)   # Light blue for numbers
SYNTAX_FUNCTION = (100, 255, 200) # Cyan for functions
SYNTAX_OPERATOR = (200, 200, 200) # Light gray for operators
SYNTAX_DEFAULT = (0, 255, 0)      # Green default

# Font paths
FONT_PATH = 'fonts/youmurdererbb_reg.ttf'
FONT_CODE_PATH = 'fonts/HackNerdFont-Regular.ttf'
FONT_SIZE_LARGE = 156
FONT_SIZE_SMALL = 84
FONT_SIZE_CODE = 16

# UI Font sizes
FONT_SIZE_ROOM_TITLE = 32
FONT_SIZE_ROOM_OBJECT = 18
FONT_SIZE_ROOM_NPC = 14
FONT_SIZE_CONSOLE_OUTPUT = 14
FONT_SIZE_CONSOLE_LABEL = 24
FONT_SIZE_LOCK = 32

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
