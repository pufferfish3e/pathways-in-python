# Exit 0

**A spooky escape game where the only way out is to fix broken Python code.**

🏆 **1st place, Pathways in Python Tech for Good Hackathon 2026** (top 10 shortlisted from 300+ participants)

![Exit 0 main menu: a haunted school at night](docs/images/menu.jpg)

## What is it?

You and your friend Alex walk into a haunted school, and the door slams shut behind you. Every room is locked by a computer program that doesn't work. Fix the program and the door opens. Get stuck, and Alex helps you out.

> **Explain it like I'm 5:** imagine a puzzle box that only opens when you fix a mistake in the instructions written on it. Exit 0 is a whole building of those boxes. Alex is the friend who leans over and says "look at that line again" instead of telling you the answer.

The name comes from programming: when a program finishes without any errors, it "exits with code 0". In this game, reaching exit 0 means you got out.

## Why we built it

Learning to code often means staring at an error message you don't understand. Exit 0 turns that moment into a game. Players learn to read errors, spot bugs and fix them on their own, with just enough help to keep going.

## What it looks like

| Explore a room | Fix the code |
| --- | --- |
| ![The Detention Hall, seen from above, with desks and a chalkboard](docs/images/detention-hall.jpg) | ![The in-game code editor showing a short Python program with a bug](docs/images/code-editor.jpg) |

![The Haunted Library room, where you sort books to learn how a stack works](docs/images/library.jpg)

## How you play

```mermaid
flowchart LR
    A[Pick your character] --> B[Walk around the room]
    B --> C[Find an object<br/>with a broken program]
    C --> D[Fix the code<br/>and run it]
    D -->|It works| E[Door unlocks]
    D -->|Still broken| F[Ask Alex for a hint]
    F --> D
    E --> G[Next room]
```

There are three rooms you can play right now. Each one teaches a different idea:

| Room | What you learn | In plain words |
| --- | --- | --- |
| 🏫 Detention Hall | Lists, loops and if-statements | Keeping a list of things, repeating a step, and making choices |
| 📚 Library | Stacks | A pile where the last thing you put on top is the first thing you take off, like a stack of plates |
| 🧪 Chemistry Lab | Binary search | Finding something fast by checking the middle and throwing away the half it can't be in |

Two more rooms, the Music Room and the Computer Lab, are designed but not built yet.

## How Alex helps

Alex is powered by a large language model (an AI that understands and writes text, like ChatGPT). Alex never just hands over the answer. Instead, Alex reads your code and the error it gave, then gives a hint that gets clearer each time you ask.

```mermaid
flowchart TD
    A[You ask Alex for a hint] --> B{How many times<br/>have you asked?}
    B -->|1st time| C["A gentle nudge<br/>e.g. 'Check how each list is ordered.'"]
    B -->|2nd time| D["A more specific clue<br/>e.g. 'Big runes should pair with small erasers.'"]
    B -->|3rd time or more| E["A clear pointer<br/>e.g. 'Sort the erasers from biggest to smallest.'"]
```

If no AI is set up, Alex still helps, using hints written into each puzzle by hand.

## How it works

> **Explain it like I'm 5:** the game is like a theatre. One manager decides which scene is on stage (the menu, a story video or a room). Each puzzle is an actor that knows its broken lines and what the fixed version should do. Alex is a helper backstage who can be swapped for a different helper without changing the show.

```mermaid
flowchart TD
    Main[main.py<br/>starts the game] --> App[GameApp<br/>picks which screen is showing<br/>and saves your progress]
    App --> Menu[Menu and<br/>character select]
    App --> Story[Story videos]
    App --> Levels[Level select]
    App --> Room[Puzzle room]
    Room --> Puzzles[Puzzles<br/>one file per puzzle]
    Room --> Runner[Code runner<br/>runs your fixed code]
    Room --> AI[Alex<br/>AI hint helper]
    AI --> Models[(Azure OpenAI, OpenAI,<br/>Anthropic, Groq,<br/>xAI or Ollama)]
```

Here's what happens when you press **F5** to run your code:

```mermaid
sequenceDiagram
    actor You
    participant Room as Puzzle room
    participant Runner as Code runner
    participant Puzzle as Puzzle checker
    You->>Room: Press F5
    Room->>Runner: Run the edited code
    Runner-->>Room: Output, or the error message
    Room->>Puzzle: Is this the right answer?
    Puzzle-->>Room: Yes or no
    Room-->>You: Door opens, or try again
```

A few details for developers:

- **Puzzles:** each puzzle is a class that extends `BasePuzzle` and supplies its broken starting code and a checker. Adding a puzzle means adding one file in `src/puzzles/`.
- **Code runner:** your code runs with a restricted set of Python built-ins, so it can only use safe basics like `print`, `len` and `range`, not things like opening files. It lives in `src/puzzles/code_executor.py`.
- **Swappable AI:** Alex talks to every model through LangChain (a library that gives different AI providers one shared interface), so switching providers is a settings change, not a code change.
- **Saving:** finished rooms, solved puzzles and watched cutscenes are saved to a local file, so you can pick up where you left off.

## Run it on your computer

You need **Python 3.10 or newer**.

1. Download the code:

   ```bash
   git clone https://github.com/pufferfish3e/pathways-in-python.git
   cd pathways-in-python
   ```

2. Install what the game needs:

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # on Windows: .venv\Scripts\activate
   pip install -e ".[openai]"
   ```

   Prefer [uv](https://docs.astral.sh/uv/)? Run `uv venv && uv pip install -e ".[openai]"` instead.

3. Start the game:

   ```bash
   python main.py
   ```

### Turning on AI hints (optional)

1. Copy `.env.example` and name the copy `.env`.
2. Paste in a key for **one** AI provider.
3. Restart the game.

The game uses the first provider it finds, in this order: Azure OpenAI, xAI, Groq, then OpenAI. The `openai` install option above covers both OpenAI and Azure OpenAI. For Groq or xAI, install with `".[groq]"` or `".[xai]"` instead. More detail is in [docs/AI_HINTS_SETUP.md](docs/AI_HINTS_SETUP.md).

## Controls

| Where | Key | What it does |
| --- | --- | --- |
| Menus | `←` `→` and `Enter` | Move and select |
| Rooms | `W` `A` `S` `D` or arrow keys | Walk around |
| Rooms | `E` | Look at an object, or close the code editor |
| Code editor | Type, `Backspace`, `Enter` | Edit the code |
| Code editor | `F5` | Run your code |
| Code editor | **AI Hint** button | Ask Alex for help |
| Anywhere | `Esc` | Go back |

## Built with

- [Python](https://www.python.org/) and [Pygame](https://www.pygame.org/) for the game itself
- [LangChain](https://www.langchain.com/) for Alex's AI hints
- [MoviePy](https://zulko.github.io/moviepy/) for the story videos
- [pandas](https://pandas.pydata.org/) for the Chemistry Lab puzzle data

## Team

Built by a team of three:

- [pufferfish3e](https://github.com/pufferfish3e), lead developer
- [xTurtleXP](https://github.com/xTurtleXP)
- [shi7ian](https://github.com/shi7ian)

Our design notes from the hackathon, like how the puzzles get harder and how Alex was wired up, are in [docs/](docs/).

## License

MIT. See [LICENSE](LICENSE).
