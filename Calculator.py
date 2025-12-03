# calculator.py
import tkinter as tk
from tkinter import ttk

class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simple Calculator")
        self.resizable(False, False)
        self._create_widgets()
        self.expression = ""

    def _create_widgets(self):
        # Display
        self.display_var = tk.StringVar(value="0")
        display = ttk.Entry(self, textvariable=self.display_var, justify="right", font=("Segoe UI", 20))
        display.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=5, pady=5)
        display.bind("<Key>", lambda e: "break")  # make it read-only via keyboard

        # Buttons layout (text, row, col, colspan)
        buttons = [
            ("C", 1, 0), ("⌫", 1, 1), ("%", 1, 2), ("/", 1, 3),
            ("7", 2, 0), ("8", 2, 1), ("9", 2, 2), ("*", 2, 3),
            ("4", 3, 0), ("5", 3, 1), ("6", 3, 2), ("-", 3, 3),
            ("1", 4, 0), ("2", 4, 1), ("3", 4, 2), ("+", 4, 3),
            ("±", 5, 0), ("0", 5, 1), (".", 5, 2), ("=", 5, 3),
        ]

        for (text, r, c) in buttons:
            btn = ttk.Button(self, text=text, command=lambda t=text: self._on_button(t))
            btn.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)

        # Make grid expand equally
        for i in range(6):
            self.rowconfigure(i, weight=1)
        for j in range(4):
            self.columnconfigure(j, weight=1)

        # Keyboard bindings
        for key in "0123456789":
            self.bind(key, self._on_key)
        for key in ["+", "-", "*", "/", ".", "%"]:
            self.bind(key, self._on_key)
        self.bind("<Return>", lambda e: self._on_button("="))
        self.bind("<BackSpace>", lambda e: self._on_button("⌫"))
        self.bind("<Escape>", lambda e: self._on_button("C"))
        self.bind("<KeyPress-minus>", self._on_key)  # handle numpad minus

    def _on_key(self, event):
        # route keyboard presses to button handling
        key = event.char
        if key:
            if key == "\r":
                self._on_button("=")
            else:
                self._on_button(key)

    def _on_button(self, label):
        if label == "C":
            self.expression = ""
            self.display_var.set("0")
            return
        if label == "⌫":
            self.expression = self.expression[:-1]
            self.display_var.set(self.expression or "0")
            return
        if label == "=":
            self._calculate()
            return
        if label == "±":
            # toggle sign
            if self.expression:
                # try to toggle sign of the last number
                import re
                tokens = re.split(r'([+\-*/%])', self.expression)
                if tokens:
                    last = tokens[-1]
                    if last.startswith("-"):
                        tokens[-1] = last[1:]
                    else:
                        tokens[-1] = "-" + last
                    self.expression = "".join(tokens)
                    self.display_var.set(self.expression)
            return

        # append safe tokens
        if label in "+-*/%":
            # prevent duplicate operator
            if not self.expression:
                # allow leading minus only
                if label != "-":
                    return
            if self.expression and self.expression[-1] in "+-*/%":
                # replace operator
                self.expression = self.expression[:-1] + label
            else:
                self.expression += label
        else:
            # digits or dot
            self.expression += label

        self.display_var.set(self.expression)

    def _calculate(self):
        expr = self.expression
        if not expr:
            return
        # safe evaluation: allow digits, operators, parentheses, dot, percent
        import re
        if not re.fullmatch(r"[0-9+\-*/%.() ]+", expr):
            self.display_var.set("Error")
            self.expression = ""
            return
        try:
            # percent operator: treat '%' as modulo or percentage? We'll convert x% to (x/100)
            # Replace occurrences like '50%' with '(50/100)'
            expr = re.sub(r'(\d+(\.\d+)?)%', r'(\1/100)', expr)
            result = eval(expr, {"__builtins__":None}, {})
            # format result: drop trailing .0
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self.display_var.set(str(result))
            self.expression = str(result)
        except Exception:
            self.display_var.set("Error")
            self.expression = ""

if __name__ == "__main__":
    app = Calculator()
    app.geometry("360x480")
    app.mainloop()
