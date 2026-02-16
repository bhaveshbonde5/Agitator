"""
Comprehensive Agitator Design Software
Features: Power requirements, shaft design with 1st & 2nd critical speeds, 
bottom/top/dual support configurations, impeller selection
"""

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
        
        # Initialize CFD and Cost modules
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
        
        # Storage for calculation results
        self.calculation_results = {}
        
        # Initialize comprehensive impeller database
        self.impeller_database = self.create_impeller_database()
        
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
        
        # Menu bar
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
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_impeller_database(self):
        """Create comprehensive impeller database with 19 impeller types"""
        return {
            # RADIAL FLOW IMPELLERS
            "Rushton Turbine": {
                "type": "Radial Flow",
                "Np_turbulent": 5.0,
                "Np_laminar": 300,
                "Nq": 0.75,
                "Re_min": 10000,
                "viscosity_range": "Low to Medium (<5000 cP)",
                "applications": ["Gas Dispersion", "Liquid-Liquid Dispersion", "High Shear Mixing"],
                "industries": ["Chemical Processing", "Fermentation", "Pharmaceuticals"]
            },
            "Disc Turbine": {
                "type": "Radial Flow",
                "Np_turbulent": 4.5,
                "Np_laminar": 280,
                "Nq": 0.70,
                "Re_min": 10000,
                "viscosity_range": "Low to Medium (<5000 cP)",
                "applications": ["Gas Dispersion", "Emulsification"],
                "industries": ["Chemical Processing", "Pharmaceuticals"]
            },
            "Curved Blade Turbine": {
                "type": "Radial Flow",
                "Np_turbulent": 3.5,
                "Np_laminar": 250,
                "Nq": 0.80,
                "Re_min": 8000,
                "viscosity_range": "Low to Medium (<5000 cP)",
                "applications": ["Gas Dispersion", "General Mixing", "Suspension"],
                "industries": ["Chemical Processing", "Wastewater", "Mining"]
            },
            
            # AXIAL FLOW IMPELLERS
            "Pitched Blade Turbine": {
                "type": "Axial Flow",
                "Np_turbulent": 1.5,
                "Np_laminar": 150,
                "Nq": 0.60,
                "Re_min": 5000,
                "viscosity_range": "Low to Medium (<10000 cP)",
                "applications": ["Blending", "Heat Transfer", "Solid Suspension", "General Purpose"],
                "industries": ["Chemical Processing", "Food & Beverage", "Wastewater", "General Industrial"]
            },
            "Propeller": {
                "type": "Axial Flow",
                "Np_turbulent": 0.35,
                "Np_laminar": 80,
                "Nq": 0.50,
                "Re_min": 5000,
                "viscosity_range": "Very Low (<100 cP)",
                "applications": ["Blending Low Viscosity", "Flow Circulation"],
                "industries": ["Wastewater", "Water Treatment", "Chemical Processing"]
            },
            "Paddle": {
                "type": "Radial/Axial Flow",
                "Np_turbulent": 2.0,
                "Np_laminar": 200,
                "Nq": 0.45,
                "Re_min": 3000,
                "viscosity_range": "Low to Medium (<5000 cP)",
                "applications": ["Blending", "Gentle Mixing"],
                "industries": ["Food & Beverage", "Chemical Processing"]
            },
            
            # HIGH EFFICIENCY IMPELLERS
            "Hydrofoil": {
                "type": "High Efficiency Axial Flow",
                "Np_turbulent": 0.30,
                "Np_laminar": 100,
                "Nq": 0.55,
                "Re_min": 5000,
                "viscosity_range": "Low to Medium (<15000 cP)",
                "applications": ["Blending", "Solid Suspension", "Low Power Mixing", "Heat Transfer"],
                "industries": ["Chemical Processing", "Food & Beverage", "Wastewater", "General Industrial"]
            },
            "Hydrofoil A315": {
                "type": "High Efficiency Axial Flow",
                "Np_turbulent": 0.32,
                "Np_laminar": 95,
                "Nq": 0.58,
                "Re_min": 4000,
                "viscosity_range": "Very Low to Low (<1000 cP)",
                "applications": ["Low Power Blending", "Gentle Suspension"],
                "industries": ["Chemical Processing", "Food & Beverage"]
            },
            "Hydrofoil A310": {
                "type": "High Efficiency Axial Flow",
                "Np_turbulent": 0.28,
                "Np_laminar": 110,
                "Nq": 0.52,
                "Re_min": 5000,
                "viscosity_range": "Low to Medium (<20000 cP)",
                "applications": ["General Blending", "Medium Viscosity Mixing"],
                "industries": ["Chemical Processing", "Food & Beverage", "General Industrial"]
            },
            "Retreat Curve Impeller": {
                "type": "High Efficiency Axial Flow",
                "Np_turbulent": 0.65,
                "Np_laminar": 120,
                "Nq": 0.48,
                "Re_min": 6000,
                "viscosity_range": "Low to Medium (<10000 cP)",
                "applications": ["Shear-Sensitive Blending", "Gentle Mixing"],
                "industries": ["Food & Beverage", "Pharmaceuticals", "Cosmetics"]
            },
            "Intermig": {
                "type": "High Efficiency Mixed Flow",
                "Np_turbulent": 0.75,
                "Np_laminar": 140,
                "Nq": 0.62,
                "Re_min": 7000,
                "viscosity_range": "Low to Medium (<15000 cP)",
                "applications": ["Blending", "Suspension", "General Purpose"],
                "industries": ["Chemical Processing", "Food & Beverage"]
            },
            "MIG Impeller": {
                "type": "High Efficiency Mixed Flow",
                "Np_turbulent": 0.70,
                "Np_laminar": 135,
                "Nq": 0.60,
                "Re_min": 6500,
                "viscosity_range": "Low to Medium (<15000 cP)",
                "applications": ["Blending", "Suspension"],
                "industries": ["Chemical Processing", "General Industrial"]
            },
            
            # CLOSE CLEARANCE IMPELLERS
            "Anchor": {
                "type": "Close Clearance",
                "Np_turbulent": 1.0,
                "Np_laminar": 300,
                "Nq": 0.25,
                "Re_min": 10,
                "viscosity_range": "Medium to Very High (1000-100000 cP)",
                "applications": ["High Viscosity Mixing", "Heat Transfer", "Batch Processing"],
                "industries": ["Chemical Processing", "Food & Beverage", "Polymers", "Adhesives"]
            },
            "Gate Anchor": {
                "type": "Close Clearance",
                "Np_turbulent": 1.2,
                "Np_laminar": 320,
                "Nq": 0.28,
                "Re_min": 10,
                "viscosity_range": "Medium to Very High (1000-100000 cP)",
                "applications": ["High Viscosity Mixing", "Heat Transfer"],
                "industries": ["Chemical Processing", "Polymers"]
            },
            "Helical Ribbon": {
                "type": "Close Clearance",
                "Np_turbulent": 0.8,
                "Np_laminar": 400,
                "Nq": 0.20,
                "Re_min": 5,
                "viscosity_range": "Very High (>50000 cP)",
                "applications": ["Very High Viscosity", "Non-Newtonian Fluids", "Paste Mixing"],
                "industries": ["Food & Beverage", "Polymers", "Adhesives", "Cosmetics"]
            },
            "Double Helical Ribbon": {
                "type": "Close Clearance",
                "Np_turbulent": 1.0,
                "Np_laminar": 450,
                "Nq": 0.22,
                "Re_min": 5,
                "viscosity_range": "Very High (>50000 cP)",
                "applications": ["Very High Viscosity", "Paste Mixing", "Bottom Sweeping"],
                "industries": ["Food & Beverage", "Polymers", "Adhesives"]
            },
            "Frame Impeller": {
                "type": "Close Clearance",
                "Np_turbulent": 0.9,
                "Np_laminar": 280,
                "Nq": 0.26,
                "Re_min": 10,
                "viscosity_range": "Medium to High (5000-80000 cP)",
                "applications": ["Heat Transfer", "High Viscosity Blending"],
                "industries": ["Chemical Processing", "Polymers"]
            },
            "Helical Screw": {
                "type": "Close Clearance Axial",
                "Np_turbulent": 0.7,
                "Np_laminar": 350,
                "Nq": 0.30,
                "Re_min": 10,
                "viscosity_range": "Medium to Very High (5000-100000 cP)",
                "applications": ["Bottom Sweeping", "Solid Suspension in Viscous Fluids"],
                "industries": ["Food & Beverage", "Chemical Processing"]
            },
            
            # SPECIALIZED IMPELLERS
            "High Shear Disperser": {
                "type": "Radial High Shear",
                "Np_turbulent": 3.0,
                "Np_laminar": 220,
                "Nq": 0.35,
                "Re_min": 8000,
                "viscosity_range": "Low to Medium (<5000 cP)",
                "applications": ["Emulsification", "Fine Dispersion", "Particle Size Reduction"],
                "industries": ["Cosmetics", "Pharmaceuticals", "Food & Beverage", "Paints & Coatings"]
            }
        }
        
    def setup_input_tab(self):
        # Main container with scrollbar
        canvas = tk.Canvas(self.input_frame)
        scrollbar = ttk.Scrollbar(self.input_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Industry Selection
        industry_frame = ttk.LabelFrame(scrollable_frame, text="Application Type", padding=10)
        industry_frame.grid(row=0, column=0, columnspan=2, sticky='ew', padx=10, pady=5)
        
        self.industry_var = tk.StringVar(value="Chemical Processing")
        industries = ["Chemical Processing", "Wastewater Treatment", "Food & Beverage", "General Industrial"]
        
        for i, ind in enumerate(industries):
            ttk.Radiobutton(industry_frame, text=ind, variable=self.industry_var, 
                          value=ind).grid(row=0, column=i, padx=10)
        
        # Tank Parameters
        tank_frame = ttk.LabelFrame(scrollable_frame, text="Tank Geometry", padding=10)
        tank_frame.grid(row=1, column=0, sticky='ew', padx=10, pady=5)
        
        self.tank_diameter = self.create_labeled_entry(tank_frame, "Tank Diameter (m):", 0, "2.0")
        self.liquid_height = self.create_labeled_entry(tank_frame, "Liquid Height (m):", 1, "2.0")
        self.tank_bottom_var = tk.StringVar(value="Flat")
        ttk.Label(tank_frame, text="Tank Bottom:").grid(row=2, column=0, sticky='w', pady=5)
        ttk.Combobox(tank_frame, textvariable=self.tank_bottom_var, 
                    values=["Flat", "Dished", "Conical"], width=27).grid(row=2, column=1, pady=5)
        
        # Fluid Properties
        fluid_frame = ttk.LabelFrame(scrollable_frame, text="Fluid Properties", padding=10)
        fluid_frame.grid(row=2, column=0, sticky='ew', padx=10, pady=5)
        
        self.density = self.create_labeled_entry(fluid_frame, "Density (kg/m³):", 0, "1000")
        self.viscosity = self.create_labeled_entry(fluid_frame, "Viscosity (Pa·s):", 1, "0.001")
        self.surface_tension = self.create_labeled_entry(fluid_frame, "Surface Tension (N/m):", 2, "0.072")
        
        # Process Requirements
        process_frame = ttk.LabelFrame(scrollable_frame, text="Process Requirements", padding=10)
        process_frame.grid(row=3, column=0, sticky='ew', padx=10, pady=5)
        
        self.mixing_objective_var = tk.StringVar(value="Blending")
        ttk.Label(process_frame, text="Mixing Objective:").grid(row=0, column=0, sticky='w', pady=5)
        ttk.Combobox(process_frame, textvariable=self.mixing_objective_var,
                    values=["Blending", "Suspension", "Gas Dispersion", "Heat Transfer", "Emulsification"],
                    width=27).grid(row=0, column=1, pady=5)
        
        self.required_mixing_time = self.create_labeled_entry(process_frame, "Required Mixing Time (s):", 1, "60")
        self.operating_temp = self.create_labeled_entry(process_frame, "Operating Temperature (°C):", 2, "25")
        
        # Impeller Configuration
        impeller_config_frame = ttk.LabelFrame(scrollable_frame, text="Impeller Configuration", padding=10)
        impeller_config_frame.grid(row=1, column=1, rowspan=2, sticky='new', padx=10, pady=5)
        
        self.impeller_type_var = tk.StringVar(value="Rushton Turbine")
        ttk.Label(impeller_config_frame, text="Impeller Type:").grid(row=0, column=0, sticky='w', pady=5)
        # Populate with all available impellers from database
        impeller_list = sorted(list(self.impeller_database.keys()))
        ttk.Combobox(impeller_config_frame, textvariable=self.impeller_type_var,
                    values=impeller_list,
                    width=27).grid(row=0, column=1, pady=5)
        
        self.impeller_diameter = self.create_labeled_entry(impeller_config_frame, "Impeller Diameter (m):", 1, "0.67")
        self.num_impellers = self.create_labeled_entry(impeller_config_frame, "Number of Impellers:", 2, "1")
        self.impeller_clearance = self.create_labeled_entry(impeller_config_frame, "Bottom Clearance (m):", 3, "0.5")
        self.rotation_speed = self.create_labeled_entry(impeller_config_frame, "Rotation Speed (RPM):", 4, "100")
        
        # Shaft Design Parameters
        shaft_frame = ttk.LabelFrame(scrollable_frame, text="Shaft Design Parameters", padding=10)
        shaft_frame.grid(row=3, column=1, sticky='ew', padx=10, pady=5)
        
        self.shaft_material_var = tk.StringVar(value="Stainless Steel 316")
        ttk.Label(shaft_frame, text="Shaft Material:").grid(row=0, column=0, sticky='w', pady=5)
        ttk.Combobox(shaft_frame, textvariable=self.shaft_material_var,
                    values=["Carbon Steel", "Stainless Steel 304", "Stainless Steel 316", "Alloy Steel"],
                    width=27).grid(row=0, column=1, pady=5)
        
        self.shaft_support_var = tk.StringVar(value="Top Supported")
        ttk.Label(shaft_frame, text="Shaft Support Type:").grid(row=1, column=0, sticky='w', pady=5)
        ttk.Combobox(shaft_frame, textvariable=self.shaft_support_var,
                    values=["Top Supported", "Bottom Supported", "Top & Bottom Supported"],
                    width=27).grid(row=1, column=1, pady=5)
        
        self.shaft_length = self.create_labeled_entry(shaft_frame, "Shaft Length (m):", 2, "2.5")
        self.bearing_span = self.create_labeled_entry(shaft_frame, "Bearing Span (m):", 3, "0.5")
        self.safety_factor = self.create_labeled_entry(shaft_frame, "Safety Factor:", 4, "2.5")
        self.lateral_load = self.create_labeled_entry(shaft_frame, "Additional Lateral Load (N):", 5, "0")
        
        # Calculate Button
        calc_frame = ttk.Frame(scrollable_frame)
        calc_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        calc_button = ttk.Button(calc_frame, text="⚙ Calculate Design", command=self.calculate_design)
        calc_button.pack(side='left', padx=10, ipadx=20, ipady=5)
        
        ttk.Button(calc_frame, text="🔄 Reset All", command=self.reset_inputs).pack(side='left', padx=10)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def create_labeled_entry(self, parent, label_text, row, default_value=""):
        ttk.Label(parent, text=label_text).grid(row=row, column=0, sticky='w', pady=5)
        entry = ttk.Entry(parent, width=30)
        entry.grid(row=row, column=1, pady=5)
        entry.insert(0, default_value)
        return entry
        
    def setup_results_tab(self):
        # Results display with scrollbar
        results_canvas = tk.Canvas(self.results_frame)
        results_scrollbar = ttk.Scrollbar(self.results_frame, orient="vertical", command=results_canvas.yview)
        results_container = ttk.Frame(results_canvas)
        
        results_container.bind(
            "<Configure>",
            lambda e: results_canvas.configure(scrollregion=results_canvas.bbox("all"))
        )
        
        results_canvas.create_window((0, 0), window=results_container, anchor="nw")
        results_canvas.configure(yscrollcommand=results_scrollbar.set)
        
        # Power Requirements Section
        power_frame = ttk.LabelFrame(results_container, text="⚡ Power Requirements", padding=10)
        power_frame.grid(row=0, column=0, columnspan=2, sticky='ew', padx=5, pady=5)
        
        self.power_number_label = ttk.Label(power_frame, text="Power Number (Np): -", font=('Arial', 10))
        self.power_number_label.grid(row=0, column=0, sticky='w', pady=3, padx=10)
        
        self.reynolds_label = ttk.Label(power_frame, text="Reynolds Number (Re): -", font=('Arial', 10))
        self.reynolds_label.grid(row=0, column=1, sticky='w', pady=3, padx=10)
        
        self.power_required_label = ttk.Label(power_frame, text="Power Required (kW): -", font=('Arial', 10, 'bold'))
        self.power_required_label.grid(row=1, column=0, sticky='w', pady=3, padx=10)
        
        self.motor_power_label = ttk.Label(power_frame, text="Recommended Motor Power (kW): -", font=('Arial', 10, 'bold'))
        self.motor_power_label.grid(row=1, column=1, sticky='w', pady=3, padx=10)
        
        # Shaft Design Section
        shaft_results_frame = ttk.LabelFrame(results_container, text="🔧 Shaft Design Results", padding=10)
        shaft_results_frame.grid(row=1, column=0, sticky='ew', padx=5, pady=5)
        
        self.shaft_support_type_label = ttk.Label(shaft_results_frame, text="Support Type: -")
        self.shaft_support_type_label.grid(row=0, column=0, sticky='w', pady=3)
        
        self.shaft_torque_label = ttk.Label(shaft_results_frame, text="Shaft Torque (N·m): -")
        self.shaft_torque_label.grid(row=1, column=0, sticky='w', pady=3)
        
        self.bending_moment_label = ttk.Label(shaft_results_frame, text="Max Bending Moment (N·m): -")
        self.bending_moment_label.grid(row=2, column=0, sticky='w', pady=3)
        
        self.combined_stress_label = ttk.Label(shaft_results_frame, text="Combined Stress (MPa): -")
        self.combined_stress_label.grid(row=3, column=0, sticky='w', pady=3)
        
        self.min_shaft_diameter_label = ttk.Label(shaft_results_frame, text="Minimum Shaft Diameter (mm): -")
        self.min_shaft_diameter_label.grid(row=4, column=0, sticky='w', pady=3)
        
        self.recommended_shaft_diameter_label = ttk.Label(shaft_results_frame, text="Recommended Shaft Diameter (mm): -", font=('Arial', 10, 'bold'))
        self.recommended_shaft_diameter_label.grid(row=5, column=0, sticky='w', pady=3)
        
        self.deflection_label = ttk.Label(shaft_results_frame, text="Maximum Deflection (mm): -")
        self.deflection_label.grid(row=6, column=0, sticky='w', pady=3)
        
        # Critical Speed Section
        critical_speed_frame = ttk.LabelFrame(results_container, text="📊 Critical Speed Analysis", padding=10)
        critical_speed_frame.grid(row=1, column=1, sticky='ew', padx=5, pady=5)
        
        self.critical_speed_1_label = ttk.Label(critical_speed_frame, text="1st Critical Speed (RPM): -", font=('Arial', 10, 'bold'))
        self.critical_speed_1_label.grid(row=0, column=0, sticky='w', pady=3)
        
        self.speed_ratio_1_label = ttk.Label(critical_speed_frame, text="Operating/1st Critical Ratio: -")
        self.speed_ratio_1_label.grid(row=1, column=0, sticky='w', pady=3)
        
        self.critical_speed_2_label = ttk.Label(critical_speed_frame, text="2nd Critical Speed (RPM): -", font=('Arial', 10, 'bold'))
        self.critical_speed_2_label.grid(row=2, column=0, sticky='w', pady=3)
        
        self.speed_ratio_2_label = ttk.Label(critical_speed_frame, text="Operating/2nd Critical Ratio: -")
        self.speed_ratio_2_label.grid(row=3, column=0, sticky='w', pady=3)
        
        self.speed_margin_label = ttk.Label(critical_speed_frame, text="Safety Margin: -")
        self.speed_margin_label.grid(row=4, column=0, sticky='w', pady=3)
        
        # Mixing Performance Section
        mixing_frame = ttk.LabelFrame(results_container, text="🌀 Mixing Performance", padding=10)
        mixing_frame.grid(row=2, column=0, columnspan=2, sticky='ew', padx=5, pady=5)
        
        self.flow_number_label = ttk.Label(mixing_frame, text="Flow Number (Nq): -")
        self.flow_number_label.grid(row=0, column=0, sticky='w', pady=3, padx=10)
        
        self.pumping_capacity_label = ttk.Label(mixing_frame, text="Pumping Capacity (m³/s): -")
        self.pumping_capacity_label.grid(row=0, column=1, sticky='w', pady=3, padx=10)
        
        self.mixing_time_label = ttk.Label(mixing_frame, text="Estimated Mixing Time (s): -")
        self.mixing_time_label.grid(row=1, column=0, sticky='w', pady=3, padx=10)
        
        self.blend_time_label = ttk.Label(mixing_frame, text="Blend Time 95% (s): -", font=('Arial', 10, 'bold'))
        self.blend_time_label.grid(row=1, column=1, sticky='w', pady=3, padx=10)
        
        self.tip_speed_label = ttk.Label(mixing_frame, text="Impeller Tip Speed (m/s): -")
        self.tip_speed_label.grid(row=2, column=0, sticky='w', pady=3, padx=10)
        
        # Design Status
        status_frame = ttk.LabelFrame(results_container, text="✓ Design Status & Recommendations", padding=10)
        status_frame.grid(row=3, column=0, columnspan=2, sticky='ew', padx=5, pady=5)
        
        self.design_status_text = tk.Text(status_frame, height=12, width=100, wrap='word')
        self.design_status_text.grid(row=0, column=0, pady=5)
        
        status_scrollbar = ttk.Scrollbar(status_frame, command=self.design_status_text.yview)
        status_scrollbar.grid(row=0, column=1, sticky='ns')
        self.design_status_text.config(yscrollcommand=status_scrollbar.set)
        
        results_canvas.pack(side="left", fill="both", expand=True)
        results_scrollbar.pack(side="right", fill="y")
        
    def setup_impeller_tab(self):
        impeller_container = ttk.Frame(self.impeller_frame)
        impeller_container.pack(fill='both', expand=True, padx=10, pady=10)
        
        ttk.Label(impeller_container, text="Comprehensive Impeller Selection Guide", 
                 font=('Arial', 16, 'bold')).pack(pady=10)
        
        # Create text widget for impeller information
        self.impeller_info_text = tk.Text(impeller_container, height=35, width=140, wrap='word', font=('Courier', 9))
        info_scrollbar = ttk.Scrollbar(impeller_container, orient="vertical", command=self.impeller_info_text.yview)
        self.impeller_info_text.config(yscrollcommand=info_scrollbar.set)
        
        self.impeller_info_text.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        info_scrollbar.pack(side='right', fill='y')
        
        impeller_guide = self.generate_comprehensive_impeller_guide()
        self.impeller_info_text.insert('1.0', impeller_guide)
        self.impeller_info_text.config(state='disabled')
        
    def generate_comprehensive_impeller_guide(self):
        guide = "=" * 120 + "\n"
        guide += "COMPREHENSIVE IMPELLER SELECTION GUIDE - 19 Impeller Types\n"
        guide += "=" * 120 + "\n\n"
        
        # Organize by flow type
        flow_categories = {
            "RADIAL FLOW IMPELLERS": [],
            "AXIAL FLOW IMPELLERS": [],
            "CLOSE CLEARANCE IMPELLERS": [],
            "HIGH EFFICIENCY IMPELLERS": []
        }
        
        for imp_name, imp_data in self.impeller_database.items():
            flow_type = imp_data["type"]
            if "Radial" in flow_type:
                flow_categories["RADIAL FLOW IMPELLERS"].append((imp_name, imp_data))
            elif "Close Clearance" in flow_type:
                flow_categories["CLOSE CLEARANCE IMPELLERS"].append((imp_name, imp_data))
            elif "High Efficiency" in flow_type or "Hydrofoil" in imp_name:
                flow_categories["HIGH EFFICIENCY IMPELLERS"].append((imp_name, imp_data))
            elif "Axial" in flow_type:
                flow_categories["AXIAL FLOW IMPELLERS"].append((imp_name, imp_data))
        
        for category, impellers in flow_categories.items():
            if impellers:
                guide += f"\n{'='*120}\n{category}\n{'='*120}\n\n"
                
                for imp_name, imp_data in impellers:
                    guide += f"► {imp_name}\n"
                    guide += f"   Type: {imp_data['type']}\n"
                    guide += f"   Power Number (Np): {imp_data['Np_turbulent']}\n"
                    guide += f"   Flow Number (Nq): {imp_data['Nq']}\n"
                    guide += f"   Min Reynolds Number: {imp_data['Re_min']}\n"
                    guide += f"   Viscosity Range: {imp_data['viscosity_range']}\n"
                    guide += f"   Applications: {', '.join(imp_data['applications'])}\n"
                    guide += f"   Industries: {', '.join(imp_data['industries'])}\n"
                    guide += "-" * 120 + "\n\n"
        
        # Add selection criteria
        guide += "\n" + "=" * 120 + "\n"
        guide += "SELECTION CRITERIA\n"
        guide += "=" * 120 + "\n\n"
        
        guide += "VISCOSITY-BASED SELECTION:\n"
        guide += "-" * 120 + "\n"
        guide += "  • Very Low (<10 cP):        Propeller, Hydrofoil A315, Paddle\n"
        guide += "  • Low (10-100 cP):          Rushton, Pitched Blade, Hydrofoil, Curved Blade, Disc Turbine\n"
        guide += "  • Medium (100-5000 cP):     Pitched Blade, Hydrofoil A310, Retreat Curve, Intermig, MIG\n"
        guide += "  • High (5000-50000 cP):     Anchor, Gate Anchor, Frame Impeller, Helical Screw\n"
        guide += "  • Very High (>50000 cP):    Helical Ribbon, Double Helical Ribbon\n\n"
        
        guide += "APPLICATION-BASED SELECTION:\n"
        guide += "-" * 120 + "\n"
        guide += "  • Blending (Low Power):              Hydrofoil, Propeller, Retreat Curve\n"
        guide += "  • Blending (General):                Pitched Blade, Intermig, MIG\n"
        guide += "  • Gas Dispersion:                    Rushton Turbine, Disc Turbine, Curved Blade\n"
        guide += "  • Solid Suspension:                  Hydrofoil, Pitched Blade, MIG\n"
        guide += "  • Heat Transfer (Low Viscosity):     Pitched Blade, Hydrofoil\n"
        guide += "  • Heat Transfer (High Viscosity):    Anchor, Gate Anchor, Frame Impeller\n"
        guide += "  • Emulsification/Dispersion:         High Shear Disperser, Rushton\n"
        guide += "  • Shear-Sensitive Products:          Retreat Curve, Hydrofoil, Propeller\n"
        guide += "  • Very Viscous/Non-Newtonian:        Helical Ribbon, Double Helical Ribbon\n\n"
        
        guide += "TANK GEOMETRY GUIDELINES:\n"
        guide += "-" * 120 + "\n"
        guide += "  • D/T Ratio (Impeller/Tank Diameter):\n"
        guide += "      - Standard turbines:              D/T = 0.33 (D = T/3)\n"
        guide += "      - High efficiency impellers:      D/T = 0.30 - 0.40\n"
        guide += "      - Close clearance:                D/T = 0.90 - 0.98\n\n"
        guide += "  • Bottom Clearance:\n"
        guide += "      - Single impeller:                C = D to T/3\n"
        guide += "      - Multiple impellers:             Spacing = D to 1.5D\n"
        guide += "      - Use multiple impellers when:    H/T > 1.5\n\n"
        
        guide += "POWER NUMBER RANGES:\n"
        guide += "-" * 120 + "\n"
        guide += "  • Ultra-Low Power:    Np < 0.5  (Hydrofoil, Propeller)\n"
        guide += "  • Low Power:          Np = 0.5-2.0  (Pitched Blade, Retreat Curve, Intermig)\n"
        guide += "  • Medium Power:       Np = 2.0-4.0  (Paddle, High Shear Disperser, Curved Blade)\n"
        guide += "  • High Power:         Np = 4.0-6.0  (Rushton, Disc Turbine)\n"
        guide += "  • Variable Power:     Depends on Re  (All close-clearance impellers)\n\n"
        
        guide += "REYNOLDS NUMBER REGIMES:\n"
        guide += "-" * 120 + "\n"
        guide += "  • Laminar:         Re < 10       → Use close-clearance impellers\n"
        guide += "  • Transitional:    10 < Re < 100  → Flow regime unstable\n"
        guide += "  • Turbulent:       Re > 100      → Most turbines perform well\n"
        guide += "  • Fully Turbulent: Re > 10,000   → Power number becomes constant\n\n"
        
        return guide
    
    def calculate_design(self):
        try:
            # Get all input values
            T = float(self.tank_diameter.get())
            H = float(self.liquid_height.get())
            D = float(self.impeller_diameter.get())
            N = float(self.rotation_speed.get()) / 60  # Convert RPM to RPS
            rho = float(self.density.get())
            mu = float(self.viscosity.get())
            num_imp = int(self.num_impellers.get())
            shaft_length = float(self.shaft_length.get())
            bearing_span = float(self.bearing_span.get())
            safety_factor = float(self.safety_factor.get())
            lateral_load = float(self.lateral_load.get())
            
            # Get selected impeller data
            impeller_name = self.impeller_type_var.get()
            impeller_data = self.impeller_database[impeller_name]
            
            # Calculate Reynolds Number
            Re = (rho * N * D**2) / mu
            
            # Get Power Number based on impeller type and Re
            Np = self.get_power_number(impeller_data, Re)
            Nq = impeller_data["Nq"] if isinstance(impeller_data["Nq"], (int, float)) else 0.5
            
            # Calculate Power Required (W)
            P = Np * rho * (N**3) * (D**5)
            P_kW = P / 1000
            
            # Motor power with safety margin
            motor_power_kW = P_kW * 1.5
            
            # Calculate Torque
            torque = P / (2 * math.pi * N) if N > 0 else 0
            
            # Get material properties
            allowable_shear, yield_strength = self.get_material_properties(self.shaft_material_var.get())
            E = self.get_youngs_modulus(self.shaft_material_var.get())  # GPa
            material_density = self.get_material_density(self.shaft_material_var.get())  # kg/m³
            
            # Shaft Design based on support type
            support_type = self.shaft_support_var.get()
            
            # Calculate loads
            radial_thrust = 0.15 * math.sqrt(max(P, 1) * rho * max(N, 0.01) * D**3)  # N
            impeller_weight = num_imp * 7850 * 9.81 * 0.03 * D**2  # N (steel impeller est.)
            total_lateral_load = radial_thrust + lateral_load
            
            # Calculate bending moment and deflection based on support type
            if support_type == "Top Supported":
                M_max = total_lateral_load * shaft_length + impeller_weight * shaft_length / 2
                L_critical = shaft_length
                boundary_factor_1 = 0.25
                boundary_factor_2 = 6.27
                
            elif support_type == "Bottom Supported":
                impeller_location = shaft_length * 0.7
                M_max = total_lateral_load * impeller_location * (shaft_length - impeller_location) / shaft_length
                M_max += impeller_weight * impeller_location * (shaft_length - impeller_location) / shaft_length
                L_critical = shaft_length
                boundary_factor_1 = 1.0
                boundary_factor_2 = 4.0
                
            else:  # Top & Bottom Supported
                M_max = total_lateral_load * bearing_span / 8 + impeller_weight * bearing_span / 8
                L_critical = bearing_span
                boundary_factor_1 = 4.0
                boundary_factor_2 = 7.85 / 4.73
            
            # Combined stress analysis
            M_eq = math.sqrt(M_max**2 + (0.75 * torque)**2)  # Equivalent moment
            
            # Minimum shaft diameter (mm)
            d_min = ((32 * safety_factor * M_eq) / (math.pi * allowable_shear * 1e6)) ** (1/3) * 1000
            
            # Recommended diameter
            d_recommended = self.round_to_standard_size(d_min * 1.15)
            
            # Calculate actual stresses
            d_m = d_recommended / 1000
            I = math.pi * (d_m/2)**4 / 4
            J = math.pi * (d_m/2)**4 / 2
            
            sigma_b = M_max * (d_m/2) / I / 1e6 if I > 0 else 0
            tau_t = torque * (d_m/2) / J / 1e6 if J > 0 else 0
            sigma_combined = math.sqrt(sigma_b**2 + 3*tau_t**2)
            
            # Deflection calculation
            if support_type == "Top Supported":
                deflection = (total_lateral_load * shaft_length**3) / (3 * E * 1e9 * I) * 1000 if I > 0 else 0
            elif support_type == "Bottom Supported":
                a = shaft_length * 0.7
                b = shaft_length * 0.3
                deflection = (total_lateral_load * a * b * (shaft_length**2 - a**2 - b**2)) / (6 * E * 1e9 * I * shaft_length) * 1000 if I > 0 else 0
            else:
                deflection = (total_lateral_load * L_critical**3) / (192 * E * 1e9 * I) * 1000 if I > 0 else 0
            
            # Mass calculation
            shaft_mass = material_density * math.pi * (d_m/2)**2 * shaft_length
            impeller_mass = num_imp * 80 * (D/0.5)**2  # kg
            total_mass = impeller_mass + 0.33 * shaft_mass
            
            # Critical Speed Calculations
            if support_type == "Top Supported":
                freq_1 = (1/(2*math.pi)) * math.sqrt((3*E*1e9*I)/(max(total_mass, 0.1) * shaft_length**3)) if I > 0 else 0
                freq_2 = freq_1 * boundary_factor_2
            elif support_type == "Bottom Supported":
                freq_1 = (math.pi/(2*shaft_length**2)) * math.sqrt((E*1e9*I)/max(total_mass, 0.1)) if I > 0 else 0
                freq_2 = freq_1 * boundary_factor_2
            else:
                freq_1 = (4.73**2/(2*math.pi*L_critical**2)) * math.sqrt((E*1e9*I)/max(total_mass, 0.1)) if I > 0 else 0
                freq_2 = (7.85**2/(2*math.pi*L_critical**2)) * math.sqrt((E*1e9*I)/max(total_mass, 0.1)) if I > 0 else 0
            
            critical_speed_1_rpm = freq_1 * 60
            critical_speed_2_rpm = freq_2 * 60
            
            # Operating speed
            N_rpm = N * 60
            speed_ratio_1 = N_rpm / critical_speed_1_rpm if critical_speed_1_rpm > 0 else 0
            speed_ratio_2 = N_rpm / critical_speed_2_rpm if critical_speed_2_rpm > 0 else 0
            
            # Safety margin
            if 0.7 <= speed_ratio_1 <= 1.3:
                margin_status = "⚠ IN RESONANCE ZONE!"
                margin_1 = 0
            elif speed_ratio_1 < 0.7:
                margin_1 = (0.7 - speed_ratio_1) / 0.7 * 100
                margin_status = "✓ Below resonance"
            else:
                margin_1 = (speed_ratio_1 - 1.3) / 1.3 * 100
                margin_status = "✓ Above resonance"
            
            # Mixing Performance
            Q = Nq * N * D**3
            C = self.get_mixing_time_constant(impeller_name)
            theta_m = C * (H/T) * (T/D)**2 / max(N, 0.01)
            blend_time = 5 * theta_m
            tip_speed = math.pi * D * N
            DT_ratio = D/T
            
            # Update Results Display
            self.power_number_label.config(text=f"Power Number (Np): {Np:.2f}")
            self.reynolds_label.config(text=f"Reynolds Number (Re): {Re:.2e}")
            self.power_required_label.config(text=f"Power Required: {P_kW:.2f} kW")
            self.motor_power_label.config(text=f"Recommended Motor Power: {motor_power_kW:.2f} kW")
            
            self.shaft_support_type_label.config(text=f"Support Type: {support_type}")
            self.shaft_torque_label.config(text=f"Shaft Torque: {torque:.2f} N·m")
            self.bending_moment_label.config(text=f"Max Bending Moment: {M_max:.2f} N·m")
            self.combined_stress_label.config(text=f"Combined Stress: {sigma_combined:.1f} MPa (Allow: {allowable_shear:.0f} MPa)")
            self.min_shaft_diameter_label.config(text=f"Min Shaft Diameter: {d_min:.1f} mm")
            self.recommended_shaft_diameter_label.config(text=f"Recommended Diameter: {d_recommended:.0f} mm")
            self.deflection_label.config(text=f"Max Deflection: {deflection:.2f} mm")
            
            self.critical_speed_1_label.config(text=f"1st Critical Speed: {critical_speed_1_rpm:.0f} RPM")
            self.speed_ratio_1_label.config(text=f"Operating/1st Critical: {speed_ratio_1:.3f}")
            self.critical_speed_2_label.config(text=f"2nd Critical Speed: {critical_speed_2_rpm:.0f} RPM")
            self.speed_ratio_2_label.config(text=f"Operating/2nd Critical: {speed_ratio_2:.3f}")
            self.speed_margin_label.config(text=f"Safety Margin: {margin_1:.1f}% - {margin_status}")
            
            if 0.7 <= speed_ratio_1 <= 1.3:
                self.resonance_warning_label.config(text="⚠ CRITICAL: IN RESONANCE ZONE!", foreground='red')
            elif 0.7 <= speed_ratio_2 <= 1.3:
                self.resonance_warning_label.config(text="⚠ Near 2nd resonance", foreground='orange')
            else:
                self.resonance_warning_label.config(text="✓ Safe from resonance", foreground='green')
            
            self.flow_number_label.config(text=f"Flow Number (Nq): {Nq:.2f}")
            self.pumping_capacity_label.config(text=f"Pumping: {Q:.4f} m³/s ({Q*3600:.1f} m³/hr)")
            self.mixing_time_label.config(text=f"Mixing Time: {theta_m:.1f} s")
            self.blend_time_label.config(text=f"Blend Time (95%): {blend_time:.1f} s")
            self.tip_speed_label.config(text=f"Tip Speed: {tip_speed:.2f} m/s")
            self.dt_ratio_label.config(text=f"D/T Ratio: {DT_ratio:.3f}")
            
            # Design Status
            self.update_design_status(Re, speed_ratio_1, speed_ratio_2, tip_speed, DT_ratio, 
                                     deflection, shaft_length, sigma_combined, allowable_shear,
                                     blend_time, float(self.required_mixing_time.get()),
                                     impeller_name, impeller_data)
            
            messagebox.showinfo("Success", "Design calculated successfully!")
            self.notebook.select(1)  # Switch to results tab
            
        except ValueError as e:
            messagebox.showerror("Input Error", f"Please check your inputs:\n{str(e)}")
        except Exception as e:
            messagebox.showerror("Calculation Error", f"An error occurred:\n{str(e)}")
    
    def get_power_number(self, impeller_data, Re):
        """Calculate power number based on Reynolds number and impeller type"""
        Np_turbulent = impeller_data["Np_turbulent"]
        
        if Np_turbulent == "Variable":
            # For close-clearance impellers, use empirical correlation
            if Re < 10:
                return 300 / max(Re, 0.1)
            elif Re < 100:
                return 50 / max(Re, 0.1)
            else:
                return 10 / max(Re, 1)
        else:
            # For turbulent impellers, check if Re is sufficient
            Re_min = impeller_data["Re_min"]
            if Re < 10:
                return Np_turbulent * (10 / max(Re, 0.01))
            elif Re < Re_min:
                # Transition region
                return Np_turbulent * (Re_min / max(Re, 1)) ** 0.15
            else:
                return Np_turbulent
    
    def get_mixing_time_constant(self, impeller_name):
        """Get mixing time constant based on impeller type"""
        constants = {
            "Rushton Turbine": 5.0,
            "Pitched Blade Turbine (4-blade, 45°)": 4.0,
            "Pitched Blade Turbine (6-blade, 45°)": 4.5,
            "Hydrofoil (A310)": 3.5,
            "Hydrofoil (A315)": 3.2,
            "Propeller (3-blade marine)": 3.0,
            "Anchor": 15.0,
            "Helical Ribbon": 20.0,
            "Helical Screw": 18.0,
            "Gate Anchor": 16.0,
            "Retreat Curve Impeller": 4.2,
            "Curved Blade Turbine": 5.5,
            "High Shear Disperser": 6.0,
            "Paddle": 8.0,
            "Disc Turbine (Flat blade)": 5.2,
            "Intermig": 4.8,
            "Frame Impeller": 14.0,
            "Double Helical Ribbon": 22.0,
            "MIG (Maxflo)": 4.5
        }
        return constants.get(impeller_name, 5.0)
    
    def get_material_properties(self, material):
        """Return allowable shear stress and yield strength in MPa"""
        materials = {
            "Carbon Steel": (80, 250),
            "Stainless Steel 304": (110, 215),
            "Stainless Steel 316": (120, 220),
            "Alloy Steel": (140, 415),
            "Duplex Stainless": (160, 450)
        }
        return materials.get(material, (100, 200))
    
    def get_youngs_modulus(self, material):
        """Return Young's modulus in GPa"""
        materials = {
            "Carbon Steel": 200,
            "Stainless Steel 304": 193,
            "Stainless Steel 316": 193,
            "Alloy Steel": 205,
            "Duplex Stainless": 200
        }
        return materials.get(material, 200)
    
    def get_material_density(self, material):
        """Return material density in kg/m³"""
        materials = {
            "Carbon Steel": 7850,
            "Stainless Steel 304": 8000,
            "Stainless Steel 316": 8000,
            "Alloy Steel": 7850,
            "Duplex Stainless": 7800
        }
        return materials.get(material, 7850)
    
    def round_to_standard_size(self, diameter_mm):
        """Round to nearest standard shaft size"""
        standard_sizes = [20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 180, 200, 220, 250, 280, 300]
        for size in standard_sizes:
            if diameter_mm <= size:
                return size
        return math.ceil(diameter_mm / 10) * 10
    
    def update_design_status(self, Re, sr1, sr2, tip_speed, dt_ratio, deflection, shaft_length, stress, allow_stress, blend_time, req_time, imp_name, imp_data):
        """Update the design status text box"""
        self.design_status_text.config(state='normal')
        self.design_status_text.delete('1.0', tk.END)
        
        status = []
        status.append(f"Design calculated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        status.append(f"Industry: {self.industry_var.get()} | Objective: {self.mixing_objective_var.get()}")
        status.append(f"Impeller: {imp_name} ({imp_data['type']})")
        status.append(f"Support: {self.shaft_support_var.get()}\n")
        status.append("=" * 100)
        
        # Reynolds regime
        if Re < 10:
            status.append("⚠ LAMINAR FLOW (Re < 10) - Consider close-clearance impeller")
        elif Re < 100:
            status.append("⚠ TRANSITIONAL FLOW (10 < Re < 100) - Flow may be unstable")
        elif Re < 10000:
            status.append("✓ TURBULENT FLOW (Re > 100) - Good mixing")
        else:
            status.append("✓ FULLY TURBULENT (Re > 10,000) - Excellent mixing")
        
        # Critical speed check
        if 0.7 <= sr1 <= 1.3:
            status.append("❌ CRITICAL DANGER: Operating in 1st resonance zone (0.7-1.3)!")
            status.append("   → MUST change RPM or increase shaft diameter immediately")
        elif 0.7 <= sr2 <= 1.3:
            status.append("⚠ WARNING: Near 2nd critical speed resonance")
            status.append("   → Monitor vibration, consider shaft stiffening")
        elif sr1 > 1.3:
            status.append(f"✓ Supercritical operation (ratio={sr1:.2f})")
            status.append("   → Ensure smooth startup through resonance")
        else:
            status.append(f"✓ Subcritical operation (ratio={sr1:.2f}) - Safe")
        
        # Deflection check
        allow_def = shaft_length * 1000 * 0.001
        if deflection > allow_def:
            status.append(f"⚠ Deflection ({deflection:.2f}mm) > limit ({allow_def:.2f}mm)")
            status.append("   → Increase shaft diameter or add support")
        else:
            status.append(f"✓ Deflection OK ({deflection:.2f}mm < {allow_def:.2f}mm)")
        
        # Stress check
        if stress > allow_stress * 0.9:
            status.append(f"⚠ Stress near limit ({stress:.1f}/{allow_stress:.1f} MPa)")
        else:
            status.append(f"✓ Stress acceptable ({stress:.1f}/{allow_stress:.1f} MPa)")
        
        # Tip speed
        if tip_speed > 10:
            status.append(f"⚠ High tip speed ({tip_speed:.2f} m/s) - Add baffles to prevent vortex")
        else:
            status.append(f"✓ Tip speed OK ({tip_speed:.2f} m/s)")
        
        # D/T ratio
        if dt_ratio < 0.25 or dt_ratio > 0.50:
            status.append(f"⚠ D/T ratio ({dt_ratio:.3f}) outside optimal 0.25-0.40 range")
        else:
            status.append(f"✓ D/T ratio optimal ({dt_ratio:.3f})")
        
        # Mixing time
        if blend_time > req_time * 1.2:
            status.append(f"⚠ Blend time ({blend_time:.1f}s) exceeds requirement ({req_time}s)")
            status.append("   → Increase RPM, larger impeller, or try different type")
        else:
            status.append(f"✓ Mixing time meets requirement ({blend_time:.1f}s ≤ {req_time}s)")
        
        status.append("=" * 100)
        status.append(f"Recommended Actions: Review warnings above and adjust design parameters as needed.")
        
        self.design_status_text.insert('1.0', '\n'.join(status))
        self.design_status_text.config(state='disabled')
    
    def show_selected_impeller_info(self):
        """Show detailed info about currently selected impeller"""
        imp_name = self.impeller_type_var.get()
        imp_data = self.impeller_database[imp_name]
        
        info = f"IMPELLER: {imp_name}\n\n"
        info += f"Type: {imp_data['type']}\n"
        info += f"Power Number (Np): {imp_data['Np_turbulent']}\n"
        info += f"Flow Number (Nq): {imp_data['Nq']}\n"
        info += f"Minimum Reynolds: {imp_data['Re_min']}\n"
        info += f"Viscosity Range: {imp_data['viscosity_range']}\n\n"
        info += f"Applications:\n  • " + "\n  • ".join(imp_data['applications']) + "\n\n"
        info += f"Industries:\n  • " + "\n  • ".join(imp_data['industries'])
        
        messagebox.showinfo(f"Impeller Information", info)
    
    def show_impeller_selector(self):
        """Show impeller selection wizard"""
        messagebox.showinfo("Impeller Selector", 
                          "Use the Impeller Selection Guide tab for comprehensive selection criteria.\n\n"
                          "Quick tips:\n"
                          "• Low viscosity → Hydrofoil, Pitched Blade\n"
                          "• High viscosity → Anchor, Helical Ribbon\n"
                          "• Gas dispersion → Rushton, Disc Turbine\n"
                          "• Low power → Hydrofoil, Propeller")
    
    def reset_inputs(self):
        """Reset all input fields to defaults"""
        if messagebox.askyesno("Reset", "Reset all inputs to default values?"):
            messagebox.showinfo("Reset", "Please restart the application to reset all values")
    
    def save_design(self):
        """Save design to JSON file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            design_data = {
                "timestamp": datetime.now().isoformat(),
                "industry": self.industry_var.get(),
                "tank_diameter": self.tank_diameter.get(),
                "liquid_height": self.liquid_height.get(),
                "impeller_type": self.impeller_type_var.get(),
                "shaft_support": self.shaft_support_var.get(),
            }
            with open(filename, 'w') as f:
                json.dump(design_data, f, indent=2)
            messagebox.showinfo("Saved", f"Design saved to {filename}")
    
    def load_design(self):
        """Load design from JSON file"""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'r') as f:
                    design_data = json.load(f)
                self.industry_var.set(design_data.get("industry", ""))
                self.tank_diameter.delete(0, tk.END)
                self.tank_diameter.insert(0, design_data.get("tank_diameter", ""))
                messagebox.showinfo("Loaded", f"Design loaded from {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not load design:\n{str(e)}")
    
    def export_report(self):
        """Export design report to text file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write("AGITATOR DESIGN REPORT\n")
                    f.write("=" * 80 + "\n\n")
                    f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                    status_text = self.design_status_text.get('1.0', tk.END)
                    f.write(status_text)
                messagebox.showinfo("Exported", f"Report exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not export report:\n{str(e)}")
    
    def show_about(self):
        """Show about dialog"""
        about_text = """Agitator Design Application v2.0
        
Professional agitator design software with:
• 19 comprehensive impeller types
• Advanced shaft design (top/bottom/dual support)
• 1st and 2nd critical speed analysis
• Complete mixing performance calculations

For chemical, wastewater, food & beverage,
pharmaceutical, and general industrial applications.

© 2024 - Professional Edition"""
        
        messagebox.showinfo("About", about_text)

    def setup_impeller_tab(self):
        impeller_container = ttk.Frame(self.impeller_frame)
        impeller_container.pack(fill='both', expand=True, padx=10, pady=10)

        ttk.Label(impeller_container, text="Impeller Selection Guide",
                 font=('Arial', 14, 'bold')).pack(pady=10)

        # Create text widget for impeller information
        self.impeller_info_text = tk.Text(impeller_container, height=30, width=120, wrap='word', font=('Courier', 10))
        self.impeller_info_text.pack(fill='both', expand=True, padx=10, pady=10)

        scroll = ttk.Scrollbar(impeller_container, command=self.impeller_info_text.yview)
        scroll.pack(side='right', fill='y')
        self.impeller_info_text.config(yscrollcommand=scroll.set)

        impeller_guide = """
═══════════════════════════════════════════════════════════════════════════════
                          IMPELLER SELECTION GUIDE
═══════════════════════════════════════════════════════════════════════════════

1. RUSHTON TURBINE (Radial Flow - Disk with 6 Flat Blades)
   ─────────────────────────────────────────────────────────────
   Applications: Gas dispersion, fast reactions, high shear mixing
   Industries: Chemical processing, fermentation, pharmaceutical
   Reynolds Number Range: Re > 10,000 (fully turbulent)
   Power Number (Np): 5.0 - 6.0
   Flow Number (Nq): 0.7 - 0.8
   
   ✓ Advantages: 
     • Excellent gas dispersion capability
     • High shear rates for breakup/emulsification
     • Well-studied, predictable performance
     
   ✗ Disadvantages: 
     • High power consumption
     • Poor top-to-bottom turnover
     • Creates compartmentalized zones

2. PITCHED BLADE TURBINE (Axial Flow - 45° Angled Blades)
   ─────────────────────────────────────────────────────────────
   Applications: Blending, heat transfer, solid suspension, mild dispersion
   Industries: General industrial, chemical, food processing, water treatment
   Reynolds Number Range: Re > 5,000
   Power Number (Np): 1.5 - 2.0 (45° pitch), 1.3 (60° pitch)
   Flow Number (Nq): 0.5 - 0.6
   
   ✓ Advantages:
     • Good bulk circulation pattern
     • Lower power than Rushton
     • Versatile for many applications
     
   ✗ Disadvantages:
     • Lower shear than Rushton
     • Less effective for gas dispersion

3. HYDROFOIL (High Efficiency Axial Flow - Curved Airfoil Blades)
   ─────────────────────────────────────────────────────────────
   Applications: Blending, solid suspension, heat transfer, low-shear mixing
   Industries: Wastewater, chemical processing, food & beverage, pulp/paper
   Reynolds Number Range: Re > 3,000
   Power Number (Np): 0.3 - 0.5
   Flow Number (Nq): 0.5 - 0.7
   
   ✓ Advantages:
     • Very energy efficient (60-70% less power vs Rushton)
     • Excellent pumping capacity
     • Gentle mixing for shear-sensitive materials
     
   ✗ Disadvantages:
     • Lower shear rates
     • More expensive than conventional impellers
     • Not ideal for gas dispersion

4. ANCHOR (Close Clearance - Wall Scraping)
   ─────────────────────────────────────────────────────────────
   Applications: High viscosity fluids, heat transfer at tank walls, scraping
   Industries: Food processing, polymer production, crystallization
   Reynolds Number Range: Re < 100 (laminar flow)
   Power Number (Np): Variable with Re (decreases as Re increases)
   
   ✓ Advantages:
     • Excellent wall scraping and heat transfer
     • Prevents wall buildup
     • Good for temperature-sensitive materials
     
   ✗ Disadvantages:
     • Poor bulk mixing efficiency
     • High initial cost
     • Limited to low speeds

5. HELICAL RIBBON (Close Clearance - Helical Screw)
   ─────────────────────────────────────────────────────────────
   Applications: Very high viscosity, non-Newtonian fluids, pastes
   Industries: Food (dough, paste), cosmetics, adhesives, sealants
   Reynolds Number Range: Re < 50 (highly laminar)
   Power Number (Np): Highly geometry dependent
   
   ✓ Advantages:
     • Best for very viscous materials (>50,000 cP)
     • Top-to-bottom circulation in laminar regime
     • Gentle mixing action
     
   ✗ Disadvantages:
     • Limited to very low speeds
     • Expensive to manufacture
     • Difficult to clean

═══════════════════════════════════════════════════════════════════════════════
                             SELECTION CRITERIA
═══════════════════════════════════════════════════════════════════════════════

VISCOSITY-BASED SELECTION:
──────────────────────────
• Low viscosity (< 50 cP):           → Rushton, Pitched Blade, Hydrofoil
• Medium viscosity (50-5,000 cP):    → Pitched Blade, Hydrofoil
• High viscosity (5,000-50,000 cP):  → Anchor, Helical Ribbon
• Very high viscosity (> 50,000 cP): → Helical Ribbon only

APPLICATION-BASED SELECTION:
────────────────────────────
• Blending/Mixing:        → Hydrofoil, Pitched Blade Turbine
• Gas Dispersion:         → Rushton Turbine
• Solid Suspension:       → Hydrofoil, Pitched Blade Turbine
• Heat Transfer (walls):  → Anchor (high visc.), Hydrofoil (low visc.)
• Emulsification:         → Rushton Turbine (high shear)
• Solids Dissolution:     → Pitched Blade, Hydrofoil

TANK DIAMETER TO IMPELLER DIAMETER RATIO (T/D):
───────────────────────────────────────────────
• Standard turbulent mixing:  T/D = 3.0 (D = T/3)
• High efficiency:             T/D = 2.5 to 3.5
• High viscosity/laminar:      T/D = 1.05 to 1.20 (close clearance)

STANDARD CONFIGURATIONS:
────────────────────────
• Single impeller:    Bottom clearance = D to T/3
• Dual impellers:     Spacing between impellers = D to 1.5D
• Multiple impellers: Use when H/T > 1.5 (tall tanks)
• Baffles:            4 baffles at T/12 width for turbulent flow

POWER PER UNIT VOLUME (Typical Ranges):
────────────────────────────────────────
• Blending (low viscosity):        0.1 - 0.3 kW/m³
• Suspension (light solids):       0.3 - 0.6 kW/m³  
• Suspension (heavy solids):       0.6 - 1.5 kW/m³
• Gas dispersion:                  0.5 - 2.0 kW/m³
• High viscosity blending:         1.0 - 5.0 kW/m³
        """

        self.impeller_info_text.insert('1.0', impeller_guide)
        self.impeller_info_text.config(state='disabled')

    def calculate_design(self):
        try:
            # Get all input values
            T = float(self.tank_diameter.get())
            H = float(self.liquid_height.get())
            D = float(self.impeller_diameter.get())
            N = float(self.rotation_speed.get()) / 60  # Convert RPM to RPS
            rho = float(self.density.get())
            mu = float(self.viscosity.get())
            num_imp = int(self.num_impellers.get())
            shaft_length = float(self.shaft_length.get())
            bearing_span = float(self.bearing_span.get())
            safety_factor = float(self.safety_factor.get())
            lateral_load = float(self.lateral_load.get())

            # Calculate Reynolds Number
            Re = (rho * N * D**2) / mu

            # Determine Power Number
            Np = self.get_power_number(self.impeller_type_var.get(), Re)

            # Calculate Power Required (W)
            P = Np * rho * (N**3) * (D**5)
            P_kW = P / 1000

            # Motor power with safety margin
            motor_power_kW = P_kW * 1.5

            # Calculate Torque
            torque = P / (2 * math.pi * N)

            # Get material properties
            allowable_shear = self.get_material_properties(self.shaft_material_var.get())
            E = self.get_youngs_modulus(self.shaft_material_var.get())  # GPa
            material_density = self.get_material_density(self.shaft_material_var.get())

            # Shaft Design based on support type
            support_type = self.shaft_support_var.get()

            # Calculate loads
            radial_thrust = 0.1 * math.sqrt(P * rho * N * D**3)  # Empirical
            impeller_weight = num_imp * rho * 9.81 * 0.05 * D**2  # N
            total_lateral_load = radial_thrust + lateral_load

            # Calculate bending moment and critical speed parameters based on support type
            if support_type == "Top Supported":
                # Cantilever beam
                M_max = total_lateral_load * shaft_length + impeller_weight * shaft_length / 2
                L_critical = shaft_length
                mode_1_factor = 0.25  # Cantilever first mode
                mode_2_factor = 6.27  # Second mode frequency ratio

            elif support_type == "Bottom Supported":
                # Simply supported beam
                impeller_location = shaft_length * 0.7
                M_max = total_lateral_load * impeller_location * (shaft_length - impeller_location) / shaft_length
                L_critical = shaft_length
                mode_1_factor = 1.0  # Simply supported
                mode_2_factor = 4.0  # Second mode ratio

            else:  # Top & Bottom Supported
                # Fixed-fixed beam
                M_max = total_lateral_load * shaft_length / 8
                L_critical = bearing_span
                mode_1_factor = 22.37  # Fixed-fixed (4.73^2)
                mode_2_factor = (7.85/4.73)  # Mode ratio

            # Combined stress analysis
            M_eq = math.sqrt(M_max**2 + torque**2)

            # Minimum shaft diameter (mm)
            d_min = ((32 * safety_factor * M_eq) / (math.pi * allowable_shear * 1e6)) ** (1/3) * 1000

            # Recommended diameter
            d_recommended = self.round_to_standard_size(d_min * 1.15)

            # Calculate stresses with recommended diameter
            d_m = d_recommended / 1000
            I = math.pi * (d_m/2)**4 / 4
            J = math.pi * (d_m/2)**4 / 2

            sigma_b = M_max * (d_m/2) / I / 1e6  # MPa
            tau_t = torque * (d_m/2) / J / 1e6  # MPa
            sigma_combined = math.sqrt(sigma_b**2 + 3*tau_t**2)

            # Deflection calculation
            if support_type == "Top Supported":
                deflection = (total_lateral_load * shaft_length**3) / (3 * E * 1e9 * I) * 1000
            elif support_type == "Bottom Supported":
                a = shaft_length * 0.7
                b = shaft_length * 0.3
                deflection = (total_lateral_load * a * b * (shaft_length**2 - a**2 - b**2)) / (6 * E * 1e9 * I * shaft_length) * 1000
            else:
                deflection = (total_lateral_load * shaft_length**3) / (192 * E * 1e9 * I) * 1000

            # Mass calculations for critical speed
            shaft_mass = material_density * math.pi * (d_m/2)**2 * shaft_length
            impeller_mass = num_imp * 50 * (D/0.5)**2
            total_mass = impeller_mass + 0.33 * shaft_mass

            # Critical Speed Calculations - 1st and 2nd modes
            if support_type == "Top Supported":
                # Cantilever - Rayleigh method
                freq_1 = (1/(2*math.pi)) * math.sqrt((3*E*1e9*I)/(total_mass * shaft_length**3))
                freq_2 = freq_1 * 6.27  # Theoretical ratio for cantilever 2nd mode

            elif support_type == "Bottom Supported":
                # Simply supported - Euler beam theory
                freq_1 = (math.pi/(2*shaft_length**2)) * math.sqrt((E*1e9*I)/total_mass)
                freq_2 = freq_1 * 4.0  # n=2 mode

            else:  # Top & Bottom
                # Fixed-fixed beam - eigenvalue method
                freq_1 = (4.73**2/(2*math.pi*L_critical**2)) * math.sqrt((E*1e9*I)/total_mass)
                freq_2 = (7.85**2/(2*math.pi*L_critical**2)) * math.sqrt((E*1e9*I)/total_mass)

            critical_speed_1_rpm = freq_1 * 60
            critical_speed_2_rpm = freq_2 * 60

            # Speed ratios
            N_rpm = N * 60
            speed_ratio_1 = N_rpm / critical_speed_1_rpm
            speed_ratio_2 = N_rpm / critical_speed_2_rpm

            # Safety margin
            if speed_ratio_1 < 0.7:
                margin_1 = (0.7 - speed_ratio_1) / 0.7 * 100
                margin_status = f"✓ Below 1st resonance zone ({margin_1:.1f}% margin)"
            elif speed_ratio_1 > 1.3:
                margin_1 = (speed_ratio_1 - 1.3) / 1.3 * 100
                margin_status = f"✓ Above 1st resonance zone ({margin_1:.1f}% margin)"
            else:
                margin_1 = 0
                margin_status = "❌ IN 1st RESONANCE ZONE - CRITICAL!"

            # Flow and mixing calculations
            Nq = self.get_flow_number(self.impeller_type_var.get())
            Q = Nq * N * D**3

            C = self.get_mixing_time_constant(self.impeller_type_var.get())
            theta_m = C * (H/T) * (T/D)**2 / N
            blend_time = 5 * theta_m

            tip_speed = math.pi * D * N

            # Update Results Display
            self.power_number_label.config(text=f"Power Number (Np): {Np:.2f}")
            self.reynolds_label.config(text=f"Reynolds Number (Re): {Re:.2e}")
            self.power_required_label.config(text=f"Power Required: {P_kW:.2f} kW")
            self.motor_power_label.config(text=f"Recommended Motor Power: {motor_power_kW:.2f} kW")

            self.shaft_support_type_label.config(text=f"Support Type: {support_type}", font=('Arial', 10, 'bold'))
            self.shaft_torque_label.config(text=f"Shaft Torque: {torque:.2f} N·m")
            self.bending_moment_label.config(text=f"Max Bending Moment: {M_max:.2f} N·m")
            self.combined_stress_label.config(text=f"Combined Stress: {sigma_combined:.1f} MPa (Allow: {allowable_shear:.0f} MPa)")
            self.min_shaft_diameter_label.config(text=f"Minimum Shaft Diameter: {d_min:.1f} mm")
            self.recommended_shaft_diameter_label.config(text=f"Recommended Shaft Diameter: {d_recommended:.0f} mm")
            self.deflection_label.config(text=f"Maximum Deflection: {deflection:.2f} mm")

            self.critical_speed_1_label.config(text=f"1st Critical Speed: {critical_speed_1_rpm:.0f} RPM")
            self.speed_ratio_1_label.config(text=f"Operating/1st Critical: {speed_ratio_1:.3f}")
            self.critical_speed_2_label.config(text=f"2nd Critical Speed: {critical_speed_2_rpm:.0f} RPM")
            self.speed_ratio_2_label.config(text=f"Operating/2nd Critical: {speed_ratio_2:.3f}")
            self.speed_margin_label.config(text=margin_status)

            self.flow_number_label.config(text=f"Flow Number (Nq): {Nq:.2f}")
            self.pumping_capacity_label.config(text=f"Pumping: {Q:.4f} m³/s ({Q*3600:.1f} m³/hr)")
            self.mixing_time_label.config(text=f"Mixing Time: {theta_m:.1f} s")
            self.blend_time_label.config(text=f"Blend Time (95%): {blend_time:.1f} s")
            self.tip_speed_label.config(text=f"Tip Speed: {tip_speed:.2f} m/s")

            # Design Status Assessment
            self.display_design_status(Re, speed_ratio_1, speed_ratio_2, tip_speed, D, T,
                                      blend_time, deflection, shaft_length, sigma_combined,
                                      allowable_shear, support_type)

            # Switch to results tab
            self.notebook.select(1)

        except ValueError as e:
            messagebox.showerror("Input Error", f"Please check your inputs:\n{str(e)}")
        except Exception as e:
            messagebox.showerror("Calculation Error", f"An error occurred:\n{str(e)}")

    def display_design_status(self, Re, speed_ratio_1, speed_ratio_2, tip_speed, D, T,
                             blend_time, deflection, shaft_length, sigma_combined,
                             allowable_shear, support_type):
        """Display comprehensive design status and recommendations"""
        self.design_status_text.config(state='normal')
        self.design_status_text.delete('1.0', tk.END)

        status = []
        status.append(f"═══ Design Analysis Report ═══\n")
        status.append(f"Calculated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        status.append(f"Industry: {self.industry_var.get()}\n")
        status.append(f"Objective: {self.mixing_objective_var.get()}\n")
        status.append(f"Shaft Support: {support_type}\n")
        status.append(f"{'═'*60}\n\n")

        # Reynolds regime
        status.append("FLOW REGIME ANALYSIS:\n")
        if Re < 10:
            status.append("⚠ LAMINAR FLOW (Re < 10) - Consider close-clearance impeller (Anchor/Ribbon)\n")
        elif Re < 100:
            status.append("⚠ TRANSITIONAL FLOW (10 < Re < 100) - Flow unstable, power may vary\n")
        elif Re < 10000:
            status.append("✓ TURBULENT FLOW (Re > 100) - Good mixing efficiency expected\n")
        else:
            status.append("✓ FULLY TURBULENT (Re > 10,000) - Excellent mixing conditions\n")
        status.append("\n")

        # Critical speed analysis
        status.append("CRITICAL SPEED ASSESSMENT:\n")
        if 0.7 <= speed_ratio_1 <= 1.3:
            status.append("❌ CRITICAL DANGER: Operating in 1st resonance zone (0.7-1.3)!\n")
            status.append("   IMMEDIATE ACTION REQUIRED:\n")
            status.append(f"   • Change speed to <{0.7*float(self.rotation_speed.get()):.0f} RPM or >{1.3*float(self.rotation_speed.get()):.0f} RPM\n")
            status.append("   • Increase shaft diameter for higher critical speed\n")
            status.append("   • Add intermediate bearing support\n")
        elif 0.7 <= speed_ratio_2 <= 1.3:
            status.append("⚠ WARNING: Near 2nd critical speed resonance zone\n")
            status.append("   Recommendations:\n")
            status.append("   • Monitor vibration during operation\n")
            status.append("   • Consider shaft stiffening or damping\n")
        elif speed_ratio_1 > 1.3:
            status.append("✓ Supercritical operation (above 1st critical)\n")
            status.append("   • Ensure smooth acceleration through resonance during startup\n")
            status.append("   • Variable frequency drive recommended\n")
        else:
            status.append("✓ Subcritical operation - Safe from resonance\n")
        status.append("\n")

        # Deflection check
        status.append("SHAFT DEFLECTION CHECK:\n")
        allowable_def = shaft_length * 1000 * 0.001
        if deflection > allowable_def:
            status.append(f"⚠ Deflection ({deflection:.2f} mm) exceeds 0.1% of length ({allowable_def:.2f} mm)\n")
            status.append("   • Consider larger shaft diameter\n")
            status.append("   • Add intermediate bearing support\n")
        else:
            status.append(f"✓ Deflection acceptable ({deflection:.2f} mm < {allowable_def:.2f} mm limit)\n")
        status.append("\n")

        # Stress check
        status.append("STRESS ANALYSIS:\n")
        stress_ratio = sigma_combined / allowable_shear
        if stress_ratio > 1.0:
            status.append(f"❌ OVERSTRESSED: {sigma_combined:.1f} MPa > {allowable_shear:.0f} MPa allowable\n")
            status.append("   • Increase shaft diameter immediately\n")
        elif stress_ratio > 0.8:
            status.append(f"⚠ High stress utilization ({stress_ratio*100:.0f}%)\n")
            status.append("   • Consider larger shaft for better safety margin\n")
        else:
            status.append(f"✓ Stress level safe ({stress_ratio*100:.0f}% of allowable)\n")
        status.append("\n")

        # Tip speed
        status.append("TIP SPEED CHECK:\n")
        if tip_speed > 10:
            status.append(f"⚠ High tip speed ({tip_speed:.2f} m/s > 10 m/s)\n")
            status.append("   • Risk of vortexing and air entrainment\n")
            status.append("   • Install baffles (4 baffles @ T/12 width recommended)\n")
        else:
            status.append(f"✓ Tip speed acceptable ({tip_speed:.2f} m/s)\n")
        status.append("\n")

        # Geometry check
        status.append("GEOMETRY VERIFICATION:\n")
        DT_ratio = D/T
        if DT_ratio < 0.25:
            status.append(f"⚠ D/T ratio low ({DT_ratio:.2f}) - Inefficient mixing\n")
            status.append("   • Consider larger impeller diameter\n")
        elif DT_ratio > 0.5:
            status.append(f"⚠ D/T ratio high ({DT_ratio:.2f}) - Excessive power\n")
            status.append("   • Consider smaller impeller or multiple impellers\n")
        else:
            status.append(f"✓ D/T ratio optimal ({DT_ratio:.2f})\n")
        status.append("\n")

        # Mixing time
        status.append("MIXING PERFORMANCE:\n")
        required_time = float(self.required_mixing_time.get())
        if blend_time > required_time:
            status.append(f"⚠ Blend time ({blend_time:.1f}s) > requirement ({required_time}s)\n")
            status.append("   Options to reduce blend time:\n")
            status.append("   • Increase rotation speed\n")
            status.append("   • Use larger impeller diameter\n")
            status.append("   • Switch to higher flow impeller (Hydrofoil)\n")
            status.append("   • Add second impeller\n")
        else:
            status.append(f"✓ Blend time ({blend_time:.1f}s) meets requirement ({required_time}s)\n")

        status_text = ''.join(status)
        self.design_status_text.insert('1.0', status_text)
        self.design_status_text.config(state='disabled')

    def get_power_number(self, impeller_type, Re):
        """Return power number based on impeller type and Reynolds number"""
        if impeller_type == "Rushton Turbine":
            if Re > 10000:
                return 5.5
            elif Re > 100:
                return 6.0 - 0.5 * math.log10(Re/100)
            else:
                return 70 / Re
        elif impeller_type == "Pitched Blade Turbine":
            if Re > 5000:
                return 1.7
            elif Re > 100:
                return 2.0 - 0.3 * math.log10(Re/100)
            else:
                return 50 / Re
        elif impeller_type == "Hydrofoil":
            if Re > 3000:
                return 0.4
            elif Re > 100:
                return 0.5 - 0.1 * math.log10(Re/100)
            else:
                return 30 / Re
        elif impeller_type == "Anchor":
            return 200 / (Re + 10)
        elif impeller_type == "Helical Ribbon":
            return 300 / (Re + 10)
        return 2.0

    def get_flow_number(self, impeller_type):
        """Return flow number for impeller type"""
        flow_numbers = {
            "Rushton Turbine": 0.75,
            "Pitched Blade Turbine": 0.55,
            "Hydrofoil": 0.65,
            "Anchor": 0.3,
            "Helical Ribbon": 0.25
        }
        return flow_numbers.get(impeller_type, 0.5)

    def get_mixing_time_constant(self, impeller_type):
        """Return mixing time constant for impeller type"""
        constants = {
            "Rushton Turbine": 4.5,
            "Pitched Blade Turbine": 5.0,
            "Hydrofoil": 4.0,
            "Anchor": 8.0,
            "Helical Ribbon": 10.0
        }
        return constants.get(impeller_type, 5.0)

    def get_material_properties(self, material):
        """Return allowable shear stress in MPa"""
        properties = {
            "Carbon Steel": 60,
            "Stainless Steel 304": 85,
            "Stainless Steel 316": 90,
            "Alloy Steel": 100
        }
        return properties.get(material, 80)

    def get_youngs_modulus(self, material):
        """Return Young's modulus in GPa"""
        moduli = {
            "Carbon Steel": 200,
            "Stainless Steel 304": 193,
            "Stainless Steel 316": 193,
            "Alloy Steel": 205
        }
        return moduli.get(material, 200)

    def get_material_density(self, material):
        """Return material density in kg/m³"""
        densities = {
            "Carbon Steel": 7850,
            "Stainless Steel 304": 8000,
            "Stainless Steel 316": 8000,
            "Alloy Steel": 7850
        }
        return densities.get(material, 7850)

    def round_to_standard_size(self, diameter):
        """Round diameter up to nearest standard shaft size in mm"""
        standard_sizes = [20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100,
                         110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 220, 240, 260, 280, 300]
        for size in standard_sizes:
            if size >= diameter:
                return size
        return math.ceil(diameter / 10) * 10

    def reset_inputs(self):
        """Reset all input fields to default values"""
        if messagebox.askyesno("Reset", "Reset all inputs to default values?"):
            # Reset all entry fields
            self.tank_diameter.delete(0, tk.END)
            self.tank_diameter.insert(0, "2.0")
            self.liquid_height.delete(0, tk.END)
            self.liquid_height.insert(0, "2.0")
            self.density.delete(0, tk.END)
            self.density.insert(0, "1000")
            self.viscosity.delete(0, tk.END)
            self.viscosity.insert(0, "0.001")
            self.surface_tension.delete(0, tk.END)
            self.surface_tension.insert(0, "0.072")
            self.required_mixing_time.delete(0, tk.END)
            self.required_mixing_time.insert(0, "60")
            self.operating_temp.delete(0, tk.END)
            self.operating_temp.insert(0, "25")
            self.impeller_diameter.delete(0, tk.END)
            self.impeller_diameter.insert(0, "0.67")
            self.num_impellers.delete(0, tk.END)
            self.num_impellers.insert(0, "1")
            self.impeller_clearance.delete(0, tk.END)
            self.impeller_clearance.insert(0, "0.5")
            self.rotation_speed.delete(0, tk.END)
            self.rotation_speed.insert(0, "100")
            self.shaft_length.delete(0, tk.END)
            self.shaft_length.insert(0, "2.5")
            self.bearing_span.delete(0, tk.END)
            self.bearing_span.insert(0, "0.5")
            self.safety_factor.delete(0, tk.END)
            self.safety_factor.insert(0, "2.5")
            self.lateral_load.delete(0, tk.END)
            self.lateral_load.insert(0, "0")

    def save_design(self):
        """Save current design to JSON file"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            if filename:
                design_data = {
                    "industry": self.industry_var.get(),
                    "tank_diameter": self.tank_diameter.get(),
                    "liquid_height": self.liquid_height.get(),
                    "tank_bottom": self.tank_bottom_var.get(),
                    "density": self.density.get(),
                    "viscosity": self.viscosity.get(),
                    "surface_tension": self.surface_tension.get(),
                    "mixing_objective": self.mixing_objective_var.get(),
                    "required_mixing_time": self.required_mixing_time.get(),
                    "operating_temp": self.operating_temp.get(),
                    "impeller_type": self.impeller_type_var.get(),
                    "impeller_diameter": self.impeller_diameter.get(),
                    "num_impellers": self.num_impellers.get(),
                    "impeller_clearance": self.impeller_clearance.get(),
                    "rotation_speed": self.rotation_speed.get(),
                    "shaft_material": self.shaft_material_var.get(),
                    "shaft_support": self.shaft_support_var.get(),
                    "shaft_length": self.shaft_length.get(),
                    "bearing_span": self.bearing_span.get(),
                    "safety_factor": self.safety_factor.get(),
                    "lateral_load": self.lateral_load.get()
                }
                with open(filename, 'w') as f:
                    json.dump(design_data, f, indent=4)
                messagebox.showinfo("Success", "Design saved successfully!")
        except Exception as e:
            messagebox.showerror("Save Error", f"Could not save file:\n{str(e)}")

    def load_design(self):
        """Load design from JSON file"""
        try:
            filename = filedialog.askopenfilename(
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            if filename:
                with open(filename, 'r') as f:
                    design_data = json.load(f)

                # Load data into fields
                self.industry_var.set(design_data.get("industry", "Chemical Processing"))
                self.tank_diameter.delete(0, tk.END)
                self.tank_diameter.insert(0, design_data.get("tank_diameter", "2.0"))
                self.liquid_height.delete(0, tk.END)
                self.liquid_height.insert(0, design_data.get("liquid_height", "2.0"))
                self.tank_bottom_var.set(design_data.get("tank_bottom", "Flat"))
                self.density.delete(0, tk.END)
                self.density.insert(0, design_data.get("density", "1000"))
                self.viscosity.delete(0, tk.END)
                self.viscosity.insert(0, design_data.get("viscosity", "0.001"))
                self.surface_tension.delete(0, tk.END)
                self.surface_tension.insert(0, design_data.get("surface_tension", "0.072"))
                self.mixing_objective_var.set(design_data.get("mixing_objective", "Blending"))
                self.required_mixing_time.delete(0, tk.END)
                self.required_mixing_time.insert(0, design_data.get("required_mixing_time", "60"))
                self.operating_temp.delete(0, tk.END)
                self.operating_temp.insert(0, design_data.get("operating_temp", "25"))
                self.impeller_type_var.set(design_data.get("impeller_type", "Rushton Turbine"))
                self.impeller_diameter.delete(0, tk.END)
                self.impeller_diameter.insert(0, design_data.get("impeller_diameter", "0.67"))
                self.num_impellers.delete(0, tk.END)
                self.num_impellers.insert(0, design_data.get("num_impellers", "1"))
                self.impeller_clearance.delete(0, tk.END)
                self.impeller_clearance.insert(0, design_data.get("impeller_clearance", "0.5"))
                self.rotation_speed.delete(0, tk.END)
                self.rotation_speed.insert(0, design_data.get("rotation_speed", "100"))
                self.shaft_material_var.set(design_data.get("shaft_material", "Stainless Steel 316"))
                self.shaft_support_var.set(design_data.get("shaft_support", "Top Supported"))
                self.shaft_length.delete(0, tk.END)
                self.shaft_length.insert(0, design_data.get("shaft_length", "2.5"))
                self.bearing_span.delete(0, tk.END)
                self.bearing_span.insert(0, design_data.get("bearing_span", "0.5"))
                self.safety_factor.delete(0, tk.END)
                self.safety_factor.insert(0, design_data.get("safety_factor", "2.5"))
                self.lateral_load.delete(0, tk.END)
                self.lateral_load.insert(0, design_data.get("lateral_load", "0"))

                messagebox.showinfo("Success", "Design loaded successfully!")
        except Exception as e:
            messagebox.showerror("Load Error", f"Could not load file:\n{str(e)}")

    def export_report(self):
        """Export design report to text file"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            if filename:
                with open(filename, 'w') as f:
                    f.write("═══════════════════════════════════════════════════════════════\n")
                    f.write("           AGITATOR DESIGN CALCULATION REPORT\n")
                    f.write("═══════════════════════════════════════════════════════════════\n\n")
                    f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"Industry: {self.industry_var.get()}\n")
                    f.write(f"Application: {self.mixing_objective_var.get()}\n\n")

                    f.write("INPUT PARAMETERS:\n")
                    f.write("-" * 60 + "\n")
                    f.write(f"Tank Diameter: {self.tank_diameter.get()} m\n")
                    f.write(f"Liquid Height: {self.liquid_height.get()} m\n")
                    f.write(f"Fluid Density: {self.density.get()} kg/m³\n")
                    f.write(f"Viscosity: {self.viscosity.get()} Pa·s\n")
                    f.write(f"Impeller Type: {self.impeller_type_var.get()}\n")
                    f.write(f"Impeller Diameter: {self.impeller_diameter.get()} m\n")
                    f.write(f"Rotation Speed: {self.rotation_speed.get()} RPM\n")
                    f.write(f"Shaft Material: {self.shaft_material_var.get()}\n")
                    f.write(f"Shaft Support: {self.shaft_support_var.get()}\n")
                    f.write(f"Shaft Length: {self.shaft_length.get()} m\n\n")

                    f.write("RESULTS:\n")
                    f.write("-" * 60 + "\n")
                    f.write(f"{self.power_number_label.cget('text')}\n")
                    f.write(f"{self.reynolds_label.cget('text')}\n")
                    f.write(f"{self.power_required_label.cget('text')}\n")
                    f.write(f"{self.motor_power_label.cget('text')}\n\n")

                    f.write("SHAFT DESIGN:\n")
                    f.write("-" * 60 + "\n")
                    f.write(f"{self.shaft_torque_label.cget('text')}\n")
                    f.write(f"{self.bending_moment_label.cget('text')}\n")
                    f.write(f"{self.combined_stress_label.cget('text')}\n")
                    f.write(f"{self.recommended_shaft_diameter_label.cget('text')}\n")
                    f.write(f"{self.deflection_label.cget('text')}\n\n")

                    f.write("CRITICAL SPEED ANALYSIS:\n")
                    f.write("-" * 60 + "\n")
                    f.write(f"{self.critical_speed_1_label.cget('text')}\n")
                    f.write(f"{self.speed_ratio_1_label.cget('text')}\n")
                    f.write(f"{self.critical_speed_2_label.cget('text')}\n")
                    f.write(f"{self.speed_ratio_2_label.cget('text')}\n")
                    f.write(f"{self.speed_margin_label.cget('text')}\n\n")

                    f.write("MIXING PERFORMANCE:\n")
                    f.write("-" * 60 + "\n")
                    f.write(f"{self.blend_time_label.cget('text')}\n")
                    f.write(f"{self.pumping_capacity_label.cget('text')}\n")
                    f.write(f"{self.tip_speed_label.cget('text')}\n\n")

                    f.write("DESIGN STATUS:\n")
                    f.write("-" * 60 + "\n")
                    f.write(self.design_status_text.get('1.0', tk.END))

                messagebox.showinfo("Success", "Report exported successfully!")
        except Exception as e:
            messagebox.showerror("Export Error", f"Could not export report:\n{str(e)}")

    def show_about(self):
        """Show about dialog"""
        about_text = """
Agitator Design Application v2.0
Professional Edition

Features:
• Power requirement calculations
• Comprehensive shaft design
• 1st and 2nd critical speed analysis
• Top, bottom, and dual support configurations
• Multiple impeller types
• Multiple industry applications

Designed for:
• Chemical Processing
• Wastewater Treatment
• Food & Beverage
• General Industrial Mixing

Developed with Tusharr
© 2024
        """
        messagebox.showinfo("About", about_text)

    def setup_cfd_tab(self):
        """Setup CFD Analysis tab"""
        ttk.Label(self.cfd_frame, text="CFD Analysis - Calculate design first to populate",
                 font=('Arial', 12)).pack(pady=20)
        messagebox.showinfo("CFD Tab", "CFD tab created - will be populated after calculations")

    def setup_cost_tab(self):
        """Setup Cost Estimation tab"""
        ttk.Label(self.cost_frame, text="Cost Estimation - Calculate design first to populate",
                 font=('Arial', 12)).pack(pady=20)
        messagebox.showinfo("Cost Tab", "Cost tab created - will be populated after calculations")

def main():
    root = tk.Tk()
    app = AgitatorDesigner(root)
    root.mainloop()

if __name__ == "__main__":
    main()