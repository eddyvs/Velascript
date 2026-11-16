import customtkinter as TK
from PIL import Image

PADDING = 20

class InfoView:

    def __init__(self, app, grid, pointer):

        self.grid = grid
        self.frame = TK.CTkFrame(app, width=200)
        self.frame.grid(row = 0, column=self.grid.cols)
        self.pointer = pointer
        self.pointerLabel = TK.CTkLabel(self.frame, text=f"{self.pointer.memory}", font=("Arial", 24, "bold"))
        self.pointerLabel.place(relx=0.5, rely=0.5, anchor="center")

        self.refresh()

    def refresh(self):
        mem = self.pointer.memory
        shown = "" if mem is None else mem
        self.pointerLabel.configure(text=f"hand: {shown}\nfacing: {self.pointer.direction}")

class GridView:

    def __init__(self, app, grid, size=1000):

        self.grid = grid
        self.labels = [[None]* grid.cols for _ in range(grid.rows)]
        cell_w = size / grid.cols - 2 * PADDING
        cell_h = size / grid.rows - 2 * PADDING
        
        for row in range(grid.rows):
            for col in range(grid.cols):
                
                frame = TK.CTkFrame(app, width=cell_w, height=cell_h)
                frame.grid(row=row, column=col, padx=PADDING, pady=PADDING)
               
                label = TK.CTkLabel(frame, text="", font=("Arial", 24, "bold"))
                label.place(relx=0.5, rely=0.5, anchor="center")
                self.labels[row][col]=label
                
        grid.on_change = self.redraw_cell
        self.redraw_all()

    def redraw_cell(self, x, y):
        v = self.grid.cells[y][x]
        self.labels[y][x].configure(text="" if v is None else f"{v}")
                
    def redraw_all(self):
        for y in range(self.grid.rows):
            for x in range(self.grid.cols):
                self.redraw_cell(x, y)

class PointerView:
    def __init__(self, app, pointer):
        self.pointer = pointer
        img = Image.open("./assets/arrow-bottom.png")
        self.image = TK.CTkImage(light_image=img, dark_image=img, size=(50, 50))
        self.label = TK.CTkLabel(app, image=self.image, text="", fg_color="transparent")
        
        self.refresh()

    def refresh(self):
        self.label.grid(row = self.pointer.y, column = self.pointer.x, sticky = "ne")