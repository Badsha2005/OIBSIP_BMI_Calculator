import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import json
import os
from datetime import datetime

class BMICalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced BMI Calculator")
        self.root.geometry("800x600")
        
        # User data storage
        self.data_file = "bmi_data.json"
        self.user_data = self.load_data()
        self.current_user = None
        
        self.create_widgets()
    
    def create_widgets(self):
        """Create all GUI components"""
        # Notebook for multiple tabs
        self.notebook = ttk.Notebook(self.root)
        
        # Calculator tab
        self.calc_tab = ttk.Frame(self.notebook)
        self.create_calculator_tab()
        
        # History tab
        self.history_tab = ttk.Frame(self.notebook)
        self.create_history_tab()
        
        self.notebook.add(self.calc_tab, text="Calculator")
        self.notebook.add(self.history_tab, text="History")
        self.notebook.pack(expand=True, fill="both")
    
    def create_calculator_tab(self):
        """Create calculator interface"""
        # User selection
        user_frame = ttk.LabelFrame(self.calc_tab, text="User Profile")
        ttk.Label(user_frame, text="Select User:").pack(side="left")
        
        self.user_var = tk.StringVar()
        self.user_dropdown = ttk.Combobox(user_frame, textvariable=self.user_var)
        self.user_dropdown['values'] = list(self.user_data.keys())
        self.user_dropdown.pack(side="left", padx=5)
        
        new_user_btn = ttk.Button(user_frame, text="New User", command=self.create_new_user)
        new_user_btn.pack(side="left")
        user_frame.pack(fill="x", padx=10, pady=5)
        
        # Input fields
        input_frame = ttk.LabelFrame(self.calc_tab, text="Enter Your Details")
        
        # Weight
        ttk.Label(input_frame, text="Weight:").grid(row=0, column=0, sticky="e")
        self.weight_var = tk.DoubleVar()
        self.weight_entry = ttk.Entry(input_frame, textvariable=self.weight_var)
        self.weight_entry.grid(row=0, column=1)
        
        self.weight_unit = tk.StringVar(value="kg")
        ttk.Radiobutton(input_frame, text="kg", variable=self.weight_unit, value="kg").grid(row=0, column=2)
        ttk.Radiobutton(input_frame, text="lbs", variable=self.weight_unit, value="lbs").grid(row=0, column=3)
        
        # Height
        ttk.Label(input_frame, text="Height:").grid(row=1, column=0, sticky="e")
        self.height_var = tk.DoubleVar()
        self.height_entry = ttk.Entry(input_frame, textvariable=self.height_var)
        self.height_entry.grid(row=1, column=1)
        
        self.height_unit = tk.StringVar(value="cm")
        ttk.Radiobutton(input_frame, text="cm", variable=self.height_unit, value="cm").grid(row=1, column=2)
        ttk.Radiobutton(input_frame, text="ft", variable=self.height_unit, value="ft").grid(row=1, column=3)
        
        input_frame.pack(fill="x", padx=10, pady=5)
        
        # Calculate button
        calc_btn = ttk.Button(self.calc_tab, text="Calculate BMI", command=self.calculate)
        calc_btn.pack(pady=10)
        
        # Results display
        self.result_frame = ttk.LabelFrame(self.calc_tab, text="Results")
        
        self.bmi_var = tk.StringVar(value="BMI: ")
        ttk.Label(self.result_frame, textvariable=self.bmi_var, font=('Arial', 14)).pack()
        
        self.category_var = tk.StringVar(value="Category: ")
        ttk.Label(self.result_frame, textvariable=self.category_var, font=('Arial', 12)).pack()
        
        self.result_frame.pack(fill="x", padx=10, pady=5)
    
    def create_history_tab(self):
        """Create history visualization tab"""
        self.history_canvas_frame = ttk.Frame(self.history_tab)
        self.history_canvas_frame.pack(fill="both", expand=True)
        
        # Will be populated when user is selected
        self.figure = None
        self.canvas = None
    
    def create_new_user(self):
        """Create a new user profile"""
        username = simpledialog.askstring("New User", "Enter username:")
        if username and username not in self.user_data:
            self.user_data[username] = []
            self.user_dropdown['values'] = list(self.user_data.keys())
            self.user_var.set(username)
            self.current_user = username
            messagebox.showinfo("Success", f"User {username} created!")
    
    def calculate(self):
        """Calculate BMI and store results"""
        try:
            # Get and validate inputs
            weight = self.weight_var.get()
            height = self.height_var.get()
            
            if weight <= 0 or height <= 0:
                messagebox.showerror("Error", "Weight and height must be positive values")
                return
            
            # Convert units if needed
            if self.weight_unit.get() == "lbs":
                weight = weight * 0.453592  # lbs to kg
            
            if self.height_unit.get() == "ft":
                height = height * 0.3048  # ft to meters
            elif self.height_unit.get() == "cm":
                height = height / 100  # cm to meters
            
            # Calculate BMI
            bmi = round(weight / (height ** 2), 1)
            
            # Classify
            if bmi < 18.5:
                category = "Underweight"
            elif 18.5 <= bmi < 25:
                category = "Normal weight"
            elif 25 <= bmi < 30:
                category = "Overweight"
            else:
                category = "Obese"
            
            # Update display
            self.bmi_var.set(f"BMI: {bmi}")
            self.category_var.set(f"Category: {category}")
            
            # Store data if user is selected
            current_user = self.user_var.get()
            if current_user in self.user_data:
                self.current_user = current_user
                record = {
                    "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "weight": weight,
                    "height": height,
                    "bmi": bmi,
                    "category": category
                }
                self.user_data[current_user].append(record)
                self.save_data()
                self.update_history_tab()
        
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers")
    
    def update_history_tab(self):
        """Update the history visualization"""
        if not self.current_user or not self.user_data[self.current_user]:
            return
        
        # Clear previous figure
        for widget in self.history_canvas_frame.winfo_children():
            widget.destroy()
        
        # Create new figure
        self.figure = plt.Figure(figsize=(6, 4), dpi=100)
        ax = self.figure.add_subplot(111)
        
        # Prepare data
        records = self.user_data[self.current_user]
        dates = [datetime.strptime(r['date'], "%Y-%m-%d %H:%M") for r in records]
        bmis = [r['bmi'] for r in records]
        
        # Plot
        ax.plot(dates, bmis, marker='o')
        ax.set_title(f"BMI History for {self.current_user}")
        ax.set_ylabel("BMI")
        ax.grid(True)
        
        # Add category reference lines
        ax.axhline(y=18.5, color='green', linestyle='--', alpha=0.3)
        ax.axhline(y=25, color='orange', linestyle='--', alpha=0.3)
        ax.axhline(y=30, color='red', linestyle='--', alpha=0.3)
        
        # Add to canvas
        self.canvas = FigureCanvasTkAgg(self.figure, self.history_canvas_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
    
    def load_data(self):
        """Load user data from file"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return {}
        return {}
    
    def save_data(self):
        """Save user data to file"""
        with open(self.data_file, 'w') as f:
            json.dump(self.user_data, f, indent=2)

if __name__ == "__main__":
    root = tk.Tk()
    app = BMICalculator(root)
    root.mainloop()