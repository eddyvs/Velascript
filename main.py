import customtkinter as TK
from PIL import Image
import random

app = TK.CTk()
appwidth = 1000
appheight = 1000
app.geometry(f"{appwidth}x{appheight}")






class Pointer:

    def __init__(self, x, y, canvas):
        self.canvas = canvas
        self.rows = len(self.canvas)
        self.cols = len(self.canvas[0])
        self.x = x
        self.y = y
        self.memory = None
        self.direction = None

        self.configs = TK.CTkImage(
        dark_image=Image.open("./assets/arrow-bottom.png"),
        light_image=Image.open("./assets/arrow-bottom.png"),
        size=(100,100)
        )
        self.getPointer = TK.CTkLabel(app, image=self.configs, text="", fg_color="transparent")
        self.getPointer.grid(row=self.y, column=self.x)
        
    def updateCoordinates(self, x, y):    
        self.x = x
        self.y = y
        self.getPointer.grid(row=self.y, column=self.x)

    def get(self):
        readValue = self.canvas[self.y][self.x]
        if readValue == None:
            return self.memory
        elif readValue not in ["←", "→", "↑", "↓"]:
            self.memory = readValue
            return self.memory
        elif readValue in ["←", "→", "↑", "↓"]:
            self.direction = readValue
            return self.direction

    def push(self):
        self.canvas[self.y][self.x]= self.memory
        return self.memory

    def move(self, direction):
        if direction == "L":
            self.x-=1
        elif direction == "R":
            self.x+=1
        elif direction == "U":
            self.y-=1
        elif direction == "D":
            self.y+=1

        self.y = self.y % self.rows
        self.x = self.x % self.cols
        self.getPointer.grid(row=self.y, column=self.x)

    def evaluate(self):

        if self.direction==None:
            return None

        elif self.direction in ["←", "→", "↑", "↓"]:
            if self.direction == "←":
                self.move("L")
            elif self.direction == "→":
                self.move("R")
            elif self.direction == "↑":
                self.move("U")
            elif self.direction == "↓":
                self.move("D")
        else:
            return None


    def step(self):
        self.get()
        self.evaluate()
        self.move(self.direction)




class Canvas:
    
    paddingX = 20
    paddingY = 20

    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.canvas = [cols*[None] for _ in range(rows)] 
        self.labels = [cols*[None] for _ in range(rows)] 
        
        
        for row in range(self.rows):
            for col in range(self.cols):
                
                frame = TK.CTkFrame(master=app, width=(appwidth)/self.cols-2*Canvas.paddingX, height=(appheight)/self.rows-2*Canvas.paddingY)

                label = TK.CTkLabel(frame, text=f"{self.canvas[row][col]}")

                self.labels[row][col]=label
                frame.grid(row=row, column=col, padx=Canvas.paddingX, pady=Canvas.paddingY)
                label.place(relx=0.5, rely=0.5, anchor="center")
                
    def reDrawValue(self, col, row):
        v = self.canvas[row][col]
        self.labels[row][col].configure(text=f"{v}")



        




canvas = Canvas(5, 6)
canvas.canvas[0][0]="→"
# canvas.canvas[0][4]="↓"
canvas.canvas[0][4]="↑"
# canvas.canvas[4][4]="←"
canvas.reDrawValue(0,0)
canvas.reDrawValue(4,0)
# canvas.reDrawValue(0,4)
# canvas.reDrawValue(4,4)
pointer = Pointer(0, 0, canvas.canvas)


def tick():
    pointer.step()
    app.after(500,tick)


    
    



app.after(500, tick)
app.mainloop()
