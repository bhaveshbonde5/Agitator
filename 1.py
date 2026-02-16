"""
═══════════════════════════════════════════════════════════════
        PROFESSIONAL AGITATOR DESIGN SUITE v4.0 - FULL
═══════════════════════════════════════════════════════════════
Author: Claude AI / Gemini Refined
Version: 4.0 Production (Fixed)
Features: Mechanical, CFD, Costing, ASME Jacket Design
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import math
import json
from datetime import datetime
import os

# ═══════════════════════════════════════════════════════════════
# CALCULATION ENGINE - Core Engineering Calculations
# ═══════════════════════════════════════════════════════════════

class CalculationEngine:
    """Core engineering calculations for agitator design"""
    
    @staticmethod
    def reynolds_number(density, rotation_speed_rps, diameter, viscosity):
        """Calculate Reynolds number"""
        return (density * rotation_speed_rps * diameter**2) / viscosity
    
    @staticmethod
    def power_number(impeller_type, Re):
        """Get power number based on impeller type and Reynolds number"""
        power_numbers = {
            "Rushton Turbine": lambda r: 5.5 if r > 10000 else (6.0 - 0.5 * math.log10(r/100) if r > 100 else 70/r),
            "Pitched Blade Turbine": lambda r: 1.7 if r > 5000 else (2.0 - 0.3 * math.log10(r/100) if r > 100 else 50/r),
            "Hydrofoil": lambda r: 0.4 if r > 3000 else (0.5 - 0.1 * math.log10(r/100) if r > 100 else 30/r),
            "Propeller": lambda r: 0.32 if r > 5000 else (0.4 - 0.08 * math.log10(r/100) if r > 100 else 40/r),
            "Anchor": lambda r: 200 / (r + 10),
            "Helical Ribbon": lambda r: 300 / (r + 10)
        }
        return power_numbers.get(impeller_type, lambda r: 2.0)(Re)
    
    @staticmethod
    def power_required(Np, density, N_rps, diameter):
        """Calculate power in Watts"""
        return Np * density * (N_rps**3) * (diameter**5)
    
    @staticmethod
    def flow_number(impeller_type):
        """Flow number for different impellers"""
        flow_numbers = {
            "Rushton Turbine": 0.75,
            "Pitched Blade Turbine": 0.55,
            "Hydrofoil": 0.65,
            "Propeller": 0.60,
            "Anchor": 0.30,
            "Helical Ribbon": 0.25
        }
        return flow_numbers.get(impeller_type, 0.5)
    
    @staticmethod
    def mixing_time_constant(impeller_type):
        """Mixing time constant"""
        constants = {
            "Rushton Turbine": 4.5,
            "Pitched Blade Turbine": 5.0,
            "Hydrofoil": 4.0,
            "Propeller": 4.2,
            "Anchor": 8.0,
            "Helical Ribbon": 10.0
        }
        return constants.get(impeller_type, 5.0)
    
    @staticmethod
    def critical_speed_calculation(support_type, E_GPa, I_m4, mass_kg, length_m):
        """Calculate 1st and 2nd critical speeds based on support type"""
        E = E_GPa * 1e9  # Convert GPa to Pa
        I = I_m4         # Corrected variable reference
        
        # Avoid math errors for empty/zero inputs
        if mass_kg <= 0 or length_m <= 0: return 0, 0

        if support_type == "Top Supported":  # Cantilever
            freq_1 = (1/(2*math.pi)) * math.sqrt((3*E*I)/(mass_kg * length_m**3))
            freq_2 = freq_1 * 6.27
        elif support_type == "Bottom Supported":  # Simply supported
            freq_1 = (math.pi/(2*length_m**2)) * math.sqrt((E*I)/mass_kg)
            freq_2 = freq_1 * 4.0
        else:  # Top & Bottom Supported (Fixed-fixed)
            freq_1 = (4.73**2/(2*math.pi*length_m**2)) * math.sqrt((E*I)/mass_kg)
            freq_2 = (7.85**2/(2*math.pi*length_m**2)) * math.sqrt((E*I)/mass_kg)
        
        return freq_1 * 60, freq_2 * 60  # Convert to RPM
    
    @staticmethod
    def shaft_diameter_calculation(torque, bending_moment, allowable_stress_MPa, safety_factor):
        """Calculate minimum shaft diameter from combined loading"""
        M_eq = math.sqrt(bending_moment**2 + torque**2)
        # Minimum diameter from combined stress (meters)
        d_min = ((32 * safety_factor * M_eq) / (math.pi * allowable_stress_MPa * 1e6)) ** (1/3)
        return d_min * 1000  # Convert to mm
    
    @staticmethod
    def material_properties(material):
        """Get material properties"""
        properties = {
            "Carbon Steel": {"stress": 60, "E": 200, "density": 7850},
            "SS 304": {"stress": 85, "E": 193, "density": 8000},
            "SS 316": {"stress": 90, "E": 193, "density": 8000},
            "SS 316L": {"stress": 85, "E": 193, "density": 8000},
            "Alloy Steel": {"stress": 100, "E": 205, "density": 7850}
        }
        return properties.get(material, {"stress": 80, "E": 200, "density": 7850})
    
    @staticmethod
    def standard_shaft_size(diameter_mm):
        """Round up to standard shaft size"""
        standard_sizes = [20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100,
                         110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 220, 240, 260, 280, 300]
        for size in standard_sizes:
            if size >= diameter_mm:
                return size
        return math.ceil(diameter_mm / 10) * 10

# ═══════════════════════════════════════════════════════════════
# CFD ANALYSIS MODULE
# ═══════════════════════════════════════════════════════════════

class CFDAnalyzer:
    """CFD analysis preparation and recommendations"""
    
    @staticmethod
    def estimate_mesh_cells(tank_diameter, impeller_diameter, mesh_quality):
        volume = math.pi * (tank_diameter/2)**2 * tank_diameter
        cells_per_m3 = {"Coarse": 50000, "Medium": 100000, "Fine": 250000, "Very Fine": 500000}
        base_density = cells_per_m3.get(mesh_quality, 100000)
        
        impeller_volume = math.pi * (impeller_diameter/2)**2 * (impeller_diameter/4)
        impeller_cells = int(impeller_volume * base_density * 5)
        bulk_cells = int((volume - impeller_volume) * base_density)
        
        return {"total": impeller_cells + bulk_cells, "impeller_zone": impeller_cells, "bulk_zone": bulk_cells, "quality": mesh_quality}

    @staticmethod
    def turbulence_model_recommendation(Re):
        if Re < 2300:
            return {"primary": "Laminar", "reason": f"Re = {Re:.0f} < 2,300", "alternatives": ["None"]}
        elif Re < 10000:
            return {"primary": "k-ε Realizable", "reason": f"Re = {Re:.0f} (Transitional)", "alternatives": ["k-ω SST"]}
        else:
            return {"primary": "k-ε Standard", "reason": f"Re = {Re:.0f} (Turbulent)", "alternatives": ["k-ω SST", "RSM"]}

    @staticmethod
    def time_step_calculation(rpm, steps_per_revolution=360):
        rps = rpm / 60
        period = 1 / rps
        time_step = period / steps_per_revolution
        return {"time_step_s": time_step, "period_s": period, "steps_per_rev": steps_per_revolution, 
                "total_time_10rev": period * 10, "total_steps_10rev": steps_per_revolution * 10}

# ═══════════════════════════════════════════════════════════════
# COST ESTIMATION MODULE
# ═══════════════════════════════════════════════════════════════

class CostEstimator:
    def __init__(self):
        self.database = {
            "materials_per_kg": {"Carbon Steel": 2.5, "SS 304": 8.0, "SS 316": 12.0, "SS 316L": 13.0, "Alloy Steel": 6.0},
            "motors_usd": {0.5: 250, 1: 400, 2: 650, 5: 1200, 10: 2200, 20: 3800, 50: 8500, 100: 16000},
            "labor_per_hour": {"Machining": 75.0, "Welding": 65.0, "Assembly": 50.0, "Testing": 80.0, "Engineering": 120.0}
        }
    
    def estimate_total_project_cost(self, design_params):
        # Basic cost estimation logic
        motor_size = self.find_motor(design_params["motor_power_kw"])
        motor_cost = self.database["motors_usd"].get(motor_size, 2000)
        
        shaft_cost = design_params["shaft_diameter_mm"] * design_params["shaft_length_m"] * 5
        
        breakdown = {
            "Motor": motor_cost,
            "Shaft Material & Machining": shaft_cost,
            "Impeller Fabrication": 1200.0,
            "Engineering & Testing": 2000.0,
            "Miscellaneous": 500.0
        }
        total = sum(breakdown.values())
        return {"breakdown": breakdown, "total": total, "motor_size_kw": motor_size}

    def find_motor(self, kw):
        sizes = sorted(self.database["motors_usd"].keys())
        for s in sizes:
            if s >= kw: return s
        return sizes[-1]

# ═══════════════════════════════════════════════════════════════
# JACKET DESIGN MODULE (ASME VIII)
# ═══════════════════════════════════════════════════════════════

class JacketDesigner:
    @staticmethod
    def limpet_coil_thickness(jacket_pressure_bar, coil_diameter_mm, material, corrosion_allowance_mm=3.0):
        P = jacket_pressure_bar * 0.1  # MPa
        R = coil_diameter_mm / 2
        S = 138 # MPa (typical SS allowable stress)
        t_p = (P * R) / (S * 0.85 - 0.6 * P)
        t_total = t_p + corrosion_allowance_mm
        return {"pressure_thickness_mm": t_p, "total_thickness_mm": t_total, "recommended_thickness_mm": max(t_total, 3.0)}

# ═══════════════════════════════════════════════════════════════
# MAIN UI APPLICATION
# ═══════════════════════════════════════════════════════════════

class AgitatorProfessional:
    def __init__(self, root):
        self.root = root
        self.root.title("Professional Agitator Design Suite v4.0 - FULL PRODUCTION")
        self.root.geometry("1400x850")
        
        self.calc = CalculationEngine()
        self.cfd = CFDAnalyzer()
        self.cost = CostEstimator()
        self.jacket = JacketDesigner()
        self.results = {}

        self.create_ui()

    def create_ui(self):
        # Notebook for tabs
        self.nb = ttk.Notebook(self.root)
        self.nb.pack(fill='both', expand=True, padx=5, pady=5)

        self.tab_input = ttk.Frame(self.nb)
        self.tab_results = ttk.Frame(self.nb)
        self.tab_cfd = ttk.Frame(self.nb)
        self.tab_cost = ttk.Frame(self.nb)
        self.tab_jacket = ttk.Frame(self.nb)

        self.nb.add(self.tab_input, text="⚙️ Design Input")
        self.nb.add(self.tab_results, text="📊 Results")
        self.nb.add(self.tab_cfd, text="🌊 CFD Setup")
        self.nb.add(self.tab_cost, text="💰 Costing")
        self.nb.add(self.tab_jacket, text="🔥 Jacket")

        self.build_input_tab()
        self.build_text_tab(self.tab_results, "results_text")
        self.build_text_tab(self.tab_cfd, "cfd_text")
        self.build_text_tab(self.tab_cost, "cost_text")
        self.build_text_tab(self.tab_jacket, "jacket_text")

    def build_input_tab(self):
        frame = ttk.Frame(self.tab_input, padding=20)
        frame.pack(fill='both')

        # Input Grid
        inputs = [
            ("Tank Diameter (m)", "tank_d", "2.0"),
            ("Liquid Height (m)", "liquid_h", "2.0"),
            ("Density (kg/m³)", "density", "1000"),
            ("Viscosity (Pa·s)", "viscosity", "0.001"),
            ("Impeller Diam (m)", "imp_d", "0.67"),
            ("RPM", "rpm", "100"),
            ("Shaft Length (m)", "shaft_len", "2.5")
        ]

        self.entry_widgets = {}
        for i, (label, key, default) in enumerate(inputs):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky='w', pady=5)
            e = ttk.Entry(frame, width=15)
            e.insert(0, default)
            e.grid(row=i, column=1, pady=5, padx=10)
            self.entry_widgets[key] = e

        ttk.Label(frame, text="Impeller Type").grid(row=0, column=2, padx=20)
        self.imp_type = ttk.Combobox(frame, values=["Rushton Turbine", "Pitched Blade Turbine", "Hydrofoil", "Propeller", "Anchor"])
        self.imp_type.set("Rushton Turbine")
        self.imp_type.grid(row=0, column=3)

        ttk.Label(frame, text="Shaft Material").grid(row=1, column=2, padx=20)
        self.shaft_mat = ttk.Combobox(frame, values=["SS 316", "SS 304", "Carbon Steel", "Alloy Steel"])
        self.shaft_mat.set("SS 316")
        self.shaft_mat.grid(row=1, column=3)

        ttk.Button(frame, text="RUN COMPLETE DESIGN", command=self.calculate_all).grid(row=8, column=0, columnspan=4, pady=30, ipady=10)

    def build_text_tab(self, parent, attr_name):
        txt = scrolledtext.ScrolledText(parent, font=('Courier', 11))
        txt.pack(fill='both', expand=True, padx=10, pady=10)
        setattr(self, attr_name, txt)

    def calculate_all(self):
        try:
            # 1. Fetch Data
            d = {k: float(v.get()) for k, v in self.entry_widgets.items()}
            mat_props = self.calc.material_properties(self.shaft_mat.get())
            
            # 2. Hydraulic Calcs
            N_rps = d['rpm'] / 60
            Re = self.calc.reynolds_number(d['density'], N_rps, d['imp_d'], d['viscosity'])
            Np = self.calc.power_number(self.imp_type.get(), Re)
            P_w = self.calc.power_required(Np, d['density'], N_rps, d['imp_d'])
            torque = P_w / (2 * math.pi * N_rps)
            
            # 3. Mechanical Calcs
            force = 0.1 * (torque / (d['imp_d']/2)) # Hydraulic Force Approx
            bending = force * d['shaft_len']
            d_min = self.calc.shaft_diameter_calculation(torque, bending, mat_props['stress'], 2.5)
            d_rec = self.calc.standard_shaft_size(d_min)
            
            # 4. Critical Speed (FIXED Logic)
            d_m = d_rec / 1000
            I_m4 = (math.pi * d_m**4) / 64
            # Effective mass = Impeller (est 50kg) + 33% Shaft mass
            shaft_m = mat_props['density'] * (math.pi * (d_m/2)**2) * d['shaft_len']
            mass_total = 50 + (shaft_m * 0.33)
            
            crit1, crit2 = self.calc.critical_speed_calculation("Top Supported", mat_props['E'], I_m4, mass_total, d['shaft_len'])
            
            # 5. Populate Tabs
            self.update_results_tab(Re, Np, P_w, d_rec, crit1, d['rpm'])
            self.update_cfd_tab(d, Re)
            self.update_cost_tab(d_rec, d['shaft_len'], P_w/1000)
            self.update_jacket_tab(d['tank_d'])
            
            self.nb.select(1) # Switch to results
            
        except Exception as e:
            messagebox.showerror("Error", f"Calculation Failed: {str(e)}")

    def update_results_tab(self, Re, Np, P_w, d_rec, crit1, rpm):
        ratio = rpm / crit1 if crit1 > 0 else 0
        safety = "✓ SAFE" if (ratio < 0.7 or ratio > 1.3) else "⚠ RESONANCE WARNING"
        
        res = f"""
