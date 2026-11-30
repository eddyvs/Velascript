# Most setup code was written by me, the complicated velascript
# functions were written by claude, which was genuinely impressive.

import customtkinter as TK
from machine import Pointer, Grid, define_function
from gui import GridView, PointerView, InfoView, BG


# by me
def simple_mult():
    """2 * 3. Smallest possible program: get, multiply, put, halt."""
    grid = Grid(7, 1)
    grid.load([["G", 2, "*", 3, "P", None, "#"]])
    return grid


#the rest was by claude
def factorial_grid(n=5):
    """Recursive factorial: fact(n) = n * fact(n-1), fact(1) = 1.

    Stores n at (1,0), computes n-1 and branches on '?' (nonzero -> up).
    Base case (n-1 == 0) goes down, adds 1 to memory and returns 1.
    Recursive case wraps up to the bottom row, calls @fact with n-1, then
    climbs column 1 so '*' at (1,1) multiplies by the stored n, and returns.
    """
    FACT = [
    ['P'    , None   , '-'    , 1      , '?'    , None   , None   , None   ],
    [None   , '*'    , None   , None   , '→'    , '+'    , 1      , 'R'    ],
    [None   , '↑'    , '←'    , None   , None   , None   , None   , None   ],
    [None   , None   , None   , None   , None   , None   , None   , None   ],
    [None   , 'R'    , '↑'    , '@fact', '←'    , None   , None   , None   ],
]

    
    """n! lands at (5, 0), two cells right of the call."""
    define_function("fact", FACT)
    grid = Grid(8, 5)
    grid.load([
        ['→', 'G', n,    '@fact', 'P', None, '#', None],
        [None, None, None, None,  None, None, None, None],
        [None, None, None, None,  None, None, None, None],
        [None, None, None, None,  None, None, None, None],
        [None, None, None, None,  None, None, None, None],
    ])
    return grid


def fib_grid(n=7):
    """Recursive Fibonacci, two calls per frame. fib(n) lands at (5, 0).

    Stores n at (1,0). n < 2 -> wrap to bottom row and return n.
    Otherwise: fib(n-1) is stored at (11,1), fib(n-2) is computed, then the
    pointer loops underneath and climbs up through (11,2) '+' into the stored value.
    """
    FIB = [
        ['P'   , None  , '<'   , 2     , '?'   , None  , None  , None  , None  , None  , None  , 'R'   , None  , None  , None  , None  , None  , None  ],
        [None  , None  , None  , None  , '→'   , 'G'   , (1, 0), '-'   , 1     , '@fib', 'P'   , None  , 'G'   , (1, 0), '-'   , 2     , '@fib', '↓'   ],
        [None  , None  , None  , None  , None  , None  , None  , None  , None  , None  , None  , '+'   , None  , None  , None  , None  , None  , None  ],
        [None  , None  , None  , None  , '→'   , 'G'   , (1, 0), 'R'   , None  , None  , None  , '↑'   , None  , None  , None  , None  , None  , '←'   ],
    ]
    define_function("fib", FIB)
    grid = Grid(8, 1)
    grid.load([['→', 'G', n, '@fib', 'P', None, '#', None]])
    return grid


