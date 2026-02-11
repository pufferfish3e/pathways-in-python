# Pathways in Python 🎮🐍

**EXIT 0: A Haunted School Debugging Adventure**

An immersive educational game where you and your AI companion "Alex" debug your way through a haunted school. Learn Python fundamentals by fixing buggy code to unlock doors, solve puzzles, and escape!

## 🎯 Game Overview

You and Alex watch a viral video about a haunted school and decide to explore it together. Once inside, the door slams shut behind you—the only way out is to debug your way through 5 mysterious rooms, each teaching core Python concepts through hands-on puzzle solving.

### Core Game Loop
- **5 Rooms × 5 Puzzles** = 25 total debugging challenges
- **Progressive difficulty**: Each room introduces new concepts, with 5 variations to build mastery
- **AI Companion**: Alex provides contextual hints, emotional support, and celebrates your victories
- **Inline Code Editing**: Edit code directly in-game with syntax highlighting and instant feedback

## 🏫 Rooms & Concepts

### 🎓 Room 1: Detention Hall (COMPLETED)
**Core Concept**: Lists & Assignment vs Comparison
- **Puzzle 1A**: Attendance System - Learn `.append()` vs `=`

### 📚 Room 2: Library (IMPLEMENTED)
**Core Concept**: Loops & Iteration
- **Puzzle 2A**: Book Sorting - While loop `+=` increment operators
- **Puzzle 2B**: Candle Lighting - For loop auto-increment behavior  
- **Puzzle 2C**: Bookshelf Mechanism - Decrement operators (`-=`)
- **Puzzle 2D**: Card Catalog - Accumulation vs reassignment
- **Puzzle 2E**: Master Archive - Nested loops (final challenge)

### 🧪 Room 3: Science Lab (PLANNED)
**Core Concept**: Boolean Logic & Conditionals
- Complex AND/OR logic
- Negation operators
- Boolean operator precedence

### 🎵 Room 4: Music Room (PLANNED)
**Core Concept**: Arrays, Indexing & Off-by-One Errors
- Zero-indexing, array bounds
- 2D arrays
- Handling arrays of different lengths

### 💻 Room 5: Computer Lab (PLANNED)
**Core Concept**: Synthesis - All Previous Concepts
- Final boss with 6 bugs combining all learned concepts
- Timed challenge with escalating complexity

## 🎨 Design Philosophy

### Visual Aesthetics
- **CRT Terminal Aesthetic**: Green-on-black code editor with scanline effects
- **Room-Specific Themes**: 
  - Detention Hall: Institutional, fluorescent lighting
  - Library: Warm candlelight glow, dusty atmosphere with particle effects
- **Atmospheric Effects**: Candle flickers, dust motes, dynamic lighting
- **Responsive UI**: Click or TAB to switch between room exploration and code editing

### Learning Design
- **No Direct Answers**: Students find bugs themselves (no line highlighting)
- **Scaffolded Hints**: Alex provides 4-tier progressive hints based on attempt count
- **Instant Feedback**: Code executes immediately with clear error messages
- **Pattern Recognition**: Each room teaches variations of the same concept for mastery

## 🚀 Features

- 🎮 **Pygame**: Interactive game framework with retro aesthetics
- 🔍 **BeautifulSoup4**: Web scraping for real-time Python documentation
- 🤖 **LangChain**: AI-powered adaptive hints and emotional support from Alex
- 🌈 **Syntax Highlighting**: Color-coded Python syntax in code editor
- ✏️ **Inline Editing**: Edit code directly with cursor navigation
- 🎯 **Real-Time Execution**: Immediate code validation and output display
- ✨ **Particle Effects**: Atmospheric visual effects for immersion

## 📋 Prerequisites

- Python 3.10 or higher
- UV package manager (recommended) or pip

## 🔧 Installation

### Using UV (Recommended)

```bash
# Install UV
# On Windows:
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Create virtual environment and install dependencies
uv venv
.venv\Scripts\activate  # On Windows
uv pip install -e .
```

### Using pip

```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # On Windows

# Install dependencies
pip install -e .
```

## 🎮 Usage

Run the game:

```bash
python main.py
```

### Controls

**Menu Navigation:**
- `↑/↓` - Navigate menu options
- `ENTER` - Select option

**In-Game:**
- `CLICK` or `TAB` - Switch focus between room and code editor
- `ARROW KEYS` - Navigate code lines (when editor focused)
- `TYPE` - Edit code inline
- `ENTER` - Submit code for execution
- `H` - Toggle hint from Alex
- `ESC` - Return to menu

