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
        
        # UI Components - stretch to bottom of screen
        # Leave 40px margin at bottom (900 - 60 - 40 = 800 height available)
        self.room_renderer = GameRoomRenderer(10, 60, 520, 800, puzzle.room)
        self.code_editor = CodeEditor(540, 60, 640, 370)
        self.console = PuzzleConsole(540, 440, 640, 420)
        self.locks = LockDisplay(50, 30, 3)
        
        # Setup room
        self._setup_room()
        
        # Display buggy code
        self.code_editor.set_code(puzzle.get_buggy_code())
        
        # Fonts
        self.font_title = pygame.font.Font(FONT_PATH, 28)
        self.font_small = pygame.font.Font(FONT_PATH, 16)
        self.font_synopsis = pygame.font.Font(FONT_PATH, 14)
        
        # State tracking
        self.puzzle_solved = False
        self.show_hint = False
        self.animation_timer = 0
        self.cursor_blink_time = 0
        
        # Level intro tracking
        self.intro_timer = 0
        self.intro_duration = 3000  # 3 seconds
        self.intro_active = True
        
        # Focus management
        self.focused_area = "editor"  # "editor" or "room"
    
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
        self.intro_timer = 0
        self.intro_active = True
        self.focused_area = "editor"  # Default to editor focus
    
    def exit(self):
        """Called when exiting this state - disable text input."""
        pygame.key.stop_text_input()
    
    def handle_events(self, event):
        """Handle input during puzzle - allows inline code editing."""
        # Skip input during intro
        if self.intro_active:
            return
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                mouse_x, mouse_y = event.pos
                
                # Check which area was clicked to set focus
                if (self.code_editor.x <= mouse_x <= self.code_editor.x + self.code_editor.width and
                    self.code_editor.y <= mouse_y <= self.code_editor.y + self.code_editor.height):
                    # Clicked on code editor
                    self.focused_area = "editor"
                    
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
                
                elif (self.room_renderer.x <= mouse_x <= self.room_renderer.x + self.room_renderer.width and
                      self.room_renderer.y <= mouse_y <= self.room_renderer.y + self.room_renderer.height):
                    # Clicked on room
                    self.focused_area = "room"
        
        elif event.type == pygame.TEXTINPUT:
            # Handle text input only when editor is focused
            if self.focused_area == "editor" and event.text:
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
            elif event.key == pygame.K_TAB:
                # Tab to switch focus between editor and room
                self.focused_area = "room" if self.focused_area == "editor" else "editor"
            # Editor controls - only when editor is focused
            elif self.focused_area == "editor":
                if event.key == pygame.K_UP:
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
        # Update intro timer
        if self.intro_active:
            self.intro_timer += self.game_app.clock.get_time()
            if self.intro_timer >= self.intro_duration:
                self.intro_active = False
        
        self.cursor_blink_time += 1
        self.animation_timer += 1
        
        if self.animation_timer > 60:
            self.animation_timer = 0
    
    def draw(self):
        """Draw the puzzle screen."""
        self.screen.fill(BLACK)
        
        # Draw level intro overlay
        if self.intro_active:
            self._draw_level_intro()
            return
        
        # Draw room
        self.room_renderer.draw(self.screen)
        
        # Draw synopsis box (top right)
        self._draw_synopsis()
        
        # Draw code editor (with inline editing - code already set in __init__)
        self.code_editor.draw(self.screen)
        
        # Draw console
        self.console.draw(self.screen)
        
        # Draw focus indicators
        self._draw_focus_indicators()
        
        # Instructions and hint area (at bottom of screen)
        instruction_y = 865
        instructions = [
            "Click area or TAB to switch focus | Type to edit code",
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
    
    def _draw_level_intro(self):
        """Draw the 'Level 1' intro with fade-in effect."""
        t = self.intro_timer
        
        # Calculate alpha based on time (fade in first 1s, stay full 1s, fade out last 1s)
        if t < 1000:
            # Fade in (0 to 1000ms)
            alpha = int(255 * (t / 1000))
        elif t < 2000:
            # Full opacity (1000 to 2000ms)
            alpha = 255
        else:
            # Fade out (2000 to 3000ms)
            alpha = int(255 * (1 - ((t - 2000) / 1000)))
        
        # Create font for level intro
        level_font = pygame.font.Font(FONT_PATH, 72)
        
        # Render "Level 1" text
        text_surface = level_font.render("Level 1", True, WHITE)
        text_surface.set_alpha(alpha)
        
        # Center it on screen
        text_rect = text_surface.get_rect(center=(self.width // 2, self.height // 2))
        self.screen.blit(text_surface, text_rect)
    
    def _draw_synopsis(self):
        """Draw the puzzle synopsis/description box in top right corner."""
        # Box dimensions and position (top right)
        box_width = 480
        box_height = 90
        box_x = self.width - box_width - 15
        box_y = 15
        padding = 12
        
        # Draw background box with border
        pygame.draw.rect(self.screen, (15, 15, 25), (box_x, box_y, box_width, box_height))
        pygame.draw.rect(self.screen, (80, 80, 120), (box_x, box_y, box_width, box_height), 2)
        
        # Draw room/location label
        room_text = self.font_synopsis.render(f"📍 {self.puzzle.room}", True, CYAN)
        self.screen.blit(room_text, (box_x + padding, box_y + padding))
        
        # Draw synopsis text (multi-line)
        synopsis = getattr(self.puzzle, 'synopsis', 'A mysterious puzzle awaits...')
        y_offset = box_y + padding + 25
        
        # Split by newlines and render each line
        for line in synopsis.split('\\n'):
            line_text = self.font_synopsis.render(line, True, WHITE)
            self.screen.blit(line_text, (box_x + padding, y_offset))
            y_offset += 20    
    def _draw_focus_indicators(self):
        """Draw visual indicators showing which area has focus."""
        if self.focused_area == "editor":
            # Draw glow border around code editor
            border_color = (0, 255, 200, 180)  # Cyan glow
            pygame.draw.rect(self.screen, border_color, 
                           (self.code_editor.x - 8, self.code_editor.y - 8, 
                            self.code_editor.width + 16, self.code_editor.height + 16), 4)
        elif self.focused_area == "room":
            # Draw glow border around room
            border_color = (255, 200, 0, 180)  # Yellow glow
            pygame.draw.rect(self.screen, border_color, 
                           (self.room_renderer.x - 8, self.room_renderer.y - 8, 
                            self.room_renderer.width + 16, self.room_renderer.height + 16), 4)