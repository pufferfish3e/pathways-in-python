# 🎮 Complete Gameplay Walkthrough

## 📺 **Current Implementation Status**

### ✅ **Working Now (Syntax Debugging Mode):**

1. **Start Level**

    - Enter DETENTION HALL (Level 1)
    - See sparkles ✨ scattered around room
    - Each sparkle = code snippet to collect

2. **Collect Snippets**

    - Walk near sparkle (get close)
    - Prompt appears: `[E] Collect 🔥 Sequential Execution`
    - Press **E** to collect
    - Toast shows: "📦 Collected: Sequential Execution"
    - **Saved to JSON immediately**

3. **View Inventory**

    - Press **I** (anytime, anywhere)
    - Inventory window opens with collected snippets
    - Each card shows:
        - 🔥 Icon (emoji sprite)
        - Snippet name
        - Description preview
        - Code preview (first line)
        - Category tag
    - **Click any card** to see full details (description + full code)
    - Press **I** again to close

4. **Solve Puzzles**

    - Walk near puzzle object (📋 Whiteboard, 💻 Terminal, etc.)
    - Prompt appears: `[E] 📋 Whiteboard`
    - Press **E** to interact
    - **Terminal opens** (code editor mode)
    - See buggy code that needs fixing
    - **Edit code** using:
        - Click lines to position cursor
        - Type to add text
        - Arrow keys to navigate
        - Backspace to delete
    - **Press ENTER** to test solution
    - Console shows results
    - **If correct:** Puzzle solved, lock unlocks
    - **If wrong:** Try again or press hint button

5. **Get Hints**

    - While terminal is open (solving puzzle)
    - Click **💡 AI Hint** button (right side)
    - Alex analyzes your code and gives personalized hint
    - Click again to hide hint

6. **Complete Level**
    - Solve all required puzzles (e.g., 5 puzzles for Level 1)
    - All 3 locks unlock (top of screen)
    - Door becomes 🔓 (green)
    - Walk to door, press **E** to exit
    - **Inventory auto-saves**
    - Return to level select

---

### 🔄 **Partially Implemented (Drag-Drop Mode):**

**Status:** UI exists, not integrated with puzzles yet

**Intended Flow:**

1. Collect snippets (same as above) ✅
2. Walk neatpuzzle object
3. Press E → **Drag-Drop Workspace opens** (currently opens terminal instead) ❌
4. See puzzle slots like:
    ```
    Build a Factorial Function:
    [Base Case]     ← Empty slot
    [Recursive Step] ← Empty slot
    ```
5. Available snippets shown on right side
6. **Drag** collected snippets into slots
7. Press **Run** button to test
8. If correct → Puzzle solved

**What Needs Implementation:**

-   Puzzle definitions with slots (what snippets go where)
-   Drag-drop workspace integration (open instead of terminal)
-   Solution validation system
-   Run button + execution logic

---

## 🎯 **Current Game Mode: SYNTAX DEBUGGING**

### **Controls:**

-   **WASD / Arrow Keys** - Move player
-   **E** - Interact (collect snippets, open puzzles, exit doors)
-   **I** - Open/close inventory
-   **ENTER** - Submit code solution (when terminal open)
-   **ESC** - Exit to menu
-   **TAB** - Switch focus (room ↔ editor)
-   **Click** - Position cursor in code editor
-   **Click Inventory Cards** - View snippet details

### **Visual Guide:**

```
Room View (Exploring):
┌─────────────────────────────────────┐
│ DETENTION HALL    🔒🔒🔒            │  ← Room name + locks
│                                     │
│     [Player] 👤                     │  ← You
│          ⭐ [Snippet]                │  ← Collectible (sparkles)
│                                     │
│     📋 [Whiteboard]  💻 [Terminal]  │  ← Puzzle objects
│         [E]            [E]          │  ← Press E prompts
│                                     │
│     Alex 🤖                          │  ← AI buddy
│   "Press E to interact!"           │  ← Speech bubble
│                                     │
└─────────────────────────────────────┘
    WASD: Move | E: Interact | I: Inventory | ESC: Exit
```

```
Puzzle View (Solving):
┌─────────────────────────────────────┐
│ CODE EDITOR        💡 AI Hint       │  ← Terminal + Hint button
│ ─────────────────  ─────────────    │
│  1 students = []                    │  ← Buggy code (editable)
│  2 for student in students:         │
│  3     attendance = student  ← Bug! │  ← Your cursor here
│  4 print(attendance)                │
│ ─────────────────────────────────── │
│ OUTPUT:                             │  ← Console
│ ❌ Error: Expected list, got str    │
│ Fix the code and press ENTER!      │
└─────────────────────────────────────┘
    Type to edit | ENTER: Submit | E: Close | I: Inventory
```

```
Inventory View:
┌─────────────────────────────────────┐
│ 📦 Code Snippet Inventory  5 coll.  │
│ ─────────────────────────────────── │
│ ┌─────────────────────────────────┐ │
│ │ 🔥 Sequential Execution         │ │  ← Click to see details
│ │ Execute statements in order...  │ │
│ │ print("Hello")                  │ │
│ │ [Sequence]                      │ │
│ └─────────────────────────────────┘ │
│ ┌─────────────────────────────────┐ │
│ │ 🔀 Conditional Logic            │ │
│ │ Make decisions with if/else...  │ │
│ │ if score > 90:                  │ │
│ │ [Conditional]                   │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘
         Press [I] to close
```

