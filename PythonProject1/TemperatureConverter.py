import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("440x350")
        self.title("Temperature Converter")
        self.resizable(False, False)

        self.temp_var = tk.StringVar()
        self.unit_var = tk.StringVar(value="C to F")
        self.result_var = tk.StringVar(value="Result: --")

        container = ttk.Frame(self, padding=15)
        container.pack(fill=tk.BOTH, expand=True)

        ttk.Label(container, text="Enter Temperature:").pack(
            anchor=tk.W, pady=(0, 2)
        )
        self.temp_entry = ttk.Entry(container, textvariable=self.temp_var)
        self.temp_entry.pack(fill=tk.X, pady=(0, 10))
        self.temp_entry.focus()

        self.unit_combo = ttk.Combobox(
            container, textvariable=self.unit_var,
            values = ["C to F", "C to K", "C to C",
                      "F to C", "F to K", "F to F",
                      "K to C", "K to F", "K to K"],
            state="readonly",
        )
        self.unit_combo.pack(fill=tk.X, pady=(0, 10))

        convert_btn = ttk.Button(container,
                                 text="Convert Temperature",
                                 command=self.convert_temperature)
        convert_btn.pack(fill=tk.X, pady=(0, 10))

        clear_btn = ttk.Button(container,
                               text="Clear",
                               command=self.clear_fields)
        clear_btn.pack(fill=tk.X, pady=(0,10))

        result_label = ttk.Label(
            container, textvariable=self.result_var,
            font=("TkDefaultFont", 15, "bold")
        )
        result_label.pack(pady=5)

        self.temp_entry.bind(
            "<Return>", lambda event: self.convert_temperature()
        )


    def convert_temperature(self):
        raw_val = self.temp_var.get().strip()
        conversion = self.unit_var.get().strip()

        absolute_zeros = {
            "C": Decimal("-273.15"),
            "F": Decimal("-459.67"),
            "K": Decimal("0"),
        }

        try:
            if not raw_val:
                raise ValueError("Input field cannot be blank.")
            if not conversion:
                raise ValueError("Please select a conversion format.")

            try:
                temp = Decimal(raw_val)
            except InvalidOperation:
                raise ValueError(f"'{raw_val}' is not a valid number. Please enter digits.")

            if not temp.is_finite():
                raise ValueError(
                    "Input must be a finite real number."
                )

            source_unit, target_unit = conversion.split(" to ")
            min_temp = absolute_zeros[source_unit]

            if temp < min_temp:
                raise ValueError(
                    f"Temperature cannot be below absolute zero.\n"
                    f"Minimum possible value for {source_unit} is {min_temp}°{source_unit}."
                )

            if source_unit == "C":
                celsius = temp
            elif source_unit == "F":
                celsius = (temp - Decimal("32")) * Decimal("5") / Decimal("9")
            elif source_unit == "K":
                celsius = temp - Decimal("273.15")

            if target_unit == "C":
                result = celsius
            elif target_unit == "F":
                result = (celsius * Decimal("9") / Decimal("5")) + Decimal("32")
            elif target_unit == "K":
                result = celsius + Decimal("273.15")

            self.result_var.set(f"Result: {result:.2f} °{target_unit}")

        except ValueError as err:
            messagebox.showerror("Invalid Input", str(err))
            self.temp_entry.focus()
            self.temp_entry.select_range(0, tk.END)

    def clear_fields(self):
        self.temp_var.set("")
        self.result_var.set("Result: --")
        self.temp_entry.focus()

if __name__ == "__main__":
    app = App()
    app.mainloop()