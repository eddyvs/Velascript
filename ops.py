
DIRS = {"←":(-1, 0), "→": (1, 0), "↑": (0, -1), "↓": (0,1)}
def op_add(pointer):
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = pointer.memory + value

def op_subtract(pointer):
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = (pointer.memory - value)

def op_multiply(pointer):
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = (pointer.memory * value)

def op_divide(pointer):
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = int(pointer.memory / value)

def op_eq(pointer):
    value = pointer.getNextValue()

    if value==pointer.memory:
        pointer.memory = True
    else:
        pointer.memory = False


def op_conditional(pointer):
    if pointer.memory == True:
        pointer.direction="↑"
    elif pointer.memory == False:
        pointer.direction = "↓"

def op_halt(pointer):
    pointer.halted= True

def op_get(pointer):
    value = pointer.getNextValue()
    pointer.memory = value

def op_put(pointer):
    dx, dy = DIRS[pointer.direction]
    pointer.canvas[(pointer.y+dy)%pointer.rows][(pointer.x+dx) %pointer.cols]=pointer.memory
    pointer.canvasObject.reDrawValue((pointer.x+dx) %pointer.cols,(pointer.y+dy)%pointer.rows)