╔════════════════════════════════════════════════════════════════════════╗
║                   AGITATOR MECHANICAL DESIGN SUMMARY                   ║
╚════════════════════════════════════════════════════════════════════════╝

POWER ANALYSIS
{'='*60}
Reynolds Number:        {Re:,.0f}
Power Number (Np):      {Np:.3f}
Power Required:         {P_w/1000:.3f} kW
Recommended Motor:      {self.cost.find_motor(P_w/1000*1.5)} kW

SHAFT ANALYSIS
{'='*60}
Recommended Diameter:   {d_rec} mm
1st Critical Speed:     {crit1:.0f} RPM
Operating Ratio:        {ratio:.2f}
Design Status:          {safety}

MIXING PERFORMANCE
{'='*60}
Tip Speed:              {math.pi * float(self.entry_widgets['imp_d'].get()) * (rpm/60):.2f} m/s
Flow Number (Nq):       {self.calc.flow_number(self.imp_type.get())}
"""
        self.results_text.delete('1.0', tk.END)
        self.results_text.insert('1.0', res)

    def update_cfd_tab(self, d, Re):
        mesh = self.cfd.estimate_mesh_cells(d['tank_d'], d['imp_d'], "Medium")
        turb = self.cfd.turbulence_model_recommendation(Re)
        
        res = f"""
