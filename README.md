# Exit 0

**A haunted-school escape game where you get out by debugging Python.**

🏆 1st place, Pathways in Python Tech for Good Hackathon 2026 (top 10 shortlisted from 300+ participants).

You and your friend Alex sneak into a haunted school after a viral video, and the door locks behind you. Every room is sealed by a broken program. Fix the code and the door opens. Get stuck, and Alex (an LLM companion) gives you hints that get more specific the more attempts you make, based on your actual code and the error it threw.

## What's in it

- **Three playable rooms:** Detention Hall (lists, loops and conditionals), Library (stacks) and Chemistry Lab (binary search). Music Room and Computer Lab are designed but not built yet.
- **In-game code editor:** a CRT-style terminal with syntax highlighting, inline editing and instant feedback.
- **Escalating AI hints:** Alex sees the puzzle, your current attempt, the runtime error and your attempt count, and moves from a gentle nudge to a direct pointer.
- **Swappable LLM backends:** one LangChain interface over Azure OpenAI, OpenAI, Anthropic, Groq, xAI (Grok) and Ollama.
- **Sandboxed execution:** player code runs in a separate, killable process with a timeout and a restricted set of built-ins, so an infinite loop can't freeze the game.
- **Progress saving:** unlocked rooms, solved puzzles and seen cutscenes persist between sessions.

## How it works

```
main.py
└── GameApp (src/game_app.py)          state machine + save manager
    ├── MenuState / CutsceneState       intro, character select, story videos
    ├── LevelSelectState                room unlocks
    └── PuzzleState                     room view, editor, console, Alex
        ├── puzzles/*.py                one class per puzzle (buggy code + checker)
        ├── puzzles/code_executor.py    sandboxed subprocess runner
        └── llm_integration.py          LangChain hint generator
```

Each puzzle subclasses `BasePuzzle` and supplies its buggy starting code, the expected behaviour and a checker. `PuzzleState` sends your edited code to the executor, shows the output or traceback, and asks Alex for a hint when you press **Ask Alex**.

## Run it

Needs Python 3.10+.

```bash
git clone https://github.com/pufferfish3e/pathways-in-python.git
cd pathways-in-python

# with uv
uv venv && uv pip install -e ".[openai]"

# or with pip
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[openai]"

python main.py
```

The `openai` extra covers both OpenAI and Azure OpenAI. Use `groq`, `xai`, `anthropic` or `ollama` instead for those providers.

### AI hints

Copy `.env.example` to `.env` and fill in one provider. The game uses the first one it finds, in this order: Azure OpenAI, xAI, Groq, OpenAI. With no key set, it still runs and uses each puzzle's built-in hints. More detail is in [docs/AI_HINTS_SETUP.md](docs/AI_HINTS_SETUP.md).

## Controls

- **Menus:** arrow keys and `Enter`.
- **Room and editor:** click or press `Tab` to switch focus, then edit with the arrow keys, typing and `Backspace`.
- **Hints:** press the **Ask Alex** button.
- **Back:** `Esc`.

## Built with

Python, Pygame, LangChain, MoviePy (cutscenes) and BeautifulSoup.

## Team

Built by a 3-person team: [pufferfish3e](https://github.com/pufferfish3e) (lead developer), [xTurtleXP](https://github.com/xTurtleXP) and [shi7ian](https://github.com/shi7ian).

Design notes from the hackathon (puzzle progression, LLM integration, gameplay walkthrough) are in [docs/](docs/).

## License

MIT, see [LICENSE](LICENSE).