def pow_grid(base=3, exp=4):
    """base ** exp. A TWO-argument function: memory carries exp in, and the
    callee's 'I' pulls base from the cell to the right of the call.

    The recursive call does the same thing: it P's base into (9,4), right
    next to its own '@pow' at (8,4), then calls with memory = exp - 1.
    After returning it climbs through '*' at (4,1) into the stored base.
    """
    POW = [
        ['P'   , None  , 'I'   , 'P'   , None  , 'G'   , (1, 0), '='   , 0     , '?'   , None  , None  , None  ],
        [None  , None  , None  , None  , '*'   , None  , None  , None  , None  , 'G'   , None  , None  , None  ],
        [None  , None  , None  , None  , '↑'   , None  , None  , None  , '←'   , (4, 0), None  , None  , None  ],
        [None  , None  , None  , None  , None  , None  , None  , None  , None  , 'P'   , None  , None  , None  ],
        [None  , None  , None  , None  , None  , None  , None  , None  , '@pow', None  , None  , None  , None  ],
        [None  , None  , None  , None  , None  , None  , None  , None  , None  , 'G'   , None  , None  , None  ],
        [None  , None  , None  , None  , None  , None  , None  , None  , None  , (1, 0), None  , None  , None  ],
        [None  , None  , None  , None  , None  , None  , None  , None  , None  , '-'   , None  , None  , None  ],
        [None  , None  , None  , None  , None  , None  , None  , None  , None  , 1     , None  , None  , None  ],
        [None  , None  , None  , None  , None  , None  , None  , None  , '↑'   , '←'   , None  , None  , None  ],
        [None  , None  , None  , None  , None  , None  , None  , None  , None  , None  , None  , None  , None  ],
        [None  , None  , None  , None  , 'R'   , None  , None  , None  , None  , '→'   , 'G'   , 1     , 'R'   ],
    ]
    define_function("pow", POW)
    grid = Grid(8, 1)
    grid.load([['→', 'G', exp, '@pow', base, 'P', None, '#']])
    return grid


def gcd_grid(a=48, b=18):
    """Euclid's algorithm: gcd(a, b) = gcd(b, a mod b), b == 0 -> a.
    Same two-argument convention as pow: memory = a, right of the call = b.

    There's no mod op, so row 4 computes  a mod b = -((a / b) * b - a).
    Binary ops need their operand directly ahead, so the setup path first
    P's copies of b into (7,4) and (9,4) and a copy of a into (11,4),
    dropping them in vertically so row 4 can run straight through them.
    """
    GCD = [
        ['P'   , None  , 'I'   , 'P'   , None  , '='   , 0     , '?'   , None  , None  , None  , None  , None  , None  , None  ],
        [None  , None  , None  , None  , None  , None  , None  , 'G'   , None  , '→'   , None  , '↓'   , None  , None  , None  ],
        [None  , None  , None  , None  , None  , None  , None  , (4, 0), None  , (1, 0), None  , None  , None  , None  , None  ],
        [None  , None  , None  , None  , None  , None  , None  , 'P'   , None  , 'G'   , None  , 'P'   , None  , None  , None  ],
        [None  , None  , None  , '→'   , 'G'   , (1, 0), '/'   , None  , '*'   , None  , '-'   , None  , '*'   , -1    , '↓'   ],
        [None  , None  , None  , None  , None  , None  , None  , None  , None  , 'P'   , None  , None  , None  , 'R'   , 'P'   ],
        [None  , None  , None  , None  , None  , None  , None  , '→'   , None  , '↑'   , None  , None  , None  , '@gcd', None  ],
        [None  , None  , None  , '↑'   , None  , None  , None  , None  , None  , None  , None  , '←'   , None  , None  , 'G'   ],
        [None  , None  , None  , None  , None  , None  , None  , None  , None  , None  , None  , None  , None  , None  , (4, 0)],
        [None  , None  , None  , None  , None  , None  , None  , '→'   , 'G'   , (1, 0), 'R'   , None  , None  , '↑'   , '←'   ],
    ]
    define_function("gcd", GCD)
    grid = Grid(8, 1)
    grid.load([['→', 'G', a, '@gcd', b, 'P', None, '#']])
    return grid


