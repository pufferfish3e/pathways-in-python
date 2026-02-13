import os

files_to_delete = [
    r"c:\Users\Mohamad Aniq\OneDrive\OneDrive - Singapore Polytechnic\Documents\Singapore Polytechnic\competition, hackthons\Pathways in Python\CCDS-Hackathon\pathways-in-python\src\puzzles\puzzle_1a_attendance.py",
    r"c:\Users\Mohamad Aniq\OneDrive\OneDrive - Singapore Polytechnic\Documents\Singapore Polytechnic\competition, hackthons\Pathways in Python\CCDS-Hackathon\pathways-in-python\src\puzzles\puzzle_1b_loop_counter.py",
    r"c:\Users\Mohamad Aniq\OneDrive\OneDrive - Singapore Polytechnic\Documents\Singapore Polytechnic\competition, hackthons\Pathways in Python\CCDS-Hackathon\pathways-in-python\src\puzzles\puzzle_1c_conditional.py",
    r"c:\Users\Mohamad Aniq\OneDrive\OneDrive - Singapore Polytechnic\Documents\Singapore Polytechnic\competition, hackthons\Pathways in Python\CCDS-Hackathon\pathways-in-python\src\puzzles\puzzle_1d_accumulator.py",
    r"c:\Users\Mohamad Aniq\OneDrive\OneDrive - Singapore Polytechnic\Documents\Singapore Polytechnic\competition, hackthons\Pathways in Python\CCDS-Hackathon\pathways-in-python\src\puzzles\puzzle_1e_final_challenge.py"
]

for file_path in files_to_delete:
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"Deleted: {file_path}")
        else:
            print(f"File not found: {file_path}")
    except Exception as e:
        print(f"Error deleting {file_path}: {e}")
