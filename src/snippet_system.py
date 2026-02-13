"""Code snippet collection system for computational thinking gameplay."""

import pygame
from typing import List, Dict, Optional, Tuple
import math


class CodeSnippet:
    """Represents a collectible code fragment."""
    
    def __init__(self, id: str, name: str, description: str, code: str, 
                 category: str, level: int, puzzle_id: str, icon: str = "📜"):
        """Initialize a code snippet.
        
        Args:
            id: Unique identifier (e.g., "L1P1_sequence")
            name: Display name (e.g., "Sequential Steps")
            description: What it does (e.g., "Execute commands in order")
            code: The Python code snippet
            category: Type (e.g., "sequential", "conditional", "loop", "recursive", "dp")
            level: Which level (1, 2, or 3)
            puzzle_id: Associated puzzle (e.g., "1.1", "2.3")
            icon: Visual representation (emoji or sprite path)
        """
        self.id = id
        self.name = name
        self.description = description
        self.code = code
        self.category = category
        self.level = level
        self.puzzle_id = puzzle_id
        self.icon = icon
        self.collected = False
        
    def collect(self):
        """Mark snippet as collected."""
        self.collected = True
    
    def to_dict(self) -> dict:
        """Serialize for saving."""
        return {
            'id': self.id,
            'collected': self.collected
        }
    
    @classmethod
    def from_dict(cls, data: dict, snippet_library: Dict[str, 'CodeSnippet']) -> Optional['CodeSnippet']:
        """Deserialize from save data."""
        snippet_id = data.get('id')
        if snippet_id in snippet_library:
            snippet = snippet_library[snippet_id]
            if data.get('collected'):
                snippet.collect()
            return snippet
        return None


class CollectibleSnippet:
    """Physical collectible in the game world."""
    
    def __init__(self, snippet: CodeSnippet, x: float, y: float, collection_radius: float = 40):
        """Initialize a collectible.
        
        Args:
            snippet: The code snippet this represents
            x: X position in room
            y: Y position in room
            collection_radius: Distance at which player can collect
        """
        self.snippet = snippet
        self.x = x
        self.y = y
        self.collection_radius = collection_radius
        self.collected = False
        self.sparkle_timer = 0
        self.float_offset = 0  # For gentle floating animation
        
    def update(self, dt: float = 1/60):
        """Update animations.
        
        Args:
            dt: Delta time in seconds
        """
        if not self.collected:
            self.sparkle_timer += dt
            self.float_offset = math.sin(self.sparkle_timer * 2) * 3  # Gentle float
    
    def is_near_player(self, player_x: float, player_y: float) -> bool:
        """Check if player is close enough to collect.
        
        Args:
            player_x: Player X position
            player_y: Player Y position
            
        Returns:
            True if within collection radius
        """
        if self.collected:
            return False
        
        distance = math.sqrt((self.x - player_x)**2 + (self.y - player_y)**2)
        return distance <= self.collection_radius
    
    def collect(self):
        """Collect this snippet."""
        if not self.collected:
            self.collected = True
            self.snippet.collect()


class SnippetInventory:
    """Manages player's collected snippets."""
    
    def __init__(self):
        """Initialize empty inventory."""
        self.snippets: Dict[str, CodeSnippet] = {}  # id -> snippet
        
    def add_snippet(self, snippet: CodeSnippet):
        """Add a snippet to inventory.
        
        Args:
            snippet: The snippet to add
        """
        self.snippets[snippet.id] = snippet
        snippet.collect()
    
    def has_snippet(self, snippet_id: str) -> bool:
        """Check if player has a specific snippet.
        
        Args:
            snippet_id: The snippet ID to check
            
        Returns:
            True if snippet is in inventory
        """
        return snippet_id in self.snippets
    
    def get_snippets_by_category(self, category: str) -> List[CodeSnippet]:
        """Get all snippets of a specific category.
        
        Args:
            category: Category to filter by
            
        Returns:
            List of matching snippets
        """
        return [s for s in self.snippets.values() if s.category == category]
    
    def get_snippets_for_puzzle(self, puzzle_id: str) -> List[CodeSnippet]:
        """Get all snippets for a specific puzzle.
        
        Args:
            puzzle_id: Puzzle ID (e.g., "1.1")
            
        Returns:
            List of snippets for that puzzle
        """
        return [s for s in self.snippets.values() if s.puzzle_id == puzzle_id]
    
    def count_by_level(self, level: int) -> int:
        """Count snippets collected for a level.
        
        Args:
            level: Level number (1, 2, 3)
            
        Returns:
            Number of snippets collected
        """
        return len([s for s in self.snippets.values() if s.level == level])
    
    def to_dict(self) -> dict:
        """Serialize inventory for saving."""
        return {
            'snippets': [s.to_dict() for s in self.snippets.values()]
        }
    
    @classmethod
    def from_dict(cls, data: dict, snippet_library: Dict[str, CodeSnippet]) -> 'SnippetInventory':
        """Deserialize from save data."""
        inventory = cls()
        for snippet_data in data.get('snippets', []):
            snippet = CodeSnippet.from_dict(snippet_data, snippet_library)
            if snippet:
                inventory.add_snippet(snippet)
        return inventory


