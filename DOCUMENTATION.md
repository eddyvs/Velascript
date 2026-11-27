# Velascript

Velascript is a self-modifying, Turing-complete programming language that runs on a 2D grid.
A **pointer** walks across the grid one cell per tick. Whatever cell it lands on gets executed:
arrows steer it, symbols do arithmetic and branching, and `P` lets a program write over its
own cells while it runs. Programs can call **functions**, which are separate boards with their
own copy of the grid, so recursion works.

---

## Running it

Requirements: Python 3, `customtkinter`, `Pillow`.

```
python main.py
```

Run it from the project folder, because the pointer sprite is loaded from `./assets/arrow-bottom.png`.

To change which program runs, edit the last line of `main.py`:

```python
print(run_app(factorial_grid(5), tick=100))   # tick = milliseconds per step
```

The window animates the program and closes itself when the pointer halts.
`run_app` returns the pointer's memory, and the console prints that value along with the step count.

---

## The machine

| Concept | Description |
|---|---|
| **Grid** | A 2D board of cells, indexed `(x, y)` with `(0, 0)` at the top left. The edges wrap: walking off the right edge comes back on the left, and the same goes for top and bottom. |
| **Pointer** | Starts at `(0, 0)` facing `→`. Each tick it executes its current cell, then moves one cell forward. |
| **Memory (the "hand")** | The pointer's only register. It holds one value and starts as `None`. |
| **Cell ahead** | The neighbouring cell in the pointer's current direction. Most instructions use it as their operand. |

### Cell values

| Value | What happens when the pointer lands on it |
|---|---|
| `None` (empty) | Nothing |
| number | Nothing. It's data. |
| `(x, y)` tuple | Nothing. It's an address that `G` can read through. |
| `← → ↑ ↓` | Changes the pointer's direction |
| an instruction glyph | Runs that instruction (see below) |
| `'@name'` | Calls the function `name` |
| any other string | Nothing |

**Operands are walked over, not skipped.** In `G 5`, the `G` reads the `5` ahead of it, and on
the next tick the pointer steps onto the `5`, which does nothing. This means an operand that is
itself an instruction glyph *will* run.

---

## Instruction reference

| Glyph | Name | Effect |
|---|---|---|
| `+` | add | `memory = memory + ahead` |
| `-` | subtract | `memory = memory - ahead` |
| `*` | multiply | `memory = memory * ahead` |
| `/` | divide | `memory = int(memory / ahead)`, which truncates toward zero |
| `=` | equals | `memory = (memory == ahead)` → `True` / `False` |
| `<` | less than | `memory = (memory < ahead)`. Gives `False` if the values can't be compared. |
| `>` | greater than | `memory = (memory > ahead)`. Gives `False` if the values can't be compared. |
| `?` | branch | Truthy memory turns the pointer `↑`. Falsy memory (`False`, `0`, `None`) turns it `↓`. |
| `G` | get | `memory = ahead`. If `ahead` is a tuple `(x, y)`, memory gets the value **at** `(x, y)` instead (indirect read). |
| `P` | put | Writes memory into the cell ahead. This is how programs change themselves. |
| `#` | halt | Stops the machine |
| `@name` | call | Runs function `name` (see below) |
| `R` | return | Goes back to the caller. On the main board, this halts. |
| `I` | in | Reads a cell from the caller's board into memory |
| `O` | out | Writes memory onto the caller's board |

The arithmetic ops only apply when memory is an integer (booleans count, since in Python they are
ints). Otherwise memory is left unchanged. `?` is absolute: it always means "up" or "down",
whichever way the pointer was going before.

---

## Functions

```python
define_function("name", rows)   # rows is a 2D list, just like a board
```

Putting `'@name'` in a cell makes it a call. When the pointer executes it:

1. The current board, the position of the call cell and the direction are pushed onto the call stack.
2. The pointer moves to a **fresh copy** of the function's board, at `(0, 0)` facing `→`.
   Because every call gets its own copy, a function can `P` into its own board (local variables)
   without affecting other calls.
3. **Memory is kept as it is**, so memory carries the argument in.
4. `R` pops the stack. The pointer goes back to the call cell and moves on from there, so
   execution continues right after the `@name` cell. **Memory carries the return value out.**

The maximum call depth is 50 (`MAX_DEPTH` in `machine.py`).

### Two-argument functions with `I`

`I` and `O` work on the cell next to the call cell on the **caller's** board. Which neighbour
they use depends on the direction the function's pointer is facing *when `I`/`O` runs*. Every
function starts facing `→`, so an `I` on the function's top row reads the cell **to the right
of the call**. That gives a calling convention for two arguments:

