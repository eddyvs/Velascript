import customtkinter as TK
from machine import Pointer, Grid, define_function
from gui import GridView, PointerView, InfoView

def simple_mult():
    grid = Grid(7, 1)
    grid.load([["G", 2, "*", 3, "P", None, "#"]])
    return grid

def factorial(n):
    grid = Grid(7,1)
    define_function("recurseMult", [["*", 3, "R"]])
    grid.load([["G", n, "@recurseMult", "#"]])
    return grid


def run_app(function, tick=500):

    TICK_MS = tick   
    grid = function

    app = TK.CTk()
    app.geometry("4000x4000")        


    pointer = Pointer(grid)
    grid_view = GridView(app, grid)
    pointer_view = PointerView(app, pointer)
    info = InfoView(app, pointer, grid.cols, grid.rows)
    pointer.on_board_change = grid_view.bind


    def tick():
        pointer.step()
        pointer_view.refresh()
        info.refresh()
        if pointer.halted:
            print(f"halted after {pointer.steps} steps")
            app.destroy()
            
        else:
            app.after(TICK_MS, tick)


    app.after(TICK_MS, tick)
    app.mainloop()
    return pointer.memory


print(run_app(factorial(3)))
