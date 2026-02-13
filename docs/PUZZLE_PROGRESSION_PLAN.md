# Puzzle Progression Plan (Puzzles 2-4)

## Overview

This document outlines the difficulty progression for puzzles 2-4 in the Detention Hall room. Each puzzle builds upon the computational thinking concepts from Puzzle 1 (Loops) with gradually increasing complexity and abstraction.

---

## Puzzle 2: List Comprehension Introduction

**Room:** Computer Lab  
**Computational Thinking Concept:** List comprehension (functional loops)  
**Difficulty:** Easy-Medium

### Scenario

Students need to quickly filter the attendance list to find only present students. Alex suggests using a more Pythonic approach: list comprehension.

### Puzzle Mechanics

-   **More options, fewer slots** - 10 keywords, 4 slots
-   **Keywords:** `for`, `student`, `in`, `students`, `if`, `present`, `[`, `]`, `attendance`, `students` (duplicates)
-   **Shorter code template** - Single line with brackets and comprehension syntax

### Concept Linkage

-   Builds on Puzzle 1's loop understanding (uses `for` and `in`)
-   Introduces list comprehension as a more concise alternative
-   Teaches functional programming thinking

### Code Template

```
Code Template (filled so far):
[student for student in students if student['present']]
```

### Expected Slots

1. `[` (opening bracket)
2. `for` (loop keyword)
3. `if` (conditional in comprehension)
4. `]` (closing bracket)

### Hint

"Think about filtering only the items that meet a condition. List comprehension puts the loop inside square brackets."

---

## Puzzle 3: Dictionary Iteration

**Room:** Library  
**Computational Thinking Concept:** Working with dictionaries and key-value iteration  
**Difficulty:** Medium

### Scenario

The library has a book ordering system. Students must learn to iterate through book records (stored as dictionaries) to process orders efficiently.

### Puzzle Mechanics

-   **Options closer together, similar but different statements** - 8 keywords, 5 slots
-   **Keywords:** `for`, `book`, `in`, `books.items()`, `.get()`, `order`, `key`, `value`
-   **Longer code** - Multiple lines with dictionary methods

### Concept Linkage

-   Builds on loop understanding from Puzzle 1
-   Introduces dictionaries and `.items()` method
-   Shows different iteration patterns (index vs. key-value pairs)

### Code Template

```
Code Template (filled so far):
book_orders = {}
for key, value in books.items():
    if key == 'Biology':
        book_orders[key] = value
```

### Expected Slots

1. `for` (starts iteration)
2. `in` (iteration operator)
3. `books.items()` (dictionary method)
4. `key` (first variable in unpacking)
5. `value` (second variable in unpacking)

### Hint

"Dictionaries store data as key-value pairs. The .items() method lets you loop through both."

---

## Puzzle 4: Code Statement Arrangement

**Room:** Science Lab  
**Computational Thinking Concept:** Algorithmic thinking & statement ordering  
**Difficulty:** Medium-Hard

### Scenario

A chemistry experiment automation system needs the procedure steps in the correct order. Students must arrange full Python statements in logical sequence.

### Puzzle Mechanics

-   **Full statements to arrange** - 5 complete statement snippets, no single keywords
-   **Longer code segments** - Each "keyword" is a 1-2 line statement
-   **Requires understanding logic flow** - Must sequence imports, initialization, loops, and output correctly

### Concept Linkage

-   Synthesizes knowledge from Puzzles 1-3
-   Introduces algorithmic thinking (step sequencing)
-   Shows the importance of statement order in real code

### Code Template

```
Code Template (filled so far):
[Statement 1]
[Statement 2]
[Statement 3]
[Statement 4]
[Statement 5]
```

### Available Statements (keywords)

1. `import math`
2. `result = []`
3. `for compound in compounds:`
4. `    result.append(math.sqrt(compound))`
5. `print(result)`

### Expected Slots

1. `import math` (imports must come first)
2. `result = []` (initialize before use)
3. `for compound in compounds:` (loop setup)
4. `    result.append(math.sqrt(compound))` (loop body)
5. `print(result)` (output after processing)

### Hint

"Start by thinking about the logical flow: imports first, then variables, then loops, then output. What needs to happen before something else?"

---

## Difficulty Progression Summary

| Puzzle | Room           | Concept               | Keywords | Slots | Difficulty | Key Skill              |
| ------ | -------------- | --------------------- | -------- | ----- | ---------- | ---------------------- |
| 1      | Detention Hall | Loops                 | ~10      | 4     | Easy       | Basic syntax           |
| 2      | Computer Lab   | List Comprehension    | 10       | 4     | Easy-Med   | Functional thinking    |
| 3      | Library        | Dictionary Iteration  | 8        | 5     | Medium     | Data structure mastery |
| 4      | Science Lab    | Statement Arrangement | 5        | 5     | Med-Hard   | Algorithmic sequencing |

---

## Implementation Checklist

-   [ ] Create Puzzle 2 (List Comprehension) puzzle class
-   [ ] Add Puzzle 2 to room progression
-   [ ] Create Puzzle 3 (Dictionary Iteration) puzzle class
-   [ ] Add Puzzle 3 to room progression
-   [ ] Create Puzzle 4 (Statement Arrangement) puzzle class
-   [ ] Add Puzzle 4 to room progression
-   [ ] Test all puzzles with keyword collection system
-   [ ] Add hints for each puzzle in LLM integration
-   [ ] Verify visual progressions in UI
-   [ ] Add success explanations for each puzzle