class SnippetLibrary:
    """Central repository of all game snippets."""
    
    def __init__(self):
        """Initialize snippet library."""
        self.snippets: Dict[str, CodeSnippet] = {}
        self._load_level_1_snippets()
        self._load_level_2_snippets()
        self._load_level_3_snippets()
    
    def _load_level_1_snippets(self):
        """Load Level 1: Pattern Library snippets."""
        
        # Puzzle 1.1: The Sequence Scroll
        self.add_snippet(CodeSnippet(
            id="L1P1_sequence",
            name="Sequential Steps",
            description="Execute commands in order, one after another.",
            code="""# Sequential execution
candle1.light()
candle2.light()
candle3.light()""",
            category="sequential",
            level=1,
            puzzle_id="1.1",
            icon="📜"
        ))
        
        # Puzzle 1.2: The Conditional Shelf
        self.add_snippet(CodeSnippet(
            id="L1P2_conditional",
            name="Check Condition",
            description="Make decisions based on conditions (if-else).",
            code="""# Conditional logic
if book.color == "red":
    left_shelf.add(book)
else:
    right_shelf.add(book)""",
            category="conditional",
            level=1,
            puzzle_id="1.2",
            icon="📚"
        ))
        
        # Puzzle 1.3: The Repeating Ritual
        self.add_snippet(CodeSnippet(
            id="L1P3_loop",
            name="Repeat Action",
            description="Use loops to repeat actions instead of copying code.",
            code="""# Loop through items
for candle in candles:
    candle.light()""",
            category="loop",
            level=1,
            puzzle_id="1.3",
            icon="🕯️"
        ))
        
        # Puzzle 1.4: The Archive List
        self.add_snippet(CodeSnippet(
            id="L1P4_accumulator",
            name="Count Items",
            description="Keep track of results as you process a list.",
            code="""# Count with accumulator
count = 0
for book in books:
    if book.age > 100:
        count += 1""",
            category="accumulator",
            level=1,
            puzzle_id="1.4",
            icon="🗂️"
        ))
        
        # Puzzle 1.5: Master Organizer (uses multiple snippets)
        self.add_snippet(CodeSnippet(
            id="L1P5_combination",
            name="Combine Patterns",
            description="Use multiple patterns together to solve complex problems.",
            code="""# Combining concepts
# Sort, filter, and process""",
            category="combination",
            level=1,
            puzzle_id="1.5",
            icon="🔐"
        ))
    
    def _load_level_2_snippets(self):
        """Load Level 2: Recursion snippets."""
        
        # Puzzle 2.1: The Base Condition
        self.add_snippet(CodeSnippet(
            id="L2P1_base_case",
            name="Base Case",
            description="Stop condition to prevent infinite recursion.",
            code="""# Base case - when to stop
if books == []:
    return "Done!\"""",
            category="base_case",
            level=2,
            puzzle_id="2.1",
            icon="🛑"
        ))
        
        # Puzzle 2.2: The Countdown Chronicle
        self.add_snippet(CodeSnippet(
            id="L2P2_simple_recursion",
            name="Recursive Step",
            description="Call the function again with a smaller problem.",
            code="""# Simple recursion
def remove_books(n):
    if n == 0:
        return
    print(f"Removing book {n}")
    remove_books(n - 1)  # Smaller problem""",
            category="recursion",
            level=2,
            puzzle_id="2.2",
            icon="📚"
        ))
        
        # Puzzle 2.3: The List Processor
        self.add_snippet(CodeSnippet(
            id="L2P3_list_recursion",
            name="Process List",
            description="Split list into first item and rest, process recursively.",
            code="""# List recursion (head + tail)
def process(cards):
    if not cards:
        return []
    first = cards[0]
    rest = cards[1:]
    return [process_card(first)] + process(rest)""",
            category="list_recursion",
            level=2,
            puzzle_id="2.3",
            icon="🗂️"
        ))
        
        # Puzzle 2.4: The Branching Archive
        self.add_snippet(CodeSnippet(
            id="L2P4_tree_recursion",
            name="Tree Recursion",
            description="Multiple recursive calls (left and right branches).",
            code="""# Tree recursion
def search_tree(node):
    if node is None:
        return False
    if node.has_treasure:
        return True
    return search_tree(node.left) or search_tree(node.right)""",
            category="tree_recursion",
            level=2,
            puzzle_id="2.4",
            icon="🌳"
        ))
        
        # Puzzle 2.5: The Merge Master
        self.add_snippet(CodeSnippet(
            id="L2P5_divide_conquer",
            name="Divide & Conquer",
            description="Split problem, solve recursively, merge results.",
            code="""# Divide and conquer
def organize(scrolls):
    if len(scrolls) <= 1:
        return scrolls
    mid = len(scrolls) // 2
    left = organize(scrolls[:mid])
    right = organize(scrolls[mid:])
    return merge(left, right)""",
            category="divide_conquer",
            level=2,
            puzzle_id="2.5",
            icon="🔀"
        ))
    
    def _load_level_3_snippets(self):
        """Load Level 3: Dynamic Programming snippets."""
        
        # Puzzle 3.1: The Inefficient Ritual
        self.add_snippet(CodeSnippet(
            id="L3P1_naive",
            name="Naive Recursion",
            description="Simple but slow - recalculates same values many times.",
            code="""# Naive recursion (exponential!)
def fib(n):
    if n <= 1:
        return n
    return fib(n-1) + fib(n-2)  # Wasteful!""",
            category="naive",
            level=3,
            puzzle_id="3.1",
            icon="🐌"
        ))
        
        # Puzzle 3.2: The Memory Scroll
        self.add_snippet(CodeSnippet(
            id="L3P2_memoization",
            name="Memoization",
            description="Remember calculated results to avoid redundant work.",
            code="""# Memoization - cache results
memo = {}
def fib_memo(n):
    if n in memo:
        return memo[n]
    if n <= 1:
        return n
    memo[n] = fib_memo(n-1) + fib_memo(n-2)
    return memo[n]""",
            category="memoization",
            level=3,
            puzzle_id="3.2",
            icon="💾"
        ))
        
        # Puzzle 3.3: The Table Builder
        self.add_snippet(CodeSnippet(
            id="L3P3_tabulation",
            name="Bottom-Up DP",
            description="Build solutions from smallest to largest (tabulation).",
            code="""# Bottom-up tabulation
def fib_dp(n):
    if n <= 1:
        return n
    dp = [0] * (n + 1)
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i-1] + dp[i-2]
    return dp[n]""",
            category="tabulation",
            level=3,
            puzzle_id="3.3",
            icon="📊"
        ))
        
        # Puzzle 3.4: The Coin Collector
        self.add_snippet(CodeSnippet(
            id="L3P4_optimization",
            name="DP Optimization",
            description="Find the best solution (minimum/maximum).",
            code="""# Optimization DP
def min_coins(amount, coins):
    dp = [float('inf')] * (amount + 1)
    dp[0] = 0
    for i in range(1, amount + 1):
        for coin in coins:
            if i >= coin:
                dp[i] = min(dp[i], dp[i - coin] + 1)
    return dp[amount]""",
            category="optimization",
            level=3,
            puzzle_id="3.4",
            icon="🪙"
        ))
        
        # Puzzle 3.5: The Master Optimizer
        self.add_snippet(CodeSnippet(
            id="L3P5_2d_dp",
            name="2D DP Table",
            description="Complex problems need multi-dimensional tables.",
            code="""# 2D DP (Knapsack)
def knapsack(items, capacity):
    n = len(items)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for w in range(capacity + 1):
            if items[i-1].weight <= w:
                take = items[i-1].value + dp[i-1][w - items[i-1].weight]
                skip = dp[i-1][w]
                dp[i][w] = max(take, skip)
            else:
                dp[i][w] = dp[i-1][w]
    return dp[n][capacity]""",
            category="2d_dp",
            level=3,
            puzzle_id="3.5",
            icon="🏆"
        ))
    
    def add_snippet(self, snippet: CodeSnippet):
        """Add a snippet to the library.
        
        Args:
            snippet: Snippet to add
        """
        self.snippets[snippet.id] = snippet
    
    def get_snippet(self, snippet_id: str) -> Optional[CodeSnippet]:
        """Get a snippet by ID.
        
        Args:
            snippet_id: The snippet ID
            
        Returns:
            The snippet, or None if not found
        """
        return self.snippets.get(snippet_id)
    
    def get_snippets_for_level(self, level: int) -> List[CodeSnippet]:
        """Get all snippets for a specific level.
        
        Args:
            level: Level number (1, 2, 3)
            
        Returns:
            List of snippets for that level
        """
        return [s for s in self.snippets.values() if s.level == level]
    
    def get_snippets_for_puzzle(self, puzzle_id: str) -> List[CodeSnippet]:
        """Get all snippets for a specific puzzle.
        
        Args:
            puzzle_id: Puzzle ID (e.g., "1.1")
            
        Returns:
            List of snippets for that puzzle
        """
        return [s for s in self.snippets.values() if s.puzzle_id == puzzle_id]
