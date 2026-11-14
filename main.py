import customtkinter as TK
from PIL import Image


app = TK.CTk()
appwidth = 1000
appheight = 1000
app.geometry(f"{appwidth}x{appheight}")


def op_add(pointer):
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = pointer.memory + value

def op_subtract(pointer):
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = (pointer.memory - value)

def op_multiply(pointer):
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = (pointer.memory * value)

def op_divide(pointer):
    value = pointer.getNextValue()
    if isinstance(pointer.memory, int):
        pointer.memory = int(pointer.memory / value)

def op_eq(pointer):
    value = pointer.getNextValue()

    if value==pointer.memory:
        pointer.memory = True
    else:
        pointer.memory = False


def op_conditional(pointer):
    if pointer.memory == True:
        pointer.direction="↑"
    elif pointer.memory == False:
        pointer.direction = "↓"

def op_halt(pointer):
    pointer.halted= True



def op_get(pointer):
    value = pointer.getNextValue()
    pointer.memory = value

def op_put(pointer):
    dx, dy = Pointer.DIRS[pointer.direction]
    pointer.canvas[(pointer.y+dy)%pointer.rows][(pointer.x+dx) %pointer.cols]=pointer.memory
    pointer.canvasObject.reDrawValue((pointer.x+dx) %pointer.cols,(pointer.y+dy)%pointer.rows)









class Pointer:
    DIRS = {"←":(-1, 0), "→": (1, 0), "↑": (0, -1), "↓": (0,1)}

    def __init__(self, x, y, canvas):
        self.canvas = canvas.canvas
        self.canvasObject = canvas
        self.rows = len(self.canvas)
        self.cols = len(self.canvas[0])
        self.x = x
        self.y = y
        self.memory = None
        self.direction = None
        self.halted = False

        self.configs = TK.CTkImage(
        dark_image=Image.open("./assets/arrow-bottom.png"),
        light_image=Image.open("./assets/arrow-bottom.png"),
        size=(50,50)
        )
        self.getPointer = TK.CTkLabel(app, image=self.configs, text="", fg_color="transparent")
        self.getPointer.grid(row=self.y, column=self.x, sticky="ne")

    def get(self):
        readValue = self.canvas[self.y][self.x]
        if readValue == None:
            return self.memory
        
        elif readValue in ["←", "→", "↑", "↓"]:
            self.direction = readValue
            return self.direction
        
        elif readValue == "+":
            op_add(self)
        elif readValue == "/":
            op_divide(self)
        elif readValue == "-":
            op_subtract(self)
        elif readValue == "*":
            op_multiply(self)

        elif readValue == "=":
            op_eq(self)
        elif readValue == "?":
            op_conditional(self)
        elif readValue == "#":
            op_halt(self)
        

        elif readValue == "G":
            op_get(self)
        elif readValue== "P":
            op_put(self)

    def evaluate(self):

        if self.direction==None:
            return None

        elif self.direction in ["←", "→", "↑", "↓"]:
            dx,dy = Pointer.DIRS[self.direction]
            self.y = (self.y+dy) % self.rows
            self.x = (self.x+dx) % self.cols
            self.getPointer.grid(row=self.y, column=self.x)

    def step(self):
        self.get()
        self.evaluate()

    def getNextValue(self):
        dx, dy = Pointer.DIRS[self.direction]
        return self.canvas[(self.y+dy)%self.rows][(self.x+dx) %self.cols]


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

                label = TK.CTkLabel(frame, text=f"{self.canvas[row][col]}",    font=("Arial", 24, "bold"))

                self.labels[row][col]=label
                frame.grid(row=row, column=col, padx=Canvas.paddingX, pady=Canvas.paddingY)
                label.place(relx=0.5, rely=0.5, anchor="center")
                
    def reDrawValue(self, col, row):
        v = self.canvas[row][col]
        self.labels[row][col].configure(text=f"{v}")



        




canvas = Canvas(6, 6)
canvas.canvas[0] = ["→", "G", 3, "+", 4, "↓"]
canvas.canvas[1]=["?", 7, "=", None, "P", "←"]
for c in range(6):
    canvas.reDrawValue(c, 0)
    canvas.reDrawValue(c, 1)

pointer = Pointer(0, 0, canvas)


def tick():
    canvas.reDrawValue(3, 1)
    if pointer.halted == False:
        pointer.step()
        app.after(500,tick)
    else:
        print("done!")


    
    



app.after(500, tick)
app.mainloop()
