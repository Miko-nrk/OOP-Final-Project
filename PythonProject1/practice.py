import tkinter as tk
from tkinter import messagebox

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("400x400")
        self.title("Electricity Bill Estimator")
        self.resizable(False, False)

        self.create_widgets()

    def create_widgets(self):
        title_font = ("Arial", 14, "bold")
        label_font = ("Arial", 10)
        result_font = ("Arial", 10, "bold")

        tk.Label(self, text="Electricity Bill Estimator", font=title_font).pack(pady=15)

        input_frame = tk.Frame(self)
        input_frame.pack(pady=10, padx=20, fill="x")

        tk.Label(input_frame, text="Customer Name:", font=label_font).grid(row=0, column=0, sticky="w", pady=5)
        self.entry_name = tk.Entry(input_frame, font=label_font, width=22)
        self.entry_name.grid(row=0, column=1, pady=5, padx=5)

        tk.Label(input_frame, text="kWh Consumption:", font=label_font).grid(row=1, column=0, sticky="w", pady=5)
        self.entry_kwh = tk.Entry(input_frame, font=label_font, width=22)
        self.entry_kwh.grid(row=1, column=1, pady=5, padx=5)

        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=15)

        self.btn_estimate = tk.Button(btn_frame, text="Estimate Bill", font=label_font, width=12, bg="#4CAF50",
                                      fg="white", command=self.calculate_bill)
        self.btn_estimate.grid(row=0, column=0, padx=8)

        self.btn_clear = tk.Button(btn_frame, text="Clear", font=label_font, width=12, bg="#f44336", fg="white",
                                   command=self.clear_form)
        self.btn_clear.grid(row=0, column=1, padx=8)

        self.result_frame = tk.LabelFrame(self, text="Bill Details", font=("Arial", 10, "italic"), padx=15,
                                          pady=10)
        self.result_frame.pack(pady=10, padx=25, fill="both", expand=True)

        self.lbl_res_name = tk.Label(self.result_frame, text="Name: -", font=result_font, anchor="w")
        self.lbl_res_name.pack(fill="x", pady=2)

        self.lbl_res_kwh = tk.Label(self.result_frame, text="Consumption: -", font=result_font, anchor="w")
        self.lbl_res_kwh.pack(fill="x", pady=2)

        self.lbl_res_rate = tk.Label(self.result_frame, text="Rate Applied: -", font=result_font, anchor="w")
        self.lbl_res_rate.pack(fill="x", pady=2)

        self.lbl_res_total = tk.Label(self.result_frame, text="Estimated Bill: -", font=("Arial", 11, "bold"),
                                      fg="#1a237e", anchor="w")
        self.lbl_res_total.pack(fill="x", pady=4)

    def calculate_bill(self):
        name = self.entry_name.get().strip()
        raw_kwh = self.entry_kwh.get().strip()

        if not name:
            messagebox.showerror("Validation Error", "Customer name is required.")
            return

        try:
            kwh = float(raw_kwh)
        except ValueError:
            messagebox.showerror("Validation Error", "kWh consumption must be a valid numeric value.")
            return

        if kwh <= 0:
            messagebox.showerror("Validation Error", "kWh must be greater than 0.")
            return

        if kwh <= 100:
            rate = 5.00
        elif kwh <= 200:
            rate = 7.00
        else:
            rate = 10.00

        total_bill = kwh * rate

        self.lbl_res_name.config(text=f"Name: {name}")
        self.lbl_res_kwh.config(text=f"Consumption: {kwh:.0f} kWh" if kwh.is_integer() else f"Consumption: {kwh} kWh")
        self.lbl_res_rate.config(text=f"Rate Applied: ₱{rate:.2f}/kWh")
        self.lbl_res_total.config(text=f"Estimated Bill: ₱{total_bill:,.2f}")

    def clear_form(self):
        self.entry_name.delete(0, tk.END)
        self.entry_kwh.delete(0, tk.END)

        self.lbl_res_name.config(text="Name: -")
        self.lbl_res_kwh.config(text="Consumption: -")
        self.lbl_res_rate.config(text="Rate Applied: -")
        self.lbl_res_total.config(text="Estimated Bill: -")

        self.entry_name.focus_set()

if __name__ == "__main__":
    app = App()
    app.mainloop()

