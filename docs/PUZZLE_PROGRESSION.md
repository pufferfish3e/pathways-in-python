# 🎮 Complete Puzzle Progression Guide

## Overview: 15 Puzzles Across 3 Levels

This document provides a quick reference for all puzzles in the computational thinking redesign.

---

## 📊 Level Summary

| Level | Theme            | Concept                  | Puzzles | Difficulty  |
| ----- | ---------------- | ------------------------ | ------- | ----------- |
| **1** | Pattern Library  | Decomposition & Patterns | 5       | ⭐ Easy     |
| **2** | Infinite Archive | Recursion                | 5       | ⭐⭐ Medium |
| **3** | Memory Chamber   | Dynamic Programming      | 5       | ⭐⭐⭐ Hard |

---

## 📚 Level 1: The Pattern Library

**Theme:** Breaking problems into steps, recognizing patterns  
**Room:** Small library with scattered pattern cards

| #   | Puzzle Name           | Object            | Concept              | Learning Goal      |
| --- | --------------------- | ----------------- | -------------------- | ------------------ |
| 1.1 | The Sequence Scroll   | 📜 Ancient Scroll | Sequential execution | Order matters      |
| 1.2 | The Conditional Shelf | 📚 Bookshelf      | If-statements        | Making decisions   |
| 1.3 | The Repeating Ritual  | 🕯️ Candelabra     | For loops            | Avoid repetition   |
| 1.4 | The Archive List      | 🗂️ Card Catalog   | List processing      | Count & accumulate |
| 1.5 | The Master Organizer  | 🔐 Vault          | Combine all          | Integration        |

### Collectible Snippets:

```python
# 1. Sequential steps
candle1.light()
candle2.light()

# 2. Conditional logic
if book.color == "red":
    left_shelf.add(book)

# 3. Loops
for candle in candles:
    candle.light()

# 4. List processing
for book in books:
    if book.age > 100:
        count += 1

# 5. Combination (uses all above)
```

---

## 🔄 Level 2: The Infinite Archive

**Theme:** Breaking problems into smaller copies of themselves  
**Room:** Recursive architecture (room within room)

| #   | Puzzle Name             | Object            | Concept          | Learning Goal     |
| --- | ----------------------- | ----------------- | ---------------- | ----------------- |
| 2.1 | The Base Condition      | 🚪 Ancient Door   | Base case        | When to stop      |
| 2.2 | The Countdown Chronicle | 📚 Book Stack     | Simple recursion | n → n-1 pattern   |
| 2.3 | The List Processor      | 🗂️ Filing Cabinet | List recursion   | Head + tail       |
| 2.4 | The Branching Archive   | 🌳 Tree Shelf     | Tree recursion   | Multiple branches |
| 2.5 | The Merge Master        | 🔐 Vault          | Divide-conquer   | Split & merge     |

### Collectible Snippets:

```python
# 1. Base case
if books == []:
    return "Done!"

# 2. Simple recursion
def countdown(n):
    if n == 0:
        return
    countdown(n - 1)

# 3. List recursion
def process(items):
    if not items:
        return []
    return [process_first(items[0])] + process(items[1:])

# 4. Tree recursion
def search_tree(node):
    if node is None:
        return False
    return search_tree(node.left) or search_tree(node.right)

# 5. Merge (divide and conquer)
def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    return merge(merge_sort(arr[:mid]), merge_sort(arr[mid:]))
```

### Visual Animations:

-   Call stack visualization
-   Tree traversal animation
-   Recursive splitting and merging

---

## ⚡ Level 3: The Memory Chamber

**Theme:** Avoiding redundant work through memoization/tabulation  
**Room:** Chamber with performance monitors

| #   | Puzzle Name            | Object                 | Concept         | Learning Goal   |
| --- | ---------------------- | ---------------------- | --------------- | --------------- |
| 3.1 | The Inefficient Ritual | 🧮 Calculating Machine | Naive recursion | See the problem |
| 3.2 | The Memory Scroll      | 💾 Memoization Tome    | Memoization     | Cache results   |
| 3.3 | The Table Builder      | 📊 DP Table            | Tabulation      | Bottom-up DP    |
| 3.4 | The Coin Collector     | 🪙 Treasury            | Optimization    | Minimum coins   |
| 3.5 | The Master Optimizer   | 🔐 Chamber             | Complex DP      | Knapsack/LCS    |

### Collectible Snippets:

```python
# 1. Naive (slow)
def fib(n):
    if n <= 1:
        return n
    return fib(n-1) + fib(n-2)  # Exponential!

# 2. Memoization
memo = {}
def fib_memo(n):
    if n in memo:
        return memo[n]
    if n <= 1:
        return n
    memo[n] = fib_memo(n-1) + fib_memo(n-2)
    return memo[n]

# 3. Tabulation
def fib_dp(n):
    dp = [0] * (n + 1)
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i-1] + dp[i-2]
    return dp[n]

# 4. Coin change
def min_coins(amount, coins):
    dp = [float('inf')] * (amount + 1)
    dp[0] = 0
    for i in range(1, amount + 1):
        for coin in coins:
            if i >= coin:
                dp[i] = min(dp[i], dp[i - coin] + 1)
    return dp[amount]

# 5. Knapsack (2D DP)
def knapsack(items, capacity):
    dp = [[0] * (capacity + 1) for _ in range(len(items) + 1)]
    # ... fill table logic
```

