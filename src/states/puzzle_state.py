"""Puzzle state for displaying and solving puzzles in-game."""

import pygame
import threading
from .base_state import BaseState
from ..puzzle_ui import CodeEditor, PuzzleConsole, GameRoomRenderer, LockDisplay, SpeechBubble, SnippetInventoryUI, DragDropWorkspace
from ..constants import *
from ..puzzles import (
    Puzzle1AAttendance, Puzzle1BLoopCounter, Puzzle1CConditional, 
    Puzzle1DAccumulator, Puzzle1EFinalChallenge,
    Puzzle2ABookSorting, Puzzle2BCandleLighting, Puzzle2CBookshelf, 
    Puzzle2DCardCatalog, Puzzle2EMasterArchive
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
        # Terminal components (positioned when shown)
        self.code_editor = CodeEditor(150, 200, 900, 400)
        self.console = PuzzleConsole(150, 610, 900, 250)
        self.locks = LockDisplay(50, 30, 3)
        self.speech_bubble = SpeechBubble(max_width=350)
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
        self.font_emoji = pygame.font.SysFont('segoeuiemoji,applegothic,notocoloremoji', 20)
        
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
        self.current_interactable = None  # Object player can interact with
        self.interaction_distance = 50  # pixels
        
        # Confirmation dialog
        self.show_exit_confirm = False
        self.confirm_dialog_image = self._load_ui_asset('dialog.png', (400, 200))
        
        # Object-to-puzzle mapping
        self.object_puzzle_map = {
            # Level 1: Detention Hall
            "📋 Whiteboard": "1A",
            "💻 Terminal": "1B",
            "🗄️ Cabinet": "1C",
            "📚 Desk": "1D",
            "🚪 Locked Door": "1E",
            # Level 2: Library
            "📚 Bookshelf": "2A",
            "🕯️ Candelabra": "2B",
            "📖 Reading Table": "2C",
            "🗂️ Card Catalog": "2D",
            "🚪 Master Archive": "2E",
        }
        
        # Room puzzle definitions
        self.room_puzzles = {
            "LIBRARY": ["2A", "2B", "2C", "2D", "2E"],
            "DETENTION HALL": ["1A", "1B", "1C", "1D", "1E"],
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
        """Load UI asset image."""
        try:
            img = pygame.image.load(f'assets/ui/{filename}')
            if size:
                img = pygame.transform.scale(img, size)
            return img
        except (pygame.error, FileNotFoundError) as e:
            print(f"Warning: Could not load UI asset '{filename}': {e}")
            return None
    
    def _load_collectible_placeholder(self):
        """Load placeholder image for collectibles."""
        try:
            img = pygame.image.load('assets/Puzzles/Music Room/The Phantom Grand Piano.png')
            # Scale to a reasonable size (64x64 pixels)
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
        else:
            # Default setup
            self._setup_detention_room()
    
    def _setup_detention_room(self):
        """Setup the detention hall room layout."""
        # Add ONLY the puzzle object for now (simplified for testing)
        self.room_renderer.add_object(1, 2, "📋 Whiteboard", (100, 100, 150))
        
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
        for gx in range(1, 11):  # Columns 1-10 (avoid edges)
            for gy in range(1, 7):  # Rows 1-6 (avoid edges)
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
                    
                    # Show feedback WITHOUT revealing the keyword
                    remaining = len(self.puzzle.get_keywords()) - len(self.current_puzzle_keywords)
                    # Removed toast notifications - using objective tracker instead
                    # if remaining > 0:
                    #     self._show_toast(f"✨ Code piece collected! — {remaining} more to find!")
                    # else:
                    #     self._show_toast(f"🎉 All code pieces found! Find the puzzle object!")
                    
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
        
        # Check if intro has been viewed before
        level_intro_id = f"level_{self.puzzle.puzzle_id[0]}_intro"
        if self.game_app.save_manager.has_viewed_cutscene(level_intro_id):
            self.intro_active = False  # Skip intro if already seen
        
        else:
            self.intro_active = True  # Show intro first time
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
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                mouse_x, mouse_y = event.pos
                
                # Handle drag-drop workspace (higher priority)
                if self.drag_workspace.visible:
                    result = self.drag_workspace.handle_mouse_down((mouse_x, mouse_y))
                    if result == 'execute':
                        # Play button clicked - validate solution
                        self._validate_drag_drop_solution()
                    elif result == 'hint':
                        # Hint button clicked - generate AI hint as toast
                        if self.current_puzzle_id:
                            self.hint_count += 1  # Increment hint counter
                            self._generate_workspace_hint()
                    return
                
                # Handle inventory UI clicks
                if self.snippet_ui.visible:
                    self.snippet_ui.handle_click((mouse_x, mouse_y), self.snippet_inventory)
                    return
                
                # Check hint button click (if terminal visible and button exists)
                if self.terminal_visible and self.hint_button_rect and self.hint_button_rect.collidepoint(mouse_x, mouse_y):
                    # Handle hint button click
                    if self.current_puzzle_id:
                        if self.show_hint:
                            # Toggle off
                            self.show_hint = False
                            self.hint_text = ""
                        else:
                            # Toggle on and generate hint
                            self.show_hint = True
                            self.hint_count += 1  # Increment hint counter
                            self._generate_ai_hint()
                    else:
                        # No puzzle loaded - show toast
                        self._show_toast("No puzzle loaded. Interact with a puzzle object first!")
                    return  # Don't process other clicks
                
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
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:  # Left click release
                if self.drag_workspace.visible:
                    self.drag_workspace.handle_mouse_up(event.pos)
        
        # Track mouse hover for hint button
        if event.type == pygame.MOUSEMOTION:
            if self.terminal_visible and self.hint_button_rect:
                self.hint_button_hover = self.hint_button_rect.collidepoint(event.pos)
        
        elif event.type == pygame.TEXTINPUT:
            # Handle text input only when editor is focused
            if self.focused_area == "editor" and event.text:
                current_line = self.code_editor.edited_lines.get(self.code_editor.cursor_line, self.code_editor.code_lines[self.code_editor.cursor_line])
                new_line = current_line[:self.code_editor.cursor_pos] + event.text + current_line[self.code_editor.cursor_pos:]
                self.code_editor.edit_line(self.code_editor.cursor_line, new_line)
                self.code_editor.cursor_pos += len(event.text)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # Close workspace if visible, otherwise show exit confirmation
                if self.drag_workspace.visible:
                    self.drag_workspace.hide()
                    self.focused_area = "room"
                else:
                    # Show confirmation dialog
                    self.show_exit_confirm = True
            elif event.key == pygame.K_RETURN:
                # Validate drag-drop solution or submit code
                if self.drag_workspace.visible and self.focused_area == "workspace":
                    self._validate_drag_drop_solution()
                elif self.terminal_visible:  # Only submit if terminal is visible
                    self._try_submit_code()
            elif event.key == pygame.K_UP:
                # Scroll keywords up in workspace
                if self.drag_workspace.visible and self.focused_area == "workspace":
                    self.drag_workspace.scroll_up()
            elif event.key == pygame.K_DOWN:
                # Scroll keywords down in workspace
                if self.drag_workspace.visible and self.focused_area == "workspace":
                    self.drag_workspace.scroll_down()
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
    
    def update(self):
        """Update puzzle state."""
        # Update intro timer
        if self.intro_active:
            self.intro_timer += self.game_app.clock.get_time()
            if self.intro_timer >= self.intro_duration:
                self.intro_active = False
                # Mark intro as viewed so it doesn't play again
                level_intro_id = f"level_{self.puzzle.puzzle_id[0]}_intro"
                self.game_app.save_manager.mark_cutscene_viewed(level_intro_id)
        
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
            
            # NEW: Check if all keywords collected for this puzzle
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
            
            # Load code for this object
            self._load_object_code(self.current_interactable)
            self._show_toast(f"Editing: {self.current_interactable}")
            
            # Show Alex's dialogue about the problem
            dialogue = self._get_object_dialogue(self.current_interactable)
            self.speech_bubble.show_message(dialogue, typewriter=True, auto_hide_frames=180)
        else:
            # Close terminal - save current code if editing an object
            if self.current_interactable and self.current_puzzle_id:
                edited_code = self.code_editor.get_edited_code()
                self.object_code_states[self.current_interactable] = edited_code
                self._show_toast("Code saved!")
            
            self.terminal_visible = False
            self.focused_area = "room"
            pygame.key.stop_text_input()  # Disable text input to prevent movement issues
    
    def _exit_room(self):
        """Exit the completed room and return to level select."""
        # Save inventory before exiting
        snippet_ids = list(self.snippet_inventory.snippets.keys())
        self.game_app.save_manager.save_inventory(snippet_ids)
        
        # Mark level as complete if this was the last room
        level_num = int(self.puzzle.puzzle_id[0]) if self.puzzle.puzzle_id else 1
        self.game_app.save_manager.complete_level(level_num)
        
        # Show completion message
        print(f"Level {level_num} complete! Returning to level select...")
        
        # Return to level select
        self.game_app.change_state(GameStateEnum.LEVEL_SELECT)
    
    def _get_object_dialogue(self, object_name: str) -> str:
        """Get Alex's dialogue for a specific object."""
        dialogues = {
            "📚 Bookshelf": "These books won't sort properly! The counter isn't incrementing. Can you fix the code?",
            "🗂️ Card Catalog": "The card catalog system is broken! Something's wrong with the loop logic.",
            "📖 Podium": "The librarian's record system has a bug. Help me debug it!",
            "🛒 Return Cart": "Books won't return to their shelves. There's an error in the sorting algorithm!",
            "📖 Reading Table": "The reading log won't update. Check the variable assignments!",
            "📋 Whiteboard": "The attendance system is stuck! It's not counting students correctly.",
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
        # Check if we have saved code for this object
        if object_name in self.object_code_states:
            self.code_editor.set_code(self.object_code_states[object_name])
            return
        
        # Get puzzle ID for this object
        puzzle_id = self.object_puzzle_map.get(object_name)
        
        if puzzle_id:
            # Load the appropriate puzzle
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
                "2E": Puzzle2EMasterArchive
            }
            
            puzzle_class = puzzle_map.get(puzzle_id)
            if puzzle_class:
                temp_puzzle = puzzle_class()
                self.code_editor.set_code(temp_puzzle.get_buggy_code())
                self.current_puzzle_id = puzzle_id
                self.hint_count = 0  # Reset hint counter for new puzzle
            else:
                self.code_editor.set_code("# Puzzle not found")
                self.current_puzzle_id = None
                self.hint_count = 0
        else:
            # No puzzle mapped to this object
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
    
    def _generate_ai_hint(self):
        """Generate an AI-powered hint in background thread."""
        if self.hint_loading:
            return  # Already generating
        
        if not self.llm_assistant.llm:
            # No AI available, use static fallback
            self.hint_text = self.puzzle.get_alex_hint()
            return
        
        # Start loading
        self.hint_loading = True
        self.hint_text = "🤔 Alex is thinking..."
        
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
            except Exception as e:
                print(f"Error generating AI hint: {e}")
                # Fallback to static hint
                self.hint_text = self.puzzle.get_alex_hint()
            finally:
                self.hint_loading = False
        
        # Start thread
        thread = threading.Thread(target=generate_hint_async, daemon=True)
        thread.start()
    
    def _generate_workspace_hint(self):
        """Generate an AI-powered hint for workspace modal display as a toast."""
        if not self.current_puzzle_id:
            return
        
        if not self.llm_assistant.llm:
            # No AI available, use static fallback
            hint = self.puzzle.get_alex_hint()
            self._show_toast(f"alex: {hint}", duration=240)
            return
        
        # Show loading state
        self._show_toast("🤔 alex: thinking...", duration=120)
        
        # Generate hint in background thread
        def generate_hint_async():
            try:
                # Get current code and error context
                current_code = ""  # Workspace is drag-drop, not code-based
                buggy_code = self.puzzle.get_buggy_code()
                
                # Get last error if available
                last_error = None
                
                # Generate AI hint
                hint = self.llm_assistant.generate_hint(
                    puzzle_code=buggy_code,
                    error_message=last_error,
                    player_attempt=current_code,
                    puzzle_title=self.puzzle.title,
                    attempts=self.puzzle.attempts,
                    hint_count=self.hint_count
                )
                
                # Extract just the hint text (remove "alex:" prefix if added)
                hint_text = hint.replace("alex:", "").strip()
                # Limit to 10 words
                words = hint_text.split()
                if len(words) > 10:
                    hint_text = " ".join(words[:10])
                
                # Display as toast with 4+ second duration for longer text
                duration = max(180, len(words) * 20)
                self._show_toast(f"alex: {hint_text}", duration=duration)
            except Exception as e:
                print(f"Error generating workspace hint: {e}")
                # Fallback to static hint
                hint = self.puzzle.get_alex_hint()
                self._show_toast(f"alex: {hint}", duration=240)
        
        # Start thread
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
        """Draw speech bubble - above Alex when exploring, top left when terminal is open."""
        if self.terminal_visible:
            # Draw in top left corner when terminal is visible
            self.speech_bubble.draw(self.screen, 30, 120, anchor="top-left")
        else:
            # Draw above Alex when exploring the room
            if len(self.room_renderer.npcs) > self.alex_npc_index:
                alex_x, alex_y, _, _ = self.room_renderer.npcs[self.alex_npc_index]
                # Convert to screen coordinates
                screen_x = self.room_renderer.x + alex_x
                screen_y = self.room_renderer.y + alex_y
                # Draw bubble above Alex
                self.speech_bubble.draw(self.screen, int(screen_x), int(screen_y), anchor="bottom")
    
    def _draw_terminal(self):
        """Draw terminal (code editor and console) with fade effect."""
        # Create a semi-transparent surface for fade effect
        if self.terminal_alpha < 255:
            terminal_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        else:
            terminal_surface = self.screen
        
        # Draw dark overlay behind terminal
        overlay_alpha = int(self.terminal_alpha * 0.7)
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, overlay_alpha))
        terminal_surface.blit(overlay, (0, 0))
        
        # Draw code editor
        if self.terminal_alpha >= 255:
            self.code_editor.draw(terminal_surface)
        else:
            # Pre-render to temporary surface for fade
            editor_surface = pygame.Surface((self.code_editor.width, self.code_editor.height), pygame.SRCALPHA)
            self.code_editor.draw(editor_surface)
            editor_surface.set_alpha(self.terminal_alpha)
            terminal_surface.blit(editor_surface, (self.code_editor.x, self.code_editor.y))
        
        # Draw console
        if self.terminal_alpha >= 255:
            self.console.draw(terminal_surface)
        else:
            console_surface = pygame.Surface((self.console.width, self.console.height), pygame.SRCALPHA)
            self.console.draw(console_surface)
            console_surface.set_alpha(self.terminal_alpha)
            terminal_surface.blit(console_surface, (self.console.x, self.console.y))
        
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
                "WASD/Arrows: Move | E: Interact | I: Inventory | ESC: Exit",
            ]
        elif self.current_puzzle_id:
            # Puzzle loaded - show all options (Hint button shown separately)
            instructions = [
                "Type to edit | ENTER: Submit | E: Close | I: Inventory | ESC: Exit",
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
        
        # Position button to the right of the code editor
        button_width = 140
        button_height = 50
        button_x = self.code_editor.x + self.code_editor.width + 20
        button_y = self.code_editor.y + 20
        
        # Create button rect for click detection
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
        
        # Draw level intro overlay
        if self.intro_active:
            self._draw_level_intro()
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
        
        # Draw toast notification
        if self.toast_message:
            self._draw_toast()
        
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
        
        # Draw hint button (if terminal is visible)
        if self.terminal_visible:
            self._draw_hint_button()
        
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
        """Draw the puzzle synopsis/description box in top right corner."""
        # Box dimensions and position (top right)
        box_width = 500
        box_height = 110  # Increased height for better wrapping
        box_x = self.width - box_width - 15
        box_y = 15
        padding = 12
        
        # Draw background box with border
        pygame.draw.rect(self.screen, (15, 15, 25), (box_x, box_y, box_width, box_height))
        pygame.draw.rect(self.screen, (80, 80, 120), (box_x, box_y, box_width, box_height), 2)
        
        # Draw room/location label with emoji support
        room_emoji_font = pygame.font.SysFont('segoeuiemoji,applegothic,notocoloremoji', 16)
        room_text = room_emoji_font.render(f"📍 {self.puzzle.room}", True, CYAN)
        self.screen.blit(room_text, (box_x + padding, box_y + padding))
        
        # Draw synopsis text with proper wrapping
        synopsis = getattr(self.puzzle, 'synopsis', 'A mysterious puzzle awaits...')
        y_offset = box_y + padding + 25
        max_width = box_width - (padding * 2)
        
        # Word wrap the synopsis
        words = synopsis.replace('\\n', ' ').split(' ')
        lines = []
        current_line = ""
        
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
        
        # Render wrapped lines
        for line in lines[:3]:  # Limit to 3 lines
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
        icon_font = pygame.font.SysFont('segoeuiemoji,applegothic,notocoloremoji', 20)
        icon = icon_font.render("📋", True, (180, 220, 255))
        hud_surface.blit(icon, (15, 12))
        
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
        """Draw toast notification at bottom right corner."""
        # Calculate fade based on remaining time
        fade_duration = 20  # frames for fade out
        if self.toast_timer < fade_duration:
            alpha = int(255 * (self.toast_timer / fade_duration))
        else:
            alpha = 255
        
        # Toast dimensions
        toast_padding = 20
        toast_text = self.font_emoji.render(self.toast_message, True, (255, 255, 255))
        toast_width = toast_text.get_width() + toast_padding * 2
        toast_height = toast_text.get_height() + toast_padding
        toast_x = self.width - toast_width - 30  # Right side with margin
        toast_y = self.height - toast_height - 30  # Bottom with margin
        
        # Draw background
        bg_surface = pygame.Surface((toast_width, toast_height), pygame.SRCALPHA)
        bg_surface.fill((40, 200, 100, min(200, alpha)))  # Green background
        self.screen.blit(bg_surface, (toast_x, toast_y))
        
        # Draw border
        border_color = (100, 255, 150, alpha)
        pygame.draw.rect(self.screen, border_color, 
                        (toast_x, toast_y, toast_width, toast_height), 3, border_radius=10)
        
        # Draw text
        toast_text.set_alpha(alpha)
        text_rect = toast_text.get_rect(center=(toast_x + toast_width // 2, toast_y + toast_height // 2))
        self.screen.blit(toast_text, text_rect)
    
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
        
        # Panel dimensions
        panel_width = 700
        panel_height = 400
        panel_x = (self.width - panel_width) // 2
        panel_y = (self.height - panel_height) // 2
        padding = 25
        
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
        
        self.screen.blit(emoji_text, (start_x, panel_y + 60))
        self.screen.blit(header_text, (start_x + emoji_text.get_width(), panel_y + 60))
        
        # Explanation text with word wrapping
        explanation_font = pygame.font.SysFont('segoeuiemoji,applegothic,notocoloremoji', 18)
        y_offset = panel_y + 130
        max_width = panel_width - (padding * 2)
        
        # Word wrap the explanation
        words = self.success_explanation_text.split(' ')
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + word + " "
            test_surface = explanation_font.render(test_line, True, WHITE)
            
            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line.strip())
                current_line = word + " "
        
        if current_line:
            lines.append(current_line.strip())
        
        # Render wrapped lines
        for line in lines[:8]:  # Limit to 8 lines
            line_text = explanation_font.render(line, True, WHITE)
            line_rect = line_text.get_rect(center=(self.width // 2, y_offset))
            self.screen.blit(line_text, line_rect)
            y_offset += 30
        
        # Footer instruction
        footer_font = pygame.font.Font(FONT_UI_PATH, 18)
        footer_text = footer_font.render("This panel will close automatically...", True, (150, 150, 150))
        footer_rect = footer_text.get_rect(center=(self.width // 2, panel_y + panel_height - 40))
        self.screen.blit(footer_text, footer_rect)