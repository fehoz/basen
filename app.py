"""basen - live number base converter for bases 2 to 36."""
import json
import os
import sys
import tkinter as tk
from tkinter import ttk

NAME = "basen"
DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"
COMMON = [2, 8, 10, 16]


def config_dir():
    base = os.environ.get("APPDATA") if sys.platform.startswith("win") else None
    base = base or os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def parse(text, base):
    """Parse text in the given base. Accepts sign, spaces, underscores."""
    t = text.strip().lower().replace("_", "").replace(" ", "")
    if not t:
        raise ValueError("empty")
    neg = t.startswith("-")
    if t[0] in "+-":
        t = t[1:]
    prefixes = {2: "0b", 8: "0o", 16: "0x"}
    if base in prefixes and t.startswith(prefixes[base]):
        t = t[2:]
    if not t:
        raise ValueError("no digits")
    value = 0
    for ch in t:
        d = DIGITS.find(ch)
        if d < 0 or d >= base:
            raise ValueError("'%s' is not a base-%d digit" % (ch, base))
        value = value * base + d
    return -value if neg else value


def format_base(n, base, group=0, upper=False):
    if n == 0:
        return "0"
    neg = n < 0
    n = abs(n)
    out = []
    while n:
        n, r = divmod(n, base)
        out.append(DIGITS[r])
    s = "".join(reversed(out))
    if upper:
        s = s.upper()
    if group:
        parts = []
        while s:
            parts.append(s[-group:])
            s = s[:-group]
        s = " ".join(reversed(parts))
    return ("-" if neg else "") + s


class App:
    def __init__(self, root):
        self.root = root
        root.title("basen")
        self.path = os.path.join(config_dir(), "settings.json")
        cfg = self.load()
        self.src_base = tk.IntVar(value=cfg["src_base"])
        self.custom = tk.IntVar(value=cfg["custom"])
        self.upper = tk.BooleanVar(value=cfg["upper"])
        self.group = tk.BooleanVar(value=cfg["group"])
        self.text = tk.StringVar(value=cfg["text"])
        self.msg = tk.StringVar()
        self.outs = {}
        self.build()
        for v in (self.src_base, self.custom, self.upper, self.group, self.text):
            v.trace_add("write", lambda *_: self.update_all())
        self.update_all()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def load(self):
        cfg = {"src_base": 10, "custom": 36, "upper": True, "group": False, "text": ""}
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            for k in cfg:
                if k in data and type(data[k]) is type(cfg[k]):
                    cfg[k] = data[k]
        except (OSError, ValueError):
            pass
        if not 2 <= cfg["src_base"] <= 36:
            cfg["src_base"] = 10
        if not 2 <= cfg["custom"] <= 36:
            cfg["custom"] = 36
        return cfg

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump({"src_base": self.safe_int(self.src_base, 10),
                           "custom": self.safe_int(self.custom, 36),
                           "upper": self.upper.get(), "group": self.group.get(),
                           "text": self.text.get()}, f)
        except OSError:
            pass

    @staticmethod
    def safe_int(var, default):
        try:
            v = var.get()
            return v if 2 <= v <= 36 else default
        except tk.TclError:
            return default

    def build(self):
        f = ttk.Frame(self.root, padding=12)
        f.pack(fill="both", expand=True)
        top = ttk.Frame(f)
        top.pack(fill="x")
        ttk.Label(top, text="Input base:").pack(side="left")
        self.spin = ttk.Spinbox(top, from_=2, to=36, width=4, textvariable=self.src_base)
        self.spin.pack(side="left", padx=4)
        for b in COMMON:
            ttk.Button(top, text=str(b), width=3,
                       command=lambda b=b: self.src_base.set(b)).pack(side="left")
        self.entry = ttk.Entry(f, textvariable=self.text, font=("Courier", 16))
        self.entry.pack(fill="x", pady=8)
        self.entry.focus_set()
        ttk.Label(f, textvariable=self.msg, foreground="#b00020").pack(anchor="w")
        grid = ttk.Frame(f)
        grid.pack(fill="x", pady=6)
        rows = [("Binary (2)", 2), ("Octal (8)", 8), ("Decimal (10)", 10), ("Hex (16)", 16)]
        for i, (label, b) in enumerate(rows):
            self.make_row(grid, i, label, b)
        ttk.Label(grid, text="Custom base:").grid(row=4, column=0, sticky="w", pady=4)
        ttk.Spinbox(grid, from_=2, to=36, width=4, textvariable=self.custom).grid(
            row=4, column=1, sticky="w")
        self.make_row(grid, 5, "Custom result", "custom")
        opts = ttk.Frame(f)
        opts.pack(fill="x")
        ttk.Checkbutton(opts, text="Uppercase", variable=self.upper).pack(side="left")
        ttk.Checkbutton(opts, text="Group digits", variable=self.group).pack(side="left", padx=8)
        ttk.Button(opts, text="Swap input/custom", command=self.swap).pack(side="right")
        grid.columnconfigure(1, weight=1)
        r = self.root
        r.bind("<Control-l>", lambda e: self.text.set(""))
        r.bind("<Command-l>", lambda e: self.text.set(""))
        r.bind("<Control-s>", lambda e: self.swap())
        r.bind("<Command-s>", lambda e: self.swap())
        for n, b in enumerate(COMMON, start=1):
            r.bind("<Alt-Key-%d>" % n, lambda e, b=b: self.src_base.set(b))
        r.bind("<Control-Shift-C>", lambda e: self.copy("custom"))

    def make_row(self, grid, i, label, key):
        ttk.Label(grid, text=label).grid(row=i, column=0, sticky="w", pady=2)
        var = tk.StringVar()
        ent = ttk.Entry(grid, textvariable=var, state="readonly", font=("Courier", 13))
        ent.grid(row=i, column=1, sticky="ew", padx=6)
        ttk.Button(grid, text="Copy", width=5, command=lambda: self.copy(key)).grid(
            row=i, column=2)
        self.outs[key] = var

    def copy(self, key):
        val = self.outs[key].get()
        if val:
            self.root.clipboard_clear()
            self.root.clipboard_append(val.replace(" ", ""))
            self.msg.set("")

    def swap(self):
        try:
            sb, cb = self.src_base.get(), self.custom.get()
            val = parse(self.text.get(), sb)
        except (ValueError, tk.TclError):
            return
        self.text.set(format_base(val, cb, upper=False))
        self.src_base.set(cb)
        self.custom.set(sb)

    def update_all(self):
        try:
            sb = self.src_base.get()
            cb = self.custom.get()
        except tk.TclError:
            self.msg.set("Base must be a number from 2 to 36.")
            return
        if not (2 <= sb <= 36 and 2 <= cb <= 36):
            self.msg.set("Base must be between 2 and 36.")
            return
        try:
            value = parse(self.text.get(), sb)
        except ValueError as exc:
            self.msg.set("" if str(exc) == "empty" else "Invalid input: " + str(exc))
            for v in self.outs.values():
                v.set("")
            return
        self.msg.set("")
        g = {2: 4, 8: 3, 10: 3, 16: 4}
        for key, var in self.outs.items():
            b = cb if key == "custom" else key
            var.set(format_base(value, b, g.get(b, 4) if self.group.get() else 0,
                                self.upper.get()))

    def close(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    App(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
