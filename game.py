import os

# --- Load Level from File ---
def load_level(filename):
    grid = []
    goals = []
    player_pos = None

    with open(filename) as f:
        for r, line in enumerate(f):
            row = line.strip().split()
            grid.append(row)
            for c, cell in enumerate(row):
                if cell == "P":
                    player_pos = [r, c]
                if cell == "G":
                    goals.append((r, c))
    return grid, goals, player_pos


# --- Render Function ---
def render(grid, goals, moves, MOVE_LIMIT):
    for r, row in enumerate(grid):
        row_str = []
        for c, cell in enumerate(row):
            if (r, c) in goals and cell == ".":  # restore G if empty
                row_str.append("G")
            else:
                row_str.append(cell)
        print(" ".join(row_str))
    print(f"Moves: {moves}/{MOVE_LIMIT}")
    print()


# --- Movement ---
def move(direction, grid, goals, player_pos, moves):
    offsets = {
        "up": (-1, 0),
        "down": (1, 0),
        "left": (0, -1),
        "right": (0, 1)
    }

    if direction not in offsets:
        print(f"⚠️ Invalid move direction: {direction}")
        return player_pos, moves

    dr, dc = offsets[direction]
    r, c = player_pos
    new_r, new_c = r + dr, c + dc

    # Bounds check
    if not (0 <= new_r < len(grid) and 0 <= new_c < len(grid[0])):
        print("❌ Can't move outside the grid!")
        return player_pos, moves

    # --- If next cell is a box, try to push it ---
    if grid[new_r][new_c] == "[]":
        box_r, box_c = new_r + dr, new_c + dc
        if not (0 <= box_r < len(grid) and 0 <= box_c < len(grid[0])):
            print("❌ Can't push box outside the grid!")
            return player_pos, moves
        if grid[box_r][box_c] in [".", "G"]:  # box can move
            grid[box_r][box_c] = "[]"         # move box
            grid[new_r][new_c] = "P"          # move player
            grid[r][c] = "."
            player_pos[:] = [new_r, new_c]
            moves += 1
        else:
            print("❌ Can't push, something is blocking!")
            return player_pos, moves

    # --- If empty space or goal, just move player ---
    elif grid[new_r][new_c] in [".", "G"]:
        grid[r][c], grid[new_r][new_c] = ".", "P"
        player_pos[:] = [new_r, new_c]
        moves += 1
    else:
        print("❌ Can't move there!")

    return player_pos, moves


# --- Win Condition ---
def check_win(grid, goals):
    for (gr, gc) in goals:
        if grid[gr][gc] != "[]":
            return False
    return True


# --- Script Parser with Loops ---
def run_script(script, grid, goals, player_pos, moves, MOVE_LIMIT):
    def execute(commands):
        nonlocal moves, player_pos
        for command in commands:
            if isinstance(command, str):  # simple command
                if command.startswith("move"):
                    _, dirn = command.split()
                    player_pos, moves = move(dirn, grid, goals, player_pos, moves)
                    render(grid, goals, moves, MOVE_LIMIT)
                    if check_win(grid, goals):
                        print("🎉 Puzzle Solved! 🎉")
                        return True
                    if moves >= MOVE_LIMIT:
                        print("💀 Game Over! Out of moves!")
                        return True
                else:
                    print(f"⚠️ Unknown command: {command}")

            elif isinstance(command, tuple):  # ("repeat", count, block)
                _, count, block = command
                for _ in range(count):
                    if execute(block):  # stop if solved or game over
                        return True
        return False

    # --- Parser ---
    def parse(lines, i=0):
        commands = []
        while i < len(lines):
            line = lines[i].strip()
            if line.startswith("repeat"):
                parts = line.split()
                count = int(parts[1])
                i += 1  # go inside block
                block, i = parse(lines, i)
                commands.append(("repeat", count, block))
            elif line == "}":
                return commands, i
            else:
                commands.append(line)
            i += 1
        return commands, i

    lines = [line for line in script.strip().splitlines() if line.strip()]
    commands, _ = parse(lines)
    execute(commands)


# --- Play One Level ---
def play_level(filename, MOVE_LIMIT=20):
    grid, goals, player_pos = load_level(filename)
    moves = 0

    render(grid, goals, moves, MOVE_LIMIT)

    while True:
        if check_win(grid, goals):
            print("🎉 Puzzle Solved! 🎉")
            return True
        if moves >= MOVE_LIMIT:
            print("💀 Game Over! Out of moves!")
            return False

        mode = input("Type 'play' for manual moves, 'script' to run a program, or 'quit': ")

        if mode == "quit":
            return False

        elif mode == "play":
            command = input("Enter command (move up/down/left/right): ")
            if command.startswith("move"):
                _, dirn = command.split()
                player_pos, moves = move(dirn, grid, goals, player_pos, moves)
            else:
                print("⚠️ Unknown command!")
            render(grid, goals, moves, MOVE_LIMIT)

        elif mode == "script":
            print("Enter your program (end with an empty line):")
            lines = []
            while True:
                line = input()
                if line.strip() == "":
                    break
                lines.append(line)
            script = "\n".join(lines)
            run_script(script, grid, goals, player_pos, moves, MOVE_LIMIT)

        render(grid, goals, moves, MOVE_LIMIT)


# --- Main Game Loop with Progression ---
def main():
    print("=== Sokoban CLI Puzzle Game ===")
    files = sorted([f for f in os.listdir("levels") if f.endswith(".txt")],
                   key=lambda x: int(x.split(".")[0]))

    for i, f in enumerate(files, 1):
        print(f"Level {i}")

    # Start from Level 1 and auto-progress
    for idx, level_file in enumerate(files, 1):
        print(f"\n--- Starting Level {idx} ---")
        solved = play_level(os.path.join("levels", level_file))
        if not solved:
            print("👋 Game Over")
            return
        if idx < len(files):
            print(f"➡️ Proceeding to Level {idx + 1}...")
        else:
            print("🏆 Congratulations! You finished all puzzles!")
            return


if __name__ == "__main__":
    main()
