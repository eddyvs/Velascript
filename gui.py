# gui.py
# All the customtkinter code. Three views, each watching a piece of machine state:
#   GridView    - the board (one frame + label per cell)
#   PointerView - the arrow sprite sitting on the pointer's cell
#   InfoView    - side panel with memory, direction, call depth and step count
# Layout uses tkinter's .grid(), so board cell (x, y) is widget column x, row y.

import customtkinter as TK
from PIL import Image

PADDING = 20   # gap around every cell, in pixels

class InfoView:
    """Side panel showing the pointer's hand (memory), facing, call depth and steps."""

    def __init__(self, app, pointer, column, rows):
        # column = first widget column to the right of the board, rows = board height
        self.pointer = pointer
        self.frame = TK.CTkFrame(app, width=200)
        self.frame.grid(row=0, column=column, rowspan=rows,
                        padx=20, pady=20, sticky="ns")
        self.label = TK.CTkLabel(self.frame, text="", font=("Arial", 24, "bold"))
        self.label.place(relx=0.5, rely=0.5, anchor="center")
        self.refresh()

    def refresh(self):
        # called every tick
        mem = self.pointer.memory
        shown = "" if mem is None else mem
        self.label.configure(
            text=f"hand: {shown}\nfacing: {self.pointer.direction}\n"
                 f"depth: {len(self.pointer.stack)}\nsteps: {self.pointer.steps}")

class GridView:
    """Draws a board. Cells are built once and reused when the pointer switches boards."""

    def __init__(self, app, grid, size=1500, cols=None, rows=None):
        # cols/rows = how many cells to build. This must fit the LARGEST board
        # the pointer can visit (function boards can be bigger than main),
        # smaller boards just leave the extra cells transparent.
        self.grid = grid
        self.cols = max(cols or 0, grid.cols)
        self.rows = max(rows or 0, grid.rows)
        self.frames = [[None] * self.cols for _ in range(self.rows)]
        self.labels = [[None] * self.cols for _ in range(self.rows)]
        # divide `size` pixels between the cells, minus the padding on each side
        cell_w = size / self.cols - 2 * PADDING
        cell_h = size / self.rows - 2 * PADDING

        for row in range(self.rows):
            for col in range(self.cols):
                frame = TK.CTkFrame(app, width=cell_w, height=cell_h)
                frame.grid(row=row, column=col, padx=PADDING, pady=PADDING)
                label = TK.CTkLabel(frame, text="", font=("Arial", 24, "bold"))
                label.place(relx=0.5, rely=0.5, anchor="center")
                self.frames[row][col] = frame      # this line was missing
                self.labels[row][col] = label
        self.base_color = self.frames[0][0].cget("fg_color")   # remembered so hidden cells can be restored
        self.bind(grid)

    def redraw_cell(self, x, y):
        # refresh one label from the board (registered as grid.on_change)
        v = self.grid.cells[y][x]
        self.labels[y][x].configure(text="" if v is None else f"{v}")

    def bind(self, grid):
        # switch to showing a different board (registered as pointer.on_board_change,
        # so it runs on every call and return)
        self.grid.on_change = lambda x, y: None     # stop listening to the old board
        self.grid = grid
        grid.on_change = self.redraw_cell
        self.redraw_all()

    def redraw_all(self):
        # redraw every cell; cells outside the current board are made invisible
        for y in range(self.rows):
            for x in range(self.cols):
                inside = x < self.grid.cols and y < self.grid.rows
                self.frames[y][x].configure(
                    fg_color=self.base_color if inside else "transparent")
                if inside:
                    self.redraw_cell(x, y)
                else:
                    self.labels[y][x].configure(text="")

class PointerView:
    """The arrow sprite that marks where the pointer is."""

    def __init__(self, app, pointer):
        self.pointer = pointer
        img = Image.open("./assets/arrow-bottom.png")   # path is relative, so run from the project folder
        self.image = TK.CTkImage(light_image=img, dark_image=img, size=(50, 50))
        self.label = TK.CTkLabel(app, image=self.image, text="", fg_color="transparent")

        self.refresh()

    def refresh(self):
        # move the sprite into the pointer's cell, pinned top-right so the cell text stays visible
        self.label.grid(row = self.pointer.y, column = self.pointer.x, sticky = "ne")
