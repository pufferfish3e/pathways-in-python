# Implementation Plan: Puzzles 2-4

## Status

✅ **Completed:**

-   Puzzle 1 (Attendance Tracking) - Loops with .append()
-   Keyword collection system
-   Drag-drop workspace UI with error feedback
-   Hint button infrastructure

🔄 **In Progress:**

-   Hint display in workspace modal

---

## Tasks to Complete

### Phase 1: Puzzle 2 Setup (List Comprehension)

-   [ ] **Task 1:** Create `puzzle_2a_filter.py` in `src/puzzles/`

    -   Implement `Puzzle2AFilter` class extending `BasePuzzle`
    -   Set title to something themed (e.g., "FAST FILTER SYSTEM")
    -   Setup 4 slots with 10 keywords (duplicates for variety)
    -   Keywords: `[`, `for`, `student`, `in`, `students`, `if`, `student['present']`, `]`, etc.
    -   Add to `puzzle_registry` in `__init__.py`

-   [ ] **Task 2:** Create test code
    -   Run game and test keyword collection for Puzzle 2
    -   Verify drag-drop works with new puzzle
    -   Test hints display

### Phase 2: Puzzle 3 Setup (Dictionary Iteration)

-   [ ] **Task 3:** Create `puzzle_3_dictionary.py` in `src/puzzles/`

    -   Implement `Puzzle3Dictionary` class
    -   Title: Something like "LIBRARY CATALOG SYSTEM"
    -   Setup 5 slots with 8 keywords
    -   Keywords: `for`, `key`, `value`, `in`, `books.items()`, `order`, etc.
    -   Include dictionary-specific syntax

-   [ ] **Task 4:** Create test code
    -   Verify works in game
    -   Check hint content

### Phase 3: Puzzle 4 Setup (Statement Arrangement)

-   [ ] **Task 5:** Create `puzzle_4_sequencing.py` in `src/puzzles/`

    -   Implement `Puzzle4Sequencing` class
    -   Title: Something like "EXPERIMENT AUTOMATION"
    -   Setup 5 slots with 5 full statement keywords (longer text)
    -   Statements: `import math`, `result = []`, `for compound...`, `result.append...`, `print(result)`
    -   This introduces multi-word "keywords"

-   [ ] **Task 6:** Create test code
    -   Test with longer statement keywords
    -   Ensure UI doesn't break with bigger chips

### Phase 4: Polish & Testing

-   [ ] **Task 7:** Update puzzle registry

    -   Add all 3 new puzzles to progression system
    -   Update room completions tracking
    -   Test room transitions

-   [ ] **Task 8:** Test full progression

    -   Collect keywords across all 4 puzzles
    -   Verify difficulty ramp feels right
    -   Check error messages make sense for each

-   [ ] **Task 9:** Add LLM hints

    -   Get Alex to provide thoughtful hints for each puzzle
    -   Integrate with `get_alex_hint()` method

-   [ ] **Task 10:** Polish UX
    -   Review puzzle descriptions
    -   Update success explanations
    -   Test edge cases (too many keywords, etc.)

---

## Code Structure Template

Each new puzzle should follow this pattern:

```python
class PuzzleXX(BasePuzzle):
    def __init__(self):
        super().__init__(
            puzzle_id="X",
            title="THEMED TITLE",
            room="ROOM NAME",
            mode="drag-drop"
        )

    def get_keywords(self) -> List[str]:
        """Return list of keywords to collect"""
        return [...]

    def get_slot_template(self) -> List[Tuple[str, List[str]]]:
        """Return (line_template, [slot_names]) tuples"""
        return [...]

    def get_bug_description(self) -> str:
        """Return 1-2 sentence description"""
        return "..."

    def get_success_explanation(self) -> str:
        """Return detailed explanation with emojis"""
        return "..."

    def execute_code(self, code: str) -> PuzzleResult:
        """Execute and validate solution"""
        result = execute_code_safely(code, timeout=3)
        # Check if correct
        return PuzzleResult(success=..., error=..., output=...)
```

---

## UI Improvements Needed

-   [x] Toggleable keywords (click to remove)
-   [x] Hint button in workspace modal
-   [ ] Hint display in workspace modal (show when [H] clicked)
-   [ ] Theme puzzle titles based on scenario
-   [ ] Show hint near output panel

---

## Timeline Estimate

-   **Phase 1:** 30 min (Puzzle 2 setup + test)
-   **Phase 2:** 30 min (Puzzle 3 setup + test)
-   **Phase 3:** 30 min (Puzzle 4 setup + test)
-   **Phase 4:** 30 min (Polish & integration)

**Total:** ~2 hours to add all 3 new puzzles and polish

---

## Notes

-   Keep keywords visually distinct from each other
-   Ensure hint text is helpful but not spoilery
-   Consider keyboard shortcuts: [H] for hint, [?] for description
-   Test with both mouse and keyboard input
-   Monitor token usage if using LLM for hint generation
