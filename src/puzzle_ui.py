"""UI components for displaying puzzles in-game."""

import os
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
        self.view_top_line = 0  # First visible line index (viewport scroll)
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
        self.gutter_hints = {}  # Optional per-line hints (0-indexed line -> hint text)
        self.gutter_hint_color = (255, 220, 120)
        
        # Load CRT terminal background image using absolute path
        try:
            base_dir = os.path.dirname(os.path.dirname(__file__))
            bg_path = os.path.join(base_dir, 'assets', 'crt_terminal.png')
            self.bg_image = pygame.image.load(bg_path)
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
        self.cursor_line = 0
        self.cursor_pos = 0
        self.view_top_line = 0
        self.highlight_line = -1  # Never highlight - students learn by finding bugs!
        self.edited_lines = {}  # Reset edited lines
        self.gutter_hints = {}

    def _get_visible_line_count(self) -> int:
        """Return number of full code rows visible in editor viewport."""
        line_height = 30
        padding_top = 50
        bottom_padding = 60
        usable = max(0, self.height - padding_top - bottom_padding)
        return max(1, usable // line_height)

    def ensure_cursor_visible(self):
        """Adjust viewport so cursor line is visible."""
        if not self.code_lines:
            self.view_top_line = 0
            self.cursor_line = 0
            self.cursor_pos = 0
            return

        self.cursor_line = max(0, min(self.cursor_line, len(self.code_lines) - 1))
        visible_count = self._get_visible_line_count()

        if self.cursor_line < self.view_top_line:
            self.view_top_line = self.cursor_line
        elif self.cursor_line >= self.view_top_line + visible_count:
            self.view_top_line = self.cursor_line - visible_count + 1

        max_top = max(0, len(self.code_lines) - visible_count)
        self.view_top_line = max(0, min(self.view_top_line, max_top))

    def set_gutter_hints(self, hints: dict):
        """Set optional line hints for gutter markers.

        Args:
            hints: Dict[int, str] where key is 0-indexed line number
        """
        self.gutter_hints = hints.copy() if hints else {}
    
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
        """Draw the code editor with modern or CRT aesthetic."""
        # Background - use image if available
        if self.bg_image:
            screen.blit(self.bg_image, (self.x, self.y))
            # Scanline overlay for CRT only
            scanline_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            for y in range(0, self.height, 3):
                pygame.draw.line(scanline_surface, (0, 0, 0, 80), (0, y), (self.width, y), 1)
            screen.blit(scanline_surface, (self.x, self.y))
        else:
            pygame.draw.rect(screen, (25, 30, 45), (self.x, self.y, self.width, self.height), border_radius=10)
            pygame.draw.rect(screen, self.line_num_color, (self.x, self.y, self.width, self.height), 2, border_radius=10)
        
        # Draw code
        if self.code_lines:
            line_height = 30  # Line height to match font size
            padding_left = 30  # Left padding from bezel
            padding_top = 50  # Top padding from bezel
            visible_count = self._get_visible_line_count()
            self.ensure_cursor_visible()
            
            # Start from top-left, not centered
            current_y = self.y + padding_top
            
            for row in range(visible_count):
                i = self.view_top_line + row
                if i >= len(self.code_lines):
                    break
                line = self.code_lines[i]
                
                display_line = self.edited_lines.get(i, line)
                is_editing = (i == self.cursor_line)
                
                if is_editing:
                    pygame.draw.rect(screen, (40, 60, 100), (self.x + 5, current_y - 2, self.width - 10, line_height), border_radius=4)
                
                # Render line number
                line_num_text = self.font_mono.render(f"{i+1:2d}", True, self.line_num_color)
                screen.blit(line_num_text, (self.x + padding_left, current_y))

                # Optional hint marker in the line-number gutter.
                if i in self.gutter_hints:
                    hint_marker = self.font_mono.render("?", True, self.gutter_hint_color)
                    screen.blit(hint_marker, (self.x + 8, current_y))
                
                # Render code text LEFT-ALIGNED with syntax highlighting
                code_x = self.x + padding_left + 50  # Line numbers + spacing
                
                if is_editing:
                    before_cursor = display_line[:self.cursor_pos]
                    after_cursor = display_line[self.cursor_pos:]
                    
                    before_text = self.font_mono.render(before_cursor, True, self.text_color)
                    screen.blit(before_text, (code_x, current_y))
                    
                    cursor_x = code_x + before_text.get_width()
                    # Blinking cursor handled in state update or just draw solid
                    pygame.draw.line(screen, (100, 200, 255), (cursor_x, current_y), (cursor_x, current_y + line_height - 5), 2)
                    
                    after_text = self.font_mono.render(after_cursor, True, self.text_color)
                    screen.blit(after_text, (cursor_x, current_y))
                else:
                    if self.enable_syntax_highlight:
                        tokens = self._tokenize_line(display_line)
                        current_x = code_x
                        for token in tokens:
                            color = self._get_syntax_color(token, token)
                            token_surface = self.font_mono.render(token, True, color)
                            screen.blit(token_surface, (current_x, current_y))
                            current_x += token_surface.get_width()
                    else:
                        code_text = self.font_mono.render(display_line, True, self.text_color)
                        screen.blit(code_text, (code_x, current_y))
                
                current_y += line_height

            # Inline hint bar for the currently selected line.
            active_hint = self.gutter_hints.get(self.cursor_line)
            if active_hint:
                hint_rect = pygame.Rect(self.x + 12, self.y + self.height - 44, self.width - 24, 28)
                pygame.draw.rect(screen, (40, 35, 20), hint_rect, border_radius=6)
                pygame.draw.rect(screen, (180, 150, 80), hint_rect, 2, border_radius=6)
                hint_text = f"Hint L{self.cursor_line + 1}: {active_hint}"
                truncated = False
                # Clip if too long for bar.
                while hint_text and self.font_mono.size(hint_text)[0] > hint_rect.width - 12:
                    hint_text = hint_text[:-1]
                    truncated = True
                if hint_text.endswith(" "):
                    hint_text = hint_text[:-1]
                if truncated and len(hint_text) > 3:
                    hint_text = hint_text[:-3] + "..."
                hint_surface = self.font_mono.render(hint_text, True, self.gutter_hint_color)
                screen.blit(hint_surface, (hint_rect.x + 6, hint_rect.y + 4))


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
        self.last_output = ""  # Track last output for AI hint context
        self.scroll_offset = 0  # For paging through output
        try:
            self.font_mono = pygame.font.Font(FONT_CODE_PATH, 24)
        except Exception:
            self.font_mono = pygame.font.Font(None, 24)
        self.bg_color = (10, 20, 10)  # Deep green/black
        self.text_color = (0, 255, 0)  # Bright green
        self.error_color = (255, 100, 100)  # Red
        self.success_color = (0, 255, 0)  # Bright green
    
    def set_output(self, output: str, is_error: bool = False):
        """Set the console output."""
        self.output_text = output
        self.is_error = is_error
        self.is_success = False
        self.last_output = output  # Save for AI hint context
        self.scroll_offset = 0  # Reset scroll when output changes
    
    def set_success(self, message: str):
        """Set a success message."""
        self.output_text = message
        self.is_error = False
        self.is_success = True
        self.last_output = message  # Save for AI hint context
        self.scroll_offset = 0  # Reset scroll when output changes
    
    def _wrap_text(self, text: str, max_width: int) -> list:
        """Wrap text to fit within max_width pixels, including long tokens."""
        if text is None:
            return [""]

        wrapped_lines = []

        for raw_line in str(text).split('\n'):
            if raw_line == "":
                wrapped_lines.append("")
                continue

            words = raw_line.split(' ')
            current_line = ""

            for word in words:
                test_line = current_line + (" " if current_line else "") + word
                if self.font_mono.size(test_line)[0] <= max_width:
                    current_line = test_line
                    continue

                # Commit current line if it already has content.
                if current_line:
                    wrapped_lines.append(current_line)
                    current_line = ""

                # Handle single long words/tokens that exceed width.
                if self.font_mono.size(word)[0] > max_width:
                    chunk = ""
                    for ch in word:
                        test_chunk = chunk + ch
                        if self.font_mono.size(test_chunk)[0] <= max_width:
                            chunk = test_chunk
                        else:
                            if chunk:
                                wrapped_lines.append(chunk)
                            chunk = ch
                    current_line = chunk
                else:
                    current_line = word

            if current_line:
                wrapped_lines.append(current_line)

        return wrapped_lines if wrapped_lines else [""]
    
    def scroll_up(self, page_size: int = 1):
        """Scroll up by one page (or a custom number of lines)."""
        self.scroll_offset = max(0, self.scroll_offset - max(1, page_size))
    
    def scroll_down(self, max_scroll: int, page_size: int = 1):
        """Scroll down by one page (or a custom number of lines)."""
        self.scroll_offset = min(max_scroll, self.scroll_offset + max(1, page_size))
    
    def draw(self, screen: pygame.Surface):
        """Draw the console with CRT aesthetic."""
        # Background
        pygame.draw.rect(screen, self.bg_color, (self.x, self.y, self.width, self.height))
        
        # Bezel/border (monitor frame)
        pygame.draw.rect(screen, (40, 40, 40), (self.x - 5, self.y - 5, self.width + 10, self.height + 10), 8)
        pygame.draw.rect(screen, (60, 60, 60), (self.x - 3, self.y - 3, self.width + 6, self.height + 6), 2)
        
        # Output label
        label_surf = self.font_mono.render("OUTPUT:", True, (150, 170, 190))
        screen.blit(label_surf, (self.x + 15, self.y + 10))
        
        # Display output text
        if self.output_text:
            color = self.text_color
            if self.is_error:
                color = (255, 150, 150)
            elif self.is_success:
                color = (150, 255, 150)

            content_x = self.x + 15
            content_y = self.y + 40
            content_width = self.width - 30

            wrapped_output_lines = self._wrap_text(self.output_text, content_width)
            line_height = self.font_mono.get_height() + 4
            max_lines_visible = max(1, (self.height - 60) // line_height)

            max_scroll = max(0, len(wrapped_output_lines) - max_lines_visible)
            self.scroll_offset = max(0, min(self.scroll_offset, max_scroll))

            start_idx = self.scroll_offset
            end_idx = min(len(wrapped_output_lines), start_idx + max_lines_visible)

            for line in wrapped_output_lines[start_idx:end_idx]:
                if content_y + line_height > self.y + self.height - 10:
                    break
                surf = self.font_mono.render(line, True, color)
                screen.blit(surf, (content_x, content_y))
                content_y += line_height
            
            # Optional page indicator when overflow occurs
            if len(wrapped_output_lines) > max_lines_visible:
                total_pages = max(1, (len(wrapped_output_lines) + max_lines_visible - 1) // max_lines_visible)
                current_page = min(total_pages, (self.scroll_offset // max_lines_visible) + 1)
                scroll_text = f"Page {current_page}/{total_pages} (use ↑/↓ to scroll)"
                scroll_font = pygame.font.Font(None, 16)
                scroll_surface = scroll_font.render(scroll_text, True, (120, 160, 120))
                screen.blit(scroll_surface, (self.x + self.width - scroll_surface.get_width() - 12, self.y + self.height - 22))
        
        # Scanline overlay
        scanline_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for y in range(0, self.height, 3):
            pygame.draw.line(scanline_surface, (0, 0, 0, 80),
                           (0, y), (self.width, y), 1)
        screen.blit(scanline_surface, (self.x, self.y))


class GameRoomRenderer:
    """Renders a game room with grid layout."""
    
    def __init__(self, x: int, y: int, width: int, height: int, room_name: str, player_character: str = "male"):
        """Initialize the room renderer.
        
        Args:
            x: X position
            y: Y position
            width: Width of room
            height: Height of room
            room_name: Name of the room (e.g., "DETENTION HALL")
            player_character: "male" or "female" for character sprite selection
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.room_name = room_name
        self.grid_size = 64
        self.room_objects = []  # List of (x, y, name, color)
        self.player_pos = (width // 2, height // 2)  # Now in pixels, not grid
        self.player_radius = 12
        self.player_direction = 'front'  # front, left, right
        self.player_walk_frame = 0  # Animation frame
        self.npcs = []  # List of (x, y, name, direction) - x,y can be pixels now
        self.npc_radius = 15
        
        # Load player sprites based on character choice
        gender = 'MALE' if player_character.lower() == 'male' else 'FEMALE'
        self.player_sprites = self._load_player_sprites(gender)
        self.alex_sprites = self._load_alex_sprites()
        
        # Load room background based on room name
        self.bg_image = self._load_room_background(room_name)
        
        # Load object sprites
        self.object_sprites = self._load_object_sprites()
    
    def _load_player_sprites(self, gender='MALE'):
        """Load player sprite images using absolute path."""
        sprites = {
            'front': None,
            'left': [],
            'right': []
        }
        
        base_dir = os.path.dirname(os.path.dirname(__file__))
        base_path = os.path.join(base_dir, 'assets', 'Character', 'Player', gender)
        
        try:
            # Load front sprite (scaled 1.5x from 32x32 to 48x48)
            front_path = os.path.join(base_path, 'front.png')
            sprites['front'] = pygame.image.load(front_path)
            sprites['front'] = pygame.transform.scale(sprites['front'], (48, 48))
            
            # Load walking animations (scaled 1.5x)
            for i in range(1, 5):
                left_path = os.path.join(base_path, f'left{i}.png')
                left = pygame.image.load(left_path)
                sprites['left'].append(pygame.transform.scale(left, (48, 48)))
                
                right_path = os.path.join(base_path, f'right{i}.png')
                right = pygame.image.load(right_path)
                sprites['right'].append(pygame.transform.scale(right, (48, 48)))
        except (pygame.error, FileNotFoundError) as e:
            print(f"Warning: Could not load player sprites: {e}")
        
        return sprites
    
    def _load_alex_sprites(self):
        """Load Alex (LLM) sprite images using absolute path."""
        sprites = {
            'front': None,
            'left': None,
            'right': None
        }
        
        base_dir = os.path.dirname(os.path.dirname(__file__))
        base_path = os.path.join(base_dir, 'assets', 'Character', 'LLM')
        
        try:
            front_path = os.path.join(base_path, 'LLM FRIEND CHARACTER.png')
            sprites['front'] = pygame.image.load(front_path)
            sprites['front'] = pygame.transform.scale(sprites['front'], (48, 48))
            
            left_path = os.path.join(base_path, 'LLM FRIEND CHARACTER (LEFT).png')
            sprites['left'] = pygame.image.load(left_path)
            sprites['left'] = pygame.transform.scale(sprites['left'], (48, 48))
            
            right_path = os.path.join(base_path, 'LLM FRIEND CHARACTER (RIGHT).png')
            sprites['right'] = pygame.image.load(right_path)
            sprites['right'] = pygame.transform.scale(sprites['right'], (48, 48))
        except (pygame.error, FileNotFoundError) as e:
            print(f"Warning: Could not load Alex sprites: {e}")
        
        return sprites
    
    def _load_room_background(self, room_name: str):
        """Load background image based on room name using absolute path."""
        bg_map = {
            'LIBRARY': ['floor', 'library floor.png'],
            'DETENTION HALL': ['floor', 'detention hall.png'],
            'COMPUTER LAB': ['floor', 'Computer Lab.png'],
            'MUSIC ROOM': ['floor', 'Music Room.png'],
            'CHEMISTRY LAB': ['floor', 'The Science (Chemistry) Lab.png']
        }
        
        bg_parts = bg_map.get(room_name)
        if bg_parts:
            try:
                base_dir = os.path.dirname(os.path.dirname(__file__))
                bg_path = os.path.join(base_dir, 'assets', bg_parts[0], bg_parts[1])
                print(f"[ROOM] Loading background: {bg_path}")
                bg_image = pygame.image.load(bg_path)
                print(f"[ROOM] Background loaded successfully, scaling to {self.width}x{self.height}")
                scaled_image = pygame.transform.scale(bg_image, (self.width, self.height))
                return scaled_image
            except (pygame.error, FileNotFoundError, Exception) as e:
                print(f"Warning: Could not load room background '{room_name}': {e}")
                print(f"[ROOM] Using fallback grid background")
        
        return None
    
    def _load_object_sprites(self):
        """Load object sprites for rooms using absolute path."""
        sprites = {}
        
        # Detention Hall objects
        detention_objects = [
            ('🔐 Digital Keypad', ['Puzzles', 'Detention Hall', 'digital keypad.png'], (80, 80)),
            ('Graffiti-Covered Chalkboard', ['Puzzles', 'Detention Hall', 'Graffiti-Covered Chalkboard.png'], (120, 80)),
        ]
        
        # Library objects
        library_objects = [
            ('📚 Bookshelf', ['Puzzles', 'Library', 'enchanted bookshelf.png'], (64, 80)),
            ('🗂️ Card Catalog', ['Puzzles', 'Library', 'The Card Catalog Cabinet.png'], (64, 64)),
            ('📖 Podium', ['Puzzles', 'Library', 'The Head Librarian\'s Podium.png'], (64, 64)),
            ('🛒 Return Cart', ['Puzzles', 'Library', 'The Return Cart.png'], (64, 64))
        ]
        
        # Load all objects
        base_dir = os.path.dirname(os.path.dirname(__file__))
        for obj_name, path_parts, size in detention_objects + library_objects:
            try:
                full_path = os.path.join(base_dir, 'assets', *path_parts)
                sprite = pygame.image.load(full_path)
                sprites[obj_name] = pygame.transform.scale(sprite, size)
            except (pygame.error, FileNotFoundError) as e:
                print(f"Warning: Could not load object sprite '{obj_name}': {e}")
        
        return sprites
    
    def add_object(self, grid_x: int, grid_y: int, name: str, color=(100, 100, 100)):
        """Add an object to the room.
        
        Args:
            grid_x: Grid X position
            grid_y: Grid Y position
            name: Object name
            color: RGB color
        """
        self.room_objects.append((grid_x, grid_y, name, color))
    
    def set_player_pos(self, x: float, y: float, direction: str = None):
        """Set player position in pixels (relative to room).
        
        Args:
            x: X position in pixels
            y: Y position in pixels
            direction: Direction facing ('front', 'left', 'right'), or None to keep current
        """
        old_x, old_y = self.player_pos
        self.player_pos = (x, y)
        
        # Auto-determine direction based on movement
        if direction:
            self.player_direction = direction
        else:
            dx = x - old_x
            dy = y - old_y
            
            if abs(dx) > abs(dy) and abs(dx) > 0.5:
                self.player_direction = 'right' if dx > 0 else 'left'
                # Increment walk frame for animation
                self.player_walk_frame += 0.2
            elif abs(dx) < 0.1 and abs(dy) < 0.1:
                # Not moving, face front
                self.player_direction = 'front'
                self.player_walk_frame = 0
    
    def add_npc(self, x: float, y: float, name: str, is_grid: bool = True):
        """Add an NPC to the room.
        
        Args:
            x: X position (grid or pixel based on is_grid)
            y: Y position (grid or pixel based on is_grid)
            name: NPC name
            is_grid: If True, x/y are grid coords; if False, x/y are pixels
        """
        if is_grid:
            # Convert grid to pixel coordinates (center of grid cell)
            px = x * self.grid_size + self.grid_size // 2
            py = y * self.grid_size + self.grid_size // 2
            self.npcs.append((px, py, name, 'front'))  # Add direction
        else:
            self.npcs.append((x, y, name, 'front'))  # Add direction
    
    def update_npc_pos(self, npc_index: int, x: float, y: float, direction: str = None):
        """Update NPC position by index (in pixels).
        
        Args:
            npc_index: Index of NPC to update
            x: New x position in pixels
            y: New y position in pixels
            direction: New direction ('front', 'left', 'right'), or None to keep current
        """
        if 0 <= npc_index < len(self.npcs):
            old_x, old_y, name, old_dir = self.npcs[npc_index]
            new_dir = direction if direction else old_dir
            
            # Auto-determine direction based on movement if not specified
            if direction is None:
                dx = x - old_x
                if abs(dx) > 0.5:
                    new_dir = 'right' if dx > 0 else 'left'
            
            self.npcs[npc_index] = (x, y, name, new_dir)
    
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
        try:
            font = pygame.font.Font(None, FONT_SIZE_ROOM_TITLE)
            title = font.render(self.room_name, True, (100, 150, 255))
            screen.blit(title, (self.x + 10, self.y + 10))
        except:
            # Skip title if font rendering fails
            pass
        
        # Draw objects as rectangles or sprites
        for grid_x, grid_y, name, color in self.room_objects:
            px = self.x + grid_x * self.grid_size
            py = self.y + grid_y * self.grid_size
            
            # Try to draw sprite first
            sprite_drawn = False
            if name in self.object_sprites:
                sprite = self.object_sprites[name]
                sprite_rect = sprite.get_rect(topleft=(px + 2, py + 2))
                screen.blit(sprite, sprite_rect)
                sprite_drawn = True
            else:
                # Check for partial name match (e.g., "📚 Bookshelf" matches any bookshelf)
                for sprite_name, sprite in self.object_sprites.items():
                    if sprite_name in name or any(word in name for word in sprite_name.split()):
                        sprite_rect = sprite.get_rect(topleft=(px + 2, py + 2))
                        screen.blit(sprite, sprite_rect)
                        sprite_drawn = True
                        break
            
            # Fallback to colored rectangle
            if not sprite_drawn:
                # Draw filled rectangle for object
                pygame.draw.rect(screen, color, (px + 2, py + 2, self.grid_size - 4, self.grid_size - 4))
                # Draw border
                pygame.draw.rect(screen, (200, 200, 200), (px + 2, py + 2, self.grid_size - 4, self.grid_size - 4), 2)
            
            # Labels removed - objects shown by sprites only
        
        # Draw NPCs (always visible) - now using pixel coordinates with sprites
        for npc_x, npc_y, name, direction in self.npcs:
            px = self.x + npc_x
            py = self.y + npc_y
            
            # Try to draw Alex sprite
            sprite_drawn = False
            if 'Alex' in name and self.alex_sprites.get(direction):
                sprite = self.alex_sprites[direction]
                sprite_rect = sprite.get_rect(center=(int(px), int(py)))
                screen.blit(sprite, sprite_rect)
                sprite_drawn = True
            
            # Fallback to circle if no sprite
            if not sprite_drawn:
                pygame.draw.circle(screen, (150, 200, 150), (int(px), int(py)), self.npc_radius)
                pygame.draw.circle(screen, (200, 200, 200), (int(px), int(py)), self.npc_radius, 2)
            
            # Draw name label below sprite (removed - only sprite shown)
            # label_font = pygame.font.Font(None, FONT_SIZE_ROOM_NPC)
            # label = label_font.render(name, True, (255, 255, 255))
            # screen.blit(label, (int(px) - 25, int(py) + 20))
        
        # Draw player (always visible) - now using pixel coordinates with sprites
        if self.player_pos:
            px = self.x + self.player_pos[0]
            py = self.y + self.player_pos[1]
            
            # Try to draw player sprite
            sprite_drawn = False
            if self.player_direction == 'front' and self.player_sprites.get('front'):
                sprite = self.player_sprites['front']
                sprite_rect = sprite.get_rect(center=(int(px), int(py)))
                screen.blit(sprite, sprite_rect)
                sprite_drawn = True
            elif self.player_direction in ['left', 'right']:
                walk_sprites = self.player_sprites.get(self.player_direction, [])
                if walk_sprites:
                    frame_index = int(self.player_walk_frame) % len(walk_sprites)
                    sprite = walk_sprites[frame_index]
                    sprite_rect = sprite.get_rect(center=(int(px), int(py)))
                    screen.blit(sprite, sprite_rect)
                    sprite_drawn = True
            
            # Fallback to circle if no sprite loaded
            if not sprite_drawn:
                pygame.draw.circle(screen, (100, 255, 100), (int(px), int(py)), self.player_radius)
                pygame.draw.circle(screen, (255, 255, 255), (int(px), int(py)), self.player_radius, 2)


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
                symbol = "[DONE]"
                color = (0, 255, 0)
            else:
                symbol = "🔒"
                color = (255, 100, 100)
            
            # Draw lock
            text = font.render(f"{i+1}", True, color)
            pygame.draw.circle(screen, color, (x, y), 15, 2 if not self.lock_states[i] else 0)
            screen.blit(text, (x - 5, y - 8))


class SpeechBubble:
    """Speech bubble for NPC dialogue with typewriter effect."""
    
    def __init__(self, max_width: int = 250):
        """Initialize the speech bubble.
        
        Args:
            max_width: Maximum width of the bubble
        """
        self.max_width = max_width
        self.text = ""
        self.full_text = ""  # Complete text to display
        self.visible = False
        self.typewriter_index = 0  # For typewriter effect
        self.typewriter_speed = 2  # Characters per frame
        self.padding = 15
        self.line_spacing = 25
        self.auto_hide_duration = 0  # Frames to show before auto-hide (0 = no auto-hide)
        self.display_timer = 0
        self.use_typewriter = True
        
        try:
            self.font = pygame.font.Font(FONT_UI_PATH, 18)
        except:
            self.font = pygame.font.Font(None, 18)
        
        # Colors
        self.bg_color = (40, 40, 50, 240)  # Semi-transparent dark
        self.text_color = (255, 255, 255)
        self.border_color = (150, 200, 255)
        self.avatar_surface = None
        self.avatar_size = (80, 80)
    
    def show_message(self, message: str, typewriter: bool = True, auto_hide_frames: int = 0):
        """Show a message in the speech bubble.
        
        Args:
            message: Text to display
            typewriter: Enable typewriter effect
            auto_hide_frames: Auto-hide after this many frames (0 = no auto-hide)
        """
        self.full_text = message
        self.visible = True
        self.typewriter_index = 0
        self.use_typewriter = typewriter
        self.auto_hide_duration = auto_hide_frames
        self.display_timer = 0
        
        if not typewriter:
            self.text = message
            self.typewriter_index = len(message)
        else:
            self.text = ""
    
    def hide(self):
        """Hide the speech bubble."""
        self.visible = False
        self.text = ""
        self.typewriter_index = 0
    
    def update(self):
        """Update the speech bubble (typewriter effect, auto-hide)."""
        if not self.visible:
            return
        
        # Typewriter effect
        if self.use_typewriter and self.typewriter_index < len(self.full_text):
            self.typewriter_index += self.typewriter_speed
            self.text = self.full_text[:self.typewriter_index]
        
        # Auto-hide timer
        if self.auto_hide_duration > 0:
            self.display_timer += 1
            if self.display_timer >= self.auto_hide_duration:
                self.hide()
    
    def _wrap_text(self, text: str, available_width: int) -> list[str]:
        """Wrap text to fit within available width.
        
        Returns:
            List of wrapped lines
        """
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            text_surface = self.font.render(test_line, True, self.text_color)
            
            if text_surface.get_width() <= available_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines if lines else [""]
    
    def draw(self, screen: pygame.Surface, x: int, y: int, anchor: str = "bottom", avatar: pygame.Surface = None):
        """Draw the speech bubble at specified position.
        
        Args:
            screen: Pygame surface to draw on
            x: X position
            y: Y position
            anchor: 'top', 'bottom', 'top-left', or 'bottom-right'
            avatar: Optional avatar image to draw inside
        """
        if not self.visible or not self.text:
            return
        
        # padding and dimensions
        padding = self.padding
        avatar_width = 0
        if avatar:
            avatar_width = self.avatar_size[0] + padding
            
        available_text_width = self.max_width - (padding * 2) - avatar_width
        
        # Wrap text into lines
        lines = self._wrap_text(self.text, available_text_width)
        
        # Calculate bubble dimensions
        # Height is at least avatar height if provided
        text_height = len(lines) * self.line_spacing
        bubble_height = max(text_height, self.avatar_size[1] if avatar else 0) + padding * 2
        bubble_width = self.max_width
        
        # Calculate bubble position based on anchor
        draw_tail = False
        if anchor == "top-left":
            bubble_x = x
            bubble_y = y
        elif anchor == "bottom-right":
            bubble_x = screen.get_width() - bubble_width - 20
            bubble_y = screen.get_height() - bubble_height - 20
        elif anchor == "bottom":
            bubble_y = y - bubble_height - 10
            bubble_x = x - bubble_width // 2
            draw_tail = True
        else:  # "top"
            bubble_y = y + 10
            bubble_x = x - bubble_width // 2
            draw_tail = True
        
        # Store rect for click detection (specifically for the close button)
        self.rect = pygame.Rect(bubble_x, bubble_y, bubble_width, bubble_height)
        
        # Create semi-transparent surface for bubble
        bubble_surface = pygame.Surface((bubble_width, bubble_height), pygame.SRCALPHA)
        
        # Draw rounded rectangle background
        pygame.draw.rect(bubble_surface, self.bg_color, 
                        (0, 0, bubble_width, bubble_height), border_radius=15)
        pygame.draw.rect(bubble_surface, self.border_color, 
                        (0, 0, bubble_width, bubble_height), width=2, border_radius=15)
        
        # Draw Avatar
        if avatar:
            # Scale avatar if necessary
            scaled_avatar = pygame.transform.scale(avatar, self.avatar_size)
            bubble_surface.blit(scaled_avatar, (padding, padding))
            
        # Draw text lines
        text_start_x = padding + avatar_width
        for i, line in enumerate(lines):
            text_surface = self.font.render(line, True, self.text_color)
            text_y = padding + i * self.line_spacing
            # Vertically center text if bubble is taller than text
            if text_height < self.avatar_size[1] and avatar:
                text_y += (self.avatar_size[1] - text_height) // 2
            bubble_surface.blit(text_surface, (text_start_x, text_y))
            
        # Draw X close button in top right
        close_padding = 8
        self.close_button_rel_rect = pygame.Rect(bubble_width - 25, 5, 20, 20)
        pygame.draw.circle(bubble_surface, (100, 100, 120), self.close_button_rel_rect.center, 10)
        x_font = pygame.font.SysFont(None, 20, bold=True)
        x_text = x_font.render("X", True, (255, 255, 255))
        x_rect = x_text.get_rect(center=self.close_button_rel_rect.center)
        bubble_surface.blit(x_text, x_rect)
        
        # Adjust close button to absolute screen coordinates for click detection
        self.close_button_rect = pygame.Rect(bubble_x + self.close_button_rel_rect.x, 
                                            bubble_y + self.close_button_rel_rect.y, 
                                            self.close_button_rel_rect.width, 
                                            self.close_button_rel_rect.height)
        
        # Draw tail
        if draw_tail:
            tail_points = []
            if anchor == "bottom":
                tail_points = [(bubble_width // 2 - 10, bubble_height), (bubble_width // 2, bubble_height + 10), (bubble_width // 2 + 10, bubble_height)]
            else:
                tail_points = [(bubble_width // 2 - 10, 0), (bubble_width // 2, -10), (bubble_width // 2 + 10, 0)]
            pygame.draw.polygon(bubble_surface, self.bg_color, tail_points)
            pygame.draw.lines(bubble_surface, self.border_color, False, tail_points, 2)
        
        # Blit bubble to screen
        screen.blit(bubble_surface, (bubble_x, bubble_y))


class SnippetInventoryUI:
    """UI panel for displaying collected code snippets."""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        """Initialize the inventory UI.
        
        Args:
            x: X position
            y: Y position
            width: Panel width
            height: Panel height
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.visible = False
        self.scroll_offset = 0
        self.selected_index = -1
        self.show_detail = False
        self.detail_snippet = None
        
        try:
            self.font_title = pygame.font.Font(FONT_UI_PATH, 24)
            self.font_snippet = pygame.font.Font(FONT_UI_PATH, 18)
            self.font_code = pygame.font.Font(FONT_CODE_PATH, 14)
        except:
            self.font_title = pygame.font.Font(None, 24)
            self.font_snippet = pygame.font.Font(None, 18)
            self.font_code = pygame.font.Font(None, 14)
        
        # Colors
        self.bg_color = (20, 20, 30, 240)
        self.header_color = (40, 60, 80)
        self.snippet_bg = (30, 40, 50)
        self.snippet_selected = (50, 80, 100)
        self.text_color = (220, 220, 220)
        self.code_color = (100, 200, 150)
        self.border_color = (80, 120, 160)
    
    def toggle(self):
        """Toggle inventory visibility."""
        self.visible = not self.visible
    
    def show(self):
        """Show inventory."""
        self.visible = True
    
    def hide(self):
        """Hide inventory."""
        self.visible = False
        self.show_detail = False
        self.detail_snippet = None
    
    def draw(self, screen: pygame.Surface, inventory):
        """Draw the inventory panel.
        
        Args:
            screen: Surface to draw on
            inventory: SnippetInventory instance
        """
        if not self.visible:
            return
        
        # Semi-transparent overlay
        overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        # Main panel
        panel_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        panel_surface.fill(self.bg_color)
        pygame.draw.rect(panel_surface, self.border_color, (0, 0, self.width, self.height), 3, border_radius=10)
        
        # Header
        pygame.draw.rect(panel_surface, self.header_color, (0, 0, self.width, 60), border_radius=10)
        title = self.font_title.render("📦 Code Snippet Inventory", True, self.text_color)
        panel_surface.blit(title, (20, 15))
        
        # Count
        count_text = f"{len(inventory.snippets)} collected"
        count = self.font_snippet.render(count_text, True, (150, 200, 150))
        panel_surface.blit(count, (self.width - 150, 20))
        
        # Snippets list
        y_offset = 80
        for i, snippet in enumerate(inventory.snippets.values()):
            if y_offset > self.height - 40:
                break
            
            # Snippet card
            card_height = 120
            card_y = y_offset + self.scroll_offset
            
            if -card_height < card_y < self.height:
                bg_color = self.snippet_selected if i == self.selected_index else self.snippet_bg
                pygame.draw.rect(panel_surface, bg_color, (10, card_y, self.width - 20, card_height), border_radius=8)
                pygame.draw.rect(panel_surface, self.border_color, (10, card_y, self.width - 20, card_height), 2, border_radius=8)
                
                # Icon and name
                icon_name = self.font_snippet.render(f"{snippet.icon} {snippet.name}", True, self.text_color)
                panel_surface.blit(icon_name, (20, card_y + 10))
                
                # Description
                desc = self.font_code.render(snippet.description[:60] + "..." if len(snippet.description) > 60 else snippet.description, 
                                            True, (180, 180, 180))
                panel_surface.blit(desc, (20, card_y + 40))
                
                # Code preview (first line)
                code_lines = snippet.code.split('\n')
                if code_lines:
                    code_preview = code_lines[0][:50] + "..." if len(code_lines[0]) > 50 else code_lines[0]
                    code = self.font_code.render(code_preview, True, self.code_color)
                    panel_surface.blit(code, (20, card_y + 65))
                
                # Category tag
                tag = self.font_code.render(f"[{snippet.category}]", True, (100, 150, 200))
                panel_surface.blit(tag, (20, card_y + 90))
            
            y_offset += card_height + 10
        
        # Instructions
        instructions = self.font_code.render("Press [I] to close", True, (150, 150, 150))
        panel_surface.blit(instructions, (self.width - 150, self.height - 30))
        
        # Blit to screen (centered)
        screen.blit(panel_surface, (self.x, self.y))
        
        # Draw detail panel if a snippet is selected
        if self.show_detail and self.detail_snippet:
            self._draw_detail_panel(screen)
    
    def handle_click(self, pos, inventory):
        """Handle click on inventory items.
        
        Args:
            pos: Mouse position (x, y)
            inventory: SnippetInventory instance
        """
        if not self.visible:
            return
        
        mouse_x, mouse_y = pos
        
        # Check if click is within inventory panel
        if not (self.x <= mouse_x <= self.x + self.width and self.y <= mouse_y <= self.y + self.height):
            # Click outside - close detail if open
            if self.show_detail:
                self.show_detail = False
                self.detail_snippet = None
            return
        
        # Check if clicking on a snippet card
        y_offset = 80
        for i, snippet in enumerate(inventory.snippets.values()):
            card_height = 120
            card_y = self.y + y_offset + self.scroll_offset
            
            if card_y < self.y or card_y > self.y + self.height - 40:
                y_offset += card_height + 10
                continue
            
            card_rect = pygame.Rect(self.x + 10, card_y, self.width - 20, card_height)
            if card_rect.collidepoint(mouse_x, mouse_y):
                # Toggle detail view for this snippet
                if self.show_detail and self.detail_snippet == snippet:
                    self.show_detail = False
                    self.detail_snippet = None
                else:
                    self.show_detail = True
                    self.detail_snippet = snippet
                    self.selected_index = i
                return
            
            y_offset += card_height + 10
    
    def _draw_detail_panel(self, screen: pygame.Surface):
        """Draw detail panel for selected snippet.
        
        Args:
            screen: Surface to draw on
        """
        # Panel dimensions (right side of screen)
        panel_width = 500
        panel_height = 700
        panel_x = screen.get_width() - panel_width - 50
        panel_y = 100
        
        # Semi-transparent background
        detail_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        detail_surface.fill((15, 15, 25, 250))
        pygame.draw.rect(detail_surface, (100, 150, 200), (0, 0, panel_width, panel_height), 3, border_radius=12)
        
        # Header with icon
        header_height = 80
        pygame.draw.rect(detail_surface, (30, 50, 70), (0, 0, panel_width, header_height), border_radius=12)
        
        # Large icon
        icon_font = pygame.font.Font(FONT_UI_PATH, 48)
        icon_text = icon_font.render(self.detail_snippet.icon, True, (255, 255, 255))
        detail_surface.blit(icon_text, (20, 15))
        
        # Title
        title_text = self.font_title.render(self.detail_snippet.name, True, (255, 255, 255))
        detail_surface.blit(title_text, (90, 25))
        
        # Close button hint
        close_hint = self.font_code.render("[Click again to close]", True, (150, 150, 150))
        detail_surface.blit(close_hint, (panel_width - 180, 55))
        
        # Description section
        y_pos = header_height + 20
        desc_label = self.font_snippet.render("Description:", True, (150, 200, 255))
        detail_surface.blit(desc_label, (20, y_pos))
        y_pos += 30
        
        # Wrap description text
        words = self.detail_snippet.description.split()
        lines = []
        current_line = ""
        for word in words:
            test_line = current_line + word + " "
            if self.font_code.size(test_line)[0] < panel_width - 40:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word + " "
        if current_line:
            lines.append(current_line)
        
        for line in lines[:5]:  # Max 5 lines
            line_text = self.font_code.render(line.strip(), True, (200, 200, 200))
            detail_surface.blit(line_text, (20, y_pos))
            y_pos += 22
        
        y_pos += 20
        
        # Code section
        code_label = self.font_snippet.render("Code:", True, (150, 200, 255))
        detail_surface.blit(code_label, (20, y_pos))
        y_pos += 30
        
        # Code box background
        code_box_height = min(400, panel_height - y_pos - 80)
        pygame.draw.rect(detail_surface, (10, 10, 15), (10, y_pos, panel_width - 20, code_box_height), border_radius=8)
        pygame.draw.rect(detail_surface, (50, 100, 150), (10, y_pos, panel_width - 20, code_box_height), 2, border_radius=8)
        
        # Code text
        code_lines = self.detail_snippet.code.split('\n')
        code_y = y_pos + 10
        for i, code_line in enumerate(code_lines[:20]):  # Max 20 lines
            if code_y > y_pos + code_box_height - 20:
                # Add "..." if truncated
                more_text = self.font_code.render("... (more lines)", True, (150, 150, 150))
                detail_surface.blit(more_text, (20, code_y))
                break
            
            # Truncate long lines
            display_line = code_line[:70] + "..." if len(code_line) > 70 else code_line
            code_text = self.font_code.render(display_line, True, (100, 200, 150))
            detail_surface.blit(code_text, (20, code_y))
            code_y += 18
        
        # Category tag at bottom
        tag_y = panel_height - 50
        category_text = self.font_snippet.render(f"Category: {self.detail_snippet.category}", True, (100, 150, 200))
        detail_surface.blit(category_text, (20, tag_y))
        
        # Level/Puzzle info
        info_text = self.font_code.render(f"Level {self.detail_snippet.level} • Puzzle {self.detail_snippet.puzzle_id}", 
                                          True, (150, 150, 150))
        detail_surface.blit(info_text, (20, tag_y + 25))
        
        # Blit detail panel to screen
        screen.blit(detail_surface, (panel_x, panel_y))


class DragDropWorkspace:
    """Workspace for assembling code snippets via drag-and-drop."""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        """Initialize the workspace.
        
        Args:
            x: X position
            y: Y position
            width: Workspace width
            height: Workspace height
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.visible = False
        
        # Slots for snippets
        self.slots = []  # List of {"name": str, "snippet": CodeSnippet or None, "rect": pygame.Rect}
        self.dragging_snippet = None
        self.drag_offset = (0, 0)
        
        # Available snippets (player can drag from these)
        self.available_snippets = []  # List of {"snippet": CodeSnippet, "rect": pygame.Rect}
        
        # Error feedback system
        self.error_message = ""
        self.error_timer = 0
        self.error_duration = 240  # frames (4 seconds)
        
        try:
            self.font_title = pygame.font.SysFont('segoeui,arial,helvetica', 28, bold=True)
            self.font_slot = pygame.font.SysFont('segoeui,arial,helvetica', 18)
            self.font_code = pygame.font.Font(FONT_CODE_PATH, 14)
        except:
            self.font_title = pygame.font.SysFont('arial', 28, bold=True)
            self.font_slot = pygame.font.SysFont('arial', 18)
            self.font_code = pygame.font.Font(None, 14)
        
        # Emoji font for special characters
        self.font_emoji = pygame.font.SysFont('segoeuiemoji,applegothic,notocoloremoji', 24)
        
        # Colors
        self.bg_color = (25, 25, 35, 250)
        self.slot_empty_color = (40, 50, 60)
        self.slot_filled_color = (50, 80, 60)
        self.slot_hover_color = (60, 90, 70)
        self.snippet_color = (70, 110, 90)
        self.border_color = (100, 150, 200)
        self.text_color = (220, 220, 220)
        
        # Button rects (initialized here, set properly in draw())
        self.play_button_rect = None
        self.help_button_rect = None
        self.hint_button_rect = None
    
    def setup_puzzle(self, title: str, slot_names: list, available_snippets: list, puzzle_description: str = "", hint_text: str = ""):
        """Setup the workspace for a specific puzzle.
        
        Args:
            title: Title of the puzzle
            slot_names: List of (line, slot_ids) tuples from template
            available_snippets: List of keyword strings player can use
            puzzle_description: Description of what the puzzle teaches
            hint_text: Hint text for the puzzle
        """
        self.puzzle_title = title
        self.puzzle_description = puzzle_description
        self.hint_text = hint_text
        self.show_help = False
        self.slot_template = slot_names  # Store the full template
        self.filled_slots = {}  # Map slot_name -> keyword
        self.keyword_chips = []  # Available keywords to drag
        self.fill_sequence = []  # Track order of filled keywords
        
        # Extract all slot names in order
        self.expected_slots = []
        for line, slots in slot_names:
            self.expected_slots.extend(slots)
        
        # Create keyword chips (dynamically sized and wrapped)
        chip_height = 40
        chip_margin = 10
        padding = 20  # Padding inside chip
        start_x = self.x + 50
        start_y = self.y + 130  # Shifted down for better layout
        max_width = self.width - 100  # Available width for chips
        
        current_x = start_x
        current_y = start_y
        
        for i, keyword in enumerate(available_snippets):
            # Calculate chip width based on text
            text_width = self.font_code.size(keyword)[0]
            chip_width = text_width + (padding * 2)
            
            # Wrap to next row if needed
            if current_x + chip_width > start_x + max_width:
                current_x = start_x
                current_y += chip_height + chip_margin
            
            chip_rect = pygame.Rect(current_x, current_y, chip_width, chip_height)
            self.keyword_chips.append({
                "keyword": keyword,
                "rect": chip_rect,
                "used": False
            })
            
            current_x += chip_width + chip_margin
        
        self.dragging_keyword = None
        self.drag_offset = (0, 0)
        self.scroll_offset = 0  # Vertical scroll for keywords
        self.max_scroll = max(0, current_y - start_y)  # Total scrollable height
        
        # Help button position
        self.help_button_rect = None  # Will be set during draw
    
    def show(self):
        """Show the workspace."""
        self.visible = True
    
    def hide(self):
        """Hide the workspace."""
        self.visible = False
    
    def scroll_up(self):
        """Scroll keywords up."""
        self.scroll_offset = max(0, self.scroll_offset - 50)
    
    def scroll_down(self):
        """Scroll keywords down."""
        scroll_limit = max(0, self.max_scroll - 100)  # Keep some keywords visible
        self.scroll_offset = min(scroll_limit, self.scroll_offset + 50)
    
    def show_error(self, message: str):
        """Show error message in workspace."""
        self.error_message = message
        self.error_timer = self.error_duration
    
    def update(self):
        """Update workspace state (call every frame)."""
        if self.error_timer > 0:
            self.error_timer -= 1
    
    def handle_mouse_down(self, pos):
        """Handle mouse button down (click keyword to fill or click play button).
        
        Args:
            pos: Mouse position (x, y)
        """
        if not self.visible:
            return None
        
        # Check if clicking play button
        if hasattr(self, 'play_button_rect') and self.play_button_rect and self.play_button_rect.collidepoint(pos):
            return 'execute'  # Signal to execute the solution
        
        # Check if clicking help button
        if self.help_button_rect and self.help_button_rect.collidepoint(pos):
            self.show_help = not self.show_help
            return None
        
        # Check if clicking hint button
        if hasattr(self, 'hint_button_rect') and self.hint_button_rect and self.hint_button_rect.collidepoint(pos):
            return 'hint'  # Signal to generate AI hint
        
        # Check if clicking on a keyword chip (account for scroll offset)
        for chip in self.keyword_chips:
            scrolled_rect = pygame.Rect(chip["rect"].x, chip["rect"].y - self.scroll_offset, 
                                        chip["rect"].width, chip["rect"].height)
            if scrolled_rect.collidepoint(pos):
                # Toggle: if used, remove from slots; if not used, add to next slot
                if chip["used"]:
                    # Find and remove this keyword from filled slots
                    keyword_to_remove = chip["keyword"]
                    slots_to_remove = [k for k, v in self.filled_slots.items() if v == keyword_to_remove]
                    for slot in slots_to_remove:
                        del self.filled_slots[slot]
                        self.fill_sequence.remove(keyword_to_remove)
                    chip["used"] = False
                else:
                    # Fill the next empty slot
                    if len(self.fill_sequence) < len(self.expected_slots):
                        slot_name = self.expected_slots[len(self.fill_sequence)]
                        self.filled_slots[slot_name] = chip["keyword"]
                        self.fill_sequence.append(chip["keyword"])
                        chip["used"] = True
                return None
    
    def handle_mouse_up(self, pos):
        """Handle mouse button up (drop keyword).
        
        Args:
            pos: Mouse position (x, y)
        """
        if not self.visible or not self.dragging_keyword:
            return
        
        # For now, just reset dragging (we'll add slot detection later)
        self.dragging_keyword = None
    
    def is_complete(self) -> bool:
        """Check if all expected slots are filled.
        
        Returns:
            True if all slots have keywords
        """
        # Extract expected slots from template
        expected_slots = []
        for line, slots in self.slot_template:
            if slots:  # If this line has slots
                expected_slots.extend(slots)
        
        return len(self.filled_slots) >= len(expected_slots)
    
    def get_assembled_code(self) -> str:
        """Get the assembled code from filled slots.
        
        Returns:
            Combined code string
        """
        code_parts = []
        for slot in self.slots:
            if slot["snippet"]:
                code_parts.append(f"# {slot['name']}")
                code_parts.append(slot["snippet"].code)
                code_parts.append("")
        return "\n".join(code_parts)
    
    def _tokenize_line(self, line: str) -> list:
        """Tokenize a code line for syntax highlighting.
        
        Args:
            line: Code line to tokenize
            
        Returns:
            List of (token, token_type) tuples
        """
        import re
        
        keywords = {'for', 'in', 'print', 'students', 'attendance', 'def', 'return', 'class', 'if', 'else', 'while', 'append'}
        tokens = []
        
        # Split while preserving operators and strings
        pattern = r'''(\'[^\']*\'|\"[^\"]*\"|[=\[\]()]+|[a-zA-Z_][a-zA-Z0-9_]*|[0-9]+|[.,;:]|[\s]+)'''
        parts = re.findall(pattern, line)
        
        for part in parts:
            if not part:
                continue
            # Check if it's a string
            if part[0] in ('"', "'"):
                tokens.append((part, 'string'))
            # Check if it's a keyword
            elif part in keywords:
                tokens.append((part, 'keyword'))
            # Check if it's an operator
            elif part in ('=', '[', ']', '(', ')', '.', ',', ':', ';'):
                tokens.append((part, 'operator'))
            # Default - identifier or number
            else:
                tokens.append((part, 'default'))
        
        return tokens
    
    def draw(self, screen: pygame.Surface, mouse_pos):
        """Draw the workspace.
        
        Args:
            screen: Surface to draw on
            mouse_pos: Current mouse position
        """
        if not self.visible:
            return
        
        # Dark overlay with subtle pattern effect
        overlay = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
        overlay.fill((0, 0, 10, 220))
        screen.blit(overlay, (0, 0))
        
        # Main workspace panel with game-style gradient
        workspace_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Create layered border effect for depth
        for i in range(3, 0, -1):
            offset = (3 - i) * 2
            border_alpha = 80 + (i * 40)
            inner_rect = (offset, offset, self.width - offset * 2, self.height - offset * 2)
            pygame.draw.rect(workspace_surface, (20 + i * 10, 30 + i * 15, 45 + i * 10, border_alpha), 
                           inner_rect, border_radius=15)
        
        # Outer glow border
        pygame.draw.rect(workspace_surface, (80, 140, 200, 255), (0, 0, self.width, self.height), 4, border_radius=15)
        pygame.draw.rect(workspace_surface, (120, 180, 240, 150), (2, 2, self.width - 4, self.height - 4), 2, border_radius=14)
        
        # Title with emoji
        emoji = self.font_emoji.render("🧩", True, self.text_color)
        workspace_surface.blit(emoji, (20, 20))
        title = self.font_title.render(f" {getattr(self, 'puzzle_title', 'Puzzle')}", True, self.text_color)
        workspace_surface.blit(title, (50, 20))
        
        # Puzzle info/synopsis below title
        puzzle_info = getattr(self, 'puzzle_description', '')
        if puzzle_info:
            info_font = pygame.font.SysFont('segoeui,arial,helvetica', 16)
            # Word wrap the description
            words = puzzle_info.split(' ')
            lines = []
            current_line = ""
            max_width = self.width - 100  # Leave margins
            
            for word in words:
                test_line = current_line + word + " "
                if info_font.size(test_line)[0] <= max_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line.strip())
                    current_line = word + " "
            if current_line:
                lines.append(current_line.strip())
            
            # Render each line of the description (limit to 1-2 lines)
            for i, line in enumerate(lines[:2]):
                info_text = info_font.render(line, True, (150, 200, 220))
                workspace_surface.blit(info_text, (50, 65 + i * 18))
        
        # Play button (top right) - Execute solution - compact for icon only
        play_button_width = 50
        play_button_height = 45
        play_button_x = self.width - play_button_width - 20
        play_button_y = 15
        
        # Check if hovering
        play_button_rect = pygame.Rect(self.x + play_button_x, self.y + play_button_y, 
                                       play_button_width, play_button_height)
        is_hovering_play = play_button_rect.collidepoint(mouse_pos)
        
        # Draw button with hover effect
        button_color = (80, 180, 100) if is_hovering_play else (60, 140, 80)
        border_color = (120, 220, 140) if is_hovering_play else (100, 180, 120)
        
        pygame.draw.rect(workspace_surface, button_color, 
                        (play_button_x, play_button_y, play_button_width, play_button_height), 
                        border_radius=8)
        pygame.draw.rect(workspace_surface, border_color, 
                        (play_button_x, play_button_y, play_button_width, play_button_height), 
                        2, border_radius=8)
        
        # Play icon - use text instead of emoji
        play_text = self.font_code.render("Run", True, (255, 255, 255))
        play_text_rect = play_text.get_rect(center=(play_button_x + play_button_width // 2, play_button_y + play_button_height // 2))
        workspace_surface.blit(play_text, play_text_rect)
        
        # Store button rect for click detection
        self.play_button_rect = play_button_rect
        
        
        # Draw keyword chips at top (with scrolling)
        keyword_area_height = 150  # Visible area for keywords
        
        for chip in self.keyword_chips:
            # Apply scroll offset
            scrolled_y = chip["rect"].y - self.scroll_offset
            local_rect = pygame.Rect(chip["rect"].x - self.x, scrolled_y - self.y,
                                    chip["rect"].width, chip["rect"].height)
            
            # Skip if outside visible area
            if local_rect.y < 115 or local_rect.y > 115 + keyword_area_height:
                continue
            
            # Check if hovering over this chip (account for scroll)
            adjusted_chip_rect = pygame.Rect(chip["rect"].x, scrolled_y, chip["rect"].width, chip["rect"].height)
            is_hovering = adjusted_chip_rect.collidepoint(mouse_pos) and not chip["used"]
            
            # Chip color (grayed out if used, highlighted if hovering)
            if chip["used"]:
                chip_color = (60, 60, 70)
                text_color = (120, 120, 120)
                border_color = (80, 80, 90)
            elif is_hovering:
                chip_color = (90, 140, 190)  # Brighter blue on hover
                text_color = (255, 255, 255)
                border_color = (120, 180, 240)  # Bright border
            else:
                chip_color = (70, 110, 150)
                text_color = (255, 255, 255)
                border_color = self.border_color
            
            pygame.draw.rect(workspace_surface, chip_color, local_rect, border_radius=8)
            pygame.draw.rect(workspace_surface, border_color, local_rect, 2, border_radius=8)
            
            # Keyword text
            keyword_text = self.font_code.render(chip["keyword"], True, text_color)
            text_rect = keyword_text.get_rect(center=(local_rect.centerx, local_rect.centery))
            workspace_surface.blit(keyword_text, text_rect)
        
        # Draw scroll indicators if needed (with text instead of emoji)
        if self.scroll_offset > 0:
            # Can scroll up - show text indicator
            up_text = self.font_code.render("^ more above", True, (150, 200, 255))
            workspace_surface.blit(up_text, (self.width - 140, 115))
        
        if self.scroll_offset < self.max_scroll - 100:
            # Can scroll down - show text indicator
            down_text = self.font_code.render("v more below", True, (150, 200, 255))
            workspace_surface.blit(down_text, (self.width - 140, 250))
        
        # Draw template with fillable slots (with syntax highlighting)
        template_y = 260
        line_height = 35
        
        # Syntax highlighting colors
        keyword_color = (100, 200, 255)  # Blue for keywords
        string_color = (150, 255, 100)   # Green for strings
        operator_color = (255, 150, 150) # Red for operators
        default_color = (180, 220, 180)  # Default color
        
        # Keywords to highlight
        keywords = {'for', 'in', 'print', 'students', 'attendance', 'def', 'return', 'class', 'if', 'else', 'while'}
        
        # Track global slot index across all lines
        global_slot_index = 1
        
        for i, (line_template, slot_names) in enumerate(getattr(self, 'slot_template', [])):
            y_pos = template_y + i * line_height
            
            # Replace SLOT placeholders with filled keywords or ___
            line = line_template
            for slot_name in slot_names:
                placeholder = f"SLOT{global_slot_index}"
                if slot_name in self.filled_slots:
                    keyword = self.filled_slots[slot_name]
                    line = line.replace(placeholder, keyword)
                else:
                    line = line.replace(placeholder, "___")
                global_slot_index += 1
            
            # Tokenize and highlight the line
            x_offset = 50
            tokens = self._tokenize_line(line)
            for token, token_type in tokens:
                # Determine color based on token type
                if token_type == 'keyword':
                    color = keyword_color
                elif token_type == 'string':
                    color = string_color
                elif token_type == 'operator':
                    color = operator_color
                else:
                    color = default_color
                
                token_text = self.font_code.render(token, True, color)
                workspace_surface.blit(token_text, (x_offset, y_pos))
                x_offset += token_text.get_width()
        
        # Help button to view puzzle description (bigger font)
        help_button_y = template_y + len(getattr(self, 'slot_template', [])) * line_height + 15
        help_button_x = 50
        help_font_button = pygame.font.SysFont('segoeui,arial,helvetica', 15, bold=True)
        help_text = help_font_button.render("[?] Puzzle Info", True, (150, 200, 255))
        help_text_rect = help_text.get_rect(topleft=(help_button_x, help_button_y))
        
        # Store button rect for click detection (account for workspace position)
        self.help_button_rect = pygame.Rect(
            self.x + help_button_x, 
            self.y + help_button_y, 
            help_text_rect.width, 
            help_text_rect.height
        )
        
        # Draw help button with hover effect (bigger font)
        # is_hovering_help = self.help_button_rect.collidepoint(mouse_pos)
        # help_color = (200, 230, 255) if is_hovering_help else (150, 200, 255)
        # help_text = help_font_button.render("[?] Puzzle Info", True, help_color)
        # workspace_surface.blit(help_text, (help_button_x, help_button_y))
        
        # Draw help panel if visible (no background/border, just text)
        if getattr(self, 'show_help', False):
            help_panel_y = help_button_y + 35
            help_panel_width = self.width - 100
            
            # Description text - simple wrapped text
            desc = getattr(self, 'puzzle_description', 'No description available.')
            
            # Word wrap the description
            words = desc.split(' ')
            lines = []
            current_line = ""
            max_width = help_panel_width - 30
            
            desc_font = pygame.font.SysFont('segoeui,arial,helvetica', 14)
            
            for word in words:
                test_line = current_line + word + " "
                if desc_font.size(test_line)[0] <= max_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line.strip())
                    current_line = word + " "
            
            if current_line:
                lines.append(current_line.strip())
            
            # Render lines
            for i, line in enumerate(lines[:10]):  # Max 10 lines
                if i * 20 + help_panel_y > self.height - 150:  # Stop if goes too low
                    break
                desc_text = desc_font.render(line, True, (200, 210, 220))
                workspace_surface.blit(desc_text, (65, help_panel_y + i * 20))
        
        # Draw dragging keyword (follows mouse)
        if self.dragging_keyword:
            drag_rect = pygame.Rect(mouse_pos[0] - self.x - self.drag_offset[0], 
                                    mouse_pos[1] - self.y - self.drag_offset[1], 
                                    100, 40)
            pygame.draw.rect(workspace_surface, (100, 150, 200, 230), drag_rect, border_radius=8)
            pygame.draw.rect(workspace_surface, (200, 220, 255), drag_rect, 3, border_radius=8)
            
            drag_text = self.font_code.render(self.dragging_keyword, True, (255, 255, 255))
            text_rect = drag_text.get_rect(center=(drag_rect.centerx, drag_rect.centery))
            workspace_surface.blit(drag_text, text_rect)
        
        # Hints are now shown as toast notifications instead of modal popup
        
        # Output/Error panel at bottom (always visible for feedback)
        output_y = self.height - 180
        output_height = 100
        output_width = self.width - 100
        
        # Panel background
        pygame.draw.rect(workspace_surface, (25, 30, 40), 
                        (50, output_y, output_width, output_height), border_radius=10)
        pygame.draw.rect(workspace_surface, (60, 80, 100), 
                        (50, output_y, output_width, output_height), 2, border_radius=10)
        
        # Output label
        output_label = self.font_code.render("OUTPUT:", True, (150, 170, 190))
        workspace_surface.blit(output_label, (65, output_y + 10))
        
        # Show error message if active (using code font)
        if self.error_timer > 0:
            # Pulsing effect for active errors
            pulse = 0.5 + 0.5 * abs((self.error_timer % 30) - 15) / 15
            
            # Error icon
            error_icon = self.font_emoji.render("❌", True, (255, int(100 * pulse), int(100 * pulse)))
            workspace_surface.blit(error_icon, (65, output_y + 35))
            
            # Error text with wrapping (using code font)
            words = self.error_message.split(' ')
            lines = []
            current_line = ""
            max_width = output_width - 100
            
            for word in words:
                test_line = current_line + word + " "
                if self.font_code.size(test_line)[0] <= max_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line.strip())
                    current_line = word + " "
            if current_line:
                lines.append(current_line.strip())
            
            for i, line in enumerate(lines[:2]):
                error_text = self.font_code.render(line, True, (255, 180, 180))
                workspace_surface.blit(error_text, (105, output_y + 35 + i * 22))
        else:
            # Show ready or waiting message (using code font)
            if self.is_complete():
                ready_text = self.font_code.render("✓ All slots filled. Ready!", True, (150, 220, 150))
                workspace_surface.blit(ready_text, (65, output_y + 45))
            else:
                waiting_text = self.font_code.render("Waiting for input...", True, (120, 130, 140))
                workspace_surface.blit(waiting_text, (65, output_y + 45))
        
        # Error feedback panel (if active) - REMOVED, now using output panel
        # Completion status - REMOVED, now using output panel
        
        # Ask Alex button (bottom right, for hints)
        hint_button_y = self.height - 70
        hint_button_x = self.width - 140
        hint_button_rect = pygame.Rect(hint_button_x, hint_button_y, 120, 30)
        self.hint_button_rect = pygame.Rect(
            self.x + hint_button_x,
            self.y + hint_button_y,
            120, 30
        )
        
        # Check if hovering hint button
        is_hovering_hint = self.hint_button_rect.collidepoint(mouse_pos)
        hint_color = (200, 230, 255) if is_hovering_hint else (150, 200, 255)
        
        pygame.draw.rect(workspace_surface, (40, 60, 80), hint_button_rect, border_radius=6)
        pygame.draw.rect(workspace_surface, hint_color, hint_button_rect, 2, border_radius=6)
        
        hint_button_text = self.font_code.render("Ask Alex", True, hint_color)
        hint_text_rect = hint_button_text.get_rect(center=(hint_button_x + 60, hint_button_y + 15))
        workspace_surface.blit(hint_button_text, hint_text_rect)
        
        # Close instruction
        close_text = self.font_code.render("[ESC] Close  [ENTER] Execute Solution", True, (150, 150, 150))
        workspace_surface.blit(close_text, (20, self.height - 30))
        
        # Blit to screen
        screen.blit(workspace_surface, (self.x, self.y))
