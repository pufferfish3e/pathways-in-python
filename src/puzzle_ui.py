"""UI components for displaying puzzles in-game."""

import pygame
from typing import Optional, Callable
import re
from .constants import *


class CodeEditor:
    """A code editor UI component with CRT terminal aesthetic."""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        """Initialize the code editor.
        
        Args:
            x: X position
            y: Y position
            width: Width of editor
            height: Height of editor
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.code_lines = []
        self.cursor_line = 0
        self.cursor_pos = 0  # Position within the line being edited
        try:
            self.font_mono = pygame.font.Font(FONT_CODE_PATH, FONT_SIZE_CODE)
        except:
            self.font_mono = pygame.font.Font(None, 26)  # Fallback
        self.bg_color = (10, 20, 10)  # Deep green/black
        self.text_color = (0, 255, 0)  # Bright green glow
        self.line_num_color = (0, 150, 0)  # Darker green
        self.bug_color = (255, 100, 100)  # Red for bugs
        self.highlight_line = -1  # Line to highlight as buggy
        self.scanline_surface = None
        self.edited_lines = {}  # Dict to track edited lines
        self.enable_syntax_highlight = True  # Toggle for syntax highlighting
        
        # Load CRT terminal background image
        try:
            self.bg_image = pygame.image.load('assets/crt_terminal.png')
            self.bg_image = pygame.transform.scale(self.bg_image, (self.width, self.height))
        except (pygame.error, FileNotFoundError):
            self.bg_image = None
        
    def set_code(self, code: str, bug_line: Optional[int] = None):
        """Set the code to display.
        
        Args:
            code: Python code as string
            bug_line: Ignored - no hints! Students find bugs themselves
        """
        self.code_lines = code.strip().split('\n')
        self.highlight_line = -1  # Never highlight - students learn by finding bugs!
        self.edited_lines = {}  # Reset edited lines
    
    def edit_line(self, line_num: int, new_content: str):
        """Edit a specific line."""
        if 0 <= line_num < len(self.code_lines):
            self.edited_lines[line_num] = new_content
    
    def get_edited_code(self) -> str:
        """Get the code with all edits applied."""
        result = []
        for i, line in enumerate(self.code_lines):
            if i in self.edited_lines:
                result.append(self.edited_lines[i])
            else:
                result.append(line)
        return '\n'.join(result)
    
    def _draw_scanlines(self, surface: pygame.Surface):
        """Draw CRT scanline effect."""
        scanline_surface = pygame.Surface((self.width, self.height))
        scanline_surface.fill((0, 0, 0))
        
        # Create scanlines
        for y in range(0, self.height, 2):
            pygame.draw.line(scanline_surface, (0, 0, 0, 128),
                           (0, y), (self.width, y), 1)
        
        return scanline_surface
    
    def _get_syntax_color(self, token: str, text: str) -> tuple:
        """Get color for syntax token based on simple regex patterns."""
        if not self.enable_syntax_highlight:
            return self.text_color
        
        # Keywords
        keywords = {'def', 'class', 'if', 'else', 'elif', 'for', 'while', 'return', 
                   'import', 'from', 'try', 'except', 'with', 'as', 'pass', 'break',
                   'continue', 'in', 'not', 'and', 'or', 'is', 'None', 'True', 'False'}
        if text in keywords:
            return SYNTAX_KEYWORD
        
        # Strings
        if text.startswith(("'", '"', "'''", '"""')):
            return SYNTAX_STRING
        
        # Comments
        if text.startswith('#'):
            return SYNTAX_COMMENT
        
        # Numbers
        if text.replace('.', '').replace('-', '').isdigit():
            return SYNTAX_NUMBER
        
        # Functions (word followed by parenthesis)
        if re.match(r'^[a-zA-Z_]\w*(?=\()', text):
            return SYNTAX_FUNCTION
        
        # Operators
        if text in {'+', '-', '*', '/', '%', '=', '==', '!=', '<', '>', '<=', '>=', '(', ')', '[', ']', '{', '}', ',', ':', '.'}:
            return SYNTAX_OPERATOR
        
        return SYNTAX_DEFAULT
    
    def _tokenize_line(self, line: str) -> list:
        """Simple tokenizer for syntax highlighting."""
        tokens = []
        current = ""
        in_string = False
        string_char = None
        in_comment = False
        
        i = 0
        while i < len(line):
            char = line[i]
            
            # Handle comments
            if char == '#' and not in_string:
                if current:
                    tokens.append(current)
                    current = ""
                tokens.append(line[i:])  # Rest is comment
                break
            
            # Handle strings
            if char in ('"', "'") and not in_comment:
                if in_string and char == string_char:
                    current += char
                    tokens.append(current)
                    current = ""
                    in_string = False
                    string_char = None
                elif not in_string:
                    if current:
                        tokens.append(current)
                        current = ""
                    in_string = True
                    string_char = char
                    current = char
                else:
                    current += char
            elif in_string:
                current += char
            # Handle operators and delimiters
            elif char in '+-*/%=!<>()[]{},:. ':
                if current:
                    tokens.append(current)
                    current = ""
                # Keep spaces as tokens to preserve formatting
                tokens.append(char)
            else:
                current += char
            
            i += 1
        
        if current:
            tokens.append(current)
        
        return tokens
    
    def draw(self, screen: pygame.Surface):
        """Draw the code editor with CRT aesthetic."""
        # Background - use image if available
        if self.bg_image:
            screen.blit(self.bg_image, (self.x, self.y))
        else:
            pygame.draw.rect(screen, self.bg_color, (self.x, self.y, self.width, self.height))
        
        # Bezel/border (monitor frame effect)
        pygame.draw.rect(screen, (40, 40, 40), (self.x - 5, self.y - 5, self.width + 10, self.height + 10), 8)
        pygame.draw.rect(screen, (60, 60, 60), (self.x - 3, self.y - 3, self.width + 6, self.height + 6), 2)
        
        # Scanline overlay
        scanline_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for y in range(0, self.height, 3):
            pygame.draw.line(scanline_surface, (0, 0, 0, 80),
                           (0, y), (self.width, y), 1)
        screen.blit(scanline_surface, (self.x, self.y))
        
        # Draw code with LEFT ALIGNMENT (not centered) and EDITABLE IN PLACE
        if self.code_lines:
            line_height = 30  # Line height to match font size
            padding_left = 30  # Left padding from bezel
            padding_top = 50  # Top padding from bezel
            
            # Start from top-left, not centered
            current_y = self.y + padding_top
            
            for i, line in enumerate(self.code_lines):
                if current_y + line_height > self.y + self.height - 60:
                    break
                
                # Get the actual line to display (edited or original)
                display_line = self.edited_lines.get(i, line)
                
                # Check if this is the line being edited
                is_editing = (i == self.cursor_line)
                
                # Highlight the current line being edited
                if is_editing:
                    pygame.draw.rect(screen, (20, 80, 20), (self.x + 10, current_y - 5, self.width - 20, line_height))
                
                # Render line number
                line_num_text = self.font_mono.render(f"{i+1:2d}", True, self.line_num_color)
                screen.blit(line_num_text, (self.x + padding_left, current_y))
                
                # Render code text LEFT-ALIGNED with syntax highlighting
                code_x = self.x + padding_left + 50  # Line numbers + spacing
                
                if is_editing:
                    # Show cursor and allow editing (no syntax highlight during edit)
                    before_cursor = display_line[:self.cursor_pos]
                    after_cursor = display_line[self.cursor_pos:]
                    
                    before_text = self.font_mono.render(before_cursor, True, self.text_color)
                    screen.blit(before_text, (code_x, current_y))
                    
                    # Draw cursor
                    cursor_x = code_x + before_text.get_width()
                    pygame.draw.line(screen, (0, 255, 100), (cursor_x, current_y), (cursor_x, current_y + line_height - 5), 2)
                    
                    # Render after cursor
                    after_text = self.font_mono.render(after_cursor, True, self.text_color)
                    screen.blit(after_text, (cursor_x, current_y))
                else:
                    # Render with syntax highlighting
                    if self.enable_syntax_highlight:
                        tokens = self._tokenize_line(display_line)
                        current_x = code_x
                        for token in tokens:
                            color = self._get_syntax_color(token, token)
                            token_surface = self.font_mono.render(token, True, color)
                            screen.blit(token_surface, (current_x, current_y))
                            current_x += token_surface.get_width()
                    else:
                        # No syntax highlighting
                        code_text = self.font_mono.render(display_line, True, self.text_color)
                        screen.blit(code_text, (code_x, current_y))
                
                current_y += line_height


