import random
from typing import Dict, List, Optional

FACES = ["U", "R", "F", "D", "L", "B"]
DEFAULT_COLORS = {
    "U": "W",  # White (Up)
    "R": "R",  # Red (Right)
    "F": "G",  # Green (Front)
    "D": "Y",  # Yellow (Down)
    "L": "O",  # Orange (Left)
    "B": "B",  # Blue (Back)
}

VALID_MOVES = [f"{face}{mod}" for face in FACES for mod in ("", "'", "2")]


def invert_move(move: str) -> str:
    """Return the move that undoes a single standard move."""
    face = move[0]
    if move.endswith("'"):
        return face
    if move.endswith("2"):
        return move
    return f"{face}'"


class RubiksCube:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.state: Dict[str, List[str]] = {
            face: [color] * 9 for face, color in DEFAULT_COLORS.items()
        }
        self.history: List[str] = []

    def is_solved(self) -> bool:
        return all(len(set(stickers)) == 1 for stickers in self.state.values())

    @staticmethod
    def _rotate_face_cw(stickers: List[str]) -> List[str]:
        """Rotate a 3x3 face (indexed 0..8 left-to-right, top-to-bottom) clockwise."""
        return [
            stickers[6], stickers[3], stickers[0],
            stickers[7], stickers[4], stickers[1],
            stickers[8], stickers[5], stickers[2],
        ]

    def _apply_quarter_cw(self, face: str) -> None:
        s = self.state
        s[face] = self._rotate_face_cw(s[face])

        if face == "U":
            # Front top (0,1,2) <- Right top (0,1,2) <- Back top (0,1,2) <- Left top (0,1,2)
            f, r, b, l = s["F"][0:3], s["R"][0:3], s["B"][0:3], s["L"][0:3]
            s["F"][0:3], s["R"][0:3], s["B"][0:3], s["L"][0:3] = l, f, r, b

        elif face == "D":
            # Front bot (6,7,8) -> Right bot (6,7,8) -> Back bot (6,7,8) -> Left bot (6,7,8)
            f, r, b, l = s["F"][6:9], s["R"][6:9], s["B"][6:9], s["L"][6:9]
            s["F"][6:9], s["R"][6:9], s["B"][6:9], s["L"][6:9] = b, f, r, l

        elif face == "R":
            # Up right (2,5,8) -> Back left (6,3,0) -> Down right (2,5,8) -> Front right (2,5,8)
            u_idx = [2, 5, 8]
            f_idx = [2, 5, 8]
            d_idx = [2, 5, 8]
            b_idx = [6, 3, 0]  # Back face seen from behind: left column is 6,3,0 from top to bottom

            u_vals = [s["U"][i] for i in u_idx]
            f_vals = [s["F"][i] for i in f_idx]
            d_vals = [s["D"][i] for i in d_idx]
            b_vals = [s["B"][i] for i in b_idx]

            for idx, val in zip(f_idx, u_vals):
                s["F"][idx] = val
            for idx, val in zip(d_idx, f_vals):
                s["D"][idx] = val
            for idx, val in zip(b_idx, d_vals):
                s["B"][idx] = val
            for idx, val in zip(u_idx, b_vals):
                s["U"][idx] = val

        elif face == "L":
            # Up left (0,3,6) -> Front left (0,3,6) -> Down left (0,3,6) -> Back right (8,5,2)
            u_idx = [0, 3, 6]
            f_idx = [0, 3, 6]
            d_idx = [0, 3, 6]
            b_idx = [8, 5, 2]

            u_vals = [s["U"][i] for i in u_idx]
            f_vals = [s["F"][i] for i in f_idx]
            d_vals = [s["D"][i] for i in d_idx]
            b_vals = [s["B"][i] for i in b_idx]

            for idx, val in zip(b_idx, u_vals):
                s["B"][idx] = val
            for idx, val in zip(d_idx, b_vals):
                s["D"][idx] = val
            for idx, val in zip(f_idx, d_vals):
                s["F"][idx] = val
            for idx, val in zip(u_idx, f_vals):
                s["U"][idx] = val

        elif face == "F":
            # Up bot (6,7,8) -> Right left (0,3,6) -> Down top (2,1,0) -> Left right (8,5,2)
            u_idx = [6, 7, 8]
            r_idx = [0, 3, 6]
            d_idx = [2, 1, 0]
            l_idx = [8, 5, 2]

            u_vals = [s["U"][i] for i in u_idx]
            r_vals = [s["R"][i] for i in r_idx]
            d_vals = [s["D"][i] for i in d_idx]
            l_vals = [s["L"][i] for i in l_idx]

            for idx, val in zip(r_idx, u_vals):
                s["R"][idx] = val
            for idx, val in zip(d_idx, r_vals):
                s["D"][idx] = val
            for idx, val in zip(l_idx, d_vals):
                s["L"][idx] = val
            for idx, val in zip(u_idx, l_vals):
                s["U"][idx] = val

        elif face == "B":
            # Up top (0,1,2) -> Left left (6,3,0) -> Down bot (8,7,6) -> Right right (2,5,8)
            u_idx = [0, 1, 2]
            l_idx = [6, 3, 0]
            d_idx = [8, 7, 6]
            r_idx = [2, 5, 8]

            u_vals = [s["U"][i] for i in u_idx]
            l_vals = [s["L"][i] for i in l_idx]
            d_vals = [s["D"][i] for i in d_idx]
            r_vals = [s["R"][i] for i in r_idx]

            for idx, val in zip(l_idx, u_vals):
                s["L"][idx] = val
            for idx, val in zip(d_idx, l_vals):
                s["D"][idx] = val
            for idx, val in zip(r_idx, d_vals):
                s["R"][idx] = val
            for idx, val in zip(u_idx, r_vals):
                s["U"][idx] = val

    def twist(self, move: str, record: bool = True) -> bool:
        move = move.strip()
        if move not in VALID_MOVES:
            return False

        face = move[0]
        turns = 2 if move.endswith("2") else (3 if move.endswith("'") else 1)
        for _ in range(turns):
            self._apply_quarter_cw(face)

        if record:
            self.history.append(move)
        return True

    def scramble(self, steps: int = 15) -> List[str]:
        seq: List[str] = []
        last_face: Optional[str] = None
        for _ in range(max(1, steps)):
            candidates = [m for m in VALID_MOVES if m[0] != last_face]
            move = random.choice(candidates)
            self.twist(move, record=True)
            seq.append(move)
            last_face = move[0]
        return seq

    def get_hint(self) -> str:
        if self.is_solved():
            return "The cube is already solved."

        # Check White (U) cross progress as a practical beginner-friendly hint
        white_edges = [self.state["U"][i] for i in (1, 3, 5, 7)]
        solved_white_edges = sum(1 for c in white_edges if c == "W")

        next_undo = invert_move(self.history[-1]) if self.history else None
        if solved_white_edges < 4:
            msg = (
                f"Hint: Focus on the White (U) cross ({solved_white_edges}/4 white edges on U). "
                "Bring White edge stickers to the U face and match their side sticker with its center color."
            )
        else:
            msg = (
                "Hint: White cross edges are on U. Next, solve the White (U) corners, "
                "then middle-layer edges."
            )

        if next_undo:
            msg += f" (If you made a wrong turn, try `{next_undo}` to undo your last move.)"
        return msg

    def get_backtrack_solution(self) -> List[str]:
        """Return moves that unwind the recorded move history."""
        return [invert_move(m) for m in reversed(self.history)]

    def display(self) -> None:
        """Print an unfolded net of the cube."""
        s = self.state

        def row(face: str, r: int) -> str:
            start = r * 3
            return " ".join(s[face][start : start + 3])

        pad = "      "
        print("\nCube State (U=White, R=Red, F=Green, D=Yellow, L=Orange, B=Blue):")
        for r in range(3):
            print(f"{pad}{row('U', r)}")
        print()
        for r in range(3):
            print(f"{row('L', r)}   {row('F', r)}   {row('R', r)}   {row('B', r)}")
        print()
        for r in range(3):
            print(f"{pad}{row('D', r)}")
        print()