```
caller:    → G a @f b P _ #
           memory = a  (first argument)
           cell right of the call = b  (second argument, read by I)

function:  P _ I ...        save a into the next cell, then I loads b
```

`pow_grid` and `gcd_grid` both use this convention.

---

## Programming patterns

**Saving a value:** `P` writes memory into the next cell on the path, and the pointer then
walks onto it. Later you can read it from anywhere with `G (x, y)`.

**Using a saved value as an operand:** `+ - * / = < >` only read the cell directly ahead, so to
do `memory + saved` the pointer has to arrive at the saved cell with the `+` in front of it.
The usual approach is to write the value while travelling one direction, then come back
through it from another direction. In factorial, `n` is written going `→` at `(1,0)`, and later
the pointer climbs `↑` through the `*` at `(1,1)` into it.

**Branching:** `?` only sends the pointer up or down, so approach it horizontally. If you
approach it vertically, the "reverse" branch walks back over the code you just ran.

**Wrapping is free routing:** a branch that goes `↑` from row 0 shows up on the bottom row,
which is a handy spot for a base case.

**Loops:** route the path back to an earlier cell. A counter is a cell that you `G`, `+ 1`, and
`P` back on each lap. See `collatz_grid`.

**Constants as operands:** constants sit inline: `- 1`, `* 2`, `= 0`.

---

## Example programs (`main.py`)

| Function | Computes | What it shows |
|---|---|---|
| `simple_mult()` | 2 × 3 | The smallest program: get, multiply, put, halt |
| `factorial_grid(n)` | n! | Recursion, saving a local value on the function board |
| `fib_grid(n)` | Fibonacci | Two recursive calls per frame |
| `pow_grid(base, exp)` | base^exp | Two-argument function using `I` |
| `gcd_grid(a, b)` | gcd(a, b) | Euclid's algorithm. Builds `mod` from `/ * - *` because there's no mod op. |
| `collatz_grid(n)` | Collatz step count | A loop with a counter instead of recursion |

Each example's main board has the same layout: `→ G <arg> @func P _ #`. It loads the
argument, calls the function, writes the result into the empty cell, and halts. The answer is
also left in memory.

### Walkthrough: factorial

```
FACT:  P    _    -    1    ?    _    _    _
       _    *    _    _    →    +    1    R
       _    ↑    ←    _    _    _    _    _
       _    _    _    _    _    _    _    _
       _    R    ↑   @fact ←    _    _    _
```

1. `P` saves `n` into `(1,0)`.
2. `- 1` makes memory `n-1`. Then `?`:
   - `n-1 == 0` → down to `→ + 1 R`, which returns `0 + 1 = 1`.
   - otherwise → up, wrapping to `(4,4)`. `←` leads to `@fact`, which recursively computes `(n-1)!`.
3. After the call returns, the pointer goes `↑ ← ↑` into the `*` at `(1,1)`, which multiplies by
   the saved `n` in `(1,0)`. It then wraps to the `R` at `(1,4)` and returns `n!`.

---

## Code structure

| File | Role |
|---|---|
| `machine.py` | The interpreter. `Grid` (the cells, wrapping, change callback), `Pointer` (step, call/return), and the `OPS` and `DIRS` tables, plus the `FUNCTIONS` registry. Has no GUI code. |
| `ops.py` | One function per instruction. Each takes the pointer and changes its memory, direction, halted flag, or the grid. |
| `gui.py` | customtkinter views: `GridView` (the board), `PointerView` (the arrow sprite), `InfoView` (memory / direction / depth / steps). |
| `main.py` | Example programs and `run_app`, which connects the machine to the views and runs the tick loop. |

The GUI follows the machine through callbacks rather than polling:

- `Grid.on_change(x, y)` fires on every `set`, and `GridView` redraws that cell.
- `Pointer.on_board_change(grid)` fires on every call and return, and `GridView` switches to the new board.

`run_app` builds the `GridView` large enough for the biggest board (the main board or any
registered function). Smaller boards leave the extra cells transparent.

Adding an instruction means writing `op_xxx(pointer)` in `ops.py` and adding one line to `OPS` in `machine.py`.

---

## Known quirks and limitations

- `I` and `O` pick the caller's neighbour cell using the **function's** current direction, not the
  direction of the call. Keep `I`/`O` on the function's top row (still facing `→`) to mean "right of the call".
- There's no mod op. Use `a - (a / b) * b`.
- Dividing by zero raises a Python error and stops the program.
- An arithmetic op whose operand is empty (`None`) raises a Python error.
- `Grid.load` doesn't check bounds, and a block that doesn't fit raises `IndexError`.
- Functions must be defined (`define_function`) before `run_app` is called, so that the view is sized correctly.
