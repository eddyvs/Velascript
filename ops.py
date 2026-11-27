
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
    if isinstance(value, tuple):
        pointer.memory = pointer.grid.get(*value)
    else:
        pointer.memory = value

def op_put(pointer):
    pointer.grid.set(*pointer.ahead(), pointer.memory)

def op_return(pointer):
    pointer.ret()

def op_out(pointer):
    pointer.out(pointer.memory)


def op_gt(pointer):
    v = pointer.getNextValue()
    try:
        pointer.memory = bool(pointer.memory > v)
    except TypeError:          # e.g. number vs. empty cell
        pointer.memory = False

def op_lt(pointer):
    v = pointer.getNextValue()
    try:
        pointer.memory = bool(pointer.memory < v)
    except TypeError:
        pointer.memory = False
