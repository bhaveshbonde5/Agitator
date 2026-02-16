import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import math
import json
from datetime import datetime

class AgitatorDesigner:
    def __init__(self, root):
        self.root = root
        self.root.title("Agitator Design Application - Professional Edition v3.0 (CFD + Costing)")
        self.root.geometry("1400x900")
        
        # 1. DEFINE THE MISSING IMPELLER DATABASE FIRST
        self.impeller_database = {
            "Rushton Turbine": {
                "type": "Radial Flow",
                "Np_turbulent": 5.5,
                "Nq": 0.75,
                "Re_min": 10000,
                "viscosity_range": "< 50,000 cP",
                "applications": ["Gas dispersion", "High shear mixing", "Fast reactions"],
                "industries": ["Chemical", "Pharma", "Fermentation"]
            },
            "Pitched Blade Turbine": {
                "type": "Axial Flow",
                "Np_turbulent": 1.5,
                "Nq": 0.55,
                "Re_min": 5000,
                "viscosity_range": "< 25,000 cP",
                "applications": ["Blending", "Solid suspension", "Heat transfer"],
                "industries": ["General Industrial", "Food", "Water Treatment"]
            },
            "Hydrofoil": {
                "type": "High Efficiency Axial Flow",
                "Np_turbulent": 0.35,
                "Nq": 0.65,
                "Re_min": 3000,
                "viscosity_range": "< 10,000 cP",
                "applications": ["Low shear blending", "Solid suspension"],
                "industries": ["Wastewater", "Chemical", "Pulp & Paper"]
            },
            "Anchor": {
                "type": "Close Clearance",
                "Np_turbulent": "Variable",
                "Nq": 0.3,
                "Re_min": 10,
                "viscosity_range": "5,000 - 50,000 cP",
                "applications": ["High viscosity heat transfer", "Wall scraping"],
                "industries": ["Food", "Polymers", "Cosmetics"]
            },
            "Helical Ribbon": {
                "type": "Close Clearance",
                "Np_turbulent": "Variable",
                "Nq": 0.25,
                "Re_min": 10,
                "viscosity_range": "> 50,000 cP",
                "applications": ["Extremely viscous fluids", "Non-Newtonian mixing"],
                "industries": ["Polymers", "Adhesives", "Food Pastes"]
            }
        }

        # Initialize CFD and Cost modules (requires separate .py files in same folder)
        try:
            from cfd_module import CFDAnalyzer
            self.cfd_analyzer = CFDAnalyzer()
        except:
            self.cfd_analyzer = None
            
        try:
            from cost_module import CostEstimator
            self.cost_estimator = CostEstimator()
        except:
            self.cost_estimator = None
        
        self.calculation_results = {}
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.input_frame = ttk.Frame(self.notebook)
        self.results_frame = ttk.Frame(self.notebook)
        self.impeller_frame = ttk.Frame(self.notebook)
        self.cfd_frame = ttk.Frame(self.notebook)
        self.cost_frame = ttk.Frame(self.notebook)
        
        self.notebook.add(self.input_frame, text="Input Parameters")
        self.notebook.add(self.results_frame, text="Design Results")
        self.notebook.add(self.impeller_frame, text="Impeller Selection")
        self.notebook.add(self.cfd_frame, text="📊 CFD Analysis")
        self.notebook.add(self.cost_frame, text="💰 Cost Estimation")
        
        self.setup_input_tab()
        self.setup_results_tab()
        self.setup_impeller_tab()
        self.setup_cfd_tab()
        self.setup_cost_tab()
        self.create_menu()
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Save Design", command=self.save_design)
        file_menu.add_command(label="Load Design", command=self.load_design)
        file_menu.add_command(label="Export Report", command=self.export_report)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
    def setup_input_tab(self):
        canvas = tk.Canvas(self.input_frame)
        scrollbar = ttk.Scrollbar(self.input_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # UI Sections
        tank_frame = ttk.LabelFrame(scrollable_frame, text="Tank Geometry", padding=10)
        tank_frame.grid(row=0, column=0, sticky='ew', padx=10, pady=5)
        self.tank_diameter = self.create_labeled_entry(tank_frame, "Tank Diameter (m):", 0, "2.0")
        self.liquid_height = self.create_labeled_entry(tank_frame, "Liquid Height (m):", 1, "2.0")

        fluid_frame = ttk.LabelFrame(scrollable_frame, text="Fluid Properties", padding=10)
        fluid_frame.grid(row=1, column=0, sticky='ew', padx=10, pady=5)
        self.density = self.create_labeled_entry(fluid_frame, "Density (kg/m³):", 0, "1000")
        self.viscosity = self.create_labeled_entry(fluid_frame, "Viscosity (Pa·s):", 1, "0.001")

        impeller_config_frame = ttk.LabelFrame(scrollable_frame, text="Impeller Configuration", padding=10)
        impeller_config_frame.grid(row=0, column=1, rowspan=2, sticky='new', padx=10, pady=5)
        self.impeller_type_var = tk.StringVar(value="Rushton Turbine")
        ttk.Label(impeller_config_frame, text="Impeller Type:").grid(row=0, column=0, sticky='w')
        ttk.Combobox(impeller_config_frame, textvariable=self.impeller_type_var, values=list(self.impeller_database.keys()), width=27).grid(row=0, column=1)
        self.impeller_diameter = self.create_labeled_entry(impeller_config_frame, "Impeller Diameter (m):", 1, "0.67")
        self.rotation_speed = self.create_labeled_entry(impeller_config_frame, "Rotation Speed (RPM):", 2, "100")
        self.num_impellers = self.create_labeled_entry(impeller_config_frame, "Number of Impellers:", 3, "1")

        shaft_frame = ttk.LabelFrame(scrollable_frame, text="Shaft Parameters", padding=10)
        shaft_frame.grid(row=2, column=0, columnspan=2, sticky='ew', padx=10, pady=5)
        self.shaft_support_var = tk.StringVar(value="Top Supported")
        self.shaft_material_var = tk.StringVar(value="Stainless Steel 316")
        self.shaft_length = self.create_labeled_entry(shaft_frame, "Shaft Length (m):", 0, "2.5")
        self.safety_factor = self.create_labeled_entry(shaft_frame, "Safety Factor:", 1, "2.5")

        ttk.Button(scrollable_frame, text="⚙ Calculate Design", command=self.calculate_design).grid(row=3, column=0, columnspan=2, pady=20)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def create_labeled_entry(self, parent, label_text, row, default_value=""):
        ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky='w', pady=5)
        entry = ttk.Entry(parent, width=25)
        entry.grid(row=row, column=1, pady=5)
        entry.insert(0, default_value)
        return entry

    def setup_results_tab(self):
        self.power_required_label = ttk.Label(self.results_frame, text="Power Required (kW): -", font=('Arial', 12, 'bold'))
        self.power_required_label.pack(pady=10)
        self.recommended_shaft_diameter_label = ttk.Label(self.results_frame, text="Recommended Shaft Diameter (mm): -", font=('Arial', 12))
        self.recommended_shaft_diameter_label.pack(pady=10)
        self.critical_speed_1_label = ttk.Label(self.results_frame, text="1st Critical Speed (RPM): -")
        self.critical_speed_1_label.pack(pady=10)
        self.design_status_text = tk.Text(self.results_frame, height=15, width=100)
        self.design_status_text.pack(pady=10)

    def setup_impeller_tab(self):
        container = ttk.Frame(self.impeller_frame)
        container.pack(fill='both', expand=True, padx=10, pady=10)
        self.impeller_info_text = tk.Text(container, wrap='word', font=('Courier', 9))
        self.impeller_info_text.pack(fill='both', expand=True)
        guide = self.generate_comprehensive_impeller_guide()
        self.impeller_info_text.insert('1.0', guide)
        self.impeller_info_text.config(state='disabled')

    def generate_comprehensive_impeller_guide(self):
        guide = "=== IMPELLER SELECTION DATABASE ===\n\n"
        for name, data in self.impeller_database.items():
            guide += f"► {name}\n  Type: {data['type']}\n  Apps: {', '.join(data['applications'])}\n\n"
        return guide

    def calculate_design(self):
        try:
            D = float(self.impeller_diameter.get())
            N = float(self.rotation_speed.get()) / 60
            rho = float(self.density.get())
            mu = float(self.viscosity.get())
            
            Re = (rho * N * D**2) / mu
            imp_data = self.impeller_database[self.impeller_type_var.get()]
            
            # Simple Power Calculation
            Np = imp_data["Np_turbulent"] if isinstance(imp_data["Np_turbulent"], (int, float)) else 5.0
            P = Np * rho * (N**3) * (D**5)
            P_kW = P / 1000
            
            self.power_required_label.config(text=f"Power Required: {P_kW:.2f} kW")
            self.design_status_text.insert('1.0', f"Calculation successful for {self.impeller_type_var.get()}\n")
            self.notebook.select(1)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def setup_cfd_tab(self):
        ttk.Label(self.cfd_frame, text="CFD Setup Module").pack(pady=20)

    def setup_cost_tab(self):
        ttk.Label(self.cost_frame, text="Cost Estimation Module").pack(pady=20)

    def save_design(self): pass
    def load_design(self): pass
    def export_report(self): pass
    def show_about(self): pass
    def reset_inputs(self): pass
    def round_to_standard_size(self, d): return math.ceil(d / 5) * 5

if __name__ == "__main__":
    root = tk.Tk()
    app = AgitatorDesigner(root)
    root.mainloop()