def collatz_grid(n=6):
    """Counts Collatz steps until n hits 1 (even -> n/2, odd -> 3n+1).
    A loop instead of recursion, so it never grows the call stack (27 takes 111 steps).

    Column 4 stores n at (4,2) and checks n == 1. The counter lives at (11,6)
    and starts at 0. Row 2 runs right-to-left testing (n/2)*2 == n, reading the
    stored n through '=' at (5,2). Even branch: row 1 then down column 14.
    Odd branch: down column 3 then along the bottom row. Both merge at (14,9),
    wrap to the top row and ride it back to the start of the loop.
    """
    COLLATZ = [
        [None   , None   , None   , None   , '↓'    , None   , None   , None   , None   , None   , None   , None   , None   , None   , '←'    , None   ],
        ['/'    , (4, 2) , 'G'    , '←'    , 'P'    , None   , None   , None   , None   , None   , None   , None   , None   , None   , '↓'    , 2      ],
        [None   , None   , None   , '?'    , None   , '='    , None   , 2      , '*'    , 2      , '/'    , (4, 2) , 'G'    , '←'    , None   , None   ],
        [None   , None   , None   , 'G'    , '='    , None   , None   , None   , None   , None   , None   , None   , None   , None   , None   , None   ],
        [None   , None   , None   , (4, 2) , 1      , '→'    , 'G'    , (11, 6), 'R'    , None   , None   , None   , None   , None   , None   , None   ],
        [None   , None   , None   , '*'    , '→'    , '?'    , None   , None   , None   , None   , None   , None   , None   , None   , None   , None   ],
        [None   , None   , None   , 3      , None   , '→'    , 'G'    , (11, 6), '+'    , 1      , 'P'    , 0      , None   , '↑'    , None   , None   ],
        [None   , None   , None   , '+'    , None   , None   , None   , None   , None   , None   , None   , None   , None   , None   , None   , None   ],
        [None   , None   , None   , 1      , None   , None   , None   , None   , None   , None   , None   , None   , None   , None   , None   , None   ],
        [None   , None   , None   , '→'    , None   , None   , None   , None   , None   , None   , None   , None   , None   , None   , '↓'    , None   ],
    ]
    define_function("collatz", COLLATZ)
    grid = Grid(8, 1)
    grid.load([['→', 'G', n, '@collatz', 'P', None, '#', None]])
    return grid

# by me (a little claude for the keyboard pausing/advancing), help from copilot to fix bugs as well, and to write tick().
def run_app(function, tick=500):
    """Animate a program. `function` is the main Grid (e.g. factorial_grid(5)),
    `tick` is milliseconds per step. Returns the pointer's memory once it halts.
    The window closes itself on halt.
    """

    TICK_MS = tick
    grid = function

    app = TK.CTk(fg_color=BG)
    app.title("Velascript")
    app.geometry("1400x900")
    app.minsize(800, 500)
    try:
        app.after(0, lambda: app.state("zoomed"))   # start maximised (Windows/macOS)
    except Exception:
        pass

    # the board view rescales itself to whatever space it gets, so any board size fits
    pointer = Pointer(grid)
    grid_view = GridView(app, grid)
    pointer_view = PointerView(grid_view, pointer)
    info = InfoView(app, pointer)
    pointer.on_board_change = grid_view.bind   # redraw when a call/return swaps boards


    pending = None   # id of the next scheduled tick, so pausing can cancel it

    def do_step():
        # one machine step + redraw; closes the window shortly after halting
        pointer.step()
        pointer_view.refresh()
        info.refresh()
        if pointer.halted:
            app.after(1200, app.destroy)   # hold the final state on screen for a moment

    def tick():
        # one step, then reschedule itself until halted
        nonlocal pending
        pending = None
        do_step()
        if not pointer.halted:
            pending = app.after(TICK_MS, tick)

    def step_once(event=None):
        # enter: advance exactly one step, only while paused
        if info.paused and not pointer.halted:
            do_step()

    def toggle_pause(event=None):
        # space bar: stop / resume ticking (does nothing once the program has halted)
        nonlocal pending
        if pointer.halted:
            return
        if pending is not None:            # running -> pause
            app.after_cancel(pending)
            pending = None
            info.paused = True
        else:                              # paused -> resume
            info.paused = False
            pending = app.after(TICK_MS, tick)
        info.refresh()

    app.bind("<space>", toggle_pause)
    app.bind("<Return>", step_once)

    pending = app.after(TICK_MS, tick)
    app.mainloop()
    return pointer.memory

#me
print(run_app(gcd_grid(48,18), 20))
print(run_app(collatz_grid(10), 20))
print(run_app(pow_grid(3, 4), 20))
print(run_app(factorial_grid(5), 20))
print(run_app(fib_grid(7), 20))
