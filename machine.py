import ops
from collections import namedtuple

MAX_DEPTH = 50
Frame = namedtuple("Frame", "grid x y direction")   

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
    ">": ops.op_gt
}

DIRS = {"←":(-1, 0), "→": (1, 0), "↑": (0, -1), "↓": (0,1)}

class Grid:

    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.cells = [[None]*cols for _ in range(rows)]
        self.on_change = lambda x, y: None

        
        
    def wrap(self, x, y):
        return x % self.cols, y % self.rows

    def get(self, x, y):
        x, y = self.wrap(x, y)
        return self.cells[y][x]

    def set(self, x, y, value):
        x, y = self.wrap(x, y)
        self.cells[y][x]=value
        self.on_change(x, y)

    def load(self, rows, x0=0, y0=0):
        for dy, row in enumerate(rows):
            for dx, value in enumerate(row):
                self.cells[y0+dy][x0+dx] = value
   
    def copy(self):
        board = Grid(self.cols, self.rows)
        board.cells = [row[:] for row in self.cells]
        return board


FUNCTIONS = {}

def define_function(name, rows):
    board = Grid(len(rows[0]), len(rows))
    board.load(rows)
    FUNCTIONS[name] = board


class Pointer:

    def __init__(self, grid, x=0, y=0, direction="→"):
        self.grid = grid
        self.x = x
        self.y = y
        self.memory = None
        self.direction = direction
        self.halted = False
        self.stack = []                        
        self.jumped = False                      
        self.on_board_change = lambda grid: None  
        
        self.steps = 0
        self.max_depth = 0

    def ahead(self):
        dx, dy= DIRS[self.direction]
        return self.grid.wrap(self.x+dx, self.y+dy)

    def execute(self):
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
        self.jumped = False
        self.execute()
        if not self.halted and not self.jumped:
            self.advance()
        self.steps += 1

    def getNextValue(self):
        #this is so cool you can do this. shoutout function unpacking
        return self.grid.get(*self.ahead())

    def call(self, name):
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
        if not self.stack:
            self.halted = True       
            return
        self.grid, self.x, self.y, self.direction = self.stack.pop()
        self.on_board_change(self.grid)

    def out(self, value):
        if not self.stack:
            return                     
        caller = self.stack[-1]
        dx, dy = DIRS[self.direction]
        caller.grid.set(caller.x + dx, caller.y + dy, value)