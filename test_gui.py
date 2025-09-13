#!/usr/bin/env python3
"""
Simple test GUI to verify the grid displays properly.
"""

import tkinter as tk
from tkinter import messagebox

def test_gui():
    """Test basic GUI functionality."""
    root = tk.Tk()
    root.title("Test Grid Display")
    root.geometry("600x400")
    
    # Create main frame
    main_frame = tk.Frame(root)
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    # Create status frame
    status_frame = tk.Frame(main_frame)
    status_frame.pack(fill=tk.X, padx=10, pady=5)
    
    status_label = tk.Label(status_frame, text="Test Grid - Should show colored squares", font=("Arial", 12, "bold"))
    status_label.pack()
    
    # Create grid frame
    grid_frame = tk.Frame(main_frame)
    grid_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    # Create test grid
    grid_cells = []
    for row in range(10):
        row_cells = []
        for col in range(10):
            # Create different colors for testing
            if (row + col) % 2 == 0:
                color = 'blue'
            else:
                color = 'red'
                
            cell = tk.Canvas(grid_frame, width=20, height=20, 
                           bg=color, borderwidth=1, relief='solid')
            cell.grid(row=row, column=col, padx=1, pady=1)
            row_cells.append(cell)
        grid_cells.append(row_cells)
    
    # Create legend
    legend_frame = tk.Frame(main_frame)
    legend_frame.pack(fill=tk.X, padx=10, pady=5)
    
    legend_text = "Legend: Blue = Even positions, Red = Odd positions"
    legend_label = tk.Label(legend_frame, text=legend_text, font=("Arial", 10))
    legend_label.pack()
    
    # Bind close event
    def on_closing():
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    print("Test GUI created. You should see a 10x10 grid with blue and red squares.")
    print("If you see the grid, the GUI is working properly.")
    
    root.mainloop()

if __name__ == "__main__":
    test_gui()
