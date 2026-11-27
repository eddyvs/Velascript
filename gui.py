import customtkinter as TK
from PIL import Image

PADDING = 20

class InfoView:
    def __init__(self, app, pointer, column, rows):
        self.pointer = pointer
        self.frame = TK.CTkFrame(app, width=200)
        self.frame.grid(row=0, column=column, rowspan=rows,
                        padx=20, pady=20, sticky="ns")
        self.label = TK.CTkLabel(self.frame, text="", font=("Arial", 24, "bold"))
        self.label.place(relx=0.5, rely=0.5, anchor="center")
        self.refresh()

    def refresh(self):
        mem = self.pointer.memory
        shown = "" if mem is None else mem
        self.label.configure(
            text=f"hand: {shown}\nfacing: {self.pointer.direction}\n"
                 f"depth: {len(self.pointer.stack)}\nsteps: {self.pointer.steps}")

class GridView:

    def __init__(self, app, grid, size=1500):
        
        self.grid = grid
        self.cols, self.rows = grid.cols, grid.rows
        self.frames = [[None] * self.cols for _ in range(self.rows)]
        self.labels = [[None] * self.cols for _ in range(self.rows)]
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
        self.base_color = self.frames[0][0].cget("fg_color")
        self.bind(grid)

    def redraw_cell(self, x, y):
        v = self.grid.cells[y][x]
        self.labels[y][x].configure(text="" if v is None else f"{v}")
                
    def bind(self, grid):
        if grid.cols > self.cols or grid.rows > self.rows:
            raise ValueError("function board is larger than the main board")
        self.grid.on_change = lambda x, y: None     # stop listening to the old board
        self.grid = grid
        grid.on_change = self.redraw_cell
        self.redraw_all()

    def redraw_all(self):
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
    def __init__(self, app, pointer):
        self.pointer = pointer
        img = Image.open("./assets/arrow-bottom.png")
        self.image = TK.CTkImage(light_image=img, dark_image=img, size=(50, 50))
        self.label = TK.CTkLabel(app, image=self.image, text="", fg_color="transparent")
        
        self.refresh()

    def refresh(self):
        self.label.grid(row = self.pointer.y, column = self.pointer.x, sticky = "ne")