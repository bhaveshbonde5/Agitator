"""
Cost Estimation Module for Agitator Design
Includes material costs, bought-out items, and fabrication costs
"""

import json
import os

class CostEstimator:
    def __init__(self):
        # Default material costs (USD per kg)
        self.material_costs = {
            "Carbon Steel": 2.5,
            "Stainless Steel 304": 8.0,
            "Stainless Steel 316": 12.0,
            "Alloy Steel": 6.0
        }
        
        # Impeller material costs (USD per kg)
        self.impeller_material_costs = {
            "Carbon Steel": 2.5,
            "Stainless Steel 304": 8.0,
            "Stainless Steel 316": 12.0,
            "Cast Iron": 1.8,
            "Bronze": 15.0
        }
        
        # Fabrication costs (USD per hour)
        self.fabrication_rates = {
            "Machining": 75.0,
            "Welding": 65.0,
            "Assembly": 50.0,
            "Testing": 80.0,
            "Engineering": 120.0
        }
        
        # Bought-out components (USD)
        self.bought_out_costs = {
            "Motor": {
                "0.5_kW": 250,
                "1_kW": 400,
                "2_kW": 650,
                "5_kW": 1200,
                "10_kW": 2200,
                "15_kW": 3000,
                "20_kW": 3800,
                "30_kW": 5500,
                "50_kW": 8500,
                "75_kW": 12000,
                "100_kW": 16000
            },
            "Gearbox": {
                "5:1": 800,
                "10:1": 1200,
                "20:1": 1800,
                "30:1": 2400,
                "40:1": 3000,
                "50:1": 3600
            },
            "Mechanical_Seal": {
                "Standard": 450,
                "Cartridge": 850,
                "Double": 1600,
                "Dry_Gas": 3500
            },
            "Bearings": {
                "Small": 150,
                "Medium": 350,
                "Large": 650,
                "Extra_Large": 1200
            },
            "Coupling": {
                "Rigid": 200,
                "Flexible": 350,
                "Fluid": 800
            },
            "Support_Structure": {
                "Light": 500,
                "Medium": 1200,
                "Heavy": 2500
            },
            "Baffles_Set": {
                "Standard_4": 400,
                "Heavy_Duty_4": 650
            }
        }
        
    def calculate_shaft_cost(self, diameter_mm, length_m, material="Stainless Steel 316"):
        """Calculate shaft material and fabrication cost"""
        # Volume calculation
        radius_m = (diameter_mm / 1000) / 2
        volume_m3 = 3.14159 * radius_m**2 * length_m
        
        # Material density (kg/m³)
        density = 7850  # Steel average
        mass_kg = volume_m3 * density
        
        # Material cost
        material_unit_cost = self.material_costs.get(material, 10.0)
        material_cost = mass_kg * material_unit_cost
        
        # Machining cost (based on diameter and length)
        machining_hours = 2 + (diameter_mm / 50) + (length_m * 2)
        machining_cost = machining_hours * self.fabrication_rates["Machining"]
        
        return {
            "mass_kg": round(mass_kg, 2),
            "material_cost": round(material_cost, 2),
            "machining_cost": round(machining_cost, 2),
            "total_shaft_cost": round(material_cost + machining_cost, 2)
        }
        
    def calculate_impeller_cost(self, impeller_type, diameter_m, material="Stainless Steel 316"):
        """Calculate impeller cost"""
        # Estimate impeller mass based on type and diameter
        if impeller_type == "Rushton Turbine":
            mass_kg = 8 * (diameter_m ** 2)
            fabrication_complexity = 1.3
        elif impeller_type == "Pitched Blade Turbine":
            mass_kg = 6 * (diameter_m ** 2)
            fabrication_complexity = 1.1
        elif impeller_type == "Hydrofoil":
            mass_kg = 5 * (diameter_m ** 2)
            fabrication_complexity = 1.8
        elif impeller_type == "Anchor":
            mass_kg = 15 * (diameter_m ** 2)
            fabrication_complexity = 1.5
        else:  # Helical Ribbon
            mass_kg = 12 * (diameter_m ** 2)
            fabrication_complexity = 2.0
            
        # Material cost
        material_unit_cost = self.impeller_material_costs.get(material, 10.0)
        material_cost = mass_kg * material_unit_cost
        
        # Fabrication cost
        base_fab_hours = 8 + (diameter_m * 10)
        fabrication_hours = base_fab_hours * fabrication_complexity
        fabrication_cost = (fabrication_hours * 0.6 * self.fabrication_rates["Machining"] + 
                           fabrication_hours * 0.4 * self.fabrication_rates["Welding"])
        
        return {
            "mass_kg": round(mass_kg, 2),
            "material_cost": round(material_cost, 2),
            "fabrication_cost": round(fabrication_cost, 2),
            "total_impeller_cost": round(material_cost + fabrication_cost, 2)
        }
        
    def select_motor_cost(self, required_power_kw):
        """Select appropriate motor and return cost"""
        # Find next standard motor size
        motor_sizes = [0.5, 1, 2, 5, 10, 15, 20, 30, 50, 75, 100]
        selected_size = None
        
        for size in motor_sizes:
            if size >= required_power_kw:
                selected_size = size
                break
                
        if selected_size is None:
            selected_size = 100
            
        # Get cost
        key = f"{selected_size}_kW"
        cost = self.bought_out_costs["Motor"].get(key, 20000)
        
        return {
            "motor_size_kw": selected_size,
            "motor_cost": cost
        }
        
    def estimate_total_cost(self, design_params, bought_out_selections):
        """Calculate total project cost"""
        costs = {}
        
        # Shaft cost
        shaft_cost_data = self.calculate_shaft_cost(
            design_params["shaft_diameter_mm"],
            design_params["shaft_length_m"],
            design_params["shaft_material"]
        )
        costs["shaft"] = shaft_cost_data["total_shaft_cost"]
        
        # Impeller cost (multiple if needed)
        impeller_cost_data = self.calculate_impeller_cost(
            design_params["impeller_type"],
            design_params["impeller_diameter_m"],
            design_params.get("impeller_material", "Stainless Steel 316")
        )
        costs["impellers"] = impeller_cost_data["total_impeller_cost"] * design_params["num_impellers"]
        
        # Motor cost
        motor_data = self.select_motor_cost(design_params["motor_power_kw"])
        costs["motor"] = motor_data["motor_cost"]
        
        # Bought-out items
        costs["gearbox"] = bought_out_selections.get("gearbox_cost", 1200)
        costs["seal"] = bought_out_selections.get("seal_cost", 850)
        costs["bearings"] = bought_out_selections.get("bearing_cost", 350)
        costs["coupling"] = bought_out_selections.get("coupling_cost", 350)
        costs["support"] = bought_out_selections.get("support_cost", 1200)
        costs["baffles"] = bought_out_selections.get("baffle_cost", 400)
        
        # Assembly and testing
        assembly_hours = 16 + (design_params["shaft_length_m"] * 4)
        costs["assembly"] = assembly_hours * self.fabrication_rates["Assembly"]
        
        testing_hours = 8
        costs["testing"] = testing_hours * self.fabrication_rates["Testing"]
        
        # Engineering
        engineering_hours = 20
        costs["engineering"] = engineering_hours * self.fabrication_rates["Engineering"]
        
        # Miscellaneous (5% of total)
        subtotal = sum(costs.values())
        costs["miscellaneous"] = subtotal * 0.05
        
        # Total
        total = sum(costs.values())
        
        return {
            "breakdown": costs,
            "subtotal": round(subtotal, 2),
            "total": round(total, 2)
        }
        
    def save_cost_database(self, filename):
        """Save current cost database to file"""
        data = {
            "material_costs": self.material_costs,
            "impeller_material_costs": self.impeller_material_costs,
            "fabrication_rates": self.fabrication_rates,
            "bought_out_costs": self.bought_out_costs
        }
        with open(filename, 'w') as f:
            json.dump(data, f, indent=4)
            
    def load_cost_database(self, filename):
        """Load cost database from file"""
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                data = json.load(f)
                self.material_costs = data.get("material_costs", self.material_costs)
                self.impeller_material_costs = data.get("impeller_material_costs", self.impeller_material_costs)
                self.fabrication_rates = data.get("fabrication_rates", self.fabrication_rates)
                self.bought_out_costs = data.get("bought_out_costs", self.bought_out_costs)
