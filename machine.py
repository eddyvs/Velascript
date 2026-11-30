# machine.py

# the "model" of my program, runs the grid and pointer logic on the background without any connection to customtkinter.
# around 50% me, i wrote the core model logic and then had claude despaghetti it and make it more compartamentalized

import ops
from collections import namedtuple

# Maximum number of nested function calls before we give up (stops runaway recursion)
MAX_DEPTH = 50

# One saved call on the call stack: which board we came from, where the call
# cell was, and which way we were facing. Restored by Pointer.ret().
Frame = namedtuple("Frame", "grid x y direction")

# dictionary of all placeable operations
OPS = {
    "+": ops.op_add,
    "-": ops.op_subtract,
    "*": ops.op_multiply,
    "/": ops.op_divide,
    "=": ops.op_eq,
    "?": ops.op_conditional,
    "#": ops.op_halt,
    "G": ops.op_get,
    "P": ops.op_put,
    "R": ops.op_return,
    "O": ops.op_out,
    "<": ops.op_lt,
    ">": ops.op_gt,
    "I": ops.op_in
}

# Arrow glyph -> (dx, dy)
DIRS = {"←":(-1, 0), "→": (1, 0), "↑": (0, -1), "↓": (0,1)}

# 50% me, 50% claude, copilot used to help write get(), set()
class Grid:
    """A 2D board of cells, indexed cells[y][x]. Edges wrap around"""

    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.cells = [[None]*cols for _ in range(rows)]
        self.name = "main"     # function boards get their function's name (shown in the GUI)
        # called with (x, y) whenever set() changes a cell; the GUI replaces this
        self.on_change = lambda x, y: None



    def wrap(self, x, y):
        # the only place wrapping happens: walking off one edge comes back on the other
        return x % self.cols, y % self.rows

    def get(self, x, y):
        x, y = self.wrap(x, y)
        return self.cells[y][x]

    def set(self, x, y, value):
        x, y = self.wrap(x, y)
        self.cells[y][x]=value
        self.on_change(x, y)   # tell whoever is drawing this board to redraw the cell

    def load(self, rows, x0=0, y0=0):
        # copy a 2D list into the board starting at (x0, y0).
        # Writes directly (no on_change) and does no bounds checking.
        for dy, row in enumerate(rows):
            for dx, value in enumerate(row):
                self.cells[y0+dy][x0+dx] = value

    def copy(self):
        # fresh board with the same contents. Every function call runs on its own
        # copy, so a function can P into its own board without breaking the next call.
        board = Grid(self.cols, self.rows)
        board.cells = [row[:] for row in self.cells]
        board.name = self.name
        return board


# name -> Grid. The template board for each function, copied on every call.
FUNCTIONS = {}

#claude
def define_function(name, rows):
    """Register a function board so '@name' cells can call it."""
    board = Grid(len(rows[0]), len(rows))
    board.load(rows)
    board.name = name
    FUNCTIONS[name] = board

#50% me, 50% claude, copilot used to help write all functions except call(), ret(), out() and take()
class Pointer:
    """The interpreter. Has a position, a direction, and one register (memory)."""

    def __init__(self, grid, x=0, y=0, direction="→"):
        self.grid = grid              # the board currently being run (changes on call/return)
        self.x = x
        self.y = y
        self.memory = None            # the "hand": the single value the pointer carries
        self.direction = direction
        self.halted = False
        self.stack = []               # call stack of Frames
        self.jumped = False           # set by call() so step() doesn't advance off (0,0)
        self.on_board_change = lambda grid: None  # GUI hook, called when we switch boards

        self.steps = 0                # stats shown in the GUI
        self.max_depth = 0

    def ahead(self):
        # coordinates of the neighbouring cell in the current direction (wrapped)
        dx, dy= DIRS[self.direction]
        return self.grid.wrap(self.x+dx, self.y+dy)

    def execute(self):
        # run whatever is in the current cell:
        #   arrow -> turn, op glyph -> run the op, '@name' -> call a function,
        #   anything else (numbers, None, tuples, other strings) -> nothing
        cell = self.grid.get(self.x, self.y)
        if cell in DIRS:
            self.direction = cell
        elif cell in OPS:
            OPS[cell](self)
        elif isinstance(cell, str) and cell.startswith("@"):
            self.call(cell[1:])

    def advance(self):
        self.x, self.y = self.ahead()

    def step(self):
        # one tick: execute the current cell, then move one cell forward
        # (unless we halted, or just jumped onto a new board at (0,0))
        self.jumped = False
        self.execute()
        if not self.halted and not self.jumped:
            self.advance()
        self.steps += 1

    def getNextValue(self):
        # value of the cell ahead (the operand for most ops)
        #this is so cool you can do this. shoutout function unpacking
        return self.grid.get(*self.ahead())

    def call(self, name):
        # '@name': save where we are, then start running a fresh copy of the
        # function's board at (0,0) facing right. memory is NOT saved or cleared,
        # so it carries the argument in (and the return value back out).
        if name not in FUNCTIONS:
            raise ValueError(f"unknown function: {name}")
        if len(self.stack) >= MAX_DEPTH:
            raise RuntimeError("call stack too deep")
        self.stack.append(Frame(self.grid, self.x, self.y, self.direction))
        self.max_depth = max(self.max_depth, len(self.stack))
        self.grid = FUNCTIONS[name].copy()
        self.x, self.y = 0, 0
        self.direction = "→"
        self.jumped = True
        self.on_board_change(self.grid)

    def ret(self):
        # 'R': go back to the call cell on the caller's board. step() then advances
        # past it, so execution continues right after the '@name' cell.
        if not self.stack:
            self.halted = True        # returning from the main board just ends the program
            return
        self.grid, self.x, self.y, self.direction = self.stack.pop()
        self.on_board_change(self.grid)

    def out(self, value):
        # 'O': write onto the caller's board, in the cell next to the call cell.
        # Which neighbour is picked by the FUNCTION's current direction.
        if not self.stack:
            return
        caller = self.stack[-1]
        dx, dy = DIRS[self.direction]
        caller.grid.set(caller.x + dx, caller.y + dy, value)

    def take(self):
        # 'I': read from the caller's board, from the cell next to the call cell.
        # Same direction rule as out(): moving right means "the cell right of the call",
        # which is how two-argument functions get their second argument.
        if not self.stack:
            return                     # the main board has no outside
        caller = self.stack[-1]
        dx, dy = DIRS[self.direction]
        self.memory = caller.grid.get(caller.x + dx, caller.y + dy)
