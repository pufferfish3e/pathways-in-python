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
        self.player_pos = (width // 2, height // 2)  # Now in pixels, not grid
        self.player_radius = 12
        self.player_direction = 'front'  # front, left, right
        self.player_walk_frame = 0  # Animation frame
        self.npcs = []  # List of (x, y, name, direction) - x,y can be pixels now
        self.npc_radius = 15
        
        # Load player sprites (default to MALE, can be configured)
        self.player_sprites = self._load_player_sprites('MALE')
        self.alex_sprites = self._load_alex_sprites()
        
        # Load room background based on room name
        self.bg_image = self._load_room_background(room_name)
        
        # Load object sprites
        self.object_sprites = self._load_object_sprites()
    
    def _load_player_sprites(self, gender='MALE'):
        """Load player sprite images."""
        sprites = {
            'front': None,
            'left': [],
            'right': []
        }
        
        base_path = f'assets/Character/Player/{gender}'
        
        try:
            # Load front sprite
            sprites['front'] = pygame.image.load(f'{base_path}/front.png')
            sprites['front'] = pygame.transform.scale(sprites['front'], (32, 32))
            
            # Load walking animations
            for i in range(1, 5):
                left = pygame.image.load(f'{base_path}/left{i}.png')
                sprites['left'].append(pygame.transform.scale(left, (32, 32)))
                
                right = pygame.image.load(f'{base_path}/right{i}.png')
                sprites['right'].append(pygame.transform.scale(right, (32, 32)))
        except (pygame.error, FileNotFoundError) as e:
            print(f"Warning: Could not load player sprites: {e}")
        
        return sprites
    
    def _load_alex_sprites(self):
        """Load Alex (LLM) sprite images."""
        sprites = {
            'front': None,
            'left': None,
            'right': None
        }
        
        base_path = 'assets/Character/LLM'
        
        try:
            sprites['front'] = pygame.image.load(f'{base_path}/LLM FRIEND CHARACTER.png')
            sprites['front'] = pygame.transform.scale(sprites['front'], (32, 32))
            
            sprites['left'] = pygame.image.load(f'{base_path}/LLM FRIEND CHARACTER (LEFT).png')
            sprites['left'] = pygame.transform.scale(sprites['left'], (32, 32))
            
            sprites['right'] = pygame.image.load(f'{base_path}/LLM FRIEND CHARACTER (RIGHT).png')
            sprites['right'] = pygame.transform.scale(sprites['right'], (32, 32))
        except (pygame.error, FileNotFoundError) as e:
            print(f"Warning: Could not load Alex sprites: {e}")
        
        return sprites
    
    def _load_room_background(self, room_name: str):
        """Load background image based on room name."""
        bg_map = {
            'LIBRARY': 'assets/floor/library floor.png',
            'DETENTION HALL': 'assets/floor/detention hall.png',
            'COMPUTER LAB': 'assets/floor/Computer Lab.png',
            'MUSIC ROOM': 'assets/floor/Music Room.png',
            'CHEMISTRY LAB': 'assets/floor/The Science (Chemistry) Lab.png'
        }
        
        bg_path = bg_map.get(room_name)
        if bg_path:
            try:
                bg_image = pygame.image.load(bg_path)
                return pygame.transform.scale(bg_image, (self.width, self.height))
            except (pygame.error, FileNotFoundError) as e:
                print(f"Warning: Could not load room background '{bg_path}': {e}")
        
        return None
    
    def _load_object_sprites(self):
        """Load object sprites for rooms."""
        sprites = {}
        
        # Library objects
        library_objects = [
            ('📚 Bookshelf', 'assets/Puzzles/Library/enchanted bookshelf.png', (64, 80)),
            ('🗂️ Card Catalog', 'assets/Puzzles/Library/The Card Catalog Cabinet.png', (64, 64)),
            ('📖 Podium', 'assets/Puzzles/Library/The Head Librarian\'s Podium.png', (64, 64)),
            ('🛒 Return Cart', 'assets/Puzzles/Library/The Return Cart.png', (64, 64))
        ]
        
        for obj_name, path, size in library_objects:
            try:
                sprite = pygame.image.load(path)
                sprites[obj_name] = pygame.transform.scale(sprite, size)
            except (pygame.error, FileNotFoundError) as e:
                print(f"Warning: Could not load object sprite '{obj_name}': {e}")
        
        # Chemistry Lab objects
        chemistry_objects = [
            ('The Laser Microscope', 'assets/Puzzles/Science (Chemistry) Lab/The Laser Microscope.png', (64, 64)),
            ('The Alchemical Mixing Station', 'assets/Puzzles/Science (Chemistry) Lab/The Alchemical Mixing Station.png', (80, 80)),
            ('The Gas Control Valve', 'assets/Puzzles/Science (Chemistry) Lab/The Gas Control Valve.png', (64, 64)),
            ('The Bio-Containment Tank', 'assets/Puzzles/Science (Chemistry) Lab/The Bio-Containment Tank.png', (64, 80))
        ]
        
        for obj_name, path, size in chemistry_objects:
            try:
                sprite = pygame.image.load(path)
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
        font = pygame.font.Font(None, FONT_SIZE_ROOM_TITLE)
        title = font.render(self.room_name, True, (100, 150, 255))
        screen.blit(title, (self.x + 10, self.y + 10))
        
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
                symbol = "✅"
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
    
    def _wrap_text(self, text: str) -> list[str]:
        """Wrap text to fit within max width.
        
        Returns:
            List of wrapped lines
        """
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            text_surface = self.font.render(test_line, True, self.text_color)
            
            if text_surface.get_width() <= self.max_width - self.padding * 2:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines if lines else [""]
    
    def draw(self, screen: pygame.Surface, x: int, y: int, anchor: str = "bottom"):
        """Draw the speech bubble at specified position.
        
        Args:
            screen: Pygame surface to draw on
            x: X position (center for top/bottom, left edge for top-left)
            y: Y position (anchor point - top, bottom, or top-left)
            anchor: 'top', 'bottom', or 'top-left'
        """
        if not self.visible or not self.text:
            return
        
        # Wrap text into lines
        lines = self._wrap_text(self.text)
        
        # Calculate bubble dimensions
        bubble_height = len(lines) * self.line_spacing + self.padding * 2
        bubble_width = self.max_width
        
        # Calculate bubble position based on anchor
        if anchor == "top-left":
            # Position at exact x, y (no centering, no tail)
            bubble_x = x
            bubble_y = y
            draw_tail = False
        elif anchor == "bottom":
            bubble_y = y - bubble_height - 10  # 10px gap above anchor
            bubble_x = x - bubble_width // 2
            draw_tail = True
        else:  # "top"
            bubble_y = y + 10  # 10px gap below anchor
            bubble_x = x - bubble_width // 2
            draw_tail = True
        
        # Create semi-transparent surface for bubble
        bubble_surface = pygame.Surface((bubble_width, bubble_height), pygame.SRCALPHA)
        
        # Draw rounded rectangle background
        pygame.draw.rect(bubble_surface, self.bg_color, 
                        (0, 0, bubble_width, bubble_height), border_radius=10)
        pygame.draw.rect(bubble_surface, self.border_color, 
                        (0, 0, bubble_width, bubble_height), width=2, border_radius=10)
        
        # Draw text lines
        for i, line in enumerate(lines):
            text_surface = self.font.render(line, True, self.text_color)
            text_x = self.padding
            text_y = self.padding + i * self.line_spacing
            bubble_surface.blit(text_surface, (text_x, text_y))
        
        # Draw pointer/tail (small triangle pointing to speaker) - only if not top-left
        if draw_tail:
            tail_points = []
            if anchor == "bottom":
                # Tail points down
                tail_points = [
                    (bubble_width // 2 - 10, bubble_height),
                    (bubble_width // 2, bubble_height + 10),
                    (bubble_width // 2 + 10, bubble_height)
                ]
            else:
                # Tail points up
                tail_points = [
                    (bubble_width // 2 - 10, 0),
                    (bubble_width // 2, -10),
                    (bubble_width // 2 + 10, 0)
                ]
            
            pygame.draw.polygon(bubble_surface, self.bg_color, tail_points)
            pygame.draw.lines(bubble_surface, self.border_color, False, tail_points, 2)
        
        # Blit bubble to screen
        screen.blit(bubble_surface, (bubble_x, bubble_y))

