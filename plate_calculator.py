#!/usr/bin/env python3
"""
THE APP:
Visual barbell plate calculator that shows you exactly how to load your bar
with color-coded plates. Calculates optimal plate combinations and displays
them on a realistic barbell visualization.

WHAT TO FIGURE OUT:
- How do you calculate the minimum number of plates needed?
- How do you draw a barbell with plates on a Tkinter canvas?
- How do you make color-coded plates match real gym equipment?
- How do you save and load favorite lifts?
- How do you handle unit conversion (lbs ↔ kg)?
- How do you create an intuitive GUI layout?

START HERE:
First, set up the plate configurations (weights, colors, sizes).
Then create the Tkinter GUI with input fields and canvas.
Next, implement the plate calculation algorithm (greedy approach).
Then, draw the barbell visualization on the canvas.
Finally, add save/load functionality with JSON.

KEY CONCEPTS:
- Tkinter Canvas: Draw custom graphics (rectangles for plates, lines for bar)
- Greedy algorithm: Start with largest plates, work down to smallest
- Color mapping: Dictionary mapping weights to standard gym colors
- Event binding: Update calculations as user types
- JSON persistence: Save favorite lifts between sessions
"""

#---------------------------------------------
# THE CODE SKELETON

# Import necessary modules
import tkinter as tk
from tkinter import ttk, messagebox
import json
from pathlib import Path




# Plate colors (standard gym colors)
PLATE_COLORS_LBS = {
    45: "#FF0000",   # Red
    35: "#FFFF00",   # Yellow
    25: "#00FF00",   # Green
    10: "#FF69B4",   # Pink
    5:  "#0000FF",   # Blue
    2.5: "#FF6666"   # Small Red (lighter shade)
      
}

PLATE_COLORS_KG = {
    25: "#FF0000",   # Red
    20: "#0000FF",   # Blue
    15: "#FFFF00",   # Yellow
    10: "#00FF00",   # Green
    5:  "#FF69B4",   # Pink
    2.5: "#FF6666",  # Small Red (lighter shade)
    1.25: "#6666FF"  # Small Blue (lighter shade)
    
}

# Plate dimensions (width, height) - larger weights = bigger plates
PLATE_SIZES_LBS = {
    45: (25, 90),
    35: (22, 80),
    25: (19, 70),
    10: (16, 55),
    5:  (13, 45),
    2.5: (10, 35),
       
}

PLATE_SIZES_KG = {
    25: (25, 90),
    20: (22, 80),
    15: (19, 70),
    10: (16, 55),
    5:  (13, 45),
    2.5: (10, 35),
    1.25: (8, 30),
       
}

# Available plates (sorted largest to smallest)
PLATES_LBS = list(PLATE_SIZES_LBS.keys())
PLATES_KG = list(PLATE_SIZES_KG.keys())

# Bar weights (name: (lbs, kg))
BARS = {
    'Standard Olympic (45 lbs / 20 kg)': (45, 20),
    'Women\'s Olympic (35 lbs / 15 kg)': (35, 15),
    'Training Bar (15 lbs / 7 kg)': (15, 7),
    
}


