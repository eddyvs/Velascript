import ops
OPS = {
    "+": ops.op_add,
    "-": ops.op_subtract,
    "*": ops.op_multiply,
    "/": ops.op_divide,
    "=": ops.op_eq,
    "?": ops.op_conditional,
    "#": ops.op_halt,
    "G": ops.op_get,
    "P": ops.op_put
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


class Pointer:

    def __init__(self, grid, x=0, y=0, direction="→"):
        self.grid = grid
        self.x = x
        self.y = y
        self.memory = None
        self.direction = direction
        self.halted = False

    def ahead(self):
        dx, dy= DIRS[self.direction]
        return self.grid.wrap(self.x+dx, self.y+dy)

    def execute(self):
        cell = self.grid.get(self.x, self.y)
        if cell in DIRS:
            self.direction = cell
        elif cell in OPS:
            OPS[cell](self)

    def advance(self):
        self.x, self.y = self.ahead()

    def step(self):
        self.execute()
        if not self.halted:
            self.advance()

    def getNextValue(self):
        #this is so fucking cool you can do this. shoutout function unpacking
        return self.grid.get(*self.ahead())