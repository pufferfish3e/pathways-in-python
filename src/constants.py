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

# Library/Candlelight Theme Colors
CANDLELIGHT_AMBER = (255, 191, 128)
CANDLELIGHT_ORANGE = (255, 147, 79)
LIBRARY_WOOD = (101, 67, 33)
LIBRARY_DARK = (25, 20, 15)
PARCHMENT = (243, 229, 171)
INK_BLUE = (30, 60, 114)
DUSTY_PURPLE = (102, 85, 120)

# Syntax highlighting colors
SYNTAX_KEYWORD = (255, 100, 180)  # Pink for keywords
SYNTAX_STRING = (255, 200, 100)   # Orange for strings
SYNTAX_COMMENT = (100, 150, 100)  # Gray-green for comments
SYNTAX_NUMBER = (100, 200, 255)   # Light blue for numbers
SYNTAX_FUNCTION = (100, 255, 200) # Cyan for functions
SYNTAX_OPERATOR = (200, 200, 200) # Light gray for operators
SYNTAX_DEFAULT = (0, 255, 0)      # Green default

# Drag-drop UI colors
KEYWORD_BG = (40, 40, 50)         # Dark background for keyword buttons
KEYWORD_BORDER = (100, 150, 255)  # Blue border
KEYWORD_HOVER = (60, 60, 80)      # Lighter on hover
SLOT_EMPTY = (30, 30, 35)         # Empty slot background
SLOT_FILLED = (50, 80, 50)        # Filled slot (green tint)
SLOT_BORDER = (80, 80, 90)        # Slot border
ERROR_RED = (255, 80, 80)         # Error text/highlights
SUCCESS_GREEN = (80, 255, 120)    # Success text/highlights
SUCCESS_BG = (30, 50, 30)         # Success panel background

# Font paths
FONT_PATH = 'fonts/youmurdererbb_reg.ttf'  # Stylistic/dramatic text
FONT_UI_PATH = 'fonts/SNPro-VariableFont_wght.ttf'  # UI, dialogs, instructions
FONT_CODE_PATH = 'fonts/HackNerdFont-Regular.ttf'
FONT_SIZE_LARGE = 156
FONT_SIZE_SMALL = 84
FONT_SIZE_CODE = 16  # Reduced for better fit in terminal

# UI Font sizes
FONT_SIZE_ROOM_TITLE = 32
FONT_SIZE_ROOM_OBJECT = 18
FONT_SIZE_ROOM_NPC = 14
FONT_SIZE_CONSOLE_OUTPUT = 20  # Increased for terminal output
FONT_SIZE_CONSOLE_LABEL = 24
FONT_SIZE_LOCK = 32
FONT_SIZE_ERROR = 18  # Error messages
FONT_SIZE_SUCCESS = 20  # Success explanations
FONT_SIZE_KEYWORD = 18  # Drag-drop keywords

# Level Selection UI
FONT_SIZE_LEVEL_TITLE = 48
FONT_SIZE_LEVEL_CARD = 36
FONT_SIZE_LEVEL_INFO = 20

# Level Selection Colors
LEVEL_LOCKED = (80, 80, 80)      # Gray for locked levels
LEVEL_UNLOCKED = (100, 150, 255) # Blue for unlocked
LEVEL_COMPLETED = (100, 255, 100) # Green for completed
LEVEL_SELECTED = (255, 200, 0)   # Gold highlight

# Room grid system for collectibles
ROOM_GRID_COLS = 12  # Extended grid for more spawn points
ROOM_GRID_ROWS = 8   # 12x8 = 96 possible positions
KEYWORD_COLLECTION_RADIUS = 60  # pixels for proximity detection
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
    LEVEL_SELECT = 6
