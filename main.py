import customtkinter as TK
from PIL import Image
from machine import Grid, Pointer
from gui import GridView, PointerView, InfoView

TICK_MS = 500


app = TK.CTk()
app.geometry(f"1500x1000")

grid = Grid(6, 6)
grid.load([
    ["→", "G", 3, "+", 4, "↓"],
    ["#", None, "#", None, "P", "←"],
])

pointer = Pointer(grid)
grid_view = GridView(app, grid)
pointer_view = PointerView(app, pointer)
info_view = InfoView(app, grid, pointer)

def tick():
    pointer.step()
    pointer_view.refresh()
    info_view.refresh()

    if not pointer.halted:
        app.after(TICK_MS, tick)
    else:
        print("Done")



app.after(500, tick)
app.mainloop()
