import tkinter as tk
from tkinter import messagebox, ttk


SAMPLE_PUZZLE = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]


def is_valid(board: list[list[int]], row: int, col: int, num: int) -> bool:
    """Return True if placing `num` at `board[row][col]` does not violate Sudoku rules."""
    for i in range(9):
        if board[row][i] == num or board[i][col] == num:
            return False

    box_row = (row // 3) * 3
    box_col = (col // 3) * 3
    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            if board[r][c] == num:
                return False

    return True


def is_initial_board_valid(board: list[list[int]]) -> bool:
    """Validate that existing non-zero entries do not conflict with each other."""
    for r in range(9):
        for c in range(9):
            val = board[r][c]
            if val != 0:
                board[r][c] = 0
                valid = is_valid(board, r, c, val)
                board[r][c] = val
                if not valid:
                    return False
    return True


def find_empty_mrv(board: list[list[int]]) -> tuple[int, int, list[int]] | None:
    """Find the empty cell with the fewest valid candidates (Minimum Remaining Values)."""
    best_cell: tuple[int, int, list[int]] | None = None
    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                candidates = [n for n in range(1, 10) if is_valid(board, r, c, n)]
                if not candidates:
                    return (r, c, [])
                if best_cell is None or len(candidates) < len(best_cell[2]):
                    best_cell = (r, c, candidates)
                    if len(candidates) == 1:
                        return best_cell
    return best_cell


def solve_sudoku(board: list[list[int]]) -> bool:
    """Solve a 9x9 Sudoku grid in-place using backtracking with MRV heuristic."""
    empty = find_empty_mrv(board)
    if empty is None:
        return True

    row, col, candidates = empty
    if not candidates:
        return False

    for num in candidates:
        board[row][col] = num
        if solve_sudoku(board):
            return True
        board[row][col] = 0

    return False


class SudokuSolverGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Sudoku Solver — Task 03 (SD)")
        self.root.resizable(False, False)
        self.root.configure(padx=18, pady=16)

        tk.Label(
            root,
            text="Automatic Sudoku Solver",
            font=("Segoe UI", 14, "bold"),
        ).pack(pady=(0, 4))

        tk.Label(
            root,
            text="Enter digits 1–9 (leave blank or 0 for empty cells) and click Solve",
            font=("Segoe UI", 9),
        ).pack(pady=(0, 12))

        grid_outer = tk.Frame(root, bg="#222222", padx=2, pady=2)
        grid_outer.pack()

        self.cells: list[list[tk.Entry]] = []
        vcmd = (root.register(self._validate_cell), "%P")

        for br in range(3):
            for bc in range(3):
                box_frame = tk.Frame(grid_outer, bg="#222222", padx=1, pady=1)
                box_frame.grid(row=br, column=bc, padx=1, pady=1)

        for r in range(9):
            row_entries: list[tk.Entry] = []
            for c in range(9):
                br, bc = r // 3, c // 3
                cell_holder = tk.Frame(grid_outer, bg="#222222")
                cell_holder.grid(
                    row=r,
                    column=c,
                    padx=(2 if c % 3 == 0 else 0, 2 if c % 3 == 2 else 0),
                    pady=(2 if r % 3 == 0 else 0, 2 if r % 3 == 2 else 0),
                )
                entry = tk.Entry(
                    cell_holder,
                    width=3,
                    font=("Segoe UI", 13, "bold"),
                    justify="center",
                    relief="solid",
                    bd=1,
                    validate="key",
                    validatecommand=vcmd,
                )
                entry.pack(ipady=4)
                row_entries.append(entry)
            self.cells.append(row_entries)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=14)

        ttk.Button(btn_frame, text="Solve Puzzle", command=self.handle_solve).pack(
            side="left", padx=5
        )
        ttk.Button(btn_frame, text="Load Sample", command=self.load_sample).pack(
            side="left", padx=5
        )
        ttk.Button(btn_frame, text="Clear Grid", command=self.clear_grid).pack(
            side="left", padx=5
        )

        self.status_var = tk.StringVar(value="Ready. Load sample or enter a puzzle.")
        tk.Label(root, textvariable=self.status_var, font=("Segoe UI", 9)).pack()

        self.load_sample()

    @staticmethod
    def _validate_cell(proposed: str) -> bool:
        return proposed == "" or (len(proposed) == 1 and proposed in "1234567890")

    def _read_grid(self) -> list[list[int]]:
        board: list[list[int]] = []
        for r in range(9):
            row: list[int] = []
            for c in range(9):
                val = self.cells[r][c].get().strip()
                row.append(int(val) if val and val != "0" else 0)
            board.append(row)
        return board

    def _write_grid(self, board: list[list[int]], given_mask: list[list[bool]]) -> None:
        for r in range(9):
            for c in range(9):
                entry = self.cells[r][c]
                entry.delete(0, tk.END)
                val = board[r][c]
                if val != 0:
                    entry.insert(0, str(val))
                entry.config(fg="#0b5394" if given_mask[r][c] else "#137333")

    def load_sample(self) -> None:
        given_mask = [[val != 0 for val in row] for row in SAMPLE_PUZZLE]
        self._write_grid(SAMPLE_PUZZLE, given_mask)
        self.status_var.set("Sample puzzle loaded (blue = given clues).")

    def clear_grid(self) -> None:
        for r in range(9):
            for c in range(9):
                self.cells[r][c].delete(0, tk.END)
                self.cells[r][c].config(fg="#000000")
        self.status_var.set("Grid cleared.")

    def handle_solve(self) -> None:
        board = self._read_grid()
        given_mask = [[val != 0 for val in row] for row in board]

        if not is_initial_board_valid(board):
            messagebox.showerror(
                "Invalid Puzzle",
                "Duplicate numbers found in the same row, column, or 3x3 box.",
            )
            self.status_var.set("Invalid puzzle configuration.")
            return

        working_board = [row[:] for row in board]
        if solve_sudoku(working_board):
            self._write_grid(working_board, given_mask)
            self.status_var.set("Solved! (Green = filled automatically)")
        else:
            messagebox.showwarning("No Solution", "This Sudoku puzzle has no valid solution.")
            self.status_var.set("No solution exists for this grid.")


if __name__ == "__main__":
    app_root = tk.Tk()
    SudokuSolverGUI(app_root)
    app_root.mainloop()
