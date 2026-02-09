"""Puzzle state for displaying and solving puzzles in-game."""

import pygame
from .base_state import BaseState
from ..puzzle_ui import CodeEditor, PuzzleConsole, GameRoomRenderer, LockDisplay
from ..constants import *
from ..puzzles import Puzzle1AAttendance


class PuzzleState(BaseState):
    """State for displaying a puzzle in-game."""
    
    def __init__(self, game_app, puzzle):
        """Initialize the puzzle state.
        
        Args:
            game_app: The main game app
            puzzle: The puzzle object to display
        """
        super().__init__(game_app)
        self.puzzle = puzzle
        
        # UI Components - centered terminal layout
        self.room_renderer = GameRoomRenderer(10, 60, 520, 680, puzzle.room)
        self.code_editor = CodeEditor(540, 60, 640, 400)
        self.console = PuzzleConsole(540, 470, 640, 270)
        self.locks = LockDisplay(50, 30, 3)
        
        # Setup room
        self._setup_room()
        
        # Display buggy code
        self.code_editor.set_code(puzzle.get_buggy_code())
        
        # Fonts
        self.font_title = pygame.font.Font(FONT_PATH, 28)
        self.font_small = pygame.font.Font(FONT_PATH, 16)
        
        # State tracking
        self.puzzle_solved = False
        self.show_hint = False
        self.animation_timer = 0
        self.cursor_blink_time = 0
    
    def _setup_room(self):
        """Setup the detention room layout."""
        # Add furniture
        self.room_renderer.add_object(1, 2, "📋 Whiteboard", (100, 100, 150))
        self.room_renderer.add_object(4, 2, "🗄️ Cabinet", (80, 80, 80))
        self.room_renderer.add_object(0, 1, "💻 Terminal", (50, 150, 50))
        self.room_renderer.add_object(2, 0, "🚪 Locked Door", (150, 100, 50))
        
        # Add desks
        for i in range(5):
            self.room_renderer.add_object(i, 4, "📚 Desk", (100, 80, 60))
        
        # Add NPCs
        self.room_renderer.add_npc(1, 2, "Alex 🤖")
        self.room_renderer.set_player_pos(2, 4)
    
    def enter(self):
        """Called when entering this state - enable text input."""
        pygame.key.start_text_input()
    
    def exit(self):
        """Called when exiting this state - disable text input."""
        pygame.key.stop_text_input()
    
    def handle_events(self, event):
        """Handle input during puzzle - allows inline code editing."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            # Click on code editor to select a line for editing
            if event.button == 1:  # Left click
                mouse_x, mouse_y = event.pos
                # Check if click is in code editor bounds
                if (self.code_editor.x <= mouse_x <= self.code_editor.x + self.code_editor.width and
                    self.code_editor.y <= mouse_y <= self.code_editor.y + self.code_editor.height):
                    # Calculate which line was clicked
                    padding_top = 50
                    line_height = 30
                    start_y = self.code_editor.y + padding_top
                    relative_y = mouse_y - start_y
                    clicked_line = relative_y // line_height
                    
                    if 0 <= clicked_line < len(self.code_editor.code_lines):
                        self.code_editor.cursor_line = clicked_line
                        # Calculate cursor position based on x coordinate
                        padding_left = 30
                        code_x = self.code_editor.x + padding_left + 50
                        relative_x = mouse_x - code_x
                        if relative_x > 0:
                            current_line = self.code_editor.edited_lines.get(clicked_line, self.code_editor.code_lines[clicked_line])
                            # Estimate position (rough approximation)
                            char_width = self.code_editor.font_mono.size('W')[0]  # Monospace width
                            self.code_editor.cursor_pos = min(len(current_line), max(0, relative_x // char_width))
                        else:
                            self.code_editor.cursor_pos = 0
        elif event.type == pygame.TEXTINPUT:
            # Handle text input (printable characters)
            if event.text:
                current_line = self.code_editor.edited_lines.get(self.code_editor.cursor_line, self.code_editor.code_lines[self.code_editor.cursor_line])
                new_line = current_line[:self.code_editor.cursor_pos] + event.text + current_line[self.code_editor.cursor_pos:]
                self.code_editor.edit_line(self.code_editor.cursor_line, new_line)
                self.code_editor.cursor_pos += len(event.text)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game_app.change_state(GameStateEnum.MENU)
            elif event.key == pygame.K_RETURN:
                self._try_submit_code()
            elif event.key == pygame.K_h:
                self.show_hint = not self.show_hint
            elif event.key == pygame.K_UP:
                # Move to previous line
                if self.code_editor.cursor_line > 0:
                    self.code_editor.cursor_line -= 1
                    self.code_editor.cursor_pos = 0
            elif event.key == pygame.K_DOWN:
                # Move to next line
                if self.code_editor.cursor_line < len(self.code_editor.code_lines) - 1:
                    self.code_editor.cursor_line += 1
                    self.code_editor.cursor_pos = 0
            elif event.key == pygame.K_LEFT:
                # Move cursor left
                if self.code_editor.cursor_pos > 0:
                    self.code_editor.cursor_pos -= 1
            elif event.key == pygame.K_RIGHT:
                # Move cursor right
                current_line = self.code_editor.edited_lines.get(self.code_editor.cursor_line, self.code_editor.code_lines[self.code_editor.cursor_line])
                if self.code_editor.cursor_pos < len(current_line):
                    self.code_editor.cursor_pos += 1
            elif event.key == pygame.K_BACKSPACE:
                # Delete character before cursor
                if self.code_editor.cursor_pos > 0:
                    current_line = self.code_editor.edited_lines.get(self.code_editor.cursor_line, self.code_editor.code_lines[self.code_editor.cursor_line])
                    new_line = current_line[:self.code_editor.cursor_pos - 1] + current_line[self.code_editor.cursor_pos:]
                    self.code_editor.edit_line(self.code_editor.cursor_line, new_line)
                    self.code_editor.cursor_pos -= 1
    
    def _try_submit_code(self):
        """Execute the player's code and check if it's correct."""
        # Get the edited code from the editor
        edited_code = self.code_editor.get_edited_code()
        
        if not edited_code.strip():
            self.console.set_output("❌ Error: No code to submit!", is_error=True)
            return
        
        # Record attempt
        self.puzzle.record_attempt()
        
        # Execute the code
        result = self.puzzle.execute_code(edited_code)
        
        if result.success:
            self.puzzle_solved = True
            self.puzzle.mark_solved()
            self.console.set_success("✅ CORRECT! Puzzle solved!")
            self.locks.unlock(0)  # Unlock first lock
        else:
            # Show error or expected output
            if result.error:
                self.console.set_output(f"❌ {result.error}", is_error=True)
            else:
                output_msg = f"Expected:\n{result.expected_output}\n\nGot:\n{result.output}"
                self.console.set_output(output_msg, is_error=True)
    
    def update(self):
        """Update puzzle state."""
        self.cursor_blink_time += 1
        self.animation_timer += 1
        
        if self.animation_timer > 60:
            self.animation_timer = 0
    
    def draw(self):
        """Draw the puzzle screen."""
        self.screen.fill(BLACK)
        
        # Draw room
        self.room_renderer.draw(self.screen)
        
        # Draw code editor (with inline editing - code already set in __init__)
        self.code_editor.draw(self.screen)
        
        # Draw console
        self.console.draw(self.screen)
        
        # Instructions and hint area
        instruction_y = 730
        instructions = [
            "Click a line or use UP/DOWN arrows to select | Type to edit",
            "ENTER to submit | H for hint | ESC to menu",
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, BLUE)
            self.screen.blit(text, (20, instruction_y + i * 25))
        
        # Hint if requested
        if self.show_hint:
            hint_text = self.puzzle.get_alex_hint()
            hint_surface = self.font_small.render(hint_text, True, YELLOW)
            pygame.draw.rect(self.screen, (30, 30, 30), (20, self.height - 60, self.width - 40, 50))
            pygame.draw.rect(self.screen, YELLOW, (20, self.height - 60, self.width - 40, 50), 2)
            self.screen.blit(hint_surface, (30, self.height - 50))
        
        # Success message
        if self.puzzle_solved:
            success_text = self.font_title.render("🎉 PUZZLE SOLVED!", True, GREEN)
            success_rect = success_text.get_rect(center=(self.width // 2, self.height // 2))
            self.screen.blit(success_text, success_rect)