---

## 🔧 **Collectible Sprites: Current Implementation**

**Q: Do collectibles use original sprites?**
**A: Currently using EMOJI icons (🔥, 🔀, 🔁, etc.) with sparkle effects**

### Types of Collectibles:

-   **🔥 Sequential Execution** - Orange glow
-   **🔀 Conditional Logic** - Blue glow
-   **🔁 Loop Patterns** - Purple glow
-   **➕ Accumulator Pattern** - Green glow
-   **🌳 Recursion** - Cyan glow
-   etc.

### Visual Effect:

```
    ⭐
   ⭐🔥⭐     ← Animated sparkles
    ⭐        ← Emoji icon in center
              ← Rotating star shape
[E] Collect 🔥 Sequential Execution
```

**Recommendation:**

-   **Keep emoji icons** - They're clear, colorful, work instantly
-   **Alternative:** You could add PNG sprites if you want custom designs
-   **Hybrid:** Use emoji + sparkle animation (current) + optional border sprite

---

## 📝 **Save System: What Gets Saved**

**File:** `src/save_data.json`

**Auto-saves when:**

-   ✅ Collecting any snippet (immediate)
-   ✅ Solving any puzzle
-   ✅ Completing a level
-   ✅ Exiting to menu (ESC → Yes)
-   ✅ Closing game

**What's saved:**

```json
{
    "completed_levels": [1],
    "unlocked_levels": [1, 2],
    "puzzles_solved": {
        "1A": true,
        "1B": true
    },
    "collected_snippets": ["L1P1", "L1P2", "L1P3"],
    "viewed_cutscenes": ["level_1_intro"],
    "player_character": "male",
    "first_time_player": false
}
```

**On game restart:**

-   ✅ Inventory restored (collected snippets respawn in inventory)
-   ✅ Progress restored (solved puzzles stay solved)
-   ✅ Level unlocks restored
-   ✅ Collectibles won't respawn if already collected

---

## 🎓 **Level 1: Syntax Debugging Mode**

**Puzzles (5 total):**

1. **📋 Whiteboard** (1A) - Attendance System (lists & append)
2. **💻 Terminal** (1B) - Loop counter (iteration)
3. **🗄️ Cabinet** (1C) - Conditional check (if/else)
4. **📚 Desk** (1D) - Accumulator pattern (sum)
5. **🚪 Door** (1E) - Final challenge (combination)

**Learning Goals:**

-   Fix syntax errors
-   Understand lists, loops, conditionals
-   Debug Python code
-   Build problem-solving skills

**Current Status:** ✅ Puzzle 1A exists, needs 4 more puzzles

---

## 💭 **Question: Should We Enable Drag-Drop Mode?**

### **Option 1: Keep Current (Recommended)**

-   Finish 4 more Level 1 syntax puzzles
-   Keep debugging mode for all levels
-   Simple, focused, working now
-   **Pros:** Fast to finish, proven educational value
-   **Cons:** Less "game-like", more traditional

### **Option 2: Add Drag-Drop (More Work)**

-   Wire up workspace to puzzles
-   Create slot-based puzzle definitions
-   Add solution validation
-   **Pros:** More engaging, innovative, visual learning
-   **Cons:** 2-3 hours more dev work, two systems to maintain

### **Option 3: Hybrid (Best of Both)**

-   Level 1: Keep debugging (learn syntax)
-   Level 2-3: Use drag-drop (learn patterns/algorithms)
-   **Pros:** Each method used where it shines
-   **Cons:** Two systems, more complex

---

## 🚀 **Next Steps Based on Your Choice:**

### **If keeping debugging mode:**

1. Create 4 more Level 1 puzzles (1B-1E)
2. Test full level walkthrough
3. Polish UI/feedback
4. Ready to ship!

### **If adding drag-drop:**

1. Define puzzle slots structure
2. Wire workspace to open on E press
3. Add drag-from-inventory logic
4. Implement solution validation
5. Create 5 Level 1 assembly puzzles

### **If hybrid:**

1. Finish Level 1 with debugging
2. Build drag-drop for Level 2
3. Test both systems
4. Create Level 2-3 content

---

## 🎮 **How to Complete a Level (Current System):**

1. **Start level** → Spawn in room
2. **Explore** → Find all 5 sparkle collectibles
3. **Collect snippets** → Press E near each one
4. **Check inventory** → Press I to see collection
5. **Approach puzzle object** → Walk near it
6. **Interact** → Press E to open terminal
7. **Read Alex's hint** → Speech bubble explains problem
8. **Fix the bug** → Edit code, test with ENTER
9. **Click AI Hint** → If stuck, get personalized help
10. **Solve puzzle** → Lock unlocks (visual feedback)
11. **Repeat** → Do all 5 puzzles
12. **Exit** → Walk to green door, press E
13. **Level complete!** → Progress saved, next level unlocked

**Time per level:** ~10-15 minutes

---

## ❓ **What Do You Want?**

**Please choose:**

1. **"Keep debugging, finish Level 1"** → I'll create puzzles 1B-1E
2. **"Enable drag-drop mode"** → I'll wire up the workspace
3. **"Show me both working"** → I'll create one of each as demo

Let me know and I'll patch accordingly! 🔧