# PlateCalculator class
class PlateCalculator:

    """Main application class for the barbell plate calculator."""

    def __init__(self, root):
        self.root = root
        self.root.title("🏋️Barbell Plate Calculator")
        self.root.geometry("900x900")
        self.root.resizable(False, False)

        self.unit = "lbs"
        self.bar_weight = 45
        self.saved_lifts_file = Path('saved_lifts.json')

        self.create_widgets()
        
        self.calculate_plates()
        
    
    # Create all UI widgets
    def create_widgets(self):

        """create main UI widgets for the application."""

        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title = tk.Label(main_frame, text="🏋️Barbell Plate Calculator", font=("Arial", 20, "bold"),anchor="center")
        title.pack(pady=10)

        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(input_frame, text= "Target Weight:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        self.weight_var = tk.StringVar(value="225")
        weight_entry = tk.Entry(input_frame, textvariable=self.weight_var, width=10, font=('Arial', 14))
        weight_entry.pack(side=tk.LEFT, padx=5)
        weight_entry.bind('<KeyRelease>', lambda e: self.calculate_plates())

        self.unit_var = tk.StringVar(value="lbs")
        unit_lbs = tk.Radiobutton(input_frame, text="lbs", variable=self.unit_var, value="lbs", command=self.toggle_unit)
        unit_lbs.pack(side=tk.LEFT, padx=5)
        unit_kg = tk.Radiobutton(input_frame, text="kg", variable=self.unit_var, value="kg", command=self.toggle_unit)
        unit_kg.pack(side=tk.LEFT, padx=5)

        tk.Label(input_frame, text="Bar Type:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        self.bar_var = tk.StringVar(value="Standard Olympic (45 lbs / 20 kg)")
        bar_dropdown = ttk.Combobox(input_frame, textvariable=self.bar_var, values=list(BARS.keys()), state="readonly", width=30)
        bar_dropdown.pack(side=tk.LEFT, padx=5)
        bar_dropdown.bind('<<ComboboxSelected>>', lambda e: self.update_bar())
        
        presets_frame = ttk.Frame(main_frame)
        presets_frame.pack(fill=tk.X, pady=10)
        tk.Label(presets_frame, text="Quick Presets:", font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        for preset in [135, 185, 225, 315, 405]:
            btn = tk.Button(presets_frame, text=str(preset), command=lambda p=preset: self.load_preset_weight(p))
            btn.pack(side=tk.LEFT, padx=3)

        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
    
        self.canvas = tk.Canvas(main_frame, width=850, height=200, bg='white', relief=tk.SUNKEN, bd=2)
        self.canvas.pack(pady=10)

        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Results section
        results_frame = ttk.Frame(main_frame)
        results_frame.pack(fill=tk.BOTH, expand=False)

        tk.Label(results_frame, text="PLATES PER SIDE:", font=('Arial', 12, 'bold')).pack(anchor=tk.W, pady=5)
        self.plates_text = tk.Text(results_frame, height=6, width=50, font=('Arial', 11), state=tk.DISABLED)
        self.plates_text.pack(fill=tk.X, pady=5)

        self.total_label = tk.Label(results_frame, text="", font=('Arial', 11, 'bold'))
        self.total_label.pack(pady=5)
        
        ttk.Separator(main_frame, orient='horizontal').pack(fill=tk.X, pady=10)

        # Saved lifts section
        saved_frame = ttk.Frame(main_frame)
        saved_frame.pack(fill=tk.X)
        tk.Label(saved_frame, text="SAVED LIFTS:", font=('Arial', 11, 'bold')).pack(side=tk.LEFT, padx=5)
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Save Current Lift", command=self.save_lift, bg='#4CAF50', fg='white',
                 font=('Arial', 10, 'bold'), padx=10, pady=5).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Load Saved", command=self.load_saved_lift, bg='#2196F3', fg='white',
                 font=('Arial', 10, 'bold'), padx=10, pady=5).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Clear", command=self.clear, bg='#f44336', fg='white',
                 font=('Arial', 10, 'bold'), padx=10, pady=5).pack(side=tk.LEFT, padx=5)
     
    
    # Toggle between lbs and kg
    def toggle_unit(self):

        """Toggle between lbs and kg units."""
        
        self.unit = self.unit_var.get()
        self.update_bar()
        
        self.calculate_plates()


    def update_bar(self):

        """Update bar weight based on selected bar type."""
    
        self.bar_weight = self.bar_var.get()
        bar_lbs, bar_kg = BARS[self.bar_weight]
        self.bar_weight = bar_lbs if self.unit == "lbs" else bar_kg
        
        self.calculate_plates()
        
    
    # Load preset weight
    def load_preset_weight(self, weight):

        """Load a preset weight into the input field."""

        self.weight_var.set(str(weight))
        
        self.calculate_plates()
        
    # Calculate optimal plate combination
    def calculate_plates(self):

        """Calculate the optimal plate combination for the target weight."""
        
        try:
            target = float(self.weight_var.get())
        except ValueError:
            return 
        
        
        if target <= self.bar_weight:
            self.display_results([], target)

        plates = PLATES_LBS if self.unit == "lbs" else PLATES_KG
        
        # Round to nearest achievable weight (smallest_increment = min(plates) * 2)
        smallest_increment = min(plates) * 2
        target = round(target / smallest_increment) * smallest_increment

        # Calculate weight needed per side: (target - bar) / 2
        weight_per_side = (target - self.bar_weight) / 2
       
        # Greedy algorithm: start with largest plate
        plates_needed = []
        remaining = weight_per_side

        # Loop through plates (largest first)
        for plate in plates:
            # count = how many of this plate fit in remaining weight
            count = int(remaining / plate)
            # if count > 0:
            if count > 0:
                # add to plates_needed list
                plates_needed.append((plate, count))
                # subtract from remaining weight
                remaining -= plate * count
        
        # Display results
        self.display_results(plates_needed, target)
        
    
    # Display results in GUI
    def display_results(self, plates_needed, total_weight):
        
        # Draw barbell visualization
        """ Display results in the GUI """
        self.draw_barbell(plates_needed)        
        
        # Update plates list text widget
        # Format: "• 1 × 45 lbs (Red)"
        self.plates_text.config(state=tk.NORMAL)
        self.plates_text.delete(1.0, tk.END)

        if not plates_needed:
            self.plates_text.insert(tk.END, "No plates needed. Target weight is less than or equal to bar weight.")

        else:
            for plate, count in plates_needed:
                color_name = self.get_color_name(plate)
                self.plates_text.insert(tk.END, f"• {count} × {plate} {self.unit} ({color_name})\n")
        
        
        # Update total weight label
        other_unit = 'kg' if self.unit == 'lbs' else 'lbs'
        converted = self.convert_weight(total_weight)
        # Include conversion to other unit
        weight_per_side = (total_weight - self.bar_weight) / 2
        
        self.total_label.config(
            text=f"Total: {total_weight} {self.unit} ({converted} {other_unit})\n"
                 f"Each side: {weight_per_side} {self.unit} ({self.bar_weight} {self.unit} bar + {weight_per_side * 2} {self.unit} plates)"
        )
        
    
    # Draw barbell with plates on canvas
    def draw_barbell(self, plates_needed):

        """Draw a barbell with plates on the canvas."""
        
        # Clear canvas
        self.canvas.delete("all")

        # Bar dimensions: length=600, y=100, width=15
        bar_length = 600
        bar_x_start = 125
        bar_y = 100
        bar_width = 15

        # Draw bar
        self.canvas.create_line(
            bar_x_start, bar_y,
            bar_x_start + bar_length, bar_y,
            fill='#888888', width=bar_width
        )
        
        
        # Draw center grip area
        grip_width = 150
        grip_x = bar_x_start + (bar_length - grip_width) / 2
        self.canvas.create_rectangle(
            grip_x, bar_y - 20,
            grip_x + grip_width, bar_y + 20,
            fill='#666666', outline='black', width=2
        )
        self.canvas.create_text(
            grip_x + grip_width / 2, bar_y,
            text="GRIP", font=('Arial', 10, 'bold'), fill='white'
        )
        
        if not plates_needed:
            return
        
        # Get plate colors and sizes
        colors = PLATE_COLORS_LBS if self.unit == 'lbs' else PLATE_COLORS_KG
        sizes = PLATE_SIZES_LBS if self.unit == 'lbs' else PLATE_SIZES_KG
        
        # Draw plates on left side
        
        # For each plate in plates_needed:
        x_offset = bar_x_start - 10
        for plate, count in plates_needed:
            for _ in range(count):
            # Get color and size
                color = colors.get(plate, '#CCCCCC')
                width, height = sizes.get(plate, (10, 30))
                # Draw rectangle (plate)
                self.canvas.create_rectangle(
                    x_offset - width, bar_y - height/2,
                    x_offset, bar_y + height/2,
                    fill=color, outline='black', width=2
                )
            # Add label with weight
                self.canvas.create_text(
                    x_offset - width/2, bar_y - height/2 - 15,
                    text=str(plate), font=('Arial', 9, 'bold')
                )
            # Move x_offset left
                x_offset -= width + 3  # 5px gap between plates
        
        
        # Draw plates on right side (mirror of left)
                # Draw plates on right side (mirror)
        x_offset = bar_x_start + bar_length + 10
        for plate_weight, count in plates_needed:
            for _ in range(count):
                color = colors.get(plate_weight, '#CCCCCC')
                width, height = sizes.get(plate_weight, (10, 30))
                
                # Draw plate
                self.canvas.create_rectangle(
                    x_offset, bar_y - height/2,
                    x_offset + width, bar_y + height/2,
                    fill=color, outline='black', width=2
                )
                
                # Label
                self.canvas.create_text(
                    x_offset + width/2, bar_y - height/2 - 15,
                    text=str(plate_weight), font=('Arial', 9, 'bold')
                )
                
                x_offset += width + 3
        
    
    # Get color name for plate weight
    def get_color_name(self, plate_weight):

        """Get color name for plate weight"""

        # Dictionary mapping weights to color names
        colors_lbs = {45: 'Red', 35: 'Yellow', 25: 'Green', 10: 'White', 5: 'Blue', 2.5: 'Small Red'}
        colors_kg = {25: 'Red', 20: 'Blue', 15: 'Yellow', 10: 'Green', 5: 'White', 2.5: 'Small Red', 1.25: 'Small Blue'}

        colors = colors_lbs if self.unit == 'lbs' else colors_kg
        return colors.get(plate_weight, 'Gray')
    
    # Convert between lbs and kg
    def convert_weight(self, weight):
        
        # If lbs: multiply by 0.453592
        if self.unit == 'lbs':
            return round(weight * 0.453592, 1)
        # If kg: multiply by 2.20462
        return round(weight * 2.20462, 1)

    
    # Save current lift to JSON
    def save_lift(self):

        """Save the current lift (weight and unit) to a JSON file with a user-defined name."""
        
        # Get current weight
        try:
            weight = float(self.weight_var.get())
        except ValueError:
            messagebox.showerror("error", "invalid weight.")
            return

        # Ask user for lift name (dialog)
        dialog = tk.Toplevel(self.root)
        dialog.title("Save Lift")
        dialog.geometry("300x150")

        tk.Label(dialog, text="lift name:", font=('Arial', 12)).pack(pady=10)

        name_var = tk.StringVar()
        entry = tk.Entry(dialog, textvariable=name_var, font=('Arial', 12))
        entry.pack(pady=5)
        entry.focus()

        def save():
            name =  name_var.get().strip()
            if not name:
                messagebox.showerror("error", "lift name cannot be empty.")
                return
    
        # Load existing lifts from JSON
            lifts = {}
            if self.saved_lifts_file.exists():
                with open(self.saved_lifts_file, 'r') as f:
                    lifts = json.load(f)
        
        # Add new lift
            lifts[name] = {
                'weight': weight,
                'unit': self.unit
            }
        
        
        # Save to JSON file
            with open(self.saved_lifts_file, 'w') as f:
                json.dump(lifts, f, indent=2)

            dialog.destroy()
            messagebox.showinfo("success", f"lift '{name}' saved successfully.")

        tk.Button(dialog, text="Save", command=save, bg='#4CAF50', fg='white',
                 font=('Arial', 10, 'bold'), padx=20, pady=5).pack(pady=10)
        
    
    # Load saved lifts from JSON
    def load_saved_lift(self):
        
        """ Load a saved lift from the JSON file and populate the input fields with its weight and unit."""

        # Check if file exists
        if not self.saved_lifts_file.exists():
            messagebox.showinfo("info", "no saved lifts found.")
            return

        # Load lifts
        with open(self.saved_lifts_file, 'r') as f:
            lifts = json.load(f)
        if not lifts:
            messagebox.showinfo("info", "no saved lifts found.")
            return
        # Show dialog with list of lifts
        dialog = tk.Toplevel(self.root)
        dialog.title("Load Saved Lift")
        dialog.geometry("400x300")

        tk.Label(dialog, text="Select a lift:", font=('Arial', 12)).pack(pady=10) 
        listbox = tk.Listbox(dialog, font=('Arial', 12))    
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)      
        
        # When selected, load weight and unit
        for name, data in lifts.items():
            listbox.insert(tk.END, f"{name} - {data['weight']} {data['unit']}")

            def load():
                selection = listbox.curselection()
                if not selection:
                    messagebox.showerror("error", "no lift selected.")
                    return
                name = list(lifts.keys())[selection[0]]
                data = lifts[name]
                self.weight_var.set(str(data['weight']))
                self.unit_var.set(data['unit'])
                self.toggle_unit()
                dialog.destroy()
                messagebox.showinfo("success", f"lift '{name}' loaded successfully.")
        
        tk.Button(dialog, text="Load", command=load, bg='#2196F3', fg='white',
                 font=('Arial', 10, 'bold'), padx=20, pady=5).pack(pady=10)
            
        
    
    # Clear input
    def clear(self):

        """Clear the input fields and reset to default values."""
        
        # Reset weight to bar weight
        self.weight_var.set("45")
        self.calculate_plates()
        
        
        # Recalculate
        self.calculate_plates()


# Main function
def main():
    # Create Tkinter root window
    root = tk.Tk()
    # Create PlateCalculator instance
    app = PlateCalculator(root)
    # Start main loop
    root.mainloop()
    
# Run main
if __name__ == "__main__":
    main()