### Visual Animations:

-   Performance counter (calculations)
-   Call tree explosion (naive)
-   Memoization cache hits (green)
-   DP table filling animation
-   Before/after comparison

---

## 🎯 Learning Progression

### Cumulative Skills:

**After Level 1:**

-   Sequential thinking
-   Conditional logic
-   Loops and iteration
-   List processing
-   Problem decomposition

**After Level 2:**

-   Recursive thinking
-   Base cases
-   Call stack understanding
-   Tree structures
-   Divide and conquer

**After Level 3:**

-   Optimization mindset
-   Overlapping subproblems
-   Memoization technique
-   Bottom-up building
-   Time/space complexity awareness

---

## 🎮 Gameplay Flow Per Puzzle

### Standard Puzzle Template:

1. **Enter Room**

    - See 5 puzzle objects
    - Each has a glowing collectible nearby

2. **Exploration Phase**

    - Walk around room (WASD)
    - Press `E` near collectibles to grab them
    - Read snippet descriptions in inventory (`I`)

3. **Learning Phase** (Optional)

    - Press `Tab` to open reference docs
    - AI-generated explanations for current concept
    - Python syntax examples

4. **Assembly Phase**

    - Interact with puzzle object (`E`)
    - Opens drag-and-drop workspace
    - Drag collected snippets into slots
    - Snippets have labels (Base, Recursive, Combine, etc.)

5. **Execution Phase**

    - Press "Run Solution"
    - Watch animated execution
    - Success → Toast + unlock next puzzle
    - Failure → Hint about what went wrong

6. **Completion**
    - 5/5 puzzles solved → Room unlocked
    - Exit door opens
    - Progress saved automatically

---

## 🗺️ Room Layouts

### Level 1: Pattern Library (Simple)

```
┌─────────────────────────┐
│     🚪 Exit (locked)    │
│  📜  📚  📜  🕯️  📖   │
│  Collectibles scattered  │
│         👤              │
│       Player            │
│    🗂️         🔐       │
└─────────────────────────┘
```

### Level 2: Infinite Archive (Nested)

```
┌─────────────────────────┐
│  🚪  📚  🚪             │
│      Portal to inner    │
│  📜   🌀  ┌──────┐     │
│  Mirror  │Nested│      │
│          │Room  │      │
│  👤     │ 📜📜│      │
│ Player   └──────┘      │
│  🔄                    │
└─────────────────────────┘
```

### Level 3: Memory Chamber (Performance)

```
┌─────────────────────────┐
│       🚪 Exit           │
│  💾  ⚡  💾  📊  💾   │
│  Performance monitors   │
│                         │
│  ⏱️    👤     🔍      │
│ Timer  Player  Analyzer │
│         🔐              │
└─────────────────────────┘
```

---

## 📋 Implementation Checklist

### Per-Level Requirements:

-   [ ] Design room layout (coordinates, object placement)
-   [ ] Create 5 puzzle object definitions
-   [ ] Write 5 code snippet contents
-   [ ] Generate AI doc templates for concepts
-   [ ] Implement puzzle assembly logic
-   [ ] Create execution animations
-   [ ] Test full level playthrough
-   [ ] Balance difficulty curve

---

## 🎨 Visual Design Notes

### Collectible Appearance:

-   ✨ Sparkle/glow effect
-   📜 Scroll icon (Level 1)
-   🔄 Recursive symbol (Level 2)
-   💾 Memory chip (Level 3)

### UI Colors:

-   **Level 1:** Green (beginner, growth)
-   **Level 2:** Purple (recursive, magical)
-   **Level 3:** Blue (efficiency, optimization)

### Animation Speeds:

-   Collection: 0.3s
-   Drag-drop: Smooth follow cursor
-   Execution: 0.5s per step (adjustable)
-   Success: 1.0s celebration

---

## 🚀 Implementation Priority

### Phase 1: Core (Week 1)

1. Collectible system
2. Inventory UI
3. Drag-drop workspace

### Phase 2: Level 1 (Week 1-2)

4. All 5 Level 1 puzzles
5. Basic animations

### Phase 3: Levels 2-3 (Week 2-3)

6. Level 2 puzzles + recursion viz
7. Level 3 puzzles + DP viz

### Phase 4: Polish (Week 3-4)

8. Docs system
9. Sound effects
10. Playtesting

---

**Total Puzzles:** 15  
**Total Collectibles:** 15 code snippets  
**Total Concepts:** 12+ (sequences, loops, conditions, recursion, DP, etc.)  
**Estimated Playtime:** 3-5 hours for complete game

---

🎮 **Ready to build! Starting with Phase 1...**
