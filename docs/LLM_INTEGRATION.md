# LLM Integration & Syntax Highlighting Guide

## ✅ What's Been Implemented

### 1. **HackNerdFont for Code Display**

-   ✅ Font mounted at [fonts/HackNerdFont-Regular.ttf](../fonts/HackNerdFont-Regular.ttf)
-   ✅ Applied to code editor in `puzzle_ui.py`
-   ✅ Fallback to system font if not found

### 2. **Syntax Highlighting**

-   ✅ Custom regex-based tokenizer for Python code
-   ✅ Color-coded: keywords, strings, comments, numbers, functions, operators
-   ✅ Can be toggled with `code_editor.enable_syntax_highlight = True/False`
-   ✅ Syntax colors defined in [constants.py](../src/constants.py)

### 3. **LLM Integration Framework**

-   ✅ New file: [src/llm_integration.py](../src/llm_integration.py)
-   ✅ Support for multiple LLM providers:
    -   OpenAI (GPT-4, GPT-3.5)
    -   Anthropic (Claude)
    -   Groq (fast inference)
    -   Ollama (local, free)
-   ✅ BeautifulSoup integration for web scraping
-   ✅ Environment variables for API keys

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Basic dependencies (already installed)
pip install pygame beautifulsoup4 langchain langchain-core requests python-dotenv moviepy

# Choose ONE LLM provider:

# OpenAI (recommended for production)
pip install langchain-openai

# Anthropic Claude (best quality)
pip install langchain-anthropic

# Groq (fastest, free tier available)
pip install langchain-groq

# Ollama (100% local, free, no API key)
pip install langchain-ollama
# Then: brew install ollama && ollama run llama3.2

# For advanced syntax highlighting (optional)
pip install pygments
```

### 2. Setup API Keys

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Edit `.env` with your keys:

```bash
# For OpenAI
OPENAI_API_KEY=sk-...

# For Anthropic
ANTHROPIC_API_KEY=sk-ant-...

# For Groq (fast & free tier)
GROQ_API_KEY=gsk_...

# For local Ollama (no key needed)
# Just run: ollama serve
```

---

## 💡 Best Practices for This Game

### **Recommended Setup**

1. **For Development/Testing**: Use **Ollama** (local, free)

    ```python
    from src.llm_integration import LLMPuzzleAssistant

    assistant = LLMPuzzleAssistant()
    assistant.setup_ollama("llama3.2")
    ```

2. **For Production**: Use **Groq** (fast, free tier)

    ```python
    assistant = LLMPuzzleAssistant()
    assistant.setup_groq()  # Reads from .env
    ```

3. **For Best Quality**: Use **Claude or GPT-4**
    ```python
    assistant = LLMPuzzleAssistant()
    assistant.setup_anthropic()  # or setup_openai()
    ```

---

## 🎮 Integration Examples

### Example 1: Smart Hints in Puzzles

```python
# In your puzzle_state.py, add intelligent hints

from ..llm_integration import LLMPuzzleAssistant

class PuzzleState(BaseState):
    def __init__(self, game_app, puzzle):
        super().__init__(game_app, puzzle)
        # Setup LLM assistant
        self.llm_assistant = LLMPuzzleAssistant()
        self.llm_assistant.setup_groq()  # or ollama, openai, etc.

    def get_ai_hint(self):
        """Get context-aware hint from LLM."""
        buggy_code = self.puzzle.get_buggy_code()
        player_code = self.code_editor.get_edited_code()
        error_msg = self.console.last_error

        hint = self.llm_assistant.generate_hint(
            buggy_code,
            error_msg,
            player_code
        )
        self.console.set_output(hint)
```

### Example 2: Dynamic Puzzle Generation

```python
# Generate puzzles from Python documentation

from src.llm_integration import WebScrapingPuzzleGenerator

generator = WebScrapingPuzzleGenerator()
generator.setup_groq()

# Scrape Python docs and create a puzzle
puzzle = generator.generate_puzzle_from_docs("list")
print(puzzle["buggy_code"])
print(puzzle["hint"])
```

### Example 3: Code Validation & Learning

```python
# Provide educational feedback when player solves puzzle

def _try_submit_code(self):
    edited_code = self.code_editor.get_edited_code()
    result = self.puzzle.execute_code(edited_code)

    if result.success:
        # Use LLM to explain what they learned
        analysis = self.llm_assistant.validate_and_explain(
            self.puzzle.get_buggy_code(),
            edited_code
        )
        self.console.set_success(
            f"✅ Correct!\n{analysis['explanation']}"
        )