class PuzzleConsole:
    """Console output display with CRT monitor aesthetic."""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        """Initialize the console."""
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.output_text = ""
        self.is_error = False
        self.is_success = False
        self.font_mono = pygame.font.Font(None, FONT_SIZE_CONSOLE_OUTPUT)
        self.bg_color = (10, 20, 10)  # Deep green/black
        self.text_color = (0, 255, 0)  # Bright green
        self.error_color = (255, 100, 100)  # Red
        self.success_color = (0, 255, 0)  # Bright green
    
    def set_output(self, output: str, is_error: bool = False):
        """Set the console output."""
        self.output_text = output
        self.is_error = is_error
        self.is_success = False
    
    def set_success(self, message: str):
        """Set a success message."""
        self.output_text = message
        self.is_error = False
        self.is_success = True
    
    def draw(self, screen: pygame.Surface):
        """Draw the console with CRT aesthetic."""
        # Background
        pygame.draw.rect(screen, self.bg_color, (self.x, self.y, self.width, self.height))
        
        # Bezel/border (monitor frame)
        pygame.draw.rect(screen, (40, 40, 40), (self.x - 5, self.y - 5, self.width + 10, self.height + 10), 8)
        pygame.draw.rect(screen, (60, 60, 60), (self.x - 3, self.y - 3, self.width + 6, self.height + 6), 2)
        
        # Label
        label_font = pygame.font.Font(None, FONT_SIZE_CONSOLE_LABEL)
        label_text = label_font.render("output:", True, (0, 200, 100))
        screen.blit(label_text, (self.x + 20, self.y + 15))
        
        # Draw output text below label with padding
        if self.output_text:
            # Content area with padding from bezel
            content_x = self.x + 20
            content_y = self.y + 50  # Below the label
            content_width = self.width - 40
            
            # Split output into lines and wrap if needed
            output_lines = self.output_text.split('\n')
            
            current_y = content_y
            for line in output_lines:
                if current_y + 20 > self.y + self.height - 10:
                    break
                
                # Determine color based on state
                if self.is_success:
                    text_color = self.success_color
                elif self.is_error:
                    text_color = self.error_color
                else:
                    text_color = self.text_color
                
                # Render output line
                output_text_surface = self.font_mono.render(line, True, text_color)
                screen.blit(output_text_surface, (content_x, current_y))
                current_y += 20
        
        # Scanline overlay
        scanline_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for y in range(0, self.height, 3):
            pygame.draw.line(scanline_surface, (0, 0, 0, 80),
                           (0, y), (self.width, y), 1)
        screen.blit(scanline_surface, (self.x, self.y))