def main() -> None:
    cube = RubiksCube()
    print("=== Python Rubik's Cube Simulator ===")
    print("Moves: U, D, L, R, F, B | Add ' for counter-clockwise (e.g. R') or 2 for half-turn (e.g. U2)")
    print("Commands: scramble [n], hint, solve (undo history), reset, quit")
    cube.display()

    while True:
        try:
            raw = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting.")
            break

        if not raw:
            continue

        parts = raw.split()
        cmd = parts[0]

        if cmd in ("quit", "exit"):
            break
        elif cmd == "reset":
            cube.reset()
            print("Cube reset to solved state.")
            cube.display()
        elif cmd == "scramble":
            n = 15
            if len(parts) > 1 and parts[1].isdigit():
                n = int(parts[1])
            seq = cube.scramble(n)
            print("Scrambled with:", " ".join(seq))
            cube.display()
        elif cmd == "hint":
            print(cube.get_hint())
        elif cmd == "solve":
            sol = cube.get_backtrack_solution()
            if not sol:
                print("No move history recorded to unwind.")
            else:
                print("Backtrack solution moves:", " ".join(sol))
                apply_now = input("Apply these moves automatically? (y/n): ").strip().lower()
                if apply_now == "y":
                    for m in sol:
                        cube.twist(m, record=True)
                    cube.display()
                    if cube.is_solved():
                        print("Solved!")
        else:
            # Allow space-separated moves like: R U R' U'
            applied = 0
            for token in parts:
                if cube.twist(token, record=True):
                    applied += 1
                else:
                    print(f"Unknown move or command: '{token}'")
            if applied:
                cube.display()
                if cube.is_solved():
                    print("Solved! Nice twist.")


if __name__ == "__main__":
    main()
