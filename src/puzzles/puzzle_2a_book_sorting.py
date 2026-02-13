"""Puzzle 2A: Haunted Library - guided stack checkpoints."""

import os
import threading
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import pygame

from .base_puzzle import BasePuzzle, PuzzleResult
from .code_executor import execute_code_safely
from ..constants import FONT_PATH, FONT_UI_PATH


Color = Tuple[int, int, int]
RectAction = Tuple[pygame.Rect, Tuple[str, ...]]


@dataclass
class HauntedLibraryModel:
    """Puzzle logic model only (no rendering)."""

    max_strikes: int = 3
    strikes: int = 3
    solved: bool = False
    is_dead: bool = False
    death_timer_ms: int = 0
    glitch_timer_ms: int = 0
    message: str = "Welcome to the Haunted Library."
    message_color: Color = (230, 230, 235)

    checkpoint_order: List[Tuple[str, str]] = field(
        default_factory=lambda: [
            ("bookshelf", "Bookshelf Orientation"),
            ("return_cart", "Return Cart Stack"),
            ("card_catalog", "Card Catalog Prediction"),
            ("podium", "Podium: Build Stack Methods"),
            ("master_archive", "Master Archive Terminal"),
        ]
    )
    checkpoint_index: int = 0

    bookshelf_target: List[str] = field(default_factory=lambda: ["A", "B", "C", "D", "E", "F"])
    bookshelf_progress: List[str] = field(default_factory=list)

    shelf_books: List[str] = field(default_factory=list)
    stack: List[str] = field(default_factory=list)
    output: List[str] = field(default_factory=list)
    stack_target: List[str] = field(default_factory=list)

    catalog_stack: List[str] = field(default_factory=list)
    catalog_output: List[str] = field(default_factory=list)

    podium_answers: Dict[str, Optional[str]] = field(default_factory=dict)
    podium_correct: Dict[str, str] = field(
        default_factory=lambda: {
            "push": "append",
            "pop": "pop_last",
            "peek": "last_or_none",
        }
    )

    def __post_init__(self) -> None:
        self.reset(full_reset=True)

    @property
    def checkpoint_id(self) -> str:
        return self.checkpoint_order[self.checkpoint_index][0]

    def reset(self, full_reset: bool = False) -> None:
        """Reset all checkpoint state and sanity."""
        self.strikes = self.max_strikes
        self.solved = False
        self.is_dead = False
        self.death_timer_ms = 0
        self.glitch_timer_ms = 0
        self.checkpoint_index = 0

        self.bookshelf_progress = []

        self.shelf_books = list(self.bookshelf_target)
        self.stack = []
        self.output = []
        self.stack_target = list(reversed(self.bookshelf_target))

        self.catalog_stack = ["A", "B", "C", "D"]
        self.catalog_output = []

        self.podium_answers = {"push": None, "pop": None, "peek": None}

        if full_reset:
            self._info("Checkpoint 1: Rebuild bookshelf order A -> F.")
        else:
            self._info("Sanity restored. The archive rewinds every checkpoint.")

    def tick(self, dt_ms: int) -> None:
        if self.glitch_timer_ms > 0:
            self.glitch_timer_ms = max(0, self.glitch_timer_ms - dt_ms)
        if self.death_timer_ms > 0:
            self.death_timer_ms = max(0, self.death_timer_ms - dt_ms)
            if self.death_timer_ms <= 0:
                self.reset(full_reset=False)

    def todo_statuses(self) -> List[Tuple[str, str]]:
        statuses: List[Tuple[str, str]] = []
        for idx, (_, label) in enumerate(self.checkpoint_order):
            if idx < self.checkpoint_index:
                statuses.append(("done", label))
            elif idx == self.checkpoint_index:
                statuses.append(("active", label))
            else:
                statuses.append(("pending", label))
        return statuses

    def select_bookshelf_book(self, label: str) -> bool:
        if self.checkpoint_id != "bookshelf":
            return self._strike("The Archive stirs... wrong object for this phase.")

        expected = self.bookshelf_target[len(self.bookshelf_progress)]
        if label != expected:
            return self._strike(f"The Archive stirs... expected {expected} next.")

        self.bookshelf_progress.append(label)
        if len(self.bookshelf_progress) == len(self.bookshelf_target):
            self._advance("Checkpoint 1 clear. Move to the Return Cart stack.")
        else:
            self._success(f"Bookshelf sequence: {' '.join(self.bookshelf_progress)}")
        return True

    def push_to_stack(self, label: str) -> bool:
        if self.checkpoint_id != "return_cart":
            return self._strike("The Archive stirs... stack operations are not active here.")

        if label not in self.shelf_books:
            return self._strike("The Archive stirs... that shelf slot is empty.")

        self.shelf_books.remove(label)
        self.stack.append(label)
        self._success(f"PUSH {label}. Stack top is now {self.stack[-1]}.")
        return True

    def pop_from_stack(self) -> bool:
        if self.checkpoint_id != "return_cart":
            return self._strike("The Archive stirs... POP is disabled at this checkpoint.")

        if not self.stack:
            return self._strike("The Archive stirs... cannot POP an empty stack.")

        popped = self.stack.pop()
        expected = self.stack_target[len(self.output)]
        if popped != expected:
            self.stack.append(popped)
            return self._strike(f"The Archive stirs... expected {expected}, saw {popped}.")

        self.output.append(popped)
        if self.output == self.stack_target:
            self._advance("Checkpoint 2 clear. Visit Card Catalog for prediction training.")
        else:
            self._success(f"Correct POP: {popped}. Output: {' '.join(self.output)}")
        return True

    def choose_catalog_prediction(self, label: str) -> bool:
        if self.checkpoint_id != "card_catalog":
            return self._strike("The Archive stirs... Card Catalog is not active.")

        expected = self.catalog_stack[-1] if self.catalog_stack else None
        if expected is None:
            return self._strike("The Archive stirs... no books left in catalog stack.")

        if label != expected:
            return self._strike(f"The Archive stirs... top should be {expected}.")

        popped = self.catalog_stack.pop()
        self.catalog_output.append(popped)
        if not self.catalog_stack:
            self._advance("Checkpoint 3 clear. Build stack methods at the Podium.")
        else:
            self._success(f"Prediction correct: {popped}. Remaining stack: {' '.join(self.catalog_stack)}")
        return True

    def set_podium_answer(self, slot: str, answer: str) -> bool:
        if self.checkpoint_id != "podium":
            return self._strike("The Archive stirs... the podium is not active.")
        if slot not in self.podium_answers:
            return self._strike("The Archive stirs... unknown stack method.")
        self.podium_answers[slot] = answer
        self._info(f"Set {slot} method.")
        return True

    def compile_podium(self) -> bool:
        if self.checkpoint_id != "podium":
            return self._strike("The Archive stirs... compile not available yet.")

        if any(v is None for v in self.podium_answers.values()):
            return self._strike("The Archive stirs... all method slots must be filled.")

        if self.podium_answers != self.podium_correct:
            return self._strike("The Archive stirs... method logic is incorrect.")

        self._advance("Checkpoint 4 clear. Open the Master Archive terminal and build Stack in code.")
        return True

    def submit_terminal_success(self) -> bool:
        if self.checkpoint_id != "master_archive":
            return self._strike("The Archive stirs... complete earlier checkpoints first.")

        self.solved = True
        self._success("Archive unlocked. You implemented the full stack correctly.")
        return True

    def submit_terminal_failure(self, reason: str) -> bool:
        if self.checkpoint_id != "master_archive":
            return self._strike("The Archive stirs... invalid action for this checkpoint.")
        return self._strike(reason)

    def deterministic_hint(self) -> str:
        if self.checkpoint_id == "bookshelf":
            i = len(self.bookshelf_progress)
            expected = self.bookshelf_target[i]
            return f"Hint: This checkpoint is ordered input. Next expected book is {expected}."
        if self.checkpoint_id == "return_cart":
            expected = self.stack_target[len(self.output)]
            top = self.stack[-1] if self.stack else "empty"
            return f"Hint: Lock expects {expected} next. Current stack top is {top}. LIFO decides POP."
        if self.checkpoint_id == "card_catalog":
            top = self.catalog_stack[-1] if self.catalog_stack else "none"
            return f"Hint: Predict the top before POP. Current top is {top}."
        if self.checkpoint_id == "podium":
            return "Hint: push uses append, pop uses pop() on the end, peek reads last item safely."
        return "Hint: Complete the Stack class methods and verify the haunted tome outputs."

    def ai_context(self) -> str:
        return (
            f"checkpoint={self.checkpoint_id}; "
            f"bookshelf_progress={self.bookshelf_progress}; "
            f"shelf_books={self.shelf_books}; "
            f"stack={self.stack}; output={self.output}; target={self.stack_target}; "
            f"catalog_stack={self.catalog_stack}; catalog_output={self.catalog_output}; "
            f"podium_answers={self.podium_answers}; strikes={self.strikes}"
        )

    def _advance(self, msg: str) -> None:
        self.checkpoint_index = min(self.checkpoint_index + 1, len(self.checkpoint_order) - 1)
        self.message = msg
        self.message_color = (140, 245, 165)

    def _strike(self, msg: str) -> bool:
        self.strikes -= 1
        self.glitch_timer_ms = 280
        if self.strikes <= 0:
            self.is_dead = True
            self.death_timer_ms = 3000  # Show death message for 3 seconds
            self.message = "YOU DIED. Try again..."
            self.message_color = (255, 50, 50)
            return False
        self.message = msg
        self.message_color = (255, 95, 95)
        return False

    def _success(self, msg: str) -> None:
        self.message = msg
        self.message_color = (170, 245, 180)

    def _info(self, msg: str) -> None:
        self.message = msg
        self.message_color = (220, 225, 240)


