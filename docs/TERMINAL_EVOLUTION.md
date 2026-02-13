# Terminal Evolution: Two Game Modes

## 🎮 **Current Implementation: Hybrid System**

The game now supports **TWO learning modes** that can coexist:

---

## Mode 1: **Syntax Debugging** (Traditional)

**Current Implementation:** ✅ Working

### How It Works:

1. **Interact with puzzle objects** (E key near objects)
2. **Terminal opens** showing buggy code
3. **Edit the code** line-by-line to fix syntax errors
4. **Press ENTER** to test your fix
5. **Solve the bug** to unlock progress

### Used For:

-   Level 1: Basic Python syntax (lists, loops, conditionals)
-   Level 2: Common mistakes and debugging skills

### Example Puzzle:

```python
# Bug: Using = instead of .append()
students = ["Alice", "Bob"]
attendance = []
for student in students:
    attendance = student  # ❌ Bug!
```

**Fix:** Change `attendance = student` to `attendance.append(student)`

---

## Mode 2: **Computational Thinking** (New Design)

**Current Implementation:** 🔄 Partially Ready (UI exists, puzzle structure needs completion)

### How It Works:

1. **Explore the room** to find glowing code snippets
2. **Press E** to collect snippets (they go to inventory)
3. **Press I** to view your collected snippets
4. **Interact with puzzle objects** to open the **Drag-Drop Workspace**
5. **Drag snippets** from your inventory into solution slots
6. **Arrange snippets** in the correct order/structure
7. **Press Run** to test your assembled solution

### Used For:

-   Level 2: Recursion patterns (base case, recursive step)
-   Level 3: Dynamic programming (memoization, tabulation)

### Example Puzzle:

**Puzzle:** "Build a factorial function"

**Slots in Workspace:**

```
[Base Case]      ← Drag "if n <= 1: return 1" here
[Recursive Step] ← Drag "return n * factorial(n-1)" here
```

**Available Snippets to Collect:**

-   🔥 "if n <= 1: return 1" (base case)
-   🔁 "return n \* factorial(n-1)" (recursive call)
-   🔀 "if n % 2 == 0" (wrong snippet)
-   ➕ "count += 1" (wrong snippet)

**Goal:** Choose and arrange the correct snippets to build a working function.

---

## 📊 **Which Mode When?**

| Level   | Primary Mode           | Why                                      |
| ------- | ---------------------- | ---------------------------------------- |
| Level 1 | Syntax Debugging       | Learn Python basics, fix simple mistakes |
| Level 2 | **Both**               | Transition from debugging to building    |
| Level 3 | Computational Thinking | Build complex recursive/DP solutions     |

---

## 🎯 **Current Status**

### ✅ **Implemented:**

-   Snippet collection system (sparkles in world)
-   Inventory UI (press I)
-   Snippet detail view (click on snippets)
-   Drag-drop workspace UI skeleton
-   Save/load inventory to JSON

### 🔄 **Needs Completion:**

-   Drag-drop workspace integration with puzzles
-   Puzzle slot definitions (what slots does each puzzle need?)
-   Solution validation (check if snippets are in correct slots)
-   Visual feedback for correct/incorrect arrangements

### 🆕 **To-Do for Full Computational Thinking Mode:**

1. Create puzzle definitions with slots
    ```python
    # Example structure
    puzzle = {
        "slots": [
            {"name": "Base Case", "accepts": ["L2P1", "L2P2"]},
            {"name": "Recursive Step", "accepts": ["L2P3"]}
        ],
        "correct_solution": ["L2P1", "L2P3"]
    }
    ```
2. Wire up drag-drop workspace to puzzle validation
3. Add "Run" button to execute assembled code
4. Create Level 2-3 puzzles using this system

---

## 🤔 **Recommendation**

**For Now:** Keep using **Syntax Debugging mode** for Level 1 (it's working great!)

**For Later:** Transition to **Computational Thinking mode** in Levels 2-3 where:

-   Recursion is taught through pattern assembly (not debugging)
-   DP solutions are built block-by-block
-   Understanding structure matters more than syntax

**Hybrid Approach:** Some puzzles use debugging, others use assembly - pick what's best for each concept!

---

## 🎓 **Educational Value**

### Syntax Debugging:

-   ✅ Teaches attention to detail
-   ✅ Builds debugging skills
-   ✅ Immediate feedback loop
-   ❌ Can feel like "fixing someone else's mess"

### Computational Thinking:

-   ✅ Teaches problem decomposition
-   ✅ Reinforces pattern recognition
-   ✅ Feels like building/creating
-   ✅ Perfect for complex algorithms
-   ❌ Requires more planning upfront

**Both have value!** Use debugging for foundations, assembly for advanced concepts.
