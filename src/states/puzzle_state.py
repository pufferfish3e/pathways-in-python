"""Puzzle state for displaying and solving puzzles in-game."""

from cmath import rect
import os
import pygame
import threading
from typing import List
from .base_state import BaseState
from ..puzzle_ui import CodeEditor, PuzzleConsole, GameRoomRenderer, LockDisplay, SpeechBubble, SnippetInventoryUI, DragDropWorkspace
from ..constants import *
from ..puzzles import (
    Puzzle1CursedCleanup,
    Puzzle1AAttendance, Puzzle1BLoopCounter, Puzzle1CConditional,
    Puzzle1DAccumulator, Puzzle1EFinalChallenge,
    Puzzle2ABookSorting, Puzzle2BCandleLighting, Puzzle2CBookshelf, 
    Puzzle2DCardCatalog, Puzzle2EMasterArchive,
    Puzzle3AContamination
)
from ..llm_integration import LLMPuzzleAssistant
from ..snippet_system import SnippetInventory, SnippetLibrary, CollectibleSnippet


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
        
        # Get player character choice
        player_character = game_app.save_manager.get_player_character()
        
        # UI Components
        # Room takes full screen when terminal is hidden
        self.room_renderer = GameRoomRenderer(0, 0, 1200, 900, puzzle.room, player_character)
        # Terminals (positioned to fit modular workspace at 150, 50)
        # Using a more compact layout to maximize code space
        self.code_editor = CodeEditor(150 + 30, 50 + 80, 900 - 60, 480)
        self.console = PuzzleConsole(150 + 30, 50 + 580, 900 - 60, 180)
        
        # Modern Styling for Consistency
        self.code_editor.bg_image = None
        self.code_editor.bg_color = (15, 15, 25)
        self.code_editor.text_color = (200, 230, 255)
        self.code_editor.line_num_color = (80, 120, 180)
        
        self.console.bg_color = (10, 15, 20)
        self.console.text_color = (150, 220, 150)
        
        self.locks = LockDisplay(50, 30, 3)
        self.speech_bubble = SpeechBubble(max_width=450) # Wider for bottom-right UI
        # Load Alex avatar
        try:
            self.alex_avatar = pygame.image.load("assets/Character/LLM/LLM_friend.png").convert_alpha()
        except Exception as e:
            print(f"Error loading Alex avatar: {e}")
            self.alex_avatar = None
        self.toast_message = None  # Toast notification system
        self.toast_timer = 0
        self.toast_duration = 120  # frames (~2 seconds)
        
        # New: Snippet collection system
        self.snippet_inventory = SnippetInventory()
        self.snippet_library = SnippetLibrary()
        self.snippet_ui = SnippetInventoryUI(150, 50, 900, 800)
        self.drag_workspace = DragDropWorkspace(150, 50, 900, 800)
        self.collectibles = []  # List of keyword collectibles in the world
        self.collected_keywords = set()  # Set of collected keyword IDs for current puzzle
        self.current_puzzle_keywords = []  # Keywords user has collected for solving
        
        # Load placeholder image for collectibles
        self.collectible_placeholder = self._load_collectible_placeholder()
        
        # Setup room
        self._setup_room()
        
        # Display buggy code
        self.code_editor.set_code(puzzle.get_buggy_code())
        
        # Fonts
        self.font_title = pygame.font.Font(FONT_PATH, 32)
        self.font_small = pygame.font.SysFont('segoeui,arial,helvetica', 20)
        self.font_synopsis = pygame.font.SysFont('segoeui,arial,helvetica', 16) 
        self.font_instructions = pygame.font.SysFont('segoeui,arial,helvetica', 18)
        try:
            self.font_emoji = pygame.font.SysFont('segoeuiemoji,applegothic,notocoloremoji', 20)
        except:
            # Fallback to regular font if emoji font fails
            self.font_emoji = pygame.font.SysFont('segoeui,arial,helvetica', 20)
        
        # State tracking
        self.puzzle_solved = False
        self.show_hint = False
        self.hint_text = ""  # Cached hint text
        self.hint_loading = False  # Is hint being generated
        self.hint_count = 0  # Number of hints requested for current puzzle
        self.animation_timer = 0
        self.cursor_blink_time = 0
        
        # Initialize LLM assistant for AI hints
        self.llm_assistant = LLMPuzzleAssistant()
        
        # ============================================================================
        # CUSTOMIZE AI HINT PROMPTS HERE
        # ============================================================================
        # Uncomment and modify to customize how Alex responds:
        # 
        # self.llm_assistant.set_hint_system_prompt(
        #     "You are Alex, a [YOUR STYLE HERE] Python teaching assistant..."
        # )
        # 
        # self.llm_assistant.set_hint_user_prompt_template(
        #     \"\"\"[YOUR TEMPLATE HERE]
        #     {context}
        #     Provide a {hint_level} hint...
        #     \"\"\"
        # )
        # 
        # See examples_custom_prompts.py for more examples!
        # ============================================================================
        
        self._initialize_ai_hints()
        
        # Terminal visibility and interaction
        self.terminal_visible = False
        self.terminal_alpha = 0  # For fade effect (0-255)
        self.fade_speed = 15  # Alpha change per frame
        
        # Terminal Workspace button rects (positioned to match actual visual layout)
        ws_x, ws_y = 150, 50
        self.terminal_run_button_rect = pygame.Rect(ws_x + 900 - 70, ws_y + 15, 60, 45)
        
        self.haunted_terminal_loaded = False  # Track terminal init for custom haunted checkpoint
        self.haunted_terminal_closed = False  # Allow player to close terminal during checkpoint 5
        self.haunted_run_button_rect = None
        self.haunted_close_button_rect = None
        self.haunted_hint_button_rect = None
        self.haunted_open_button_rect = None
        self.current_interactable = None  # Object player can interact with
        self.interaction_distance = 50  # pixels
        
        # Confirmation dialog
        self.show_exit_confirm = False
        self.confirm_dialog_image = self._load_ui_asset('dialog.png', (400, 200))
        
        # Object-to-puzzle mapping
        self.object_puzzle_map = {
            # Level 1: Detention Hall
            "🔐 Digital Keypad": "1A",
            " Digital Keypad": "1A",
            "💻 Terminal": "1B",
            "🗄️ Cabinet": "1C",
            "📚 Desk": "1D",
            "🚪 Locked Door": "1E",
            "Graffiti-Covered Chalkboard": "1_CLEANUP",
            
            # Level 2: Library
            "📚 Bookshelf": "2A",
            "🕯️ Candelabra": "2B",
            "📖 Reading Table": "2C",
            "🗂️ Card Catalog": "2D",
            "🚪 Master Archive": "2E",
            # Level 3: Chemistry Lab
            "🧪 Chemical Station": "3A",
        }
        
        # Room puzzle definitions
        self.room_puzzles = {
            "LIBRARY": ["2A"],
            "DETENTION HALL": ["1_CLEANUP"],
            "CHEMISTRY LAB": ["3A"],
        }
        
        # Track edited code per object
        self.object_code_states = {}  # {object_name: edited_code_string}
        self.current_puzzle_id = None
        
        # Multi-puzzle room flow tracking
        self.solved_puzzles = set()  # Puzzles solved in current session
        self.room_complete = False
        self.exit_door_unlocked = False
        self.show_completion_message = False
        self.completion_timer = 0
        self.completion_duration = 180  # 3 seconds

        # Full-screen level complete page
        self.level_complete_page_active = False
        self.level_complete_level_num = 1
        
        # Success explanation panel
        self.show_success_explanation = False
        self.success_explanation_text = ""
        self.success_explanation_timer = 0
        self.success_explanation_duration = 300  # 5 seconds
        
        # Objective tracker
        self.objective_text = ""
        self.objective_progress = 0
        self.objective_total = 0
        
        # Load solved puzzles from save
        self._load_room_progress()
        
        # Player movement tracking (pixel-based, fluid movement)
        self.player_speed = 3.0  # pixels per frame
        
        # Alex following mechanic
        self.alex_npc_index = 0  # Index of Alex in the NPCs list
        self.alex_follow_speed = 0.08  # Interpolation factor (0.0-1.0, lower = smoother/slower)
        
        # Level intro tracking
        self.intro_timer = 0
        self.intro_duration = 3000  # 3 seconds
        self.intro_active = True
        
        # Focus management
        self.focused_area = "room"  # "room" or "editor" (only editor when terminal visible)
        
        # Hint button (positioned when terminal is visible)
        self.hint_button_rect = None
        self.hint_button_hover = False
    
    def _initialize_ai_hints(self):
        """Initialize AI model for hints. Try Azure OpenAI first, then others."""
        import os
        
        print("\n" + "="*50)
        print("Initializing AI Hints System")
        print("="*50)
        
        # Try Azure OpenAI first (user's setup)
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")
        
        print(f"Azure OpenAI Endpoint: {'SET' if endpoint else 'NOT SET'}")
        print(f"Azure OpenAI API Key: {'SET' if api_key else 'NOT SET'}")
        print(f"Azure OpenAI Deployment: {deployment if deployment else 'NOT SET'}")
        
        if all([endpoint, api_key, deployment]):
            print("\n🔄 Attempting to initialize Azure OpenAI...")
            try:
                self.llm_assistant.setup_azure_openai()
                print("✅ AI hints enabled with Azure OpenAI")
                print("="*50 + "\n")
                return
            except Exception as e:
                print(f"❌ Azure OpenAI initialization failed:")
                print(f"   Error type: {type(e).__name__}")
                print(f"   Error message: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("⏭️  Skipping Azure OpenAI (credentials not complete)")
        
        # Try to initialize Grok (xAI)
        if os.getenv("XAI_API_KEY"):
            print("\n🔄 Attempting to initialize Grok (xAI)...")
            try:
                self.llm_assistant.setup_grok()
                print("✅ AI hints enabled with Grok")
                print("="*50 + "\n")
                return
            except Exception as e:
                print(f"❌ Grok initialization failed: {e}")
        
        # Fallback to Groq (free, fast)
        if os.getenv("GROQ_API_KEY"):
            print("\n🔄 Attempting to initialize Groq...")
            try:
                self.llm_assistant.setup_groq()
                print("✅ AI hints enabled with Groq")
                print("="*50 + "\n")
                return
            except Exception as e:
                print(f"❌ Groq initialization failed: {e}")
        
        # Fallback to OpenAI
        if os.getenv("OPENAI_API_KEY"):
            print("\n🔄 Attempting to initialize OpenAI...")
            try:
                self.llm_assistant.setup_openai()
                print("✅ AI hints enabled with OpenAI")
                print("="*50 + "\n")
                return
            except Exception as e:
                print(f"❌ OpenAI initialization failed: {e}")
        
        print("\n⚠️  No AI providers configured successfully.")
        print("ℹ️  Hints will use static fallbacks.")
        print("ℹ️  Set AZURE_OPENAI_* vars to enable AI hints.")
        print("="*50 + "\n")
    
    def _load_room_progress(self):
        """Load puzzle completion progress for current room from save."""
        required_puzzles = self.room_puzzles.get(self.puzzle.room, [])
        
        for puzzle_id in required_puzzles:
            if self.game_app.save_manager.is_puzzle_solved(puzzle_id):
                self.solved_puzzles.add(puzzle_id)
        
        # Update locks based on loaded progress
        self._update_locks()
        self._check_room_completion()
    
    def _load_ui_asset(self, filename: str, size: tuple = None):
        """Load UI asset image using absolute path."""
        try:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            asset_path = os.path.join(base_dir, 'assets', 'Character', 'LLM', filename)
            img = pygame.image.load(asset_path)
            if size:
                img = pygame.transform.scale(img, size)
            return img
        except (pygame.error, FileNotFoundError) as e:
            print(f"Warning: Could not load UI asset '{filename}': {e}")
            return None
    
    def _load_collectible_placeholder(self):
        """Load placeholder image for collectibles using absolute path."""
        try:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            asset_path = os.path.join(base_dir, 'assets', 'Puzzles', 'Detention Hall', 'paper.png')
            img = pygame.image.load(asset_path)
            # Scale to a reasonable size (48x48 pixels)
            img = pygame.transform.scale(img, (48, 48))
            return img
        except (pygame.error, FileNotFoundError) as e:
            print(f"Warning: Could not load collectible placeholder: {e}")
            return None
    
    def _setup_room(self):
        """Setup the room layout based on puzzle type."""
        if self.puzzle.room == "DETENTION HALL":
            self._setup_detention_room()
        elif self.puzzle.room == "LIBRARY":
            self._setup_library_room()
        elif self.puzzle.room == "CHEMISTRY LAB":
            self._setup_chemistry_lab()
        else:
            # Default setup
            self._setup_detention_room()
    
    def _setup_chemistry_lab(self):
        """Setup the chemistry lab room layout."""
        # Main station using sprite-compatible name
        self.room_renderer.add_object(2, 2, "🧪 Chemical Station", (50, 200, 100))
        
        # Add NPCs
        self.room_renderer.add_npc(1, 3, "Alex 🤖")
        
        # Set player starting position
        self.room_renderer.set_player_pos(
            self.room_renderer.width // 2, 
            self.room_renderer.height - 100
        )
    
    def _setup_detention_room(self):
        """Setup the detention hall room layout."""
        # Add ONLY the puzzle object for now (simplified for testing)
        # Digital keypad sprite will be loaded and displayed by the room renderer
        # self.room_renderer.add_object(2, 5, "🔐 Digital Keypad", (100, 100, 150))
        self.room_renderer.add_object(2, 0, "Graffiti-Covered Chalkboard", (100, 100, 150))
        
        # Commented out other objects for cleaner testing:
        # self.room_renderer.add_object(4, 2, "🗄️ Cabinet", (80, 80, 80))
        # self.room_renderer.add_object(0, 1, "💻 Terminal", (50, 150, 50))
        # self.room_renderer.add_object(2, 0, "🚪 Locked Door", (150, 100, 50))
        # for i in range(5):
        #     self.room_renderer.add_object(i, 4, "📚 Desk", (100, 80, 60))
        
        # Add NPCs (using grid coordinates)
        self.room_renderer.add_npc(1, 2, "Alex 🤖")
        # Set player starting position (now in pixels - center bottom of room)
        self.room_renderer.set_player_pos(
            self.room_renderer.width // 2, 
            self.room_renderer.height - 100
        )
    
    def _setup_library_room(self):
        """Setup the library room layout with atmospheric elements."""
        from ..constants import LIBRARY_WOOD, LIBRARY_DARK, CANDLELIGHT_AMBER, DUSTY_PURPLE
        
        # Bookshelves along the walls (using sprite-compatible names)
        self.room_renderer.add_object(0, 0, "📚 Bookshelf", LIBRARY_WOOD)
        self.room_renderer.add_object(1, 0, "📚 Bookshelf", LIBRARY_WOOD)
        self.room_renderer.add_object(3, 0, "📚 Bookshelf", LIBRARY_WOOD)
        self.room_renderer.add_object(4, 0, "📚 Bookshelf", LIBRARY_WOOD)
        
        # Librarian's podium
        self.room_renderer.add_object(2, 1, "📖 Podium", LIBRARY_WOOD)
        
        # Card catalog
        self.room_renderer.add_object(0, 2, "🗂️ Card Catalog", (90, 70, 50))
        
        # Return cart
        self.room_renderer.add_object(4, 2, "🛒 Return Cart", (120, 90, 60))
        
        # Reading tables (no sprite yet, use rectangles)
        self.room_renderer.add_object(1, 4, "📖 Reading Table", (120, 90, 60))
        self.room_renderer.add_object(3, 4, "📖 Reading Table", (120, 90, 60))
        
        # Master Archive (exit door)
        self.room_renderer.add_object(2, 0, "🚪 Master Archive", LIBRARY_DARK)
        
        # NPCs - Alex studying at table
        self.room_renderer.add_npc(1, 6, "Alex 🤖")
        # Set player starting position (now in pixels - center bottom of room)
        self.room_renderer.set_player_pos(
            self.room_renderer.width // 2,
            self.room_renderer.height - 100
        )
    
    def _spawn_collectibles(self):
        """Spawn collectible keywords for current puzzle."""
        # Clear existing collectibles
        self.collectibles.clear()
        
        # Get keywords from current puzzle
        keywords = self.puzzle.get_keywords()
        if not keywords:
            print(f"⚠️  Puzzle {self.puzzle.puzzle_id} has no keywords (free-coding mode)")
            # Clear objective if no keywords
            self.objective_text = ""
            self.objective_progress = 0
            self.objective_total = 0
            return
        
        # Set objective for keyword collection
        self.objective_text = "Collect code pieces"
        self.objective_progress = len(self.current_puzzle_keywords)
        self.objective_total = len(keywords)
        
        # Define spawn positions using larger grid
        tile_size = self.room_renderer.grid_size
        import random
        
        # Generate random positions across expanded grid (12x8 instead of 5x5)
        available_positions = []
        for gx in range(1, 19):  # Columns 1-10 (avoid edges)
            for gy in range(1, 14):  # Rows 1-6 (avoid edges)
                x = gx * tile_size + tile_size // 2
                y = gy * tile_size + tile_size // 2
                available_positions.append((x, y))
        
        # Shuffle and take positions for each keyword
        random.shuffle(available_positions)
        
        # Create keyword collectibles
        for i, keyword in enumerate(keywords):
            if i < len(available_positions):
                x, y = available_positions[i]
                # Check if already collected (use puzzle ID + keyword as unique ID)
                keyword_id = f"{self.puzzle.puzzle_id}_{keyword}"
                if keyword_id not in self.collected_keywords:
                    collectible = {
                        'keyword': keyword,
                        'x': x,
                        'y': y,
                        'id': keyword_id,
                        'sparkle_timer': random.random() * 6.28,  # Random phase
                        'collection_radius': 50
                    }
                    self.collectibles.append(collectible)
        
        print(f"✨ Spawned {len(self.collectibles)} keywords for puzzle {self.puzzle.puzzle_id}")
    
    def _check_collectible_proximity(self):
        """Check if player is near a keyword collectible."""
        player_x, player_y = self.room_renderer.player_pos
        
        for collectible in self.collectibles[:]:  # Use slice to allow removal during iteration
            distance = ((player_x - collectible['x']) ** 2 + (player_y - collectible['y']) ** 2) ** 0.5
            
            if distance < collectible['collection_radius']:
                # Player is near this collectible
                keys = pygame.key.get_pressed()
                if keys[pygame.K_e]:
                    # Collect the keyword
                    keyword = collectible['keyword']
                    keyword_id = collectible['id']
                    
                    self.collected_keywords.add(keyword_id)
                    self.current_puzzle_keywords.append(keyword)
                    self.collectibles.remove(collectible)
                    
                    # Update objective progress
                    self.objective_progress = len(self.current_puzzle_keywords)
                    
                    # Show toast notification for collected keyword
                    keyword_display = keyword.replace('_', ' ').upper()  # Format keyword name
                    remaining = len(self.puzzle.get_keywords()) - len(self.current_puzzle_keywords)
                    if remaining > 0:
                        self._show_toast(f"✨ You obtained: {keyword_display}! ({remaining} more to collect)", duration=60)
                    else:
                        self._show_toast(f"🎉 All code pieces found! Interact with the puzzle object!", duration=90)
                    
                    return  # Only collect one at a time
    
    def _draw_collectibles(self):
        """Draw keyword collectibles as placeholder objects."""
        import math
        
        player_x, player_y = self.room_renderer.player_pos
        
        for collectible in self.collectibles:
            # Update animation timer
            collectible['sparkle_timer'] += 0.05
            
            # Calculate bobbing animation
            bob_offset = int(5 * math.sin(collectible['sparkle_timer']))
            
            # Draw placeholder image (piano) or rectangle
            if self.collectible_placeholder:
                # Center the image at collectible position with bobbing
                img_rect = self.collectible_placeholder.get_rect()
                img_rect.center = (collectible['x'], collectible['y'] + bob_offset)
                self.screen.blit(self.collectible_placeholder, img_rect)
            else:
                # Fallback: draw simple rectangle
                size = 32
                rect_x = collectible['x'] - size // 2
                rect_y = collectible['y'] - size // 2 + bob_offset
                pygame.draw.rect(self.screen, (100, 150, 200), (rect_x, rect_y, size, size), border_radius=5)
                pygame.draw.rect(self.screen, (150, 200, 255), (rect_x, rect_y, size, size), 2, border_radius=5)
            
            # Check if player is nearby and show prompt (don't reveal keyword)
            distance = ((player_x - collectible['x']) ** 2 + (player_y - collectible['y']) ** 2) ** 0.5
            if distance < collectible['collection_radius']:
                # Draw "Press E to collect" prompt
                prompt_text = self.font_small.render(f"[E] Collect code piece", True, (255, 255, 100))
                # Add background for better readability
                prompt_rect = prompt_text.get_rect(center=(collectible['x'], collectible['y'] - 50))
                bg_rect = prompt_rect.inflate(20, 10)
                pygame.draw.rect(self.screen, (20, 20, 30, 220), bg_rect, border_radius=5)
                pygame.draw.rect(self.screen, (255, 255, 100), bg_rect, 2, border_radius=5)
                self.screen.blit(prompt_text, prompt_rect)

    
    def enter(self):
        """Called when entering this state."""
        pygame.key.stop_text_input()  # Start with text input OFF
        self.intro_timer = 0
        self.current_puzzle_id = self.puzzle.puzzle_id
        
        # Check if intro has been viewed before
        level_intro_id = f"level_{self.puzzle.puzzle_id[0]}_intro"
        if self.game_app.save_manager.has_viewed_cutscene(level_intro_id):
            self.intro_active = False  # Skip intro if already seen
        
        else:
            self.intro_active = True  # Show intro first time

        # Custom puzzle mode: Haunted Library runs as a direct room/state.
        if self.puzzle.mode == "haunted-library":
            self.focused_area = "room"
            self.terminal_visible = False
            self.haunted_terminal_loaded = False
            self.haunted_terminal_closed = False
            self.haunted_run_button_rect = None
            self.haunted_close_button_rect = None
            self.haunted_hint_button_rect = None
            self.haunted_open_button_rect = None
            self.console.set_output("", is_error=False)
            if hasattr(self.puzzle, "start_haunted_library"):
                self.puzzle.start_haunted_library(self.width, self.height, self.llm_assistant)
            return

        # Load saved inventory
        saved_snippet_ids = self.game_app.save_manager.load_inventory()
        for snippet_id in saved_snippet_ids:
            snippet = self.snippet_library.get_snippet(snippet_id)
            if snippet:
                self.snippet_inventory.add_snippet(snippet)
        
        # Spawn collectible snippets for this level
        self._spawn_collectibles()
        
        self.focused_area = "room"  # Start with room focus
        self.terminal_visible = False  # Terminal hidden initially
    
    def exit(self):
        """Called when exiting this state - disable text input and save inventory."""
        pygame.key.stop_text_input()
        
        # Save inventory to persistent storage
        snippet_ids = list(self.snippet_inventory.snippets.keys())
        self.game_app.save_manager.save_inventory(snippet_ids)
    
    def handle_events(self, event):
        """Handle input during puzzle - allows inline code editing."""
        # Level complete page takes over input until dismissed.
        if self.level_complete_page_active:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                self.game_app.change_state(GameStateEnum.LEVEL_SELECT)
            return

        # Handle exit confirmation dialog
        if self.show_exit_confirm:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_y:
                    self.show_exit_confirm = False
                    self.game_app.change_state(GameStateEnum.MENU)
                elif event.key == pygame.K_n or event.key == pygame.K_ESCAPE:
                    self.show_exit_confirm = False
            return
        
        # Skip input during intro
        if self.intro_active:
            return

        if self.puzzle.mode == "haunted-library":
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.show_exit_confirm = True
                return

            # Route terminal-specific controls first (open/close/run/editor input).
            if self._handle_haunted_terminal_event(event):
                return

            if hasattr(self.puzzle, "handle_haunted_event"):
                self.puzzle.handle_haunted_event(event)
            return

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                mouse_x, mouse_y = event.pos
                
                # Check Speech Bubble close button (highest priority)
                if self.speech_bubble.visible and hasattr(self.speech_bubble, 'close_button_rect'):
                    if self.speech_bubble.close_button_rect.collidepoint(mouse_x, mouse_y):
                        print(f"[UI] Speech bubble close button clicked")
                        self.speech_bubble.hide()
                        return
                
                # Handle drag-drop workspace (higher priority)
                if self.drag_workspace.visible:
                    result = self.drag_workspace.handle_mouse_down((mouse_x, mouse_y))
                    print(f"[UI] Workspace click result: {result}")  # Debug log
                    if result == 'execute':
                        # Play button clicked - validate solution
                        self._validate_drag_drop_solution()
                    elif result == 'hint':
                        # Hint button clicked - generate AI hint as toast
                        print(f"[ASK ALEX] Button pressed! current_puzzle_id={self.current_puzzle_id}, hint_count={self.hint_count}")  # Debug log
                        if self.current_puzzle_id:
                            self.hint_count += 1  # Increment hint counter
                            print(f"[ASK ALEX] Generating hint (attempt #{self.hint_count})")  # Debug log
                            self._generate_workspace_hint()
                        else:
                            print(f"[ASK ALEX] ERROR: No puzzle selected!")  # Debug log
                    return
                
                # Handle inventory UI clicks
                if self.snippet_ui.visible:
                    self.snippet_ui.handle_click((mouse_x, mouse_y), self.snippet_inventory)
                    return
                
                # Check Terminal Workspace buttons (only if terminal visible)
                if self.terminal_visible:
                    print(f"[HINT DEBUG] Terminal is visible, checking buttons...")
                    print(f"[HINT DEBUG] Run button rect: {self.terminal_run_button_rect}")
                    
                    # Check Run Button click
                    if self.terminal_run_button_rect.collidepoint(mouse_x, mouse_y):
                        print(f"[HINT DEBUG] Run button clicked!")
                        self._try_submit_code()
                        return
                        
                    # Check Hint Button click (the one next to code editor)
                    if self.hint_button_rect and self.hint_button_rect.collidepoint(mouse_x, mouse_y):
                        print(f"[HINT DEBUG] 🎯 AI HINT BUTTON CLICKED!")
                        print(f"[HINT DEBUG] current_puzzle_id: {self.current_puzzle_id}")
                        print(f"[HINT DEBUG] hint_count: {self.hint_count}")
                        
                        if self.current_puzzle_id:
                            print(f"[HINT DEBUG] ✅ Puzzle ID exists, generating hint...")
                            print(f"[HINT DEBUG] Calling _generate_ai_hint() to show Alex's speech bubble")
                            self.hint_count += 1
                            self._generate_ai_hint()
                        else:
                            print(f"[HINT DEBUG] ❌ ERROR: No current_puzzle_id!")
                        return

                # Check which area was clicked to set focus
                if (self.code_editor.x <= mouse_x <= self.code_editor.x + self.code_editor.width and
                    self.code_editor.y <= mouse_y <= self.code_editor.y + self.code_editor.height):
                    # Clicked on code editor
                    self.focused_area = "editor"
                    
                    # Calculate which line was clicked
                    padding_top = 20 # Updated padding for new UI
                    line_height = 25 # Tighter line height for the new look
                    start_y = self.code_editor.y + padding_top
                    relative_y = mouse_y - start_y
                    visible_row = relative_y // line_height
                    clicked_line = self.code_editor.view_top_line + visible_row
                    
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
                        if hasattr(self.code_editor, "ensure_cursor_visible"):
                            self.code_editor.ensure_cursor_visible()
                elif (
                    self.terminal_visible
                    and self.console.x <= mouse_x <= self.console.x + self.console.width
                    and self.console.y <= mouse_y <= self.console.y + self.console.height
                ):
                    # Clicked on console area
                    self.focused_area = "console"
                
                elif (self.room_renderer.x <= mouse_x <= self.room_renderer.x + self.room_renderer.width and
                      self.room_renderer.y <= mouse_y <= self.room_renderer.y + self.room_renderer.height):
                    # Clicked on room
                    self.focused_area = "room"
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:  # Left click release
                if self.drag_workspace.visible:
                    self.drag_workspace.handle_mouse_up(event.pos)
        
        # Track mouse hover for hint button
        if event.type == pygame.MOUSEMOTION:
            if self.hint_button_rect:
                self.hint_button_hover = self.hint_button_rect.collidepoint(event.pos)
        
        elif event.type == pygame.TEXTINPUT:
            # Handle text input only when editor is focused
            if self.focused_area == "editor" and event.text:
                current_line = self.code_editor.edited_lines.get(self.code_editor.cursor_line, self.code_editor.code_lines[self.code_editor.cursor_line])
                new_line = current_line[:self.code_editor.cursor_pos] + event.text + current_line[self.code_editor.cursor_pos:]
                self.code_editor.edit_line(self.code_editor.cursor_line, new_line)
                self.code_editor.cursor_pos += len(event.text)
        elif event.type == pygame.KEYDOWN:
            mods = pygame.key.get_mods()
            if event.key == pygame.K_ESCAPE:
                # Close workspace if visible, otherwise show exit confirmation
                if self.drag_workspace.visible:
                    self.drag_workspace.hide()
                    self.focused_area = "room"
                else:
                    # Show confirmation dialog
                    self.show_exit_confirm = True
            elif (
                self.terminal_visible
                and self.focused_area == "editor"
                and event.key == pygame.K_v
                and (mods & pygame.KMOD_CTRL)
            ):
                # Paste from clipboard into terminal editor (supports multiline/indentation)
                self._editor_paste_from_clipboard()
            elif event.key == pygame.K_F5:
                # Validate drag-drop solution or submit code
                if self.drag_workspace.visible and self.focused_area == "workspace":
                    self._validate_drag_drop_solution()
                elif self.terminal_visible:  # Only submit if terminal is visible
                    self._try_submit_code()
            elif event.key == pygame.K_UP and self.drag_workspace.visible and self.focused_area == "workspace":
                # Scroll keywords up in workspace
                self.drag_workspace.scroll_up()
            elif event.key == pygame.K_DOWN and self.drag_workspace.visible and self.focused_area == "workspace":
                # Scroll keywords down in workspace
                self.drag_workspace.scroll_down()
            elif self.terminal_visible and event.key in (pygame.K_UP, pygame.K_DOWN):
                # Terminal output paging (works while focus is editor or console)
                line_height = self.console.font_mono.get_height() + 4
                max_lines_visible = max(1, (self.console.height - 60) // line_height)
                wrapped_output_lines = self.console._wrap_text(self.console.output_text, self.console.width - 40)
                max_scroll = max(0, len(wrapped_output_lines) - max_lines_visible)

                if event.key == pygame.K_UP:
                    self.console.scroll_up(page_size=max_lines_visible)
                else:
                    self.console.scroll_down(max_scroll=max_scroll, page_size=max_lines_visible)
            elif self.terminal_visible and self.focused_area == "editor" and event.key == pygame.K_RETURN:
                # Enter inserts a newline in terminal editor (no longer submits)
                self._editor_insert_newline()
            elif event.key == pygame.K_e:
                # Interaction key - only when in room mode (not editing)
                if self.focused_area == "room":
                    self._handle_interaction()
            elif event.key == pygame.K_b:
                # Test speech bubble (with auto-hide after 3 seconds)
                self.speech_bubble.show_message(
                    "Hey! I'm Alex your AI buddy. Press E to interact with objects!",
                    typewriter=True,
                    auto_hide_frames=180  # 180 frames = ~3 seconds at 60fps
                )
            elif event.key == pygame.K_TAB:
                # Tab to switch focus between editor and room (only when terminal visible)
                if self.terminal_visible:
                    self.focused_area = "room" if self.focused_area == "editor" else "editor"
            elif event.key == pygame.K_i:
                # Toggle inventory UI
                self.snippet_ui.toggle()
                # Hide workspace if inventory is shown
                if self.snippet_ui.visible:
                    self.drag_workspace.hide()
            # Editor controls - only when editor is focused AND terminal is visible
            elif self.focused_area == "editor" and self.terminal_visible:
                if event.key == pygame.K_LEFT:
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

    def _handle_haunted_terminal_event(self, event) -> bool:
        """Handle code editor input for haunted checkpoint 5 terminal."""
        if event.type == pygame.KEYDOWN:
            mods = pygame.key.get_mods()
            if (
                self.terminal_visible
                and self.focused_area == "editor"
                and event.key == pygame.K_v
                and (mods & pygame.KMOD_CTRL)
            ):
                # Paste from clipboard into haunted terminal editor.
                self._editor_paste_from_clipboard()
                return True
            if event.key == pygame.K_F5 and self.terminal_visible:
                self._submit_haunted_terminal_code()
                return True
            if event.key == pygame.K_F4 and self.terminal_visible:
                self.haunted_terminal_closed = True
                self.terminal_visible = False
                pygame.key.stop_text_input()
                return True
            if event.key == pygame.K_t and self._is_haunted_terminal_needed():
                self.haunted_terminal_closed = False
                return True
            if self.terminal_visible and event.key in (pygame.K_UP, pygame.K_DOWN):
                # Up/Down are reserved for terminal output paging in haunted terminal.
                line_height = self.console.font_mono.get_height() + 4
                max_lines_visible = max(1, (self.console.height - 60) // line_height)
                wrapped_output_lines = self.console._wrap_text(self.console.output_text, self.console.width - 40)
                max_scroll = max(0, len(wrapped_output_lines) - max_lines_visible)
                if event.key == pygame.K_UP:
                    self.console.scroll_up(page_size=max_lines_visible)
                else:
                    self.console.scroll_down(max_scroll=max_scroll, page_size=max_lines_visible)
                return True

        if not self.terminal_visible:
            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.haunted_open_button_rect
                and self.haunted_open_button_rect.collidepoint(event.pos)
                and self._is_haunted_terminal_needed()
            ):
                self.haunted_terminal_closed = False
                return True
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Terminal action buttons
            if self.haunted_run_button_rect and self.haunted_run_button_rect.collidepoint(event.pos):
                self._submit_haunted_terminal_code()
                return True
            if self.haunted_close_button_rect and self.haunted_close_button_rect.collidepoint(event.pos):
                self.haunted_terminal_closed = True
                self.terminal_visible = False
                pygame.key.stop_text_input()
                return True
            if self.haunted_hint_button_rect and self.haunted_hint_button_rect.collidepoint(event.pos):
                if hasattr(self.puzzle, "handle_haunted_event"):
                    self.puzzle.handle_haunted_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_h))
                return True

            mouse_x, mouse_y = event.pos
            if (
                self.code_editor.x <= mouse_x <= self.code_editor.x + self.code_editor.width
                and self.code_editor.y <= mouse_y <= self.code_editor.y + self.code_editor.height
            ):
                self.focused_area = "editor"
                padding_top = 50
                line_height = 30
                start_y = self.code_editor.y + padding_top
                relative_y = mouse_y - start_y
                visible_row = relative_y // line_height
                clicked_line = self.code_editor.view_top_line + visible_row
                if 0 <= clicked_line < len(self.code_editor.code_lines):
                    self.code_editor.cursor_line = clicked_line
                    padding_left = 30
                    code_x = self.code_editor.x + padding_left + 50
                    relative_x = mouse_x - code_x
                    if relative_x > 0:
                        current_line = self.code_editor.edited_lines.get(
                            clicked_line, self.code_editor.code_lines[clicked_line]
                        )
                        char_width = self.code_editor.font_mono.size("W")[0]
                        self.code_editor.cursor_pos = min(len(current_line), max(0, relative_x // char_width))
                    else:
                        self.code_editor.cursor_pos = 0
                    if hasattr(self.code_editor, "ensure_cursor_visible"):
                        self.code_editor.ensure_cursor_visible()
            elif (
                self.console.x <= mouse_x <= self.console.x + self.console.width
                and self.console.y <= mouse_y <= self.console.y + self.console.height
            ):
                self.focused_area = "console"
            return True

        if event.type == pygame.TEXTINPUT:
            if self.focused_area == "editor" and event.text:
                current_line = self.code_editor.edited_lines.get(
                    self.code_editor.cursor_line, self.code_editor.code_lines[self.code_editor.cursor_line]
                )
                new_line = (
                    current_line[: self.code_editor.cursor_pos]
                    + event.text
                    + current_line[self.code_editor.cursor_pos :]
                )
                self.code_editor.edit_line(self.code_editor.cursor_line, new_line)
                self.code_editor.cursor_pos += len(event.text)
            return True

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_h and hasattr(self.puzzle, "handle_haunted_event"):
                self.puzzle.handle_haunted_event(event)
                return True
            if event.key == pygame.K_RETURN and self.focused_area == "editor":
                # Enter inserts newline in haunted terminal editor.
                self._editor_insert_newline()
                return True
            if event.key == pygame.K_TAB:
                self.focused_area = "editor"
                return True

            if self.focused_area == "editor":
                if event.key == pygame.K_LEFT:
                    if self.code_editor.cursor_pos > 0:
                        self.code_editor.cursor_pos -= 1
                    return True
                if event.key == pygame.K_RIGHT:
                    current_line = self.code_editor.edited_lines.get(
                        self.code_editor.cursor_line, self.code_editor.code_lines[self.code_editor.cursor_line]
                    )
                    if self.code_editor.cursor_pos < len(current_line):
                        self.code_editor.cursor_pos += 1
                    return True
                if event.key == pygame.K_BACKSPACE:
                    if self.code_editor.cursor_pos > 0:
                        current_line = self.code_editor.edited_lines.get(
                            self.code_editor.cursor_line, self.code_editor.code_lines[self.code_editor.cursor_line]
                        )
                        new_line = (
                            current_line[: self.code_editor.cursor_pos - 1]
                            + current_line[self.code_editor.cursor_pos :]
                        )
                        self.code_editor.edit_line(self.code_editor.cursor_line, new_line)
                        self.code_editor.cursor_pos -= 1
                    return True
            # Consume all remaining keydown events while terminal is active.
            return True

        return False

    def _editor_insert_newline(self):
        """Insert a newline at the current cursor position in code editor."""
        if not self.code_editor.code_lines:
            self.code_editor.code_lines = [""]
            self.code_editor.cursor_line = 0
            self.code_editor.cursor_pos = 0
            self.code_editor.edited_lines = {}
            return

        line_idx = self.code_editor.cursor_line
        cursor_pos = self.code_editor.cursor_pos

        # Materialize current editor state first.
        lines = [
            self.code_editor.edited_lines.get(i, self.code_editor.code_lines[i])
            for i in range(len(self.code_editor.code_lines))
        ]

        current = lines[line_idx]
        before = current[:cursor_pos]
        after = current[cursor_pos:]

        # Keep indentation level from current line (Python-friendly).
        indent = before[: len(before) - len(before.lstrip(" "))]
        extra_indent = "    " if before.rstrip().endswith(":") else ""

        lines[line_idx] = before
        lines.insert(line_idx + 1, indent + extra_indent + after)

        self.code_editor.code_lines = lines
        self.code_editor.edited_lines = {}
        self.code_editor.cursor_line = line_idx + 1
        self.code_editor.cursor_pos = len(indent + extra_indent)
        if hasattr(self.code_editor, "ensure_cursor_visible"):
            self.code_editor.ensure_cursor_visible()

    def _editor_insert_text(self, text: str):
        """Insert text at cursor, preserving multiline indentation and viewport state."""
        if text is None:
            return

        normalized = text.replace("\r\n", "\n").replace("\r", "\n").replace("\t", "    ")

        if not self.code_editor.code_lines:
            self.code_editor.code_lines = [""]
            self.code_editor.cursor_line = 0
            self.code_editor.cursor_pos = 0

        line_idx = self.code_editor.cursor_line
        cursor_pos = self.code_editor.cursor_pos

        # Materialize current editor state.
        lines = [
            self.code_editor.edited_lines.get(i, self.code_editor.code_lines[i])
            for i in range(len(self.code_editor.code_lines))
        ]

        current = lines[line_idx]
        before = current[:cursor_pos]
        after = current[cursor_pos:]

        parts = normalized.split("\n")
        if len(parts) == 1:
            lines[line_idx] = before + parts[0] + after
            self.code_editor.code_lines = lines
            self.code_editor.edited_lines = {}
            self.code_editor.cursor_line = line_idx
            self.code_editor.cursor_pos = cursor_pos + len(parts[0])
            if hasattr(self.code_editor, "ensure_cursor_visible"):
                self.code_editor.ensure_cursor_visible()
            return

        # Multiline paste path.
        lines[line_idx] = before + parts[0]
        insert_at = line_idx + 1

        for mid in parts[1:-1]:
            lines.insert(insert_at, mid)
            insert_at += 1

        lines.insert(insert_at, parts[-1] + after)

        self.code_editor.code_lines = lines
        self.code_editor.edited_lines = {}
        self.code_editor.cursor_line = line_idx + len(parts) - 1
        self.code_editor.cursor_pos = len(parts[-1])
        if hasattr(self.code_editor, "ensure_cursor_visible"):
            self.code_editor.ensure_cursor_visible()

    def _editor_paste_from_clipboard(self):
        """Read system clipboard and paste into terminal editor."""
        clip_text = None

        # Preferred: pygame clipboard API.
        try:
            if not pygame.scrap.get_init():
                pygame.scrap.init()
            raw = pygame.scrap.get(pygame.SCRAP_TEXT)
            if raw:
                if isinstance(raw, bytes):
                    clip_text = raw.decode("utf-8", errors="replace").replace("\x00", "")
                else:
                    clip_text = str(raw)
        except Exception:
            clip_text = None

        # Fallback: tkinter clipboard.
        if not clip_text:
            try:
                import tkinter as tk

                root = tk.Tk()
                root.withdraw()
                clip_text = root.clipboard_get()
                root.destroy()
            except Exception:
                clip_text = None

        if clip_text:
            self._editor_insert_text(clip_text)

    def _submit_haunted_terminal_code(self):
        """Submit code specifically for haunted checkpoint 5."""
        edited_code = self.code_editor.get_edited_code()
        if not edited_code.strip():
            self.console.set_output("Error: No code to submit!", is_error=True)
            return

        if not hasattr(self.puzzle, "evaluate_terminal_submission"):
            self.console.set_output("Error: Terminal challenge is unavailable.", is_error=True)
            return

        self.puzzle.record_attempt()
        result = self.puzzle.evaluate_terminal_submission(edited_code)
        if hasattr(self.puzzle, "get_terminal_line_hints"):
            self.code_editor.set_gutter_hints(self.puzzle.get_terminal_line_hints())
        if result.success:
            self.console.set_success("Stack implementation accepted.")
        else:
            if result.error:
                self.console.set_output(f"Error: {result.error}", is_error=True)
            else:
                output_msg = f"Expected:\n{result.expected_output}\n\nGot:\n{result.output}"
                self.console.set_output(output_msg, is_error=True)

    def _is_haunted_terminal_needed(self) -> bool:
        """Return True when checkpoint 5 terminal should be available."""
        return (
            self.puzzle.mode == "haunted-library"
            and hasattr(self.puzzle, "haunted_terminal_active")
            and self.puzzle.haunted_terminal_active()
        )

    def _draw_haunted_terminal_buttons(self):
        """Draw run/close buttons near the haunted terminal UI."""
        if not self.terminal_visible:
            return

        btn_w = 150
        btn_h = 44
        gap = 12
        right_x = self.code_editor.x + self.code_editor.width - btn_w
        y = self.code_editor.y - btn_h - 10

        self.haunted_run_button_rect = pygame.Rect(right_x - (btn_w + gap) * 2, y, btn_w, btn_h)
        self.haunted_hint_button_rect = pygame.Rect(right_x - (btn_w + gap), y, btn_w, btn_h)
        self.haunted_close_button_rect = pygame.Rect(right_x, y, btn_w, btn_h)

        pygame.draw.rect(self.screen, (55, 110, 65), self.haunted_run_button_rect, border_radius=8)
        pygame.draw.rect(self.screen, (140, 220, 160), self.haunted_run_button_rect, 2, border_radius=8)
        run_text = self.font_small.render("Run Code (F5)", True, (235, 255, 235))
        self.screen.blit(run_text, run_text.get_rect(center=self.haunted_run_button_rect.center))

        hint_loading = bool(getattr(self.puzzle, "_hint_loading", False))
        hint_fill = (70, 92, 134) if hint_loading else (60, 90, 135)
        hint_label = "AI Hint..." if hint_loading else "AI Hint (H)"
        pygame.draw.rect(self.screen, hint_fill, self.haunted_hint_button_rect, border_radius=8)
        pygame.draw.rect(self.screen, (175, 210, 255), self.haunted_hint_button_rect, 2, border_radius=8)
        hint_text = self.font_small.render(hint_label, True, (240, 248, 255))
        self.screen.blit(hint_text, hint_text.get_rect(center=self.haunted_hint_button_rect.center))

        pygame.draw.rect(self.screen, (85, 65, 65), self.haunted_close_button_rect, border_radius=8)
        pygame.draw.rect(self.screen, (220, 165, 165), self.haunted_close_button_rect, 2, border_radius=8)
        close_text = self.font_small.render("Close Terminal (F4)", True, (255, 235, 235))
        self.screen.blit(close_text, close_text.get_rect(center=self.haunted_close_button_rect.center))

    def _draw_haunted_open_terminal_button(self):
        """Draw button to re-open terminal after user closes it."""
        if (
            not self._is_haunted_terminal_needed()
            or self.terminal_visible
            or not self.haunted_terminal_closed
        ):
            self.haunted_open_button_rect = None
            return

        rect = pygame.Rect(self.code_editor.x + self.code_editor.width - 260, 20, 240, 50)
        self.haunted_open_button_rect = rect
        pygame.draw.rect(self.screen, (60, 90, 135), rect, border_radius=10)
        pygame.draw.rect(self.screen, (175, 210, 255), rect, 2, border_radius=10)
        txt = self.font_small.render("Open Terminal (T)", True, (240, 248, 255))
        self.screen.blit(txt, txt.get_rect(center=rect.center))

    def _sync_haunted_terminal_state(self):
        """Open/close terminal overlay when checkpoint 5 is active."""
        terminal_needed = self._is_haunted_terminal_needed()

        if terminal_needed:
            if self.haunted_terminal_closed:
                if self.terminal_visible:
                    self.terminal_visible = False
                    pygame.key.stop_text_input()
                self.haunted_run_button_rect = None
                self.haunted_close_button_rect = None
                return

            if not self.terminal_visible:
                self.terminal_visible = True
                self.focused_area = "editor"
                pygame.key.start_text_input()
                self.haunted_terminal_loaded = False

            if not self.haunted_terminal_loaded:
                if hasattr(self.puzzle, "get_terminal_starter_code"):
                    self.code_editor.set_code(self.puzzle.get_terminal_starter_code())
                if hasattr(self.puzzle, "get_terminal_line_hints"):
                    self.code_editor.set_gutter_hints(self.puzzle.get_terminal_line_hints())
                if hasattr(self.puzzle, "get_terminal_instructions"):
                    self.console.set_output(self.puzzle.get_terminal_instructions(), is_error=False)
                self.haunted_terminal_loaded = True
        else:
            if self.terminal_visible:
                self.terminal_visible = False
                pygame.key.stop_text_input()
            if hasattr(self.code_editor, "set_gutter_hints"):
                self.code_editor.set_gutter_hints({})
            self.haunted_terminal_loaded = False
            self.haunted_terminal_closed = False
            self.haunted_run_button_rect = None
            self.haunted_close_button_rect = None
            self.haunted_hint_button_rect = None
            self.haunted_open_button_rect = None

    def _try_submit_code(self):
        """Execute the player's code and check if it's correct."""
        # Get the edited code from the editor
        edited_code = self.code_editor.get_edited_code()
        
        if not edited_code.strip():
            self.console.set_output("❌ Error: No code to submit!", is_error=True)
            return
        
        # Only allow submission if we have a current puzzle
        if not self.current_puzzle_id:
            self.console.set_output("❌ Error: No puzzle selected!", is_error=True)
            return
        
        # Record attempt
        self.puzzle.record_attempt()
        
        # Execute the code
        result = self.puzzle.execute_code(edited_code)
        
        if result.success:
            # Mark puzzle as solved
            self.puzzle_solved = True
            self.puzzle.mark_solved()
            self.console.set_success("✅ CORRECT! Puzzle solved!")
            
            # Track this puzzle as solved
            if self.current_puzzle_id and self.current_puzzle_id not in self.solved_puzzles:
                self.solved_puzzles.add(self.current_puzzle_id)
                self.game_app.save_manager.mark_puzzle_solved(self.current_puzzle_id)
                self._on_puzzle_solved(self.current_puzzle_id)
        else:
            # Show error or expected output
            if result.error:
                self.console.set_output(f"❌ {result.error}", is_error=True)
            else:
                output_msg = f"Expected:\n{result.expected_output}\n\nGot:\n{result.output}"
                self.console.set_output(output_msg, is_error=True)
    
    def _validate_drag_drop_solution(self):
        """Validate the drag-drop puzzle solution."""
        # Check if all slots are filled
        if not self.drag_workspace.is_complete():
            self.drag_workspace.show_error("Not all slots filled!")
            return
        
        # Only allow submission if we have a current puzzle
        if not self.current_puzzle_id:
            self._show_toast("No puzzle selected!", duration=120)
            return
        
        # Record attempt
        self.puzzle.record_attempt()
        
        # Get the filled slots from the workspace
        filled_slots = self.drag_workspace.filled_slots
        
        # Validate using puzzle's validation method
        result = self.puzzle.validate_solution(filled_slots)
        
        if result.success:
            # Mark puzzle as solved
            self.puzzle_solved = True
            self.puzzle.mark_solved()
            
            # Collect snippets for the keywords used in this puzzle
            collected_keywords = list(set(filled_slots.values()))  # Get unique keywords used
            self._collect_puzzle_snippets(self.current_puzzle_id, collected_keywords)
            
            # Show success explanation
            explanation = self.puzzle.get_success_explanation()
            self._show_success_explanation(explanation)
            
            # Track this puzzle as solved
            if self.current_puzzle_id and self.current_puzzle_id not in self.solved_puzzles:
                self.solved_puzzles.add(self.current_puzzle_id)
                self.game_app.save_manager.mark_puzzle_solved(self.current_puzzle_id)
                self._on_puzzle_solved(self.current_puzzle_id)
            
            # Hide workspace after a delay
            self.drag_workspace.hide()
            self.focused_area = "room"
        else:
            # Show error message in workspace
            error_msg = result.error if result.error else "Incorrect solution. Try again!"
            self.drag_workspace.show_error(error_msg)
            # Also show toast for visibility
            self._show_toast(f"❌ {error_msg}", duration=180)
    
    def _show_success_explanation(self, explanation: str):
        """Show the success explanation panel."""
        self.show_success_explanation = True
        self.success_explanation_text = explanation
        self.success_explanation_timer = 0

    def _complete_haunted_library(self):
        """Complete custom Haunted Library puzzle and use existing transition flow."""
        self.puzzle_solved = True
        self.puzzle.mark_solved()

        if self.current_puzzle_id and self.current_puzzle_id not in self.solved_puzzles:
            self.solved_puzzles.add(self.current_puzzle_id)
            self.game_app.save_manager.mark_puzzle_solved(self.current_puzzle_id)
            self._on_puzzle_solved(self.current_puzzle_id)

        self._show_toast("The lock clicks open. Level complete!", duration=120)
        self._show_level_complete_page()
    
    def update(self):
        """Update puzzle state."""
        if self.level_complete_page_active:
            # Freeze gameplay while completion page is visible.
            return

        # Update intro timer
        if self.intro_active:
            self.intro_timer += self.game_app.clock.get_time()
            if self.intro_timer >= self.intro_duration:
                self.intro_active = False
                # Mark intro as viewed so it doesn't play again
                level_intro_id = f"level_{self.puzzle.puzzle_id[0]}_intro"
                self.game_app.save_manager.mark_cutscene_viewed(level_intro_id)

        if self.puzzle.mode == "haunted-library":
            self._sync_haunted_terminal_state()
            if hasattr(self.puzzle, "update_haunted_library"):
                self.puzzle.update_haunted_library(self.game_app.clock.get_time())
            if (
                not self.puzzle_solved
                and hasattr(self.puzzle, "is_haunted_library_solved")
                and self.puzzle.is_haunted_library_solved()
            ):
                self._complete_haunted_library()
            self._update_terminal_fade()
            return
        
        self.cursor_blink_time += 1
        self.animation_timer += 1
        
        if self.animation_timer > 60:
            self.animation_timer = 0
        
        # Handle player movement in room when room is focused
        if self.focused_area == "room":
            self._handle_room_movement()
        
        # Update Alex following behavior (always active)
        self._update_alex_following()
        
        # Update speech bubble
        self.speech_bubble.update()
        
        # Update terminal fade effect
        self._update_terminal_fade()
        
        # Update toast notification
        if self.toast_message and self.toast_timer > 0:
            self.toast_timer -= 1
            if self.toast_timer <= 0:
                self.toast_message = None
        
        # Update completion message
        if self.show_completion_message:
            self.completion_timer += 1
            if self.completion_timer >= self.completion_duration:
                self.show_completion_message = False
                self.completion_timer = 0
        
        # Update success explanation
        if self.show_success_explanation:
            self.success_explanation_timer += 1
            if self.success_explanation_timer >= self.success_explanation_duration:
                self.show_success_explanation = False
                self.success_explanation_timer = 0
                # Auto-transition to next puzzle after explanation
                self._transition_to_next_puzzle()
        
        # Check for nearby interactable objects
        self._check_nearby_objects()
        
        # Check for nearby collectible snippets
        if not self.terminal_visible and not self.snippet_ui.visible and not self.drag_workspace.visible:
            self._check_collectible_proximity()
    
    def _handle_room_movement(self):
        """Handle smooth pixel-based player movement using WASD/Arrow keys."""
        keys = pygame.key.get_pressed()
        
        # Get current player position (in pixels relative to room)
        current_x, current_y = self.room_renderer.player_pos
        new_x, new_y = current_x, current_y
        
        # Continuous movement - hold key to move
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            new_y -= self.player_speed
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            new_y += self.player_speed
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            new_x -= self.player_speed
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            new_x += self.player_speed
        
        # Get room dimensions and player radius
        room_width = self.room_renderer.width
        room_height = self.room_renderer.height
        player_radius = self.room_renderer.player_radius
        
        # Keep player within room bounds (accounting for player radius)
        new_x = max(player_radius, min(room_width - player_radius, new_x))
        new_y = max(player_radius + 40, min(room_height - player_radius, new_y))  # +40 for title bar
        
        # Update position if changed
        if (new_x, new_y) != (current_x, current_y):
            self.room_renderer.set_player_pos(new_x, new_y)
    
    def _update_alex_following(self):
        """Update Alex's position to smoothly follow the player."""
        # Get player position
        player_x, player_y = self.room_renderer.player_pos
        
        # Get Alex's current position
        if len(self.room_renderer.npcs) > self.alex_npc_index:
            alex_x, alex_y, _, _ = self.room_renderer.npcs[self.alex_npc_index]
            
            # Calculate distance to player
            dx = player_x - alex_x
            dy = player_y - alex_y
            distance = (dx**2 + dy**2)**0.5
            
            # Minimum distance to maintain (player radius + alex radius + padding)
            min_distance = self.room_renderer.player_radius + self.room_renderer.npc_radius + 15
            
            # Only follow if distance is greater than minimum (maintains personal space)
            if distance > min_distance:
                # Smooth interpolation (lerp) toward player position
                new_alex_x = alex_x + dx * self.alex_follow_speed
                new_alex_y = alex_y + dy * self.alex_follow_speed
                
                # Calculate new distance to ensure we don't overshoot
                new_dx = player_x - new_alex_x
                new_dy = player_y - new_alex_y
                new_distance = (new_dx**2 + new_dy**2)**0.5
                
                # If new position would be too close, stop at minimum distance
                if new_distance < min_distance:
                    # Place Alex exactly at minimum distance from player
                    direction_x = dx / distance if distance > 0 else 0
                    direction_y = dy / distance if distance > 0 else 0
                    new_alex_x = player_x - direction_x * min_distance
                    new_alex_y = player_y - direction_y * min_distance
                
                # Keep Alex within room bounds
                npc_radius = self.room_renderer.npc_radius
                new_alex_x = max(npc_radius, min(self.room_renderer.width - npc_radius, new_alex_x))
                new_alex_y = max(npc_radius + 40, min(self.room_renderer.height - npc_radius, new_alex_y))
                
                # Update Alex's position
                self.room_renderer.update_npc_pos(self.alex_npc_index, new_alex_x, new_alex_y)
    
    def _check_nearby_objects(self):
        """Check if player is near any interactable objects."""
        player_x, player_y = self.room_renderer.player_pos
        self.current_interactable = None
        
        # Check each object
        for grid_x, grid_y, name, color in self.room_renderer.room_objects:
            # Convert grid to pixel coordinates (center of object)
            obj_x = grid_x * self.room_renderer.grid_size + self.room_renderer.grid_size // 2
            obj_y = grid_y * self.room_renderer.grid_size + self.room_renderer.grid_size // 2
            
            # Calculate distance
            dx = player_x - obj_x
            dy = player_y - obj_y
            distance = (dx**2 + dy**2)**0.5
            
            # If within interaction distance, mark as interactable
            if distance <= self.interaction_distance:
                self.current_interactable = name
                break
    
    def _handle_interaction(self):
        """Handle E key interaction - toggle terminal or exit room."""
        # Reset puzzle solved state when starting new interaction
        self.puzzle_solved = False
        
        if not self.terminal_visible:
            # Check if interacting with exit door
            if self.current_interactable and ("door" in self.current_interactable.lower() or "archive" in self.current_interactable.lower()):
                if self.exit_door_unlocked:
                    # Exit to level select
                    self._exit_room()
                    return
                else:
                    # Door is locked
                    required = self.room_puzzles.get(self.puzzle.room, [])
                    remaining = len(required) - len(self.solved_puzzles)
                    self.speech_bubble.show_message(
                        f"The door is locked! Complete {remaining} more puzzle(s) to unlock it.",
                        typewriter=True,
                        auto_hide_frames=180
                    )
                    return
            
            # ONLY open terminal if near an object
            if not self.current_interactable:
                return
            
            # Check if already solved
            puzzle_id = self.object_puzzle_map.get(self.current_interactable)
            if puzzle_id and puzzle_id in self.solved_puzzles:
                self.speech_bubble.show_message(
                    f"You've already solved this puzzle! ✅",
                    typewriter=True,
                    auto_hide_frames=120
                )
                return
            
            # Load the puzzle for this object first
            self._load_object_code(self.current_interactable)
            
            # Check if all keywords collected for THIS puzzle
            required_keywords = len(self.puzzle.get_keywords())
            collected_count = len(self.current_puzzle_keywords)
            
            if required_keywords > 0 and collected_count < required_keywords:
                remaining = required_keywords - collected_count
                self.speech_bubble.show_message(
                    f"Find {remaining} more code piece(s) before attempting this puzzle!",
                    typewriter=True,
                    auto_hide_frames=180
                )
                return
            
            # Open drag-drop workspace for puzzles
            if self.puzzle.mode == "drag-drop":
                # Clear objective when puzzle opens
                self.objective_text = "Complete the puzzle"
                self.objective_progress = 0
                self.objective_total = 0
                
                # Setup workspace with collected keywords
                slot_template = self.puzzle.get_slot_template()
                puzzle_desc = self.puzzle.get_bug_description()
                hint_msg = self.puzzle.get_alex_hint() if hasattr(self.puzzle, 'get_alex_hint') else "Try to think about what each code line should do!"
                self.drag_workspace.setup_puzzle(
                    title=self.puzzle.title,
                    slot_names=slot_template,
                    available_snippets=self.current_puzzle_keywords,
                    puzzle_description=puzzle_desc,
                    hint_text=hint_msg
                )
                self.drag_workspace.show()
                self.focused_area = "workspace"
            else:
                # Open traditional terminal for free-coding mode
                self.terminal_visible = True
                self.focused_area = "editor"
                pygame.key.start_text_input()  # Enable text input for code editing
        else:
            # Closing terminal - save current code state
            if self.current_interactable and self.focused_area == "editor":
                self.object_code_states[self.current_interactable] = self.code_editor.get_edited_code()
                
            self.terminal_visible = False
            self.focused_area = "room"
            pygame.key.stop_text_input()  # Disable text input when terminal closed

    
    def _exit_room(self):
        """Show level complete page before returning to level select."""
        self._show_level_complete_page()

    def _show_level_complete_page(self):
        """Activate full-screen level completion page and persist progress."""
        level_num = int(self.puzzle.puzzle_id[0]) if self.puzzle.puzzle_id else 1
        self.level_complete_level_num = level_num

        # Persist completion and inventory once.
        snippet_ids = list(self.snippet_inventory.snippets.keys())
        self.game_app.save_manager.save_inventory(snippet_ids)
        self.game_app.save_manager.complete_level(level_num)

        self.level_complete_page_active = True
        self.show_exit_confirm = False
        self.terminal_visible = False
        self.drag_workspace.hide()
        self.snippet_ui.hide()
        pygame.key.stop_text_input()
    
    def _get_object_dialogue(self, object_name: str) -> str:
        """Get Alex's dialogue for a specific object."""
        dialogues = {
            "Graffiti-Covered Chalkboard": "Look at all this cursed graffiti! We need to clean it up by balancing the magic friction.",
            "🔐 Digital Keypad": "The digital keypad is stuck! It's not counting students correctly. Can you fix the code?",
            "📚 Bookshelf": "These books won't sort properly! The counter isn't incrementing. Can you fix the code?",
            "🗂️ Card Catalog": "The card catalog system is broken! Something's wrong with the loop logic.",
            "📖 Podium": "The librarian's record system has a bug. Help me debug it!",
            "🛒 Return Cart": "Books won't return to their shelves. There's an error in the sorting algorithm!",
            "📖 Reading Table": "The reading log won't update. Check the variable assignments!",
            "💻 Terminal": "The terminal won't execute commands. There's a syntax error somewhere!"
        }
        
        # Try exact match first
        if object_name in dialogues:
            return dialogues[object_name]
        
        # Try partial match
        for key in dialogues:
            if key in object_name or any(word in object_name for word in key.split()):
                return dialogues[key]
        
        # Default dialogue
        return "There's something wrong here. Let me check the code..."
    
    def _load_object_code(self, object_name: str):
        """Load the appropriate puzzle code for an object."""
        print(f"[PUZZLE LOAD] Loading puzzle for object: {object_name}")  # Debug log
        
        # Get puzzle ID for this object
        puzzle_id = self.object_puzzle_map.get(object_name)
        print(f"[PUZZLE LOAD] Puzzle ID for {object_name}: {puzzle_id}")  # Debug log
        
        if puzzle_id:
            # Load the appropriate puzzle
            puzzle_map = {
                # Level 1: Detention Hall
                "1_CLEANUP": Puzzle1CursedCleanup,
                # Level 2: Library
                "2A": Puzzle2ABookSorting,
                "2B": Puzzle2BCandleLighting,
                "2C": Puzzle2CBookshelf,
                "2D": Puzzle2DCardCatalog,
                "2E": Puzzle2EMasterArchive,
                # Level 3: Chemistry Lab
                "3A": Puzzle3AContamination
            }
            
            puzzle_class = puzzle_map.get(puzzle_id)
            if puzzle_class:
                # Re-use existing puzzle instance if same type (preserves data like random lists)
                if not self.puzzle or not isinstance(self.puzzle, puzzle_class) or self.current_puzzle_id != puzzle_id:
                    temp_puzzle = puzzle_class()
                    print(f"[PUZZLE LOAD] Created new puzzle object: {temp_puzzle.__class__.__name__}")
                    self.puzzle = temp_puzzle
                    self.current_puzzle_id = puzzle_id
                    self.hint_count = 0  # Reset hints for new puzzle object
                
                # Load stored edited code if available, otherwise original buggy code
                if object_name in self.object_code_states:
                    print(f"[PUZZLE LOAD] Loading saved code state for {object_name}")
                    self.code_editor.set_code(self.object_code_states[object_name])
                else:
                    self.code_editor.set_code(self.puzzle.get_buggy_code())

                print(f"[PUZZLE LOAD] Puzzle loaded: ID={puzzle_id}, hint_count reset to 0")  # Debug log
            else:
                print(f"[PUZZLE LOAD] ERROR: Puzzle class not found for {puzzle_id}")  # Debug log
                self.code_editor.set_code("# Puzzle not found")
                self.current_puzzle_id = None
                self.hint_count = 0
        else:
            # No puzzle mapped to this object
            print(f"[PUZZLE LOAD] ERROR: No puzzle mapped to object {object_name}")  # Debug log
            self.code_editor.set_code("# No puzzle for this object yet")
            self.current_puzzle_id = None
            self.hint_count = 0
    
    def _update_terminal_fade(self):
        """Update terminal fade in/out effect."""
        if self.terminal_visible and self.terminal_alpha < 255:
            self.terminal_alpha = min(255, self.terminal_alpha + self.fade_speed)
        elif not self.terminal_visible and self.terminal_alpha > 0:
            self.terminal_alpha = max(0, self.terminal_alpha - self.fade_speed)
    
    def _show_toast(self, message: str, duration: int = None):
        """Show a toast notification.
        
        Args:
            message: Toast message to display
            duration: Duration in frames (default: self.toast_duration)
        """
        self.toast_message = message
        self.toast_timer = duration if duration is not None else self.toast_duration
    
    def _collect_puzzle_snippets(self, puzzle_id: str, keywords: List[str]):
        """Collect code snippets for keywords learned in a puzzle.
        
        Args:
            puzzle_id: The puzzle ID (e.g., "1A", "1B")
            keywords: List of keywords to collect as snippets
        """
        from ..snippet_system import CodeSnippet
        
        # Keyword documentation (name, description, code)
        keyword_docs = {
            "for": ("For Loop", "Repeat a block of code for each item", "for i in range(n):\n    # code here"),
            "in": ("In Operator", "Check membership or iterate", "if item in list:\n    # code here"),
            "range": ("Range Function", "Generate numbers in a sequence", "range(start, stop, step)"),
            "range(n)": ("Range Function", "Generate numbers 0 to n-1", "range(n)  # 0, 1, 2, ..., n-1"),
            "+=": ("Add-Assign Operator", "Add and assign in one step", "total += value  # same as total = total + value"),
            ":": ("Colon", "Starts a code block", "if condition:\n    # indented code"),
            "while": ("While Loop", "Repeat while condition is true", "while condition:\n    # code here"),
            "=": ("Assignment", "Assign a value to variable", "variable = value"),
            "sum": ("Sum Function", "Calculate total of values", "sum(list)  # returns total"),
            "i": ("Loop Variable", "Counter in a for loop", "for i in range(5):\n    print(i)"),
            "0": ("Zero Literal", "The number zero", "x = 0"),
            "sum = 0": ("Initialize Sum", "Start accumulator at zero", "sum = 0  # accumulator pattern"),
            "sum + i": ("Addition Expression", "Add two values together", "result = sum + i"),
        }
        
        collected_messages = []
        
        for keyword in keywords:
            # Get keyword documentation
            if keyword in keyword_docs:
                name, description, code = keyword_docs[keyword]
            else:
                name = keyword.upper()
                description = f"Code keyword: {keyword}"
                code = keyword
            
            # Create unique ID for this keyword collection
            snippet_id = f"{puzzle_id}_{keyword.replace(' ', '_').lower()}"
            
            # Check if we already have this snippet
            if not self.snippet_inventory.has_snippet(snippet_id):
                # Create code snippet
                snippet = CodeSnippet(
                    id=snippet_id,
                    name=name,
                    description=description,
                    code=code,
                    category="keyword",
                    level=int(puzzle_id[0]),  # Extract level from puzzle_id (1A -> 1)
                    puzzle_id=puzzle_id,
                    icon="📜"
                )
                
                # Add to inventory
                self.snippet_inventory.add_snippet(snippet)
                collected_messages.append(name)
        
        # Show toast notification
        if collected_messages:
            keywords_str = ", ".join(collected_messages)
            toast_msg = f"🎓 You obtained {keywords_str}!\nCheck your inventory for more details."
            self._show_toast(toast_msg, duration=300)  # Longer duration for snippet collection
    
    def _generate_ai_hint(self):
        """Generate an AI-powered hint in background thread."""
        if self.hint_loading:
            return  # Already generating
        
        if not self.llm_assistant.llm:
            # No AI available, use static fallback
            fallback_hint = self.puzzle.get_alex_hint()
            self.hint_text = fallback_hint
            self.speech_bubble.show_message(fallback_hint, typewriter=True, auto_hide_frames=600)
            return
        
        # Start loading - show immediate feedback
        self.hint_loading = True
        self.hint_text = "🤔 Alex is thinking..."
        self.speech_bubble.show_message("🤔 Alex is thinking...", typewriter=False, auto_hide_frames=0)
        
        # Generate hint in background thread
        def generate_hint_async():
            try:
                # Get current code and error context
                current_code = self.code_editor.get_edited_code()
                buggy_code = self.puzzle.get_buggy_code()
                
                # Get last error if available
                last_error = None
                if hasattr(self.console, 'last_output') and self.console.last_output:
                    last_error = self.console.last_output
                
                # Generate AI hint
                hint = self.llm_assistant.generate_hint(
                    puzzle_code=buggy_code,
                    error_message=last_error,
                    player_attempt=current_code,
                    puzzle_title=self.puzzle.title,
                    attempts=self.puzzle.attempts,
                    hint_count=self.hint_count
                )
                
                self.hint_text = hint
                # Show hint in Alex's speech bubble with typewriter effect
                self.speech_bubble.show_message(hint, typewriter=True, auto_hide_frames=0)
            except Exception as e:
                print(f"Error generating AI hint: {e}")
                import traceback
                traceback.print_exc()
                # Fallback to static hint
                fallback = self.puzzle.get_alex_hint()
                self.hint_text = fallback
                self.speech_bubble.show_message(fallback, typewriter=True, auto_hide_frames=0)
            finally:
                self.hint_loading = False
        
        # Start thread
        thread = threading.Thread(target=generate_hint_async, daemon=True)
        thread.start()
    
    def _generate_workspace_hint(self):
        """Generate an AI-powered hint for workspace modal display as a toast."""
        print(f"[ASK ALEX] _generate_workspace_hint called")  # Debug log
        print(f"[ASK ALEX] current_puzzle_id: {self.current_puzzle_id}")  # Debug log
        print(f"[ASK ALEX] Has puzzle attr: {hasattr(self, 'puzzle')}")  # Debug log
        print(f"[ASK ALEX] Puzzle value: {self.puzzle if hasattr(self, 'puzzle') else 'N/A'}")  # Debug log
        
        if not self.current_puzzle_id:
            print(f"[ASK ALEX] ERROR: No puzzle ID selected")  # Debug log
            self._show_toast("alex: No puzzle selected yet!")
            return
        
        if not hasattr(self, 'puzzle') or not self.puzzle:
            print(f"[ASK ALEX] ERROR: Puzzle object not available")  # Debug log
            self._show_toast("alex: Error loading puzzle!")
            return
        
        print(f"[ASK ALEX] LLM available: {bool(self.llm_assistant.llm)}")  # Debug log
        
        if not self.llm_assistant.llm:
            # No AI available, use static fallback
            print(f"[ASK ALEX] Using static fallback hint")  # Debug log
            try:
                hint = self.puzzle.get_alex_hint()
                print(f"[ASK ALEX] Static hint: {hint}")  # Debug log
                self._show_toast(f"Alex: {hint}", duration=240)
            except Exception as e:
                print(f"[ASK ALEX] Error getting static hint: {e}")  # Debug log
                self._show_toast("Alex: Check your code carefully!", duration=240)
            return
        
        # Show loading state
        print(f"[ASK ALEX] Showing loading toast")  # Debug log
        self._show_toast("Alex: thinking...", duration=120)
        
        # Generate hint in background thread
        def generate_hint_async():
            try:
                print(f"[ASK ALEX] Starting async hint generation")  # Debug log
                # Get current code and error context
                current_code = ""  # Workspace is drag-drop, not code-based
                buggy_code = self.puzzle.get_buggy_code()
                
                # Get last error if available
                last_error = None
                
                print(f"[ASK ALEX] Calling LLM with puzzle_title={self.puzzle.title}, attempts={self.puzzle.attempts}, hint_count={self.hint_count}")  # Debug log
                
                # Generate AI hint
                hint = self.llm_assistant.generate_hint(
                    puzzle_code=buggy_code,
                    error_message=last_error,
                    player_attempt=current_code,
                    puzzle_title=self.puzzle.title,
                    attempts=self.puzzle.attempts,
                    hint_count=self.hint_count
                )
                
                print(f"[ASK ALEX] LLM returned: {hint}")  # Debug log
                
                # Extract just the hint text (remove "alex:" prefix if added)
                hint_text = hint.replace("alex:", "").strip()
                
                print(f"[ASK ALEX] Final hint text: {hint_text}")  # Debug log
                
                # Calculate duration based on text length (responsive)
                # ~60ms per word, minimum 2 seconds
                words = hint_text.split()
                duration = max(180, len(words) * 15)  # 15ms per word
                
                self._show_toast(f"Alex: {hint_text}", duration=duration)
                print(f"[ASK ALEX] Toast displayed (duration={duration}ms for {len(words)} words)")  # Debug log
            except Exception as e:
                print(f"[ASK ALEX] Error generating workspace hint: {e}")  # Debug log
                import traceback
                traceback.print_exc()  # Print full stack trace
                # Fallback to static hint
                try:
                    hint = self.puzzle.get_alex_hint()
                    print(f"[ASK ALEX] Using fallback static hint: {hint}")  # Debug log
                    self._show_toast(f"Alex: {hint}", duration=240)
                except:
                    print(f"[ASK ALEX] Fallback also failed, using generic message")  # Debug log
                    self._show_toast("Alex: Check your code carefully!", duration=240)
        
        # Start thread
        print(f"[ASK ALEX] Starting hint generation thread")  # Debug log
        thread = threading.Thread(target=generate_hint_async, daemon=True)
        thread.start()
    
    def _on_puzzle_solved(self, puzzle_id: str):
        """Handle puzzle completion."""
        # Update locks
        self._update_locks()
        
        # Show progress
        required = self.room_puzzles.get(self.puzzle.room, [])
        completed = len(self.solved_puzzles)
        total = len(required)
        self._show_toast(f"Puzzle {puzzle_id} complete! ({completed}/{total})")
        
        # Check if room is complete
        self._check_room_completion()
    
    def _update_locks(self):
        """Update lock display based on puzzles solved."""
        required = self.room_puzzles.get(self.puzzle.room, [])
        if not required:
            return
        
        completed = len(self.solved_puzzles)
        total_locks = 3
        
        # Unlock locks proportionally
        locks_to_unlock = int((completed / len(required)) * total_locks)
        
        for i in range(locks_to_unlock):
            self.locks.unlock(i)
    
    def _get_next_puzzle_id(self, current_id: str) -> str:
        """Get the next puzzle ID in the sequence.
        
        Args:
            current_id: Current puzzle ID (e.g., "1A", "1B")
        
        Returns:
            Next puzzle ID or None if this is the last puzzle
        """
        # Define puzzle progression sequences per room
        puzzle_sequences = {
            "DETENTION HALL": ["1A", "1B", "1C", "1D", "1E"],
            "LIBRARY": ["2A", "2B", "2C", "2D", "2E"],
            "CHEMISTRY LAB": ["3A"],
        }
        
        room = self.puzzle.room
        sequence = puzzle_sequences.get(room, [])
        
        if current_id not in sequence:
            return None
        
        current_index = sequence.index(current_id)
        if current_index < len(sequence) - 1:
            return sequence[current_index + 1]
        
        return None  # This is the last puzzle
    
    def _transition_to_next_puzzle(self):
        """Transition from current puzzle to the next one in sequence."""
        next_puzzle_id = self._get_next_puzzle_id(self.current_puzzle_id)
        
        if not next_puzzle_id:
            # No next puzzle in sequence. Only Level 2 (haunted terminal) should show
            # immediate level-complete page here.
            if str(self.current_puzzle_id).startswith("2"):
                print(f"[PUZZLE TRANSITION] Final Level 2 puzzle reached at {self.current_puzzle_id}; showing completion page")
                self._show_level_complete_page()
            else:
                print(f"[PUZZLE TRANSITION] No next puzzle after {self.current_puzzle_id}")
            return
        
        print(f"[PUZZLE TRANSITION] Transitioning from {self.current_puzzle_id} to {next_puzzle_id}")
        
        # Hide the current puzzle UI
        self.puzzle_solved = False
        self.drag_workspace.hide()
        self.code_editor.set_code("")
        self.console.set_output("", is_error=False)
        
        # Reset player position to center of room
        room_width = self.room_renderer.width
        room_height = self.room_renderer.height
        self.room_renderer.set_player_pos(room_width // 2, room_height // 2)
        print(f"[PUZZLE TRANSITION] Player position reset to center")
        
        # Clear current collectibles and keywords
        self.collectibles = []
        self.current_puzzle_keywords = []
        self.collected_keywords = set()
        
        # Load the next puzzle UI
        self._load_next_puzzle_ui(next_puzzle_id)
        
        # Spawn collectible snippets for the next puzzle
        self._spawn_collectibles()
        print(f"[PUZZLE TRANSITION] Spawned collectibles for {next_puzzle_id}")
    
    def _load_next_puzzle_ui(self, puzzle_id: str):
        """Load and display the next puzzle's UI without transition.
        
        Args:
            puzzle_id: The puzzle ID to load (e.g., "1B")
        """
        # Ensure clean state for new puzzle
        self.puzzle_solved = False
        self.show_success_explanation = False
        self.success_explanation_text = ""
        self.success_explanation_timer = 0
        
        # Puzzle class mapping
        puzzle_map = {
            # Level 1: Detention Hall
            "1A": Puzzle1AAttendance,
            "1B": Puzzle1BLoopCounter,
            "1C": Puzzle1CConditional,
            "1D": Puzzle1DAccumulator,
            "1E": Puzzle1EFinalChallenge,
            # Level 2: Library
            "2A": Puzzle2ABookSorting,
            "2B": Puzzle2BCandleLighting,
            "2C": Puzzle2CBookshelf,
            "2D": Puzzle2DCardCatalog,
            "2E": Puzzle2EMasterArchive,
            # Level 3: Chemistry Lab
            "3A": Puzzle3AContamination
        }
        
        puzzle_class = puzzle_map.get(puzzle_id)
        if not puzzle_class:
            print(f"[PUZZLE LOAD] ERROR: Puzzle class not found for {puzzle_id}")
            return
        
        # Create new puzzle instance
        new_puzzle = puzzle_class()
        self.puzzle = new_puzzle
        self.current_puzzle_id = puzzle_id
        self.hint_count = 0  # Reset hint counter
        
        print(f"[PUZZLE LOAD] Loaded puzzle {puzzle_id}: {new_puzzle.__class__.__name__}")
        
        # Load the puzzle's mode and update UI accordingly
        if new_puzzle.mode == "drag-drop":
            # Get all keywords from the puzzle (for reference/display only)
            all_keywords = new_puzzle.get_keywords()
            
            # Setup drag workspace
            slot_template = new_puzzle.get_slot_template()
            puzzle_desc = new_puzzle.get_bug_description()
            hint_msg = new_puzzle.get_alex_hint() if hasattr(new_puzzle, 'get_alex_hint') else "Try to think about what each code line should do!"
            
            self.drag_workspace.setup_puzzle(
                title=new_puzzle.title,
                slot_names=slot_template,
                available_snippets=all_keywords,
                puzzle_description=puzzle_desc,
                hint_text=hint_msg
            )
            self.drag_workspace.show()
            self.focused_area = "workspace"
            
            # Show synopsis
            self._show_toast(f"🎯 Puzzle {puzzle_id}: {new_puzzle.title}", duration=240)
            
            print(f"[PUZZLE LOAD] Drag-drop mode initialized with {len(all_keywords)} keywords")
        else:
            # Free-coding mode
            self.code_editor.set_code(new_puzzle.get_buggy_code())
            self.terminal_visible = True
            self.focused_area = "editor"
            
            self._show_toast(f"✏️ Puzzle {puzzle_id}: {new_puzzle.title}", duration=240)
            
            print(f"[PUZZLE LOAD] Free-coding mode initialized")
    
    def _check_room_completion(self):
        """Check if all puzzles in room are solved."""
        required = set(self.room_puzzles.get(self.puzzle.room, []))
        
        if required and self.solved_puzzles >= required:
            if not self.room_complete:
                self.room_complete = True
                self.exit_door_unlocked = True
                self.show_completion_message = True
                self.completion_timer = 0
                
                # Update exit door visuals
                self._unlock_exit_door()
                
                # Determine level number to mark as completed
                level_num = 1
                if self.puzzle.puzzle_id.startswith("2"):
                    level_num = 2
                
                # Mark level as completed and unlock next level
                self.game_app.save_manager.complete_level(level_num)
                
                # Show completion speech
                self.speech_bubble.show_message(
                    "Amazing work! You've solved all the puzzles. The exit door is now unlocked!",
                    typewriter=True,
                    auto_hide_frames=240
                )
    
    def _unlock_exit_door(self):
        """Unlock the exit door object."""
        # Find exit door object and mark it as unlocked
        for i, (grid_x, grid_y, name, color) in enumerate(self.room_renderer.room_objects):
            if "door" in name.lower() or "archive" in name.lower():
                # Change color to indicate unlocked (green)
                self.room_renderer.room_objects[i] = (grid_x, grid_y, f"🔓 {name[2:]}", (100, 255, 100))
    
    def _draw_speech_bubble(self):
        """Draw speech bubble - fixed at bottom right as a UI element with Alex's avatar."""
        if self.speech_bubble.visible:
            # Draw at fixed bottom-right position
            self.speech_bubble.draw(self.screen, 0, 0, anchor="bottom-right", avatar=self.alex_avatar)
    
    def _draw_terminal(self):
        """Draw terminal (code editor and console) with modular workspace frame for consistency."""
        # Create a semi-transparent surface for fade effect
        if self.terminal_alpha < 255:
            terminal_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            terminal_surface.fill((0, 0, 0, 0)) # Clear surface
        else:
            terminal_surface = self.screen
        
        # 1. Dark overlay behind terminal
        overlay_alpha = int(self.terminal_alpha * 0.7)
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 10, overlay_alpha))
        terminal_surface.blit(overlay, (0, 0))
        
        # 2. Draw Workspace Frame (Consistency with Drag-Drop)
        ws_x, ws_y, ws_w, ws_h = 150, 50, 900, 800
        
        # Layered border effect
        for i in range(3, 0, -1):
            offset = (3 - i) * 2
            border_alpha = 80 + (i * 40)
            inner_rect = (ws_x + offset, ws_y + offset, ws_w - offset * 2, ws_h - offset * 2)
            pygame.draw.rect(terminal_surface, (20 + i * 10, 30 + i * 15, 45 + i * 10, border_alpha), 
                           inner_rect, border_radius=15)
        
        # Outer glow border
        pygame.draw.rect(terminal_surface, (80, 140, 200, 255), (ws_x, ws_y, ws_w, ws_h), 4, border_radius=15)
        
        # Title with emoji
        emoji = self.font_emoji.render("💻", True, WHITE)
        terminal_surface.blit(emoji, (ws_x + 20, ws_y + 20))
        title_text = self.puzzle.title if self.puzzle else "SYSTEM TERMINAL"
        title = self.font_title.render(f" {title_text}", True, WHITE)
        terminal_surface.blit(title, (ws_x + 50, ws_y + 20))
        
        # Synopsis/Description area - REMOVED as per user request to use separate box
            
        # 3. Draw Buttons
        # Run Button
        mouse_pos = pygame.mouse.get_pos()
        is_hover_run = self.terminal_run_button_rect.collidepoint(mouse_pos)
        run_color = (80, 180, 100) if is_hover_run else (60, 140, 80)
        pygame.draw.rect(terminal_surface, run_color, self.terminal_run_button_rect, border_radius=8)
        pygame.draw.rect(terminal_surface, (100, 180, 120), self.terminal_run_button_rect, 2, border_radius=8)
        run_text = self.font_small.render("Run", True, WHITE)
        run_text_rect = run_text.get_rect(center=self.terminal_run_button_rect.center)
        terminal_surface.blit(run_text, run_text_rect)
        
        # 4. Draw code editor and console
        if self.terminal_alpha >= 255:
            self.code_editor.draw(terminal_surface)
            self.console.draw(terminal_surface)
        else:
            # Pre-render to temporary surface for fade
            editor_surface = pygame.Surface((self.code_editor.width, self.code_editor.height), pygame.SRCALPHA)
            self.code_editor.draw(editor_surface)
            editor_surface.set_alpha(self.terminal_alpha)
            terminal_surface.blit(editor_surface, (self.code_editor.x, self.code_editor.y))
            
            console_surface = pygame.Surface((self.console.width, self.console.height), pygame.SRCALPHA)
            self.console.draw(console_surface)
            console_surface.set_alpha(self.terminal_alpha)
            terminal_surface.blit(console_surface, (self.console.x, self.console.y))
        
        # 5. Controls Tip
        controls_text = self.font_small.render("[ESC] Close  [ENTER] Execute Solution", True, (150, 150, 150))
        terminal_surface.blit(controls_text, (ws_x + 20, ws_y + ws_h - 35))
        
        # Blit terminal surface if it's separate
        if self.terminal_alpha < 255:
            self.screen.blit(terminal_surface, (0, 0))
    
    def _draw_interaction_prompt(self):
        """Draw 'Press E to interact' prompt near player."""
        player_x, player_y = self.room_renderer.player_pos
        screen_x = self.room_renderer.x + player_x
        screen_y = self.room_renderer.y + player_y
        
        # Draw prompt above player
        prompt = f"[E] {self.current_interactable}"
        prompt_surface = self.font_small.render(prompt, True, (255, 255, 255))
        prompt_rect = prompt_surface.get_rect(center=(int(screen_x), int(screen_y - 40)))
        
        # Draw background with better contrast
        bg_rect = prompt_rect.inflate(30, 15)
        bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
        bg_surface.fill((0, 0, 0, 220))
        self.screen.blit(bg_surface, bg_rect)
        
        # Border
        pygame.draw.rect(self.screen, (100, 255, 100), bg_rect, 3, border_radius=8)
        
        self.screen.blit(prompt_surface, prompt_rect)
    
    def _draw_instructions(self):
        """Draw instruction text at bottom of screen."""
        instruction_y = 870
        
        if not self.terminal_visible:
            instructions = [
                "WASD/Arrows: Move | E: Interact | ESC: Exit",
            ]
        elif self.current_puzzle_id:
            # Puzzle loaded - show all options (Hint button shown separately)
            instructions = [
                "Type to edit | ENTER: New line | F5: Run | E: Close | ESC: Exit",
            ]
        else:
            # Terminal open but no puzzle (shouldn't happen often)
            instructions = [
                "E: Close terminal | ESC: Exit",
            ]
        
        for i, instruction in enumerate(instructions):
            # Dark background for better contrast
            text = self.font_instructions.render(instruction, True, (255, 255, 255))
            text_rect = text.get_rect(center=(self.width // 2, instruction_y + i * 28))
            
            # Background rectangle with padding
            bg_rect = text_rect.inflate(30, 10)
            bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
            bg_surface.fill((0, 0, 0, 180))
            self.screen.blit(bg_surface, bg_rect)
            
            self.screen.blit(text, text_rect)
    
    def _draw_exit_confirmation(self):
        """Draw exit confirmation dialog."""
        # Dark overlay
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        # Dialog box
        dialog_width = 450
        dialog_height = 220
        dialog_x = (self.width - dialog_width) // 2
        dialog_y = (self.height - dialog_height) // 2
        
        # Try to use UI asset, fallback to rectangle
        if self.confirm_dialog_image:
            scaled_dialog = pygame.transform.scale(self.confirm_dialog_image, (dialog_width, dialog_height))
            self.screen.blit(scaled_dialog, (dialog_x, dialog_y))
        else:
            pygame.draw.rect(self.screen, (40, 40, 50), (dialog_x, dialog_y, dialog_width, dialog_height), border_radius=15)
            pygame.draw.rect(self.screen, (100, 150, 255), (dialog_x, dialog_y, dialog_width, dialog_height), 3, border_radius=15)
        
        # Title
        title_font = pygame.font.Font(FONT_UI_PATH, 28)
        title = title_font.render("Exit to Menu?", True, (255, 255, 255))
        title_rect = title.get_rect(center=(self.width // 2, dialog_y + 50))
        self.screen.blit(title, title_rect)
        
        # Message
        msg_font = pygame.font.Font(FONT_UI_PATH, 18)
        msg = msg_font.render("Your progress will be saved", True, (200, 200, 200))
        msg_rect = msg.get_rect(center=(self.width // 2, dialog_y + 95))
        self.screen.blit(msg, msg_rect)
        
        # Buttons
        button_font = pygame.font.Font(FONT_UI_PATH, 22)
        yes_text = button_font.render("[Y] Yes", True, (100, 255, 100))
        no_text = button_font.render("[N] No", True, (255, 100, 100))
        
        yes_rect = yes_text.get_rect(center=(self.width // 2 - 80, dialog_y + 160))
        no_rect = no_text.get_rect(center=(self.width // 2 + 80, dialog_y + 160))
        
        self.screen.blit(yes_text, yes_rect)
        self.screen.blit(no_text, no_rect)
    
    def _draw_hint_button(self):
        """Draw the AI hint button near the terminal."""
        if not self.current_puzzle_id:
            return  # Don't show button if no puzzle loaded
        
        # Create button rect for click detection - top left, below open terminal button
        button_width = 100
        button_height = 50
        button_x = 20
        button_y = 80
        self.hint_button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
        
        # Button appearance (changes on hover and when hint is active)
        if self.hint_loading:
            bg_color = (80, 80, 120)
            border_color = (120, 120, 180)
            text_color = (200, 200, 200)
            text = "Loading..."
        elif self.show_hint:
            bg_color = (100, 60, 100)
            border_color = (180, 100, 180)
            text_color = (255, 200, 255)
            text = "💡 Hide Hint"
        elif self.hint_button_hover:
            bg_color = (60, 100, 60)
            border_color = (100, 180, 100)
            text_color = (200, 255, 200)
            text = "💡 AI Hint"
        else:
            bg_color = (40, 80, 40)
            border_color = (80, 150, 80)
            text_color = (150, 255, 150)
            text = "💡 AI Hint"
        
        # Draw button background
        pygame.draw.rect(self.screen, bg_color, self.hint_button_rect, border_radius=10)
        pygame.draw.rect(self.screen, border_color, self.hint_button_rect, 3, border_radius=10)
        
        # Draw button text
        button_font = pygame.font.Font(FONT_UI_PATH, 20)
        text_surface = button_font.render(text, True, text_color)
        text_rect = text_surface.get_rect(center=self.hint_button_rect.center)
        self.screen.blit(text_surface, text_rect)
        
        # Show hint count if hints were used
        if self.hint_count > 0:
            count_text = f"({self.hint_count})"
            count_surface = self.font_small.render(count_text, True, (200, 200, 200))
            count_rect = count_surface.get_rect(midtop=(self.hint_button_rect.centerx, self.hint_button_rect.bottom + 5))
            self.screen.blit(count_surface, count_rect)
    
    def draw(self):
        """Draw the puzzle screen."""
        self.screen.fill(BLACK)

        if self.level_complete_page_active:
            self._draw_level_complete_page()
            return
        
        # Draw level intro overlay
        if self.intro_active:
            self._draw_level_intro()
            return

        if self.puzzle.mode == "haunted-library":
            if hasattr(self.puzzle, "draw_haunted_library"):
                self.puzzle.draw_haunted_library(self.screen)
            if self.terminal_alpha > 0:
                self._draw_terminal()
            if self.terminal_visible:
                self._draw_haunted_terminal_buttons()
                self._draw_instructions()
            else:
                self.haunted_run_button_rect = None
                self.haunted_close_button_rect = None
                self.haunted_hint_button_rect = None
            self._draw_haunted_open_terminal_button()
            if self.show_exit_confirm:
                self._draw_exit_confirmation()
            return
        
        # Draw room (always visible, full screen)
        self.room_renderer.draw(self.screen)
        
        # Draw collectible snippets in the world
        self._draw_collectibles()
        
        # Draw interaction prompt if near an object
        if self.current_interactable and not self.terminal_visible:
            self._draw_interaction_prompt()
        
        # Draw terminal (code editor and console) with fade if visible or fading
        if self.terminal_alpha > 0:
            self._draw_terminal()
        
        # Draw locks (removed - puzzles are sequential)
        # self.locks.draw(self.screen)
        
        # Draw completion message
        if self.show_completion_message:
            self._draw_completion_message()
        
        # Draw success explanation panel
        if self.show_success_explanation:
            self._draw_success_explanation()
        
        # Draw exit confirmation dialog
        if self.show_exit_confirm:
            self._draw_exit_confirmation()
            return  # Don't draw other UI elements
        
        # Draw synopsis box (top right, always visible)
        self._draw_synopsis()
        
        # Draw objective tracker (bottom right)
        self._draw_objective_tracker()
        
        # Draw speech bubble above Alex
        self._draw_speech_bubble()
        
        # Draw hint button only when terminal is open (inside terminal workflow)
        if self.terminal_visible:
            self._draw_hint_button()
        else:
            self.hint_button_rect = None
            self.hint_button_hover = False
        
        # Instructions at bottom
        self._draw_instructions()
        
        # Note: Hints are now shown in the workspace modal via the [Ask Alex] button
        # (removed yellow hint box that was displayed here)
        
        # Success message (removed - success explanation dialog shows instead)
        
        # Draw snippet collection UI (inventory and workspace)
        # These should be drawn last to appear on top of everything
        if self.drag_workspace.visible:
            # Update and draw workspace modal
            mouse_pos = pygame.mouse.get_pos()
            self.drag_workspace.update()
            self.drag_workspace.draw(self.screen, mouse_pos)
        
        if self.snippet_ui.visible:
            self.snippet_ui.draw(self.screen, self.snippet_inventory)
        
        # Draw toast notification LAST so it appears on top of all modals
        if self.toast_message:
            self._draw_toast()

    def _draw_level_complete_page(self):
        """Draw full-screen level complete page."""
        # Backdrop
        self.screen.fill((8, 12, 22))
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((18, 30, 52, 190))
        self.screen.blit(overlay, (0, 0))

        # Card
        card_w, card_h = 760, 420
        card_x = (self.width - card_w) // 2
        card_y = (self.height - card_h) // 2
        pygame.draw.rect(self.screen, (20, 28, 42), (card_x, card_y, card_w, card_h), border_radius=18)
        pygame.draw.rect(self.screen, (120, 190, 255), (card_x, card_y, card_w, card_h), 3, border_radius=18)

        title_font = pygame.font.Font(FONT_PATH, 72)
        subtitle_font = pygame.font.Font(FONT_UI_PATH, 30)
        body_font = pygame.font.Font(FONT_UI_PATH, 22)

        title = title_font.render("LEVEL COMPLETE", True, (170, 235, 255))
        title_rect = title.get_rect(center=(self.width // 2, card_y + 110))
        self.screen.blit(title, title_rect)

        subtitle = subtitle_font.render(f"Level {self.level_complete_level_num} cleared!", True, (230, 245, 255))
        subtitle_rect = subtitle.get_rect(center=(self.width // 2, card_y + 180))
        self.screen.blit(subtitle, subtitle_rect)

        body = body_font.render("Amazing work. Your progress has been saved.", True, (210, 225, 245))
        body_rect = body.get_rect(center=(self.width // 2, card_y + 245))
        self.screen.blit(body, body_rect)

        prompt = body_font.render("Press ENTER / SPACE to continue", True, (140, 210, 255))
        prompt_rect = prompt.get_rect(center=(self.width // 2, card_y + 330))
        self.screen.blit(prompt, prompt_rect)
    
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
        
        # Determine level number based on puzzle ID
        level_num = 1
        if self.puzzle.puzzle_id.startswith("2"):
            level_num = 2
        
        # Render level text
        text_surface = level_font.render(f"Level {level_num}", True, WHITE)
        text_surface.set_alpha(alpha)
        
        # Center it on screen
        text_rect = text_surface.get_rect(center=(self.width // 2, self.height // 2))
        self.screen.blit(text_surface, text_rect)
    
    def _draw_synopsis(self):
    
    # --- Box dimensions and position (top right) ---
        box_width = 500
        box_height = 160
        box_x = self.width - box_width - 15
        box_y = 15
        padding = 12

        box_rect = pygame.Rect(box_x, box_y, box_width, box_height)

    # --- Create transparent rounded background ---
        box_surface = pygame.Surface((box_width, box_height), pygame.SRCALPHA)

    # Background (RGBA — last value controls transparency)
        pygame.draw.rect(
            box_surface,
            (15, 15, 25, 220),  # More opaque for readability
            box_surface.get_rect(),
            border_radius=16
        )

    # Border
        pygame.draw.rect(
            box_surface,
            (80, 80, 120, 180),
            box_surface.get_rect(),
            width=2,
            border_radius=16
        )

    # Blit rounded box onto screen
        self.screen.blit(box_surface, box_rect.topleft)

    # --- Room/location label (emoji supported) ---
        room_emoji_font = pygame.font.SysFont(
        'segoeuiemoji,applegothic,notocoloremoji',
        16
        )

        room_text = room_emoji_font.render(
            f"📍 {self.puzzle.room}",
            True,
            CYAN
        )

        self.screen.blit(room_text, (box_x + padding, box_y + padding))

    # --- Synopsis text wrapping ---
        synopsis = getattr(
            self.puzzle,
            'synopsis',
            'A mysterious puzzle awaits...'
        )

        words = synopsis.replace('\n', ' ').split(' ')
        lines = []
        current_line = ""
        max_width = box_width - (padding * 2)

        for word in words:
            test_line = current_line + word + " "
            test_surface = self.font_synopsis.render(test_line, True, WHITE)

            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line.strip())
                current_line = word + " "

        if current_line:
            lines.append(current_line.strip())

    # --- Render wrapped lines (limit to 6 lines) ---
        y_offset = box_y + padding + 25

        for line in lines[:6]:
            line_text = self.font_synopsis.render(line, True, WHITE)
            self.screen.blit(line_text, (box_x + padding, y_offset))
            y_offset += 20

    
    
    def _draw_objective_tracker(self):
        """Draw game-style objective HUD in bottom right corner."""
        if not self.objective_text:
            return  # Don't draw if no objective
        
        # HUD dimensions and position (bottom right)
        hud_width = 300
        hud_height = 90
        hud_x = self.width - hud_width - 20
        hud_y = self.height - hud_height - 20
        
        # Create semi-transparent HUD surface
        hud_surface = pygame.Surface((hud_width, hud_height), pygame.SRCALPHA)
        
        # Layered background for depth (game-style)
        # Outer glow
        pygame.draw.rect(hud_surface, (40, 80, 120, 100), 
                        (0, 0, hud_width, hud_height), border_radius=12)
        # Main background
        pygame.draw.rect(hud_surface, (20, 30, 45, 220), 
                        (3, 3, hud_width - 6, hud_height - 6), border_radius=10)
        # Inner highlight
        pygame.draw.rect(hud_surface, (30, 50, 70, 180), 
                        (6, 6, hud_width - 12, hud_height - 12), border_radius=8)
        # Accent border
        pygame.draw.rect(hud_surface, (100, 160, 220, 255), 
                        (2, 2, hud_width - 4, hud_height - 4), 2, border_radius=11)
        
        # Quest icon and title
        try:
            icon_font = pygame.font.SysFont('segoeuiemoji,applegothic,notocoloremoji', 20)
            icon = icon_font.render("📋", True, (180, 220, 255))
            hud_surface.blit(icon, (15, 12))
        except:
            # Fallback if emoji font fails
            pass
        
        title_font = pygame.font.SysFont('segoeui,arial,helvetica', 13, bold=True)
        title_text = title_font.render("QUEST", True, (160, 200, 255))
        hud_surface.blit(title_text, (45, 15))
        
        # Objective description
        desc_font = pygame.font.SysFont('segoeui,arial,helvetica', 14)
        desc_text = desc_font.render(self.objective_text, True, (220, 230, 240))
        hud_surface.blit(desc_text, (15, 40))
        
        # Progress bar if applicable
        if self.objective_total > 0:
            bar_width = hud_width - 30
            bar_height = 16
            bar_x = 15
            bar_y = hud_height - bar_height - 12
            
            # Bar background with gradient effect
            pygame.draw.rect(hud_surface, (30, 40, 55, 255), 
                           (bar_x, bar_y, bar_width, bar_height), border_radius=8)
            pygame.draw.rect(hud_surface, (60, 80, 100, 255), 
                           (bar_x, bar_y, bar_width, bar_height), 2, border_radius=8)
            
            # Progress fill with gradient
            progress_ratio = self.objective_progress / self.objective_total if self.objective_total > 0 else 0
            fill_width = int(bar_width * progress_ratio)
            
            if fill_width > 0:
                # Create gradient fill
                for i in range(fill_width):
                    gradient_factor = i / bar_width
                    color_r = int(80 + 70 * gradient_factor)
                    color_g = int(200 - 50 * gradient_factor)
                    color_b = int(120 - 40 * gradient_factor)
                    pygame.draw.line(hud_surface, (color_r, color_g, color_b), 
                                   (bar_x + i, bar_y + 2), (bar_x + i, bar_y + bar_height - 2))
                
                # Progress bar inner border
                pygame.draw.rect(hud_surface, (150, 255, 150, 200), 
                               (bar_x, bar_y, fill_width, bar_height), 1, border_radius=8)
            
            # Progress text with shadow
            progress_font = pygame.font.SysFont('segoeui,arial,helvetica', 12, bold=True)
            progress_str = f"{self.objective_progress}/{self.objective_total}"
            
            # Shadow
            shadow_text = progress_font.render(progress_str, True, (0, 0, 0))
            shadow_rect = shadow_text.get_rect(center=(bar_x + bar_width // 2 + 1, bar_y + bar_height // 2 + 1))
            hud_surface.blit(shadow_text, shadow_rect)
            
            # Main text
            progress_text = progress_font.render(progress_str, True, (255, 255, 255))
            text_rect = progress_text.get_rect(center=(bar_x + bar_width // 2, bar_y + bar_height // 2))
            hud_surface.blit(progress_text, text_rect)
        
        # Blit HUD to screen
        self.screen.blit(hud_surface, (hud_x, hud_y))
    
    def _draw_toast(self):
        """Draw toast notification at bottom right corner with LLM friend avatar and centered text."""
        # Calculate fade based on remaining time
        fade_duration = 20  # frames for fade out
        if self.toast_timer < fade_duration:
            alpha = int(255 * (self.toast_timer / fade_duration))
        else:
            alpha = 255
        
        # Load LLM friend image
        try:
            llm_image = self._load_ui_asset('LLM_friend.png', (50, 50))
        except:
            llm_image = None
        
        # Toast padding and dimensions
        toast_padding = 15
        avatar_size = 50
        avatar_margin = 10
        max_text_width = 380  # Max width for text
        
        # Create smaller font for toast text
        toast_font = pygame.font.SysFont('segoeuiemoji,applegothic,notocoloremoji', 14)
        
        # Word wrap the message - handle newlines and special characters
        normalized_text = self.toast_message.replace('\t', '    ').replace('\r', '')
        lines = []
        
        for paragraph in normalized_text.split('\n'):
            if not paragraph.strip():
                lines.append("")
                continue
            
            words = paragraph.split(' ')
            current_line = ""
            
            for word in words:
                if not word.strip():
                    continue
                test_line = (current_line + " " + word) if current_line else word
                test_width = toast_font.size(test_line)[0]
                
                if test_width < max_text_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line.strip())
                    current_line = word
            
            if current_line:
                lines.append(current_line.strip())
        
        # Calculate toast dimensions
        line_height = toast_font.get_height() + 4
        text_height = len(lines) * line_height + toast_padding * 2
        content_width = max((toast_font.size(line)[0] for line in lines), default=200)
        
        # Total width includes avatar + margin + text
        toast_width = avatar_size + avatar_margin + content_width + toast_padding * 2
        toast_height = max(avatar_size + toast_padding * 2, text_height)
        
        # Position (bottom right)
        toast_x = max(30, self.width - toast_width - 30)
        toast_y = self.height - toast_height - 30
        
        # Create toast surface with transparency
        toast_surface = pygame.Surface((toast_width, toast_height), pygame.SRCALPHA)
        
        # Draw background (dialogue box style)
        bg_color = (40, 40, 50, int(220 * alpha / 255))
        pygame.draw.rect(toast_surface, bg_color, (0, 0, toast_width, toast_height), border_radius=12)
        
        # Draw border (light blue)
        border_color = (150, 200, 255, int(alpha * 0.8))
        pygame.draw.rect(toast_surface, border_color, (0, 0, toast_width, toast_height), 3, border_radius=12)
        
        # Draw avatar image
        if llm_image:
            llm_image.set_alpha(alpha)
            avatar_rect = llm_image.get_rect(topleft=(toast_padding, (toast_height - avatar_size) // 2))
            toast_surface.blit(llm_image, avatar_rect)
        
        # Draw text (centered, right of avatar) with top padding
        text_x = avatar_size + avatar_margin + toast_padding
        text_start_y = (toast_height - text_height) // 2 + 8  # Added 8px top padding
        
        for i, line in enumerate(lines):
            line_text = toast_font.render(line, True, (255, 255, 255))
            line_text.set_alpha(alpha)
            toast_surface.blit(line_text, (text_x, text_start_y + i * line_height))
        
        # Blit to screen
        self.screen.blit(toast_surface, (toast_x, toast_y))
    
    def _draw_completion_message(self):
        """Draw room completion celebration message."""
        # Create large celebration overlay
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        # Celebration text
        celebration_font = pygame.font.Font(FONT_PATH, 64)
        text = celebration_font.render("🎉 ROOM COMPLETE! 🎉", True, (255, 215, 0))
        text_rect = text.get_rect(center=(self.width // 2, self.height // 2 - 50))
        self.screen.blit(text, text_rect)
        
        # Subtitle
        subtitle_font = pygame.font.Font(FONT_UI_PATH, 28)
        subtitle = subtitle_font.render("Exit door unlocked! Press E to continue.", True, WHITE)
        subtitle_rect = subtitle.get_rect(center=(self.width // 2, self.height // 2 + 50))
        self.screen.blit(subtitle, subtitle_rect)
    
    def _draw_success_explanation(self):
        """Draw success explanation panel with green success theme."""
        # Create semi-transparent overlay
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # Explanation text with word wrapping
        explanation_font = pygame.font.SysFont('segoeuiemoji,applegothic,notocoloremoji', 18)
        padding = 25
        panel_width = 700
        max_width = panel_width - (padding * 2)
        
        # Word wrap the explanation - handle newlines and special characters
        # First, normalize and split by newlines to preserve intentional line breaks
        normalized_text = self.success_explanation_text.replace('\t', '    ')  # Convert tabs to spaces
        lines = []
        
        # Process each paragraph (separated by newlines)
        for paragraph in normalized_text.split('\n'):
            if not paragraph.strip():
                lines.append("")  # Preserve empty lines
                continue
            
            # Word wrap this paragraph
            words = paragraph.split(' ')
            current_line = ""
            
            for word in words:
                # Skip empty words from multiple spaces
                if not word.strip():
                    continue
                
                test_line = (current_line + " " + word) if current_line else word
                test_surface = explanation_font.render(test_line, True, WHITE)
                
                if test_surface.get_width() <= max_width:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line.strip())
                    current_line = word
            
            if current_line:
                lines.append(current_line.strip())
        
        # Calculate responsive panel height based on content
        line_height = 30
        header_height = 120  # Space for emoji and "CORRECT!" text
        footer_height = 50   # Space for footer
        text_height = len(lines) * line_height
        panel_height = header_height + text_height + footer_height + (padding * 2)
        
        # Minimum height to keep it reasonable
        panel_height = max(300, min(panel_height, self.height - 100))
        
        panel_x = (self.width - panel_width) // 2
        panel_y = (self.height - panel_height) // 2
        
        # Draw panel background with green accent
        pygame.draw.rect(self.screen, (20, 40, 20), (panel_x, panel_y, panel_width, panel_height), border_radius=10)
        pygame.draw.rect(self.screen, (80, 255, 120), (panel_x, panel_y, panel_width, panel_height), 3, border_radius=10)
        
        # Success header with emoji
        header_font = pygame.font.Font(FONT_PATH, 48)
        emoji_font = pygame.font.SysFont('segoeuiemoji,applegothic,notocoloremoji', 48)
        emoji_text = emoji_font.render("✅", True, (80, 255, 120))
        header_text = header_font.render(" CORRECT!", True, (80, 255, 120))
        
        # Center both together
        total_width = emoji_text.get_width() + header_text.get_width()
        start_x = (self.width - total_width) // 2
        
        self.screen.blit(emoji_text, (start_x, panel_y + 30))
        self.screen.blit(header_text, (start_x + emoji_text.get_width(), panel_y + 30))
        
        # Render wrapped lines (left-aligned with padding)
        text_x = panel_x + padding
        y_offset = panel_y + header_height
        
        for line in lines:
            line_text = explanation_font.render(line, True, WHITE)
            self.screen.blit(line_text, (text_x, y_offset))
            y_offset += line_height
        
        # Footer instruction (positioned below all text)
        footer_font = pygame.font.Font(FONT_UI_PATH, 16)
        footer_text = footer_font.render("This panel will close automatically...", True, (150, 150, 150))
        footer_rect = footer_text.get_rect(center=(self.width // 2, panel_y + panel_height - 20))
        self.screen.blit(footer_text, footer_rect)

