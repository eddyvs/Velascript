import customtkinter as TK
from PIL import Image

PADDING = 20


class GridView:

    def __init__(self, app, grid, size=1000):

        self.grid = grid
        self.labels = [[None]* grid.cols for _ in range(grid.rows)]
        cell_w = size / grid.cols - 2 * PADDING
        cell_h = size / grid.rows - 2 * PADDING
        


        
        for row in range(self.rows):
            for col in range(self.cols):
                
                frame = TK.CTkFrame(master=app, width=(appwidth)/self.cols-2*Canvas.paddingX, height=(appheight)/self.rows-2*Canvas.paddingY)
                text = self.canvas[row][col] if self.canvas[row][col] is not None else ""
                label = TK.CTkLabel(frame, text=f"{text}",    font=("Arial", 24, "bold"))

                self.labels[row][col]=label
                frame.grid(row=row, column=col, padx=Canvas.paddingX, pady=Canvas.paddingY)
                label.place(relx=0.5, rely=0.5, anchor="center")
                
    def reDrawValue(self, col, row):
        v =  self.canvas[row][col] if self.canvas[row][col] is not None else ""
        self.labels[row][col].configure(text=f"{v}")

class PointerView:
