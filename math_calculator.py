import tkinter as tk
from tkinter import ttk, messagebox


class MathCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Calculator")
        self.root.geometry("320x500")
        self.root.resizable(False, False)
        self.root.configure(bg="#f0f4f8")

        # Set style
        style = ttk.Style()
        style.theme_use('clam')

        # Configure styles
        style.configure("TLabel", background="#f0f4f8", font=("Segoe UI", 11))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("TEntry", font=("Segoe UI", 12), padding=5)

        self.animating = False
        self.current_input = ""
        self.first_number = None
        self.operation = None
        self.create_widgets()
        self.animate_widgets()

    def create_widgets(self):
        # Button frame
        self.button_frame = ttk.Frame(self.root, padding=10)
        self.button_frame.pack(pady=10)
        self.button_frame.pack_forget()

        # Display (spans full width like numpad)
        self.display = tk.Entry(self.button_frame, font=("Segoe UI", 20, "bold"),
                              justify="right", bg="#ecf0f1", relief="flat", bd=2)
        self.display.grid(row=0, column=0, columnspan=5, padx=2, pady=(0, 10), sticky="ew")
        self.display.insert(0, "0")

        # Operation buttons
        operations = [
            ("C", self.clear, "#e74c3c"),
            ("⌫", self.backspace, "#f39c12"),
            ("%", self.percent, "#9b59b6"),
            ("÷", lambda: self.set_operation("/"), "#3498db")
        ]

        self.operation_buttons = []
        for i, (text, command, color) in enumerate(operations):
            btn = tk.Button(self.button_frame, text=text, command=command,
                          bg=color, fg="white", font=("Segoe UI", 12, "bold"),
                          relief="flat", bd=0, padx=15, pady=15,
                          activebackground=self.darken_color(color))
            btn.grid(row=1, column=i, padx=2, pady=2, sticky="ew")
            # Add press animation
            btn.bind("<Button-1>", lambda e, b=btn: self.animate_button_press(b))
            self.operation_buttons.append(btn)

        # Numpad
        numpad_buttons = [
            ("7", "8", "9", "×"),
            ("4", "5", "6", "-"),
            ("1", "2", "3", "+"),
            ("+/-", "0", ".", "=")
        ]

        for r, row in enumerate(numpad_buttons, 2):
            for c, text in enumerate(row):
                if text.isdigit() or text == ".":
                    cmd = lambda t=text: self.append_digit(t)
                    color = "#34495e"
                elif text == "=":
                    cmd = self.calculate
                    color = "#27ae60"
                elif text == "+/-":
                    cmd = self.toggle_sign
                    color = "#9b59b6"
                elif text in ["+", "-", "×", "÷", "√"]:
                    cmd = lambda t=text: self.set_operation(t)
                    color = "#3498db"
                else:
                    continue

                btn = tk.Button(self.button_frame, text=text, command=cmd,
                              bg=color, fg="white", font=("Segoe UI", 12, "bold"),
                              relief="flat", bd=0, padx=15, pady=15,
                              activebackground=self.darken_color(color))
                btn.grid(row=r, column=c, padx=2, pady=2, sticky="ew")
                # Add press animation
                btn.bind("<Button-1>", lambda e, b=btn: self.animate_button_press(b))
                self.operation_buttons.append(btn)

        for i in range(5):
            self.button_frame.columnconfigure(i, weight=1)

    def animate_widgets(self):
        # Animate widgets appearing
        self.root.after(200, lambda: self.button_frame.pack(pady=10))

    def animate_button_press(self, button):
        """Animate button press effect"""
        original_bg = button.cget("bg")
        original_relief = button.cget("relief")
        button.config(bg=self.darken_color(original_bg), relief="sunken")
        self.root.after(150, lambda: button.config(bg=original_bg, relief=original_relief))

    def append_digit(self, digit):
        if self.display.get() == "0" or self.display.get() == "Error":
            self.display.delete(0, tk.END)
        # Animate the digit appearing
        self.animate_digit_entry(digit)

    def animate_digit_entry(self, digit):
        """Animate digit appearing in display"""
        original_fg = self.display.cget("fg")
        self.display.insert(tk.END, digit)
        self.display.config(fg="#3498db")  # Blue highlight
        self.root.after(200, lambda: self.display.config(fg=original_fg))

    def set_operation(self, op):
        if self.first_number is None:
            self.first_number = float(self.display.get())
        else:
            self.calculate()
        self.operation = op
        self.display.delete(0, tk.END)
        self.display.insert(0, "0")

    def calculate(self):
        if self.first_number is None or self.operation is None:
            return
        try:
            second_number = float(self.display.get())
            if self.operation == "+":
                result = self.first_number + second_number
            elif self.operation == "-":
                result = self.first_number - second_number
            elif self.operation == "×":
                result = self.first_number * second_number
            elif self.operation == "/":
                if second_number == 0:
                    raise ZeroDivisionError
                result = self.first_number / second_number
            elif self.operation == "√":
                result = self.first_number ** 0.5
            else:
                return

            self.display.delete(0, tk.END)
            self.show_result_animated(result)
            self.first_number = result
            self.operation = None
        except (ValueError, ZeroDivisionError):
            self.display.delete(0, tk.END)
            self.display.insert(0, "Error")
            self.first_number = None
            self.operation = None

    def clear(self):
        self.display.delete(0, tk.END)
        self.display.insert(0, "0")
        self.first_number = None
        self.operation = None

    def backspace(self):
        current = self.display.get()
        if len(current) > 1:
            self.display.delete(len(current)-1, tk.END)
        else:
            self.display.delete(0, tk.END)
            self.display.insert(0, "0")

    def percent(self):
        try:
            value = float(self.display.get())
            self.display.delete(0, tk.END)
            self.display.insert(0, str(value / 100))
        except ValueError:
            pass

    def toggle_sign(self):
        try:
            value = float(self.display.get())
            value = -value
            self.display.delete(0, tk.END)
            self.display.insert(0, str(value))
        except ValueError:
            pass

    def show_result_animated(self, value):
        self.display.delete(0, tk.END)
        result_text = f"{value:.2f}"
        self.type_text(result_text, 0)

    def type_text(self, text, index):
        if index < len(text):
            self.display.insert(tk.END, text[index])
            self.root.after(30, lambda: self.type_text(text, index+1))

    def darken_color(self, color):
        # Simple color darkening for active state
        if color == "#3498db": return "#2980b9"
        elif color == "#e74c3c": return "#c0392b"
        elif color == "#9b59b6": return "#8e44ad"
        elif color == "#f39c12": return "#e67e22"
        elif color == "#1abc9c": return "#16a085"
        elif color == "#34495e": return "#2c3e50"
        elif color == "#27ae60": return "#229954"
        return color


if __name__ == "__main__":
    root = tk.Tk()
    calculator = MathCalculator(root)
    root.mainloop()
    root.mainloop()
