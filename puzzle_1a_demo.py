"""Demo script for Puzzle 1A - Attendance System."""

from src.puzzles import Puzzle1AAttendance


def main():
    """Run the puzzle demo."""
    puzzle = Puzzle1AAttendance()
    
    print(puzzle.get_description())
    
    print("\n" + "="*70)
    print("🐛 THE BUGGY CODE:")
    print("="*70)
    print(puzzle.get_buggy_code())
    
    print("\n" + "="*70)
    print("❌ WHAT HAPPENS WITH THE BUG:")
    print("="*70)
    buggy_result = puzzle.execute_code(puzzle.get_buggy_code())
    print("Output:")
    print(buggy_result.output)
    print(f"\nExpected:\n{buggy_result.expected_output}")
    print(f"\nSuccess: {buggy_result.success}")
    print(f"Issue: The bug causes attendance list variable to hold only the last student name")
    print(f"       and len() on a string returns {len('Eve')} instead of 5 students!")
    
    print("\n" + "="*70)
    print("🔍 BUG EXPLANATION:")
    print("="*70)
    print(puzzle.get_bug_description())
    
    print("\n" + "="*70)
    print("💡 ALEX'S FIRST HINT:")
    print("="*70)
    puzzle.record_attempt()
    print(puzzle.get_alex_hint())
    
    print("\n" + "="*70)
    print("✅ THE FIXED CODE:")
    print("="*70)
    print(puzzle.get_solution_code())
    
    print("\n" + "="*70)
    print("✅ WHAT HAPPENS WHEN FIXED:")
    print("="*70)
    fixed_result = puzzle.execute_code(puzzle.get_solution_code())
    print("Output:")
    print(fixed_result.output)
    print(f"\nSuccess: {fixed_result.success}")
    
    if fixed_result.success:
        puzzle.mark_solved()
        print("\n🎉 PUZZLE SOLVED!")
        print("🔓 UNLOCK: Door Lock 1 clicked green")
        print("🎨 VISUAL: Names appear on the whiteboard one by one with chalk-writing sound")
        print("\n✨ Next: Solve Puzzle 1B (Detention Lines) to unlock Lock 2!")


if __name__ == "__main__":
    main()
