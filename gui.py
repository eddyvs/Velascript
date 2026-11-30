# gui.py

#the view and controller part of the code, so gui and interaction. Similar to machine.py, this was written by me
#and then given to claude to refactor. The visual improvements at the end were all claude as it is really good at 
#making those kinds of visuals.
#copilot suggestions were used for an earlier version of this file before the big claude retrofit, just to fix customtkinter bugs and complete tedious graphics code (writing UI code sucks).

### EXEMPT THIS FILE ###



import tkinter.font as tkfont
import customtkinter as TK

TK.set_appearance_mode("dark")


#all visual improvements were claude.

MONO = "Consolas"       # cell text (Tk falls back to another font if it's missing)
UI = "Segoe UI"         # panel text
ARROW_FONT = "Segoe UI Symbol"   # arrows (bolder than the monospace ones)

# ---------- colours ----------
BG = "#14161c"          # window background
PANEL = "#1c1f27"       # side panel
CARD = "#252934"        # boxes inside the panel
TEXT = "#e8eaf0"
DIM = "#8a90a2"         # labels / secondary text
POINTER = "#ffd84d"     # pointer outline + hand value
FLASH = "#ffffff"       # outline on the cell that was just written by P / O
HALT = "#ff8197"
RUN = "#6fe0a8"

# kind of cell -> (cell fill, text colour)
STYLES = {
    "empty":   ("#20232c", TEXT),
    "arrow":   ("#1d3552", "#7cb8ff"),
    "math":    ("#4a3320", "#ffb070"),
    "compare": ("#3b2a4f", "#d29cff"),
    "control": ("#4f2330", "#ff8197"),
    "memory":  ("#1d4033", "#6fe0a8"),
    "call":    ("#143f46", "#5ce1e6"),
    "value":   ("#2b2f3b", "#f2f3f7"),
    "address": ("#2b2f3b", "#e6c86e"),
}
GROUPS = {"math": "+-*/", "compare": "=<>", "control": "?#R", "memory": "GPIO"}
ARROWS = {"←": (-1, 0), "→": (1, 0), "↑": (0, -1), "↓": (0, 1)}
LEGEND = [("arrow", "direction"), ("math", "arithmetic"), ("compare", "comparison"),
          ("control", "branch / halt / return"), ("memory", "get / put / in / out"),
          ("call", "@function call"), ("address", "(x, y) address")]


def category(v):
    """Which STYLES entry a cell value is drawn with."""
    if v is None:
        return "empty"
    if isinstance(v, tuple):
        return "address"
    if isinstance(v, str):
        if v in ARROWS:
            return "arrow"
        if v.startswith("@"):
            return "call"
        for name, glyphs in GROUPS.items():
            if len(v) == 1 and v in glyphs:
                return name
    return "value"


def fmt(v):
    """How a value is written in a cell / the panel."""
    if v is None:
        return ""
    if isinstance(v, tuple):
        return "(" + ",".join(str(i) for i in v) + ")"
    return str(v)


def rounded_rect(canvas, x0, y0, x1, y1, r, **kw):
    # Tk has no rounded rectangle; a smoothed polygon through the corners fakes one
    pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1,
           x1 - r, y1, x0 + r, y1, x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
    return canvas.create_polygon(pts, smooth=True, **kw)


