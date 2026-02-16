import tkinter as tk
from tkinter import ttk, messagebox
import math
from cfd_module import CFDAnalyzer
from cost_module import CostEstimator


class AgitatorDesigner:

    def __init__(self, root):
        self.root = root
        self.root.title("Agitator Design Application v3.0 (Clean Edition)")
        self.root.geometry("1100x700")

        # Initialize modules
        self.cfd = CFDAnalyzer()
        self.cost = CostEstimator()

        self.create_tabs()

    # =========================================================
    # GUI STRUCTURE
    # =========================================================
    def create_tabs(self):

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True)

        self.design_tab = ttk.Frame(self.notebook)
        self.cfd_tab = ttk.Frame(self.notebook)
        self.cost_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.design_tab, text="Design")
        self.notebook.add(self.cfd_tab, text="CFD Analysis")
        self.notebook.add(self.cost_tab, text="Cost Estimation")

        self.setup_design_tab()
        self.setup_cfd_tab()
        self.setup_cost_tab()

    # =========================================================
    # DESIGN TAB
    # =========================================================
    def setup_design_tab(self):

        frame = ttk.Frame(self.design_tab, padding=20)
        frame.pack()

        ttk.Label(frame, text="Tank Diameter (m)").grid(row=0, column=0)
        self.tank_diameter = ttk.Entry(frame)
        self.tank_diameter.insert(0, "2.0")
        self.tank_diameter.grid(row=0, column=1)

        ttk.Label(frame, text="Impeller Diameter (m)").grid(row=1, column=0)
        self.impeller_diameter = ttk.Entry(frame)
        self.impeller_diameter.insert(0, "0.67")
        self.impeller_diameter.grid(row=1, column=1)

        ttk.Label(frame, text="Density (kg/m³)").grid(row=2, column=0)
        self.density = ttk.Entry(frame)
        self.density.insert(0, "1000")
        self.density.grid(row=2, column=1)

        ttk.Label(frame, text="Viscosity (Pa·s)").grid(row=3, column=0)
        self.viscosity = ttk.Entry(frame)
        self.viscosity.insert(0, "0.001")
        self.viscosity.grid(row=3, column=1)

        ttk.Label(frame, text="RPM").grid(row=4, column=0)
        self.rpm = ttk.Entry(frame)
        self.rpm.insert(0, "120")
        self.rpm.grid(row=4, column=1)

        ttk.Button(frame, text="Calculate Design",
                   command=self.calculate_design).grid(row=6, columnspan=2, pady=10)

        self.result_label = ttk.Label(frame, text="")
        self.result_label.grid(row=7, columnspan=2)

    def calculate_design(self):

        try:
            T = float(self.tank_diameter.get())
            D = float(self.impeller_diameter.get())
            rho = float(self.density.get())
            mu = float(self.viscosity.get())
            rpm = float(self.rpm.get())

            N = rpm / 60
            Re = (rho * N * D ** 2) / mu

            Np = 1.8 if Re > 10000 else 3.0
            P = Np * rho * N ** 3 * D ** 5
            P_kW = P / 1000

            self.motor_power = P_kW * 1.5

            self.result_label.config(
                text=f"Re = {Re:.2e} | Power = {P_kW:.2f} kW | Motor = {self.motor_power:.2f} kW"
            )

        except:
            messagebox.showerror("Error", "Invalid input values")

    # =========================================================
    # CFD TAB
    # =========================================================
    def setup_cfd_tab(self):

        frame = ttk.Frame(self.cfd_tab, padding=20)
        frame.pack()

        ttk.Label(frame, text="Mesh Quality").grid(row=0, column=0)
        self.mesh_quality = ttk.Combobox(
            frame, values=["Coarse", "Medium", "Fine", "Very Fine"])
        self.mesh_quality.set("Medium")
        self.mesh_quality.grid(row=0, column=1)

        ttk.Button(frame, text="Generate CFD Setup",
                   command=self.generate_cfd).grid(row=1, columnspan=2, pady=10)

        self.cfd_output = tk.Text(frame, width=80, height=15)
        self.cfd_output.grid(row=2, columnspan=2)

    def generate_cfd(self):

        try:
            T = float(self.tank_diameter.get())
            D = float(self.impeller_diameter.get())
            rpm = float(self.rpm.get())

            mesh = self.cfd.estimate_mesh_size(
                T, D, self.mesh_quality.get())
            sim = self.cfd.estimate_simulation_time(rpm)
            model = self.cfd.recommend_turbulence_model(10000)

            self.cfd_output.delete("1.0", tk.END)
            self.cfd_output.insert(tk.END, f"Total Cells: {mesh['total_cells']}\n")
            self.cfd_output.insert(tk.END, f"Turbulence Model: {model['model']}\n")
            self.cfd_output.insert(tk.END, f"Time Step: {sim['time_step']:.6f} s\n")
            self.cfd_output.insert(tk.END, f"Total Steps: {sim['total_steps']}\n")

        except:
            messagebox.showerror("Error", "Calculate design first")

    # =========================================================
    # COST TAB
    # =========================================================
    def setup_cost_tab(self):

        frame = ttk.Frame(self.cost_tab, padding=20)
        frame.pack()

        ttk.Button(frame, text="Estimate Total Cost",
                   command=self.generate_cost).pack()

        self.cost_output = tk.Text(frame, width=80, height=20)
        self.cost_output.pack()

    def generate_cost(self):

        try:
            design = {
                "shaft_diameter_mm": 65,
                "shaft_length_m": 2.5,
                "shaft_material": "Stainless Steel 316",
                "impeller_type": "Pitched Blade Turbine",
                "impeller_diameter_m": float(self.impeller_diameter.get()),
                "num_impellers": 1,
                "motor_power_kw": self.motor_power
            }

            bought = {}

            result = self.cost.estimate_total_cost(design, bought)

            self.cost_output.delete("1.0", tk.END)
            self.cost_output.insert(
                tk.END, f"Total Project Cost: ${result['total']}\n\nBreakdown:\n")

            for k, v in result["breakdown"].items():
                self.cost_output.insert(tk.END, f"{k}: ${round(v,2)}\n")

        except:
            messagebox.showerror("Error", "Run design calculation first")


def main():
    root = tk.Tk()
    app = AgitatorDesigner(root)
    root.mainloop()


if __name__ == "__main__":
    main()