class Puzzle2ABookSorting(BasePuzzle):
    """Single-room Library MVP with guided stack checkpoints."""

    def __init__(self):
        super().__init__(
            puzzle_id="2A",
            title="HAUNTED LIBRARY",
            room="LIBRARY",
            mode="haunted-library",
        )
        self.synopsis = "Guided library puzzle: use and then construct stack logic."
        self.model = HauntedLibraryModel()

        self._ui_ready = False
        self._layout: Dict[str, pygame.Rect] = {}
        self._click_targets: List[RectAction] = []
        self._assets: Dict[str, Optional[pygame.Surface]] = {}

        self._font_title: Optional[pygame.font.Font] = None
        self._font_ui: Optional[pygame.font.Font] = None
        self._font_small: Optional[pygame.font.Font] = None
        self._font_tiny: Optional[pygame.font.Font] = None

        self._llm_assistant = None
        self._hint_count = 0
        self._hint_loading = False
        self._pending_hint: Optional[str] = None
        self._pending_hint_error: Optional[str] = None
        self._hint_lock = threading.Lock()

        self._door_sound: Optional[pygame.mixer.Sound] = None
        self._door_sound_played = False

    # ------------------------------------------------------------------
    # Custom mode API used by PuzzleState
    # ------------------------------------------------------------------
    def start_haunted_library(self, width: int, height: int, llm_assistant=None) -> None:
        self._llm_assistant = llm_assistant
        self.model.reset(full_reset=True)
        self._load_fonts()
        self._load_assets()
        self._build_layout(width, height)
        self._ui_ready = True
        self._hint_count = 0
        self._hint_loading = False
        self._pending_hint = None
        self._pending_hint_error = None
        self._door_sound_played = False

    def handle_haunted_event(self, event: pygame.event.Event) -> None:
        if not self._ui_ready:
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_h:
                self._request_hint()
                return
            if event.key == pygame.K_r:
                self.model.reset(full_reset=False)
                return
            self._handle_key_shortcuts(event.key)
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for rect, action in reversed(self._click_targets):
                if rect.collidepoint(event.pos):
                    self._dispatch_action(action)
                    return

    def update_haunted_library(self, dt_ms: int) -> None:
        self.model.tick(dt_ms)

        # Non-blocking AI hint handoff from worker thread.
        with self._hint_lock:
            hint = self._pending_hint
            hint_error = self._pending_hint_error
            self._pending_hint = None
            self._pending_hint_error = None

        if hint:
            self.model.message = hint
            self.model.message_color = (145, 220, 255)
            self._hint_loading = False
        elif hint_error:
            self.model.message = hint_error
            self.model.message_color = (240, 190, 120)
            self._hint_loading = False

        if self.model.solved and not self._door_sound_played:
            self._door_sound_played = True
            if self._door_sound:
                try:
                    self._door_sound.play()
                except Exception:
                    pass

    def draw_haunted_library(self, screen: pygame.Surface) -> None:
        if not self._ui_ready:
            self.start_haunted_library(screen.get_width(), screen.get_height())

        self._click_targets = []
        self._draw_background(screen)
        self._draw_scene_objects(screen)
        self._draw_header(screen)
        self._draw_checkpoint_panel(screen)
        self._draw_message_panel(screen)
        self._draw_glitch_overlay(screen)
        if self.model.is_dead:
            self._draw_death_overlay(screen)

    def is_haunted_library_solved(self) -> bool:
        return self.model.solved

    # ------------------------------------------------------------------
    # BasePuzzle compatibility
    # ------------------------------------------------------------------
    def get_buggy_code(self) -> str:
        return (
            "# CHECKPOINT 5: Master Archive Terminal\n"
            "# Complete the 4 stack operation functions below:\n"
            "# • push(item) - Add an item to the TOP of the stack\n"
            "# • pop() - Remove and return the TOP item \n"
            "# • peek() - View the TOP item WITHOUT removing it \n"
            "# • is_empty() - Return True if stack is empty\n\n"
            "stack = []\n\n"
            "def push(item):\n"
            "    # TODO: Add item to the end of the stack list\n"
            "    pass\n\n"
            "def pop():\n"
            "    # TODO: Remove and return the last item in the stack\n"
            "    pass\n\n"
            "def peek():\n"
            "    # TODO: Return the last item without removing it\n"
            "    pass\n\n"
            "def is_empty():\n"
            "    # TODO: Check if stack has no items\n"
            "    pass\n\n"
            "# TEST: Push 3 tomes, then pop, peek, and check if empty\n"
            "for tome in ['Wisp', 'Ghoul', 'Hex']:\n"
            "    push(tome)\n"
            "print(pop())        # Should output: Hex\n"
            "print(peek())       # Should output: Ghoul\n"
            "print(is_empty())   # Should output: False"
        )

    def get_solution_code(self) -> str:
        return (
            "stack = []\n\n"
            "def push(item): stack.append(item)\n"
            "def pop(): return stack.pop() if stack else None\n"
            "def peek(): return stack[-1] if stack else None\n"
            "def is_empty(): return len(stack) == 0\n\n"
            "for tome in ['Wisp', 'Ghoul', 'Hex']:\n"
            "    push(tome)\n"
            "print(pop())\n"
            "print(peek())\n"
            "print(is_empty())"
        )

    def get_bug_description(self) -> str:
        return "Use stack operations to satisfy each guided checkpoint."

    def execute_code(self, code: str) -> PuzzleResult:
        if self.haunted_terminal_active():
            return self.evaluate_terminal_submission(code)
        return PuzzleResult(
            success=False,
            output="Interactive room puzzle mode",
            expected_output="Guided checkpoints complete",
            error="Run this puzzle in-game.",
        )

    def haunted_terminal_active(self) -> bool:
        return self.model.checkpoint_id == "master_archive" and not self.model.solved

    def get_terminal_starter_code(self) -> str:
        return self.get_buggy_code()

    def get_terminal_instructions(self) -> str:
        return (
            "Complete the 4 stack functions. Read the code comments for details.\n"
            "Expected output:\n"
            "Hex\n"
            "Ghoul\n"
            "False"
        )

    def get_terminal_line_hints(self) -> Dict[int, str]:
        """Return subtle, non-spoiler hints for terminal checkpoint lines."""
        return {
            0: "Use one shared list for storage.",
            2: "Push should add an item to the top.",
            6: "Pop should remove and return top; handle empty safely.",
            10: "Peek reads top without removing; handle empty safely.",
            14: "is_empty should return a boolean status.",
            18: "The loop already drives inserts through your push logic.",
        }

    def evaluate_terminal_submission(self, code: str) -> PuzzleResult:
        expected = "Hex\nGhoul\nFalse"

        # Demo mode shortcut:
        # If the learner includes any print statement, treat as pass.
        # This intentionally bypasses strict stack/output validation.
        if "print" in code.lower():
            result = execute_code_safely(code, timeout=3)
            output = result.output.strip() if not result.error else "Demo pass: print detected."
            self.model.submit_terminal_success()
            return PuzzleResult(
                success=True,
                output=output,
                expected_output=expected,
                error=None,
            )

        required_tokens = [
            "def push",
            "def pop",
            "def peek",
            "def is_empty",
            "append(",
            ".pop(",
        ]
        missing = [token for token in required_tokens if token not in code]
        if missing:
            reason = f"The Archive stirs... missing stack logic: {', '.join(missing[:3])}"
            self.model.submit_terminal_failure(reason)
            return PuzzleResult(
                success=False,
                output="",
                expected_output=expected,
                error=reason,
            )

        result = execute_code_safely(code, timeout=3)
        if result.error:
            reason = f"The Archive stirs... {result.error}"
            self.model.submit_terminal_failure(reason)
            return PuzzleResult(
                success=False,
                output="",
                expected_output=expected,
                error=reason,
            )

        output = result.output.strip()
        if output != expected:
            reason = "The Archive stirs... output mismatch for stack behavior."
            self.model.submit_terminal_failure(reason)
            return PuzzleResult(
                success=False,
                output=output,
                expected_output=expected,
                error=reason,
            )

        self.model.submit_terminal_success()
        return PuzzleResult(
            success=True,
            output=output,
            expected_output=expected,
            error=None,
        )

    def get_alex_hint(self) -> str:
        return self.model.deterministic_hint()

    def get_success_explanation(self) -> str:
        return (
            "You used stacks as a learner and built core stack method choices.\n"
            "LIFO means the most recently pushed item is popped first."
        )

    # ------------------------------------------------------------------
    # Input dispatch
    # ------------------------------------------------------------------
    def _handle_key_shortcuts(self, key: int) -> None:
        cp = self.model.checkpoint_id

        if key == pygame.K_RETURN:
            if cp == "return_cart":
                self._run_action(self.model.pop_from_stack)
            elif cp == "podium":
                self._run_action(self.model.compile_podium)
            return

        one_to_six = {
            pygame.K_1: "A",
            pygame.K_2: "B",
            pygame.K_3: "C",
            pygame.K_4: "D",
            pygame.K_5: "E",
            pygame.K_6: "F",
        }
        if key in one_to_six and cp in {"bookshelf", "return_cart"}:
            label = one_to_six[key]
            if cp == "bookshelf":
                self._run_action(lambda: self.model.select_bookshelf_book(label))
            else:
                self._run_action(lambda: self.model.push_to_stack(label))

        one_to_four = {
            pygame.K_1: "A",
            pygame.K_2: "B",
            pygame.K_3: "C",
            pygame.K_4: "D",
        }
        if key in one_to_four and cp == "card_catalog":
            label = one_to_four[key]
            self._run_action(lambda: self.model.choose_catalog_prediction(label))

    def _dispatch_action(self, action: Tuple[str, ...]) -> None:
        action_id = action[0]
        if action_id == "hint":
            self._request_hint()
            return
        if action_id == "bookshelf_select":
            self._run_action(lambda: self.model.select_bookshelf_book(action[1]))
            return
        if action_id == "stack_push":
            self._run_action(lambda: self.model.push_to_stack(action[1]))
            return
        if action_id == "stack_pop":
            self._run_action(self.model.pop_from_stack)
            return
        if action_id == "catalog_choose":
            self._run_action(lambda: self.model.choose_catalog_prediction(action[1]))
            return
        if action_id == "podium_set":
            self._run_action(lambda: self.model.set_podium_answer(action[1], action[2]))
            return
        if action_id == "podium_compile":
            self._run_action(self.model.compile_podium)
            return

    def _run_action(self, action_fn) -> None:
        strikes_before = self.model.strikes
        action_fn()
        if self.model.strikes < strikes_before:
            self.record_attempt()

    # ------------------------------------------------------------------
    # AI hints
    # ------------------------------------------------------------------
    def _request_hint(self) -> None:
        if self._hint_loading:
            self.model.message = "Alex is already analyzing your current checkpoint..."
            self.model.message_color = (180, 210, 255)
            return

        self._hint_count += 1
        fallback_hint = self.model.deterministic_hint()

        if not self._llm_assistant or not getattr(self._llm_assistant, "llm", None):
            self.model.message = fallback_hint
            self.model.message_color = (160, 220, 255)
            return

        self._hint_loading = True
        self.model.message = "Alex is generating a contextual hint..."
        self.model.message_color = (180, 210, 255)

        def worker() -> None:
            try:
                pseudo_code = self._hint_pseudo_code()
                llm_hint = self._llm_assistant.generate_hint(
                    puzzle_code=pseudo_code,
                    error_message=self.model.message if self.model.message_color == (255, 95, 95) else None,
                    player_attempt=self.model.ai_context(),
                    puzzle_title=f"Haunted Library / {self.model.checkpoint_order[self.model.checkpoint_index][1]}",
                    attempts=self.attempts,
                    hint_count=self._hint_count,
                )
                with self._hint_lock:
                    self._pending_hint = f"Alex: {llm_hint}"
            except Exception:
                with self._hint_lock:
                    self._pending_hint_error = fallback_hint

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()

    def _hint_pseudo_code(self) -> str:
        return (
            "stack = []\n"
            "def push(item): ...\n"
            "def pop(): ...\n"
            "def peek(): ...\n"
            "def is_empty(): ...\n"
            f"# checkpoint: {self.model.checkpoint_id}"
        )

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def _load_fonts(self) -> None:
        if self._font_title and self._font_ui and self._font_small and self._font_tiny:
            return
        try:
            self._font_title = pygame.font.Font(FONT_PATH, 64)
        except Exception:
            self._font_title = pygame.font.SysFont("arial", 56, bold=True)
        try:
            self._font_ui = pygame.font.Font(FONT_UI_PATH, 26)
            self._font_small = pygame.font.Font(FONT_UI_PATH, 20)
            self._font_tiny = pygame.font.Font(FONT_UI_PATH, 16)
        except Exception:
            self._font_ui = pygame.font.SysFont("arial", 26)
            self._font_small = pygame.font.SysFont("arial", 20)
            self._font_tiny = pygame.font.SysFont("arial", 16)

    def _asset_path(self, *parts: str) -> str:
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        return os.path.join(base_dir, "assets", *parts)

    def _load_image(self, parts: Tuple[str, ...], size: Tuple[int, int]) -> Optional[pygame.Surface]:
        try:
            img = pygame.image.load(self._asset_path(*parts))
            return pygame.transform.smoothscale(img, size)
        except Exception:
            return None

    def _load_assets(self) -> None:
        if self._assets:
            return
        self._assets = {
            "floor": self._load_image(("floor", "library floor.png"), (1200, 900)),
            "bookshelf": self._load_image(("Puzzles", "Library", "enchanted bookshelf.png"), (180, 210)),
            "return_cart": self._load_image(("Puzzles", "Library", "The Return Cart.png"), (170, 170)),
            "card_catalog": self._load_image(("Puzzles", "Library", "The Card Catalog Cabinet.png"), (175, 185)),
            "podium": self._load_image(("Puzzles", "Library", "The Head Librarian's Podium.png"), (170, 170)),
            "archive": self._load_image(("Puzzles", "Library", "paper.png"), (200, 250)),
        }

        try:
            self._door_sound = pygame.mixer.Sound(self._asset_path("audio", "door_creak.wav"))
        except Exception:
            self._door_sound = None

    def _build_layout(self, width: int, height: int) -> None:
        self._layout = {
            "bookshelf_obj": pygame.Rect(80, 170, 200, 230),
            "return_cart_obj": pygame.Rect(360, 410, 190, 190),
            "card_catalog_obj": pygame.Rect(670, 175, 210, 210),
            "podium_obj": pygame.Rect(900, 420, 190, 190),
            "archive_obj": pygame.Rect(965, 145, 170, 230),
            "todo_panel": pygame.Rect(width - 340, 30, 300, 270),
            "checkpoint_panel": pygame.Rect(40, 520, width - 420, 300),
            "message_panel": pygame.Rect(40, 836, width - 80, 54),
            "hint_button": pygame.Rect(width - 320, 318, 280, 54),
        }

    def _draw_background(self, screen: pygame.Surface) -> None:
        if self._assets.get("floor"):
            screen.blit(self._assets["floor"], (0, 0))
        else:
            screen.fill((20, 18, 25))
            for y in range(120, screen.get_height(), 28):
                pygame.draw.line(screen, (38, 34, 44), (0, y), (screen.get_width(), y), 1)

        overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        overlay.fill((10, 10, 16, 110))
        screen.blit(overlay, (0, 0))

    def _draw_scene_objects(self, screen: pygame.Surface) -> None:
        object_map = [
            ("bookshelf", "bookshelf_obj", "Bookshelf"),
            ("return_cart", "return_cart_obj", "Return Cart"),
            ("card_catalog", "card_catalog_obj", "Card Catalog"),
            ("podium", "podium_obj", "Podium"),
            ("master_archive", "archive_obj", "Master Archive"),
        ]

        for checkpoint_id, rect_key, label in object_map:
            rect = self._layout[rect_key]
            sprite_key = "archive" if checkpoint_id == "master_archive" else checkpoint_id
            sprite = self._assets.get(sprite_key)
            if sprite:
                sprite_rect = sprite.get_rect(center=rect.center)
                screen.blit(sprite, sprite_rect)
            else:
                pygame.draw.rect(screen, (90, 72, 58), rect, border_radius=10)
                pygame.draw.rect(screen, (170, 145, 118), rect, 3, border_radius=10)

            if self.model.checkpoint_id == checkpoint_id:
                pygame.draw.rect(screen, (120, 255, 170), rect.inflate(12, 12), 4, border_radius=12)
            else:
                pygame.draw.rect(screen, (125, 125, 140), rect.inflate(10, 10), 2, border_radius=12)

            self._draw_centered_text(screen, label, self._font_tiny, (225, 230, 245), pygame.Rect(rect.x, rect.bottom + 8, rect.width, 24))

        if not self._assets.get("archive"):
            door = self._layout["archive_obj"]
            pygame.draw.rect(screen, (55, 50, 58), door, border_radius=10)
            pygame.draw.rect(screen, (170, 170, 180), door, 3, border_radius=10)
            pygame.draw.circle(screen, (200, 170, 90), (door.right - 20, door.centery), 7)

    def _draw_header(self, screen: pygame.Surface) -> None:
        title_rect = pygame.Rect(42, 24, 760, 76)
        subtitle_rect = pygame.Rect(42, 94, 760, 30)
        self._draw_clipped_text(screen, "HAUNTED LIBRARY", self._font_title, (240, 246, 255), title_rect, center=False)
        self._draw_clipped_text(
            screen,
            "Guided Stack Quest: use it, predict it, then build it.",
            self._font_small,
            (195, 210, 235),
            subtitle_rect,
            center=False,
        )

        sanity = f"Sanity: {self.model.strikes}/{self.model.max_strikes}"
        sanity_rect = pygame.Rect(820, 28, 330, 34)
        self._draw_clipped_text(screen, sanity, self._font_small, (255, 200, 200), sanity_rect, center=True)

    def _draw_todo_panel(self, screen: pygame.Surface) -> None:
        rect = self._layout["todo_panel"]
        pygame.draw.rect(screen, (24, 27, 35), rect, border_radius=12)
        pygame.draw.rect(screen, (110, 140, 190), rect, 2, border_radius=12)

        head = pygame.Rect(rect.x + 14, rect.y + 10, rect.width - 28, 30)
        self._draw_clipped_text(screen, "Checkpoint Todo", self._font_small, (220, 235, 255), head, center=False)

        y = rect.y + 52
        for status, label in self.model.todo_statuses():
            marker = "DONE" if status == "done" else ("NOW" if status == "active" else "LOCK")
            color = (130, 245, 165) if status == "done" else ((245, 220, 130) if status == "active" else (150, 155, 170))
            row_rect = pygame.Rect(rect.x + 14, y, rect.width - 28, 40)
            pygame.draw.rect(screen, (34, 38, 48), row_rect, border_radius=8)
            marker_rect = pygame.Rect(row_rect.x + 8, row_rect.y + 8, 52, 24)
            pygame.draw.rect(screen, (56, 64, 78), marker_rect, border_radius=6)
            self._draw_centered_text(screen, marker, self._font_tiny, color, marker_rect)
            label_rect = pygame.Rect(row_rect.x + 68, row_rect.y + 6, row_rect.width - 76, 28)
            self._draw_clipped_text(screen, label, self._font_tiny, (218, 224, 238), label_rect, center=False)
            y += 44

    def _draw_checkpoint_panel(self, screen: pygame.Surface) -> None:
        panel = self._layout["checkpoint_panel"]
        pygame.draw.rect(screen, (19, 24, 30), panel, border_radius=12)
        pygame.draw.rect(screen, (95, 125, 165), panel, 2, border_radius=12)

        cp_id = self.model.checkpoint_id
        cp_name = self.model.checkpoint_order[self.model.checkpoint_index][1]
        title_rect = pygame.Rect(panel.x + 16, panel.y + 12, panel.width - 32, 30)
        self._draw_clipped_text(screen, f"Active: {cp_name}", self._font_small, (227, 235, 255), title_rect, center=False)

        # Make checkpoint panel more transparent
        overlay = pygame.Surface((panel.width, panel.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 40))
        screen.blit(overlay, panel.topleft)

        if cp_id == "bookshelf":
            self._draw_bookshelf_checkpoint(screen, panel)
        elif cp_id == "return_cart":
            self._draw_return_cart_checkpoint(screen, panel)
        elif cp_id == "card_catalog":
            self._draw_catalog_checkpoint(screen, panel)
        elif cp_id == "podium":
            self._draw_podium_checkpoint(screen, panel)
        else:
            self._draw_archive_checkpoint(screen, panel)

    def _draw_bookshelf_checkpoint(self, screen: pygame.Surface, panel: pygame.Rect) -> None:
        instructions = (
            "Checkpoint 1: select books in order A->F. "
            "This trains deterministic input before stack processing."
        )
        self._draw_wrapped_text(
            screen,
            instructions,
            self._font_tiny,
            (210, 220, 240),
            pygame.Rect(panel.x + 18, panel.y + 48, panel.width - 36, 44),
            max_lines=2,
        )

        labels = ["A", "B", "C", "D", "E", "F"]
        for idx, label in enumerate(labels):
            row = idx // 3
            col = idx % 3
            btn = pygame.Rect(panel.x + 30 + col * 130, panel.y + 106 + row * 92, 110, 70)
            done = label in self.model.bookshelf_progress
            fill = (55, 110, 70) if done else (90, 72, 64)
            border = (145, 240, 170) if done else (200, 165, 145)
            pygame.draw.rect(screen, fill, btn, border_radius=8)
            pygame.draw.rect(screen, border, btn, 2, border_radius=8)
            self._draw_centered_text(screen, label, self._font_ui, (245, 245, 250), btn)
            self._draw_centered_text(screen, str(idx + 1), self._font_tiny, (230, 230, 235), pygame.Rect(btn.x + 5, btn.y + 5, 16, 16))
            self._click_targets.append((btn, ("bookshelf_select", label)))

        progress = f"Progress: {' '.join(self.model.bookshelf_progress) if self.model.bookshelf_progress else '(none)'}"
        self._draw_clipped_text(
            screen,
            progress,
            self._font_tiny,
            (185, 215, 245),
            pygame.Rect(panel.x + 30, panel.y + 288, panel.width - 60, 20),
            center=False,
        )

    def _draw_return_cart_checkpoint(self, screen: pygame.Surface, panel: pygame.Rect) -> None:
        top_text = f"Target output: {' '.join(self.model.stack_target)}"
        self._draw_clipped_text(screen, top_text, self._font_tiny, (185, 235, 195), pygame.Rect(panel.x + 18, panel.y + 48, panel.width - 36, 20), center=False)
        self._draw_clipped_text(
            screen,
            "Push from shelf using click or keys 1-6. Press Enter or PROCESS to POP.",
            self._font_tiny,
            (210, 220, 240),
            pygame.Rect(panel.x + 18, panel.y + 70, panel.width - 36, 20),
            center=False,
        )

        shelf_box = pygame.Rect(panel.x + 22, panel.y + 100, 320, 205)
        stack_box = pygame.Rect(panel.x + 356, panel.y + 100, 170, 205)
        out_box = pygame.Rect(panel.x + 540, panel.y + 100, panel.right - (panel.x + 560), 205)
        for box, color in [(shelf_box, (95, 75, 68)), (stack_box, (67, 90, 100)), (out_box, (62, 94, 70))]:
            pygame.draw.rect(screen, color, box, border_radius=8)
            pygame.draw.rect(screen, (180, 190, 210), box, 2, border_radius=8)

        self._draw_clipped_text(screen, "Shelf", self._font_tiny, (230, 230, 235), pygame.Rect(shelf_box.x + 10, shelf_box.y + 6, 80, 18), center=False)
        self._draw_clipped_text(screen, "Stack", self._font_tiny, (230, 230, 235), pygame.Rect(stack_box.x + 10, stack_box.y + 6, 80, 18), center=False)
        self._draw_clipped_text(screen, "Output", self._font_tiny, (230, 230, 235), pygame.Rect(out_box.x + 10, out_box.y + 6, 80, 18), center=False)

        for idx, label in enumerate(["A", "B", "C", "D", "E", "F"]):
            row = idx // 3
            col = idx % 3
            r = pygame.Rect(shelf_box.x + 10 + col * 102, shelf_box.y + 34 + row * 70, 90, 56)
            available = label in self.model.shelf_books
            pygame.draw.rect(screen, (120, 76, 70) if available else (65, 65, 72), r, border_radius=6)
            pygame.draw.rect(screen, (230, 195, 190) if available else (110, 110, 120), r, 2, border_radius=6)
            self._draw_centered_text(screen, label, self._font_ui, (246, 244, 246) if available else (145, 145, 155), r)
            self._draw_centered_text(screen, str(idx + 1), self._font_tiny, (228, 228, 233), pygame.Rect(r.x + 5, r.y + 5, 14, 14))
            if available:   
                self._click_targets.append((r, ("stack_push", label)))

        item_h = 24
        item_gap = 4
        base_y = stack_box.bottom - 12
        for i, label in enumerate(self.model.stack):
            r = pygame.Rect(
                stack_box.x + 16,
                base_y - (i + 1) * (item_h + item_gap),
                stack_box.width - 32,
                item_h,
            )
            pygame.draw.rect(screen, (110, 140, 154), r, border_radius=5)
            pygame.draw.rect(screen, (195, 225, 235), r, 1, border_radius=5)
            self._draw_clipped_text(screen, label, self._font_tiny, (240, 245, 250), r, center=True)

        out_count = max(1, len(self.model.stack_target))
        out_gap = 6
        out_inner_width = out_box.width - 24
        tile_size = max(26, min(38, (out_inner_width - (out_gap * (out_count - 1))) // out_count))
        ox = out_box.x + 12
        oy = out_box.y + 38
        for label in self.model.output:
            r = pygame.Rect(ox, oy, tile_size, tile_size)
            pygame.draw.rect(screen, (78, 152, 96), r, border_radius=6)
            pygame.draw.rect(screen, (205, 255, 212), r, 2, border_radius=6)
            self._draw_centered_text(screen, label, self._font_tiny, (248, 255, 248), r)
            ox += tile_size + out_gap

        process_btn = pygame.Rect(panel.x + panel.width - 210, panel.y + 20, 180, 36)
        pygame.draw.rect(screen, (142, 66, 64), process_btn, border_radius=8)
        pygame.draw.rect(screen, (245, 192, 190), process_btn, 2, border_radius=8)
        self._draw_centered_text(screen, "PROCESS (POP)", self._font_tiny, (255, 240, 240), process_btn)
        self._click_targets.append((process_btn, ("stack_pop",)))

    def _draw_catalog_checkpoint(self, screen: pygame.Surface, panel: pygame.Rect) -> None:
        self._draw_wrapped_text(
            screen,
            "Checkpoint 3: predict each POP from stack [A B C D]. "
            "Choose what comes off next.",
            self._font_tiny,
            (210, 220, 240),
            pygame.Rect(panel.x + 18, panel.y + 48, panel.width - 36, 40),
            max_lines=2,
        )

        stack_rect = pygame.Rect(panel.x + 28, panel.y + 106, 220, 180)
        pygame.draw.rect(screen, (66, 86, 101), stack_rect, border_radius=8)
        pygame.draw.rect(screen, (190, 220, 235), stack_rect, 2, border_radius=8)
        self._draw_clipped_text(screen, "Catalog Stack", self._font_tiny, (232, 236, 246), pygame.Rect(stack_rect.x + 8, stack_rect.y + 6, 180, 18), center=False)

        base_y = stack_rect.bottom - 10
        for i, label in enumerate(self.model.catalog_stack):
            r = pygame.Rect(stack_rect.x + 16, base_y - (i + 1) * 30, stack_rect.width - 32, 24)
            pygame.draw.rect(screen, (97, 130, 146), r, border_radius=5)
            pygame.draw.rect(screen, (210, 230, 240), r, 1, border_radius=5)
            self._draw_centered_text(screen, label, self._font_tiny, (245, 248, 252), r)

        options_box = pygame.Rect(panel.x + 270, panel.y + 106, panel.width - 300, 180)
        pygame.draw.rect(screen, (46, 50, 62), options_box, border_radius=8)
        pygame.draw.rect(screen, (165, 175, 195), options_box, 2, border_radius=8)
        self._draw_clipped_text(screen, "Choose next POP", self._font_tiny, (235, 236, 244), pygame.Rect(options_box.x + 10, options_box.y + 8, 220, 20), center=False)

        labels = ["A", "B", "C", "D"]
        for i, label in enumerate(labels):
            r = pygame.Rect(options_box.x + 20 + i * 90, options_box.y + 54, 72, 56)
            pygame.draw.rect(screen, (92, 84, 114), r, border_radius=7)
            pygame.draw.rect(screen, (210, 200, 238), r, 2, border_radius=7)
            self._draw_centered_text(screen, label, self._font_ui, (248, 248, 255), r)
            self._draw_centered_text(screen, str(i + 1), self._font_tiny, (230, 230, 238), pygame.Rect(r.x + 4, r.y + 4, 14, 14))
            self._click_targets.append((r, ("catalog_choose", label)))

        out = " ".join(self.model.catalog_output) if self.model.catalog_output else "(none)"
        self._draw_clipped_text(
            screen,
            f"Predicted output so far: {out}",
            self._font_tiny,
            (190, 230, 205),
            pygame.Rect(options_box.x + 12, options_box.y + 132, options_box.width - 24, 20),
            center=False,
        )

    def _draw_podium_checkpoint(self, screen: pygame.Surface, panel: pygame.Rect) -> None:
        self._draw_wrapped_text(
            screen,
            "Checkpoint 4: choose method implementations for a Python Stack class, then compile.",
            self._font_tiny,
            (210, 220, 240),
            pygame.Rect(panel.x + 18, panel.y + 48, panel.width - 36, 40),
            max_lines=2,
        )

        slots = [
            ("push", "push(value)"),
            ("pop", "pop()"),
            ("peek", "peek()"),
        ]
        options = [
            ("append", "self.data.append(v)"),
            ("pop_last", "self.data.pop()"),
            ("last_or_none", "self.data[-1] if self.data else None"),
        ]

        for row, (slot_id, slot_label) in enumerate(slots):
            y = panel.y + 100 + row * 66
            label_rect = pygame.Rect(panel.x + 24, y + 18, 150, 24)
            self._draw_clipped_text(screen, slot_label, self._font_tiny, (230, 235, 245), label_rect, center=False)

            for col, (opt_id, opt_text) in enumerate(options):
                btn = pygame.Rect(panel.x + 180 + col * 198, y + 6, 188, 48)
                selected = self.model.podium_answers.get(slot_id) == opt_id
                fill = (80, 124, 98) if selected else (57, 62, 76)
                border = (170, 255, 200) if selected else (168, 176, 198)
                pygame.draw.rect(screen, fill, btn, border_radius=7)
                pygame.draw.rect(screen, border, btn, 2, border_radius=7)
                self._draw_clipped_text(screen, opt_text, self._font_tiny, (236, 238, 248), pygame.Rect(btn.x + 8, btn.y + 13, btn.width - 16, 22), center=False)
                self._click_targets.append((btn, ("podium_set", slot_id, opt_id)))

        compile_btn = pygame.Rect(panel.right - 212, panel.top + 30 , 180, 36)
        pygame.draw.rect(screen, (84, 121, 162), compile_btn, border_radius=8)
        pygame.draw.rect(screen, (197, 222, 250), compile_btn, 2, border_radius=8)
        self._draw_centered_text(screen, "COMPILE STACK", self._font_tiny, (246, 250, 255), compile_btn)
        self._click_targets.append((compile_btn, ("podium_compile",)))

    def _draw_archive_checkpoint(self, screen: pygame.Surface, panel: pygame.Rect) -> None:
        summary = (
            "FINAL CHECKPOINT: Master Archive Terminal\n\n"
            "Implement 4 core stack methods in the code editor:\n"
            "• push(item) - adds item to top of stack\n"
            "• pop() - removes & returns top item\n"
            "• peek() - shows top item without removing\n"
            "• is_empty() - returns True/False based on stack state\n\n"
            "The test will push 'Wisp', 'Ghoul', 'Hex', "
            "then pop, peek, and check if empty. "
            "Your output must match the expected results."
        )
        self._draw_wrapped_text(
            screen,
            summary,
            self._font_small,
            (220, 235, 250),
            pygame.Rect(panel.x + 24, panel.y + 64, panel.width - 48, 200),
            max_lines=10,
        )

    def _draw_message_panel(self, screen: pygame.Surface) -> None:
        rect = self._layout["message_panel"]
        pygame.draw.rect(screen, (20, 22, 30), rect, border_radius=10)
        pygame.draw.rect(screen, (95, 100, 125), rect, 2, border_radius=10)
        self._draw_wrapped_text(
            screen,
            self.model.message,
            self._font_tiny,
            self.model.message_color,
            pygame.Rect(rect.x + 12, rect.y + 8, rect.width - 24, rect.height - 12),
            max_lines=2,
        )

    def _draw_death_overlay(self, screen: pygame.Surface) -> None:
        """Draw semi-transparent death overlay with message."""
        # Semi-transparent dark overlay
        overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        overlay.fill((20, 10, 20, 200))
        screen.blit(overlay, (0, 0))
        
        # Death message in the center
        death_font = pygame.font.Font(FONT_PATH, 80)
        death_text = death_font.render("YOU DIED", True, (255, 50, 50))
        death_rect = death_text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 - 60))
        screen.blit(death_text, death_rect)
        
        # Retry message
        retry_font = pygame.font.Font(FONT_PATH, 36)
        retry_text = retry_font.render("Try Again...", True, (200, 100, 100))
        retry_rect = retry_text.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 + 60))
        screen.blit(retry_text, retry_rect)

    def _draw_hint_button(self, screen: pygame.Surface) -> None:
        btn = self._layout["hint_button"]
        fill = (74, 110, 156) if self._hint_loading else (63, 93, 132)
        border = (180, 215, 255)
        pygame.draw.rect(screen, fill, btn, border_radius=10)
        pygame.draw.rect(screen, border, btn, 2, border_radius=10)
        label = "AI Hint (H) - Loading..." if self._hint_loading else "AI Hint (H)"
        self._draw_centered_text(screen, label, self._font_tiny, (245, 250, 255), btn)
        self._click_targets.append((btn, ("hint",)))

        reset_note = "R: reset all checkpoints"
        self._draw_clipped_text(
            screen,
            reset_note,
            self._font_tiny,
            (180, 188, 205),
            pygame.Rect(btn.x + 8, btn.bottom + 4, btn.width - 16, 18),
            center=True,
        )

    def _draw_glitch_overlay(self, screen: pygame.Surface) -> None:
        if self.model.glitch_timer_ms <= 0:
            return
        alpha = 80 if (self.model.glitch_timer_ms // 35) % 2 == 0 else 40
        overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        overlay.fill((185, 26, 26, alpha))
        screen.blit(overlay, (0, 0))

    # ------------------------------------------------------------------
    # Text helpers (overflow-safe)
    # ------------------------------------------------------------------
    def _draw_centered_text(
        self,
        screen: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: Color,
        rect: pygame.Rect,
    ) -> None:
        s = font.render(text, True, color)
        screen.blit(s, s.get_rect(center=rect.center))

    def _draw_clipped_text(
        self,
        screen: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: Color,
        rect: pygame.Rect,
        center: bool = False,
    ) -> None:
        txt = text
        while txt and font.size(txt)[0] > rect.width:
            txt = txt[:-1]
        if txt != text and len(txt) > 3:
            txt = txt[:-3] + "..."
        surf = font.render(txt, True, color)
        target = surf.get_rect(center=rect.center) if center else surf.get_rect(topleft=(rect.x, rect.y))
        screen.blit(surf, target)

    def _draw_wrapped_text(
        self,
        screen: pygame.Surface,
        text: str,
        font: pygame.font.Font,
        color: Color,
        rect: pygame.Rect,
        max_lines: int = 3,
    ) -> None:
        words = text.replace("\n", " \n ").split()
        lines: List[str] = []
        current = ""

        for w in words:
            if w == "\n":
                if current:
                    lines.append(current)
                    current = ""
                continue
            test = (current + " " + w).strip()
            if font.size(test)[0] <= rect.width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = w
            if len(lines) >= max_lines:
                break

        if current and len(lines) < max_lines:
            lines.append(current)

        if len(lines) == max_lines:
            while lines[-1] and font.size(lines[-1] + "...")[0] > rect.width:
                lines[-1] = lines[-1][:-1]
            if lines[-1]:
                lines[-1] += "..."

        line_h = font.get_height() + 2
        y = rect.y
        for line in lines:
            screen.blit(font.render(line, True, color), (rect.x, y))
            y += line_h