╔════════════════════════════════════════════════════════════════════════╗
║                        CFD SIMULATION PARAMETERS                       ║
╚════════════════════════════════════════════════════════════════════════╝

MESH ESTIMATION
{'='*60}
Total Cells:            {mesh['total']:,}
Impeller Zone:          {mesh['impeller_zone']:,}
Bulk Zone:              {mesh['bulk_zone']:,}

SOLVER SETTINGS
{'='*60}
Turbulence Model:       {turb['primary']}
Reason:                 {turb['reason']}
Time Step (Transient):  {self.cfd.time_step_calculation(d['rpm'])['time_step_s']:.6f} s
"""
        self.cfd_text.delete('1.0', tk.END)
        self.cfd_text.insert('1.0', res)

    def update_cost_tab(self, d_rec, s_len, p_kw):
        params = {"shaft_diameter_mm": d_rec, "shaft_length_m": s_len, "motor_power_kw": p_kw}
        data = self.cost.estimate_total_project_cost(params)
        
        res = f"""
╔════════════════════════════════════════════════════════════════════════╗
║                        PROJECT COST ESTIMATION                         ║
╚════════════════════════════════════════════════════════════════════════╝

BREAKDOWN
{'='*60}
"""
        for item, price in data['breakdown'].items():
            res += f"{item:.<40} ${price:>10,.2f}\n"
        
        res += f"{'='*60}\nTOTAL ESTIMATED COST:        ${data['total']:,.2f}"
        
        self.cost_text.delete('1.0', tk.END)
        self.cost_text.insert('1.0', res)

    def update_jacket_tab(self, tank_d):
        limpet = self.jacket.limpet_coil_thickness(6.0, 100, "SS 316")
        
        res = f"""
╔════════════════════════════════════════════════════════════════════════╗
║                      ASME VIII JACKET DESIGN                           ║
╚════════════════════════════════════════════════════════════════════════╝

LIMPET COIL (Half-Pipe)
{'='*60}
Design Pressure:        6.0 bar
Coil Size:              100 mm
Pressure Thickness:     {limpet['pressure_thickness_mm']:.2f} mm
Corrosion Allowance:    3.00 mm
RECOMMENDED THICKNESS:  {limpet['recommended_thickness_mm']:.2f} mm
"""
        self.jacket_text.delete('1.0', tk.END)
        self.jacket_text.insert('1.0', res)

if __name__ == "__main__":
    root = tk.Tk()
    app = AgitatorProfessional(root)
    root.mainloop()