class GameRoomRenderer:
    """Renders a game room with grid layout."""
    
    def __init__(self, x: int, y: int, width: int, height: int, room_name: str):
        """Initialize the room renderer.
        
        Args:
            x: X position
            y: Y position
            width: Width of room
            height: Height of room
            room_name: Name of the room (e.g., "DETENTION HALL")
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.room_name = room_name
        self.grid_size = 64
        self.room_objects = []  # List of (x, y, name, color)
        self.player_pos = (width // 2, height // 2)
        self.npcs = []  # List of (x, y, name)
        
        # Load detention room background image
        try:
            self.bg_image = pygame.image.load('assets/detention_room.png')
            self.bg_image = pygame.transform.scale(self.bg_image, (self.width, self.height))
        except (pygame.error, FileNotFoundError):
            self.bg_image = None
    
    def add_object(self, grid_x: int, grid_y: int, name: str, color=(100, 100, 100)):
        """Add an object to the room.
        
        Args:
            grid_x: Grid X position
            grid_y: Grid Y position
            name: Object name
            color: RGB color
        """
        self.room_objects.append((grid_x, grid_y, name, color))
    
    def set_player_pos(self, grid_x: int, grid_y: int):
        """Set player position."""
        self.player_pos = (grid_x, grid_y)
    
    def add_npc(self, grid_x: int, grid_y: int, name: str):
        """Add an NPC to the room."""
        self.npcs.append((grid_x, grid_y, name))
    
    def draw(self, screen: pygame.Surface):
        """Draw the room."""
        # Background - use image if available
        if self.bg_image:
            screen.blit(self.bg_image, (self.x, self.y))
        else:
            pygame.draw.rect(screen, (40, 40, 50), (self.x, self.y, self.width, self.height))
            
            # Grid lines (liminal space aesthetic) - only if no image
            grid_color = (60, 60, 70)
            for i in range(0, self.width, self.grid_size):
                pygame.draw.line(screen, grid_color, 
                               (self.x + i, self.y), 
                               (self.x + i, self.y + self.height), 1)
            for i in range(0, self.height, self.grid_size):
                pygame.draw.line(screen, grid_color, 
                               (self.x, self.y + i), 
                               (self.x + self.width, self.y + i), 1)
        
        # Room title overlay
        font = pygame.font.Font(None, FONT_SIZE_ROOM_TITLE)
        title = font.render(self.room_name, True, (100, 150, 255))
        screen.blit(title, (self.x + 10, self.y + 10))
        
        # Draw objects as rectangles (always visible)
        for grid_x, grid_y, name, color in self.room_objects:
            px = self.x + grid_x * self.grid_size
            py = self.y + grid_y * self.grid_size
            
            # Draw filled rectangle for object
            pygame.draw.rect(screen, color, (px + 2, py + 2, self.grid_size - 4, self.grid_size - 4))
            # Draw border
            pygame.draw.rect(screen, (200, 200, 200), (px + 2, py + 2, self.grid_size - 4, self.grid_size - 4), 2)
            
            # Label
            label_font = pygame.font.Font(None, FONT_SIZE_ROOM_OBJECT)
            label = label_font.render(name, True, (255, 255, 255))
            # Draw label with shadow for better visibility
            screen.blit(label, (px + 6, py + 6))
        
        # Draw NPCs (always visible)
        for grid_x, grid_y, name in self.npcs:
            px = self.x + grid_x * self.grid_size
            py = self.y + grid_y * self.grid_size
            pygame.draw.circle(screen, (150, 200, 150), (px + self.grid_size // 2, py + self.grid_size // 2), 15)
            # Border
            pygame.draw.circle(screen, (200, 200, 200), (px + self.grid_size // 2, py + self.grid_size // 2), 15, 2)
            label_font = pygame.font.Font(None, FONT_SIZE_ROOM_NPC)
            label = label_font.render(name, True, (255, 255, 255))
            screen.blit(label, (px + 5, py + self.grid_size - 20))
        
        # Draw player (always visible)
        if self.player_pos:
            px = self.x + self.player_pos[0] * self.grid_size
            py = self.y + self.player_pos[1] * self.grid_size
            pygame.draw.circle(screen, (100, 255, 100), (px + self.grid_size // 2, py + self.grid_size // 2), 12)
            # Border
            pygame.draw.circle(screen, (255, 255, 255), (px + self.grid_size // 2, py + self.grid_size // 2), 12, 2)


class LockDisplay:
    """Displays lock status for a room (3-lock door system)."""
    
    def __init__(self, x: int, y: int, num_locks: int = 3):
        """Initialize the lock display."""
        self.x = x
        self.y = y
        self.num_locks = num_locks
        self.lock_states = [False] * num_locks  # False = locked, True = unlocked
    
    def unlock(self, lock_index: int):
        """Unlock a specific lock."""
        if 0 <= lock_index < self.num_locks:
            self.lock_states[lock_index] = True
    
    def draw(self, screen: pygame.Surface):
        """Draw the locks."""
        lock_spacing = 60
        font = pygame.font.Font(None, FONT_SIZE_LOCK)
        
        for i in range(self.num_locks):
            x = self.x + i * lock_spacing
            y = self.y
            
            # Lock symbol
            if self.lock_states[i]:
                symbol = "✅"
                color = (0, 255, 0)
            else:
                symbol = "🔒"
                color = (255, 100, 100)
            
            # Draw lock
            text = font.render(f"{i+1}", True, color)
            pygame.draw.circle(screen, color, (x, y), 15, 2 if not self.lock_states[i] else 0)
            screen.blit(text, (x - 5, y - 8))