# 50% me, 50% claude.
class GridView:
    """Draws whichever board the pointer is on, scaled to fill the canvas."""

    def __init__(self, app, grid):
        app.grid_rowconfigure(0, weight=1)
        app.grid_columnconfigure(0, weight=1)
        self.canvas = TK.CTkCanvas(app, bg=BG, highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew", padx=(24, 12), pady=24)

        self.grid = grid
        self.items = {}           # (x, y) -> (rect id, text id)
        self.fonts = {}           # (family, px) -> Font, so we don't rebuild fonts every redraw
        self.cell = 0             # current cell size in pixels (0 = not laid out yet)
        self.ox = self.oy = 0     # top-left corner of the board on the canvas
        self.flash = None         # last cell written to
        self.on_layout = lambda: None   # PointerView hooks this to redraw itself

        self.canvas.bind("<Configure>", lambda e: self.layout())   # window resized
        self.bind(grid)

    # ---------- geometry ----------

    def box(self, x, y, grow=0.0):
        # pixel rectangle of cell (x, y), with a small gap between cells
        gap = self.cell * (0.07 - grow)
        x0 = self.ox + x * self.cell
        y0 = self.oy + y * self.cell
        return x0 + gap, y0 + gap, x0 + self.cell - gap, y0 + self.cell - gap

    def font(self, family, px, weight="bold"):
        key = (family, px, weight)
        if key not in self.fonts:
            # negative size = pixels instead of points, so it matches the canvas exactly
            self.fonts[key] = tkfont.Font(root=self.canvas, family=family,
                                          size=-px, weight=weight)
        return self.fonts[key]

    def fit(self, text):
        # biggest font (up to ~42% of the cell) whose text still fits the cell width.
        # Arrows are thin in a monospace font, so they get a symbol font and more size.
        family, scale = (ARROW_FONT, 0.6) if text in ARROWS else (MONO, 0.42)
        px = max(6, int(self.cell * scale))
        if text:
            width = self.font(family, px).measure(text)
            room = self.cell * 0.8
            if width > room:
                px = max(6, int(px * room / width))
        return self.font(family, px)

    # ---------- drawing ----------

    def layout(self):
        # rebuild every canvas item for the current board at the current size
        c = self.canvas
        c.delete("all")
        self.items = {}
        W, H = c.winfo_width(), c.winfo_height()
        if W < 20 or H < 20:
            return                        # not on screen yet, <Configure> will call again
        g = self.grid
        header = max(24, int(min(W, H) * 0.05))
        self.cell = min(W / g.cols, (H - header) / g.rows)
        self.ox = (W - self.cell * g.cols) / 2
        self.oy = header + (H - header - self.cell * g.rows) / 2

        name = getattr(g, "name", "main")
        title = "main board" if name == "main" else f"@{name}"
        c.create_text(self.ox + self.cell * 0.07, self.oy - header * 0.55, anchor="w",
                      text=f"{title}   {g.cols} × {g.rows}", fill=DIM,
                      font=self.font(UI, max(10, int(header * 0.5))))

        r = self.cell * 0.16
        for y in range(g.rows):
            for x in range(g.cols):
                x0, y0, x1, y1 = self.box(x, y)
                rect = rounded_rect(c, x0, y0, x1, y1, r, outline="")
                text = c.create_text((x0 + x1) / 2, (y0 + y1) / 2)
                self.items[(x, y)] = (rect, text)
                self.redraw_cell(x, y)
        self.draw_flash()
        self.on_layout()

    def redraw_cell(self, x, y):
        # recolour + retext one cell (cheap: just updates the existing items)
        if (x, y) not in self.items:
            return
        v = self.grid.cells[y][x]
        fill, colour = STYLES[category(v)]
        rect, text = self.items[(x, y)]
        label = fmt(v)
        self.canvas.itemconfigure(rect, fill=fill)
        self.canvas.itemconfigure(text, text=label, fill=colour, font=self.fit(label))

    def cell_changed(self, x, y):
        # registered as grid.on_change: a P / O wrote to this cell
        self.redraw_cell(x, y)
        self.flash = (x, y)
        self.draw_flash()

    def draw_flash(self):
        self.canvas.delete("flash")
        if self.flash and self.cell:
            x0, y0, x1, y1 = self.box(*self.flash, grow=0.02)
            rounded_rect(self.canvas, x0, y0, x1, y1, self.cell * 0.16, fill="",
                         outline=FLASH, width=max(1, self.cell * 0.025), tags="flash")
            self.canvas.tag_raise("pointer")

    def bind(self, grid):
        # switch to showing a different board (registered as pointer.on_board_change,
        # so it runs on every call and return). Boards can be different sizes,
        # so the whole layout is rebuilt.
        self.grid.on_change = lambda x, y: None     # stop listening to the old board
        self.grid = grid
        grid.on_change = self.cell_changed
        self.flash = None
        self.layout()

# everything that wasnt the gui improvements was me.
class PointerView:
    """Outlines the pointer's cell and draws a triangle showing which way it faces."""

    def __init__(self, grid_view, pointer):
        self.view = grid_view
        self.pointer = pointer
        grid_view.on_layout = self.refresh       # redraw after every resize / board switch
        self.refresh()

    def refresh(self):
        v, p = self.view, self.pointer
        c = v.canvas
        c.delete("pointer")
        if not v.cell:
            return
        x0, y0, x1, y1 = v.box(p.x, p.y, grow=0.045)
        rounded_rect(c, x0, y0, x1, y1, v.cell * 0.18, fill="", outline=POINTER,
                     width=max(2, v.cell * 0.06), tags="pointer")
        # direction triangle sitting on the outline, on the side the pointer will leave by
        # (kept out on the border so it never covers the cell's text)
        cx, cy, h = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2
        dx, dy = ARROWS[p.direction]
        bx, by = cx + dx * h * 0.92, cy + dy * h * 0.92     # base of the triangle
        w = h * 0.28
        c.create_polygon(cx + dx * h * 1.22, cy + dy * h * 1.22,
                         bx - dy * w, by + dx * w,
                         bx + dy * w, by - dx * w,
                         fill=POINTER, outline="", tags="pointer")

#basically all claude, it just rewrote all of the gui stuff. Looks good though!

class InfoView:
    """Side panel: status, call stack, the hand (memory), facing / depth / steps, legend."""

    def __init__(self, app, pointer):
        self.pointer = pointer
        self.paused = False      # set by run_app's space-bar toggle
        panel =TK.CTkFrame(app, width=300, fg_color=PANEL, corner_radius=16)
        panel.grid(row=0, column=1, sticky="ns", padx=(12, 24), pady=24)
        panel.pack_propagate(False)              # keep the fixed width

        def small(parent, text):
            return TK.CTkLabel(parent, text=text, text_color=DIM, anchor="w",
                               font=TK.CTkFont(UI, 12, "bold"))

        TK.CTkLabel(panel, text="Velascript", text_color=TEXT, anchor="w",
                    font=TK.CTkFont(UI, 28, "bold")).pack(fill="x", padx=20, pady=(20, 0))
        self.status = TK.CTkLabel(panel, text="", anchor="w", font=TK.CTkFont(UI, 14, "bold"))
        self.status.pack(fill="x", padx=20, pady=(0, 16))

        small(panel, "CALL STACK").pack(fill="x", padx=20)
        self.stack = TK.CTkLabel(panel, text="", text_color=TEXT, anchor="w", justify="left",
                                 wraplength=250, font=TK.CTkFont(MONO, 15, "bold"))
        self.stack.pack(fill="x", padx=20, pady=(0, 14))

        hand = TK.CTkFrame(panel, fg_color=CARD, corner_radius=12)
        hand.pack(fill="x", padx=20, pady=(0, 12))
        small(hand, "HAND").pack(fill="x", padx=14, pady=(10, 0))
        self.hand = TK.CTkLabel(hand, text="", text_color=POINTER, anchor="w", justify="left",
                                wraplength=230, font=TK.CTkFont(MONO, 34, "bold"))
        self.hand.pack(fill="x", padx=14, pady=(0, 10))

        row = TK.CTkFrame(panel, fg_color="transparent")
        row.pack(fill="x", padx=20)
        self.stats = {}
        for i, name in enumerate(("FACING", "DEPTH", "STEPS")):
            row.grid_columnconfigure(i, weight=1, uniform="stat")
            card = TK.CTkFrame(row, fg_color=CARD, corner_radius=12)
            card.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 4, 0 if i == 2 else 4))
            small(card, name).pack(fill="x", padx=10, pady=(8, 0))
            value = TK.CTkLabel(card, text="", text_color=TEXT, anchor="w",
                                font=TK.CTkFont(ARROW_FONT if name == "FACING" else MONO, 20, "bold"))
            value.pack(fill="x", padx=10, pady=(0, 8))
            self.stats[name] = value

        # legend sits at the bottom of the panel, and hides itself if the window is too short
        legend = TK.CTkFrame(panel, fg_color="transparent")
        legend.pack(side="bottom", fill="x", padx=20, pady=20)
        self.legend = legend
        panel.bind("<Configure>", self._fit_legend)
        small(legend, "LEGEND").pack(fill="x", pady=(0, 4))
        for kind, text in LEGEND:
            fill, colour = STYLES[kind]
            line = TK.CTkFrame(legend, fg_color="transparent")
            line.pack(fill="x", pady=2)
            TK.CTkFrame(line, width=16, height=16, fg_color=fill, border_color=colour,
                        border_width=2, corner_radius=4).pack(side="left")
            TK.CTkLabel(line, text=text, text_color=TEXT, anchor="w",
                        font=TK.CTkFont(UI, 13)).pack(side="left", padx=8)

        self.refresh()

    def _fit_legend(self, event):
        # the top part of the panel needs ~420px (more if the call stack wraps);
        # the legend needs ~250px more. Drop it rather than let it get cut off.
        needed = (self.legend.winfo_reqheight() + self.stack.winfo_reqheight()
                  + 420 * TK.ScalingTracker.get_widget_scaling(self.legend))
        if event.height < needed:
            self.legend.pack_forget()
        elif not self.legend.winfo_manager():
            self.legend.pack(side="bottom", fill="x", padx=20, pady=20)

    def refresh(self):
        # called every tick
        p = self.pointer
        boards = [getattr(f.grid, "name", "main") for f in p.stack] + [getattr(p.grid, "name", "main")]
        self.stack.configure(text="  ›  ".join(boards))
        self.hand.configure(text="—" if p.memory is None else fmt(p.memory))
        self.stats["FACING"].configure(text=p.direction)
        self.stats["DEPTH"].configure(text=str(len(p.stack)))
        self.stats["STEPS"].configure(text=str(p.steps))
        if p.halted:
            self.status.configure(text="■  halted", text_color=HALT)
        elif self.paused:
            self.status.configure(text="❚❚  paused  ·  space resume  ·  enter step", text_color=POINTER)
        else:
            self.status.configure(text="●  running  ·  space to pause", text_color=RUN)