**Code Editor:**
- `←/→` - Move cursor within line
- `↑/↓` - Move between lines
- `BACKSPACE` - Delete character
- Text input for editing

## 📁 Project Structure

```
pathways-in-python/
├── main.py                     # Entry point
├── assets/                     # Images, backgrounds, videos
│   ├── crt_terminal.png       # Code editor background
│   ├── detention_room.png     # Room background
│   └── menu_background.png    # Main menu
├── src/
│   ├── config.py              # Configuration settings
│   ├── constants.py           # Colors, fonts, game constants
│   ├── game_app.py            # Main game orchestrator
│   ├── puzzle_ui.py           # UI components (editor, console, room)
│   ├── visual_effects.py      # Particle systems and effects
│   ├── llm_integration.py     # LangChain AI integration
│   ├── scraper.py             # BeautifulSoup documentation fetcher
│   ├── puzzles/
│   │   ├── base_puzzle.py     # Base puzzle class
│   │   ├── puzzle_1a_attendance.py      # Level 1 puzzle
│   │   ├── puzzle_2a_book_sorting.py    # Level 2.1
│   │   ├── puzzle_2b_candle_lighting.py # Level 2.2
│   │   ├── puzzle_2c_bookshelf.py       # Level 2.3
│   │   ├── puzzle_2d_card_catalog.py    # Level 2.4
│   │   └── puzzle_2e_master_archive.py  # Level 2.5
│   └── states/
│       ├── menu_state.py      # Main menu
│       ├── cutscene_state.py  # Story cutscenes
│       ├── game_state.py      # Room exploration
│       └── puzzle_state.py    # Puzzle solving interface
├── fonts/                      # Custom fonts
├── pyproject.toml             # Dependencies
└── README.md                  # This file
```

## 🎓 Educational Goals

### Core Learning Outcomes
1. **Debugging Mindset**: Reading error messages, identifying bugs, testing fixes
2. **Python Fundamentals**: Variables, loops, conditionals, data structures
3. **Problem-Solving**: Breaking down complex problems into smaller steps
4. **Persistence**: Learning from mistakes, seeking help when stuck
5. **Transfer**: Applying learned concepts to new contexts

### Skill Progression
- **Room 1**: Foundation (assignment, comparison, lists)
- **Room 2**: Iteration (loops, increments, nested structures)
- **Room 3**: Logic (boolean operators, conditions)
- **Room 4**: Data (arrays, indexing, bounds)
- **Room 5**: Integration (all concepts combined)

## 🤖 LangChain Integration

Alex uses LangChain to provide:
- **Adaptive Difficulty**: Adjusts puzzle complexity based on performance
- **Contextual Hints**: 4-tier progressive hint system
- **Pattern Recognition**: Tracks common mistakes and provides targeted help
- **Emotional Support**: Encouragement during frustration, celebration of wins
- **Documentation Access**: Real-time Python docs via BeautifulSoup

## 🎨 Customization

### Adding New Puzzles

1. Create a new puzzle file in `src/puzzles/`:
```python
from .base_puzzle import BasePuzzle, PuzzleResult

class MyPuzzle(BasePuzzle):
    def __init__(self):
        super().__init__(puzzle_id="XY", title="PUZZLE NAME", room="ROOM NAME")
    
    def get_buggy_code(self) -> str:
        return "buggy code here"
    
    def get_solution_code(self) -> str:
        return "fixed code here"
    
    def execute_code(self, code: str) -> PuzzleResult:
        # Validation logic
        pass
```

2. Add to `src/puzzles/__init__.py`
3. Import in game state to trigger puzzle

### Visual Theme Customization

Edit `src/constants.py` to change colors:
```python
# Library theme colors
CANDLELIGHT_AMBER = (255, 191, 128)
LIBRARY_WOOD = (101, 67, 33)
```

## 📜 License

See [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions welcome! Ideas for new rooms, puzzles, visual effects, or accessibility improvements are appreciated.

## 🐛 Known Issues

- Infinite loop detection is approximate (checks for missing `+=` patterns)
- Particle effects may impact performance on low-end systems
- Some emoji symbols may not render correctly on all systems

## 🙏 Credits

- **Font**: You Murderer BB (menu titles)
- **Code Font**: Hack Nerd Font
- **Concept**: Inspired by educational debugging games and escape room mechanics
- **AI Integration**: Powered by LangChain

---

**Remember**: Debugging is a superpower! Every bug you find makes you a better programmer. 🐛➡️✨