```

---

## 🎨 Syntax Highlighting Customization

### Change Colors

Edit [src/constants.py](../src/constants.py):

```python
# Syntax highlighting colors
SYNTAX_KEYWORD = (255, 100, 180)  # Pink
SYNTAX_STRING = (255, 200, 100)   # Orange
SYNTAX_COMMENT = (100, 150, 100)  # Gray-green
SYNTAX_NUMBER = (100, 200, 255)   # Light blue
SYNTAX_FUNCTION = (100, 255, 200) # Cyan
```

### Toggle Highlighting

```python
# In puzzle_state.py
self.code_editor.enable_syntax_highlight = True   # On
self.code_editor.enable_syntax_highlight = False  # Off
```

### Use Pygments (Advanced)

For more advanced syntax highlighting with Pygments:

```python
from pygments import highlight
from pygments.lexers import PythonLexer
from pygments.formatters import TerminalFormatter

code = "def hello(): print('world')"
highlighted = highlight(code, PythonLexer(), TerminalFormatter())
```

---

## 🔧 Architecture

### How LLM Integration Works

```
┌─────────────────────────────────────────────────┐
│                  Puzzle State                   │
│  ┌──────────────────────────────────────────┐   │
│  │         Code Editor (Pygame)             │   │
│  │  - HackNerdFont rendering                │   │
│  │  - Syntax highlighting                   │   │
│  │  - Real-time editing                     │   │
│  └──────────────────────────────────────────┘   │
│                      ↓                           │
│  ┌──────────────────────────────────────────┐   │
│  │       LLM Puzzle Assistant               │   │
│  │  - Generate hints                        │   │
│  │  - Validate code                         │   │
│  │  - Explain concepts                      │   │
│  └──────────────────────────────────────────┘   │
│         ↓                         ↓              │
│  ┌──────────────┐         ┌──────────────────┐  │
│  │  LangChain   │         │  BeautifulSoup   │  │
│  │  (LLM API)   │         │  (Web Scraping)  │  │
│  └──────────────┘         └──────────────────┘  │
└─────────────────────────────────────────────────┘
```

### Files Modified/Created

1. ✅ [src/constants.py](../src/constants.py) - Added code font & syntax colors
2. ✅ [src/puzzle_ui.py](../src/puzzle_ui.py) - HackNerdFont + syntax highlighting
3. ✅ [src/llm_integration.py](../src/llm_integration.py) - **NEW** LLM framework
4. ✅ [.env.example](../.env.example) - Environment template
5. ✅ [pyproject.toml](../pyproject.toml) - Added dependencies

---

## 💰 Cost Considerations

| Provider               | Cost             | Speed     | Quality   | Best For                      |
| ---------------------- | ---------------- | --------- | --------- | ----------------------------- |
| **Ollama**             | Free             | Medium    | Good      | Development, testing          |
| **Groq**               | Free tier        | Very Fast | Good      | Production (free tier limits) |
| **OpenAI GPT-4o-mini** | ~$0.15/1M tokens | Fast      | Excellent | Production (budget)           |
| **Anthropic Claude**   | ~$3/1M tokens    | Medium    | Excellent | Production (quality)          |

**Recommendation for this game**: Start with **Ollama** for local dev, then **Groq** for deployment.

---

## 🐛 Troubleshooting

### Font not loading

```python
# Check if font exists
import os
print(os.path.exists('fonts/HackNerdFont-Regular.ttf'))
```

### LLM not responding

```python
# Test connection
from src.llm_integration import LLMPuzzleAssistant
assistant = LLMPuzzleAssistant()
assistant.setup_groq()  # or your provider
print(assistant.llm)  # Should not be None
```

### Syntax highlighting not working

```python
# Check if enabled
print(code_editor.enable_syntax_highlight)  # Should be True
```

---

## 📚 Next Steps

1. **Test font rendering**: Run the game and check code editor
2. **Setup LLM**: Install provider package and add API key to `.env`
3. **Integrate hints**: Add `llm_assistant.generate_hint()` to puzzle state
4. **Generate puzzles**: Use `WebScrapingPuzzleGenerator` for dynamic content
5. **Customize colors**: Adjust syntax highlighting in `constants.py`

---

## 📖 Resources

-   [LangChain Docs](https://python.langchain.com/docs/get_started/introduction)
-   [Ollama Models](https://ollama.com/library)
-   [BeautifulSoup Docs](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
-   [HackNerdFont](https://www.nerdfonts.com/)
-   [Pygame Font Docs](https://www.pygame.org/docs/ref/font.html)
