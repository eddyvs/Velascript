# ops.py
# The instruction set. Every op is a function that takes the Pointer and changes
# its state (memory, direction, halted) or the grid it is standing on.
#
# Operands: most ops read "the cell ahead" (the neighbour in the pointer's
# current direction) via pointer.getNextValue(). The pointer does NOT skip that
# cell, it walks onto it on the next tick. That's fine because numbers, tuples
# and None do nothing when executed, but an operand that is itself an op glyph
# (e.g. G '#') WILL run on the next tick.
#
# machine.OPS maps each glyph to one of these functions.

# (unused here, machine.DIRS is the one the interpreter actually uses)
DIRS = {"←":(-1, 0), "→": (1, 0), "↑": (0, -1), "↓": (0,1)}


# ---------- arithmetic: memory = memory OP (cell ahead) ----------
# Only applied when memory is an int (bools count, since bool is an int in Python).
# Otherwise memory is left unchanged.

def op_add(pointer):
    # '+'
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = pointer.memory + value

def op_subtract(pointer):
    # '-'
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = (pointer.memory - value)

def op_multiply(pointer):
    # '*'
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = (pointer.memory * value)

def op_divide(pointer):
    # '/'  integer division that truncates toward zero (int(a / b)), so -7/2 = -3
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = int(pointer.memory / value)


# ---------- comparisons: memory becomes True / False ----------

def op_eq(pointer):
    # '='  memory == cell ahead
    value = pointer.getNextValue()

    if value==pointer.memory:
        pointer.memory = True
    else:
        pointer.memory = False


def op_gt(pointer):
    # '>'  memory > cell ahead
    v = pointer.getNextValue()
    try:
        pointer.memory = bool(pointer.memory > v)
    except TypeError:          # e.g. number vs. empty cell
        pointer.memory = False

def op_lt(pointer):
    # '<'  memory < cell ahead
    v = pointer.getNextValue()
    try:
        pointer.memory = bool(pointer.memory < v)
    except TypeError:
        pointer.memory = False


# ---------- control flow ----------

def op_conditional(pointer):
    # '?'  branch: truthy memory turns the pointer up, falsy (False, 0, None) turns it down.
    # The direction is absolute, not relative to where the pointer was heading.
    pointer.direction = "↑" if pointer.memory else "↓"

def op_halt(pointer):
    # '#'  stop the machine (the pointer stays on the '#')
    pointer.halted= True


# ---------- memory <-> grid ----------

def op_get(pointer):
    # 'G'  load the cell ahead into memory.
    # If the cell ahead holds a tuple (x, y), it is treated as an ADDRESS and
    # memory gets the value at (x, y) instead (indirect read from anywhere on the board).
    value = pointer.getNextValue()
    if isinstance(value, tuple):
        pointer.memory = pointer.grid.get(*value)
    else:
        pointer.memory = value

def op_put(pointer):
    # 'P'  write memory into the cell ahead (this is how programs modify themselves)
    pointer.grid.set(*pointer.ahead(), pointer.memory)


# ---------- function calls (see Pointer.call / ret / out / take) ----------

def op_return(pointer):
    # 'R'  return to the caller's board (halts if used on the main board)
    pointer.ret()

def op_out(pointer):
    # 'O'  write memory onto the CALLER's board, next to the call cell
    pointer.out(pointer.memory)

def op_in(pointer):
    # 'I'  read a value from the CALLER's board, next to the call cell, into memory
    pointer.take()
