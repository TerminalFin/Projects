# === VA Disability Parser - Final Version ===
# === Parses data from the rated_disabilities API call at va.gov ===
# === Works on: Windows, Linux, macOS, WSL2 ===

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog, scrolledtext
import json
import pandas as pd
import os
import webbrowser

class VAParserApp:
    def __init__(self, root):
        self.root = root
        self.root.title("VA Disability Parser")
        self.root.geometry("900x600")

        self.data = pd.DataFrame()
        self.original_data = pd.DataFrame()
        self.filtered_data = pd.DataFrame()
        self.current_sort_col = None
        self.current_sort_desc = True
        self.search_var = tk.StringVar()
        self.service_var = tk.StringVar(value="All")
        self.static_var = tk.StringVar(value="All")
        
        # Detect if running in WSL
        self.is_wsl = self.detect_wsl()

        self.setup_ui()

    def detect_wsl(self):
        """Detect if running in WSL environment"""
        try:
            with open('/proc/version', 'r') as f:
                version = f.read().lower()
                return 'microsoft' in version or 'wsl' in version
        except:
            return False

    def setup_ui(self):
        top_frame = ttk.Frame(self.root)
        top_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        # Main action buttons
        open_btn = ttk.Button(top_frame, text="Open File", command=self.load_file)
        open_btn.pack(side=tk.LEFT, padx=(0, 10))

        web_btn = ttk.Button(top_frame, text="Load from VA.gov", command=self.load_from_web)
        web_btn.pack(side=tk.LEFT, padx=(0, 10))

        export_btn = ttk.Button(top_frame, text="Export", command=self.export_prompt)
        export_btn.pack(side=tk.LEFT)

        reset_btn = ttk.Button(top_frame, text="Reset Sort", command=self.reset_sort)
        reset_btn.pack(side=tk.LEFT, padx=(10, 0))

        # Total rating display (clickable)
        self.rating_label = tk.Label(top_frame, text="Total VA Rating: --% (click for details)", 
                                     fg="blue", cursor="hand2", font=('TkDefaultFont', 9, 'bold'))
        self.rating_label.pack(side=tk.RIGHT, padx=(10, 5))
        self.rating_label.bind("<Button-1>", lambda e: self.show_va_math())

        # Search box
        search_entry = ttk.Entry(top_frame, textvariable=self.search_var, width=20)
        search_entry.pack(side=tk.RIGHT, padx=(5, 0))
        search_entry.bind("<KeyRelease>", self.apply_filters_and_search)

        ttk.Label(top_frame, text="Search:").pack(side=tk.RIGHT)

        # Filter controls
        filter_frame = ttk.LabelFrame(self.root, text="Filters")
        filter_frame.pack(fill=tk.X, padx=5, pady=(0, 5))

        ttk.Label(filter_frame, text="Service Connection:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        service_combo = ttk.Combobox(filter_frame, textvariable=self.service_var, 
                                     values=["All", "Service Connected", "Not Service Connected"], 
                                     state="readonly", width=20)
        service_combo.grid(row=0, column=1, padx=5, pady=2, sticky="w")
        service_combo.bind("<<ComboboxSelected>>", self.apply_filters_and_search)

        ttk.Label(filter_frame, text="Static Status:").grid(row=0, column=2, padx=5, pady=2, sticky="w")
        static_combo = ttk.Combobox(filter_frame, textvariable=self.static_var, 
                                    values=["All", "Static", "Non-Static"], 
                                    state="readonly", width=20)
        static_combo.grid(row=0, column=3, padx=5, pady=2, sticky="w")
        static_combo.bind("<<ComboboxSelected>>", self.apply_filters_and_search)

        # Data tree view
        self.tree = ttk.Treeview(self.root, columns=["Decision", "Rating %", "Code", "Condition", "Description", "Static"], 
                                show="headings")
        self.tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        vsb = ttk.Scrollbar(self.tree, orient="vertical", command=self.tree.yview)
        vsb.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=vsb.set)

        for col in self.tree["columns"]:
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_by_column(c))
            # Set column widths
            if col == "Code":
                self.tree.column(col, width=60, minwidth=60)
            elif col == "Rating %":
                self.tree.column(col, width=80, minwidth=80)

        # Status bar
        self.status = ttk.Label(self.root, text="Ready", anchor="w")
        self.status.pack(fill=tk.X, padx=5, pady=(0, 5))

    def calculate_combined_rating(self):
        """Calculate combined VA disability rating using VA Math"""
        # Get only service connected disabilities
        service_connected = self.original_data[
            self.original_data["Decision"] == "Service Connected"
        ].copy()
        
        if service_connected.empty:
            return None, []
        
        # Get ratings and sort by percentage (highest first)
        ratings = []
        for _, row in service_connected.iterrows():
            pct = row["Rating %"]
            if pct != "N/A":
                try:
                    ratings.append({
                        'percentage': int(pct),
                        'condition': row["Condition"],
                        'description': row["Description"]
                    })
                except (ValueError, TypeError):
                    pass
        
        if not ratings:
            return None, []
        
        # Sort by percentage descending
        ratings.sort(key=lambda x: x['percentage'], reverse=True)
        
        # Calculate combined rating using VA math
        steps = []
        combined = 0
        
        for i, rating in enumerate(ratings):
            pct = rating['percentage']
            condition = rating['condition'] or rating['description'][:50]
            
            if i == 0:
                combined = pct
                steps.append({
                    'step': i + 1,
                    'condition': condition,
                    'rating': pct,
                    'calculation': f"{pct}%",
                    'combined_before_rounding': pct,
                    'combined_rounded': pct
                })
            else:
                # VA Math: New Combined = Prior Combined + (100 - Prior Combined) * New Rating / 100
                efficiency = 100 - combined
                new_combined_exact = combined + (efficiency * pct / 100)
                
                # Round to nearest integer for display
                new_combined_rounded = round(new_combined_exact)
                
                steps.append({
                    'step': i + 1,
                    'condition': condition,
                    'rating': pct,
                    'calculation': f"{combined}% + ({100 - combined}% × {pct}%) = {combined}% + {efficiency * pct / 100:.1f}% = {new_combined_exact:.1f}%",
                    'combined_before_rounding': new_combined_exact,
                    'combined_rounded': new_combined_rounded
                })
                
                combined = new_combined_rounded
        
        # Final rounding to nearest 10%
        final_rating = round(combined / 10) * 10
        
        return final_rating, steps

    def show_va_math(self):
        """Show VA Math calculation breakdown in a dialog"""
        if self.original_data.empty:
            messagebox.showinfo("No Data", 
                "Please load VA disability data first.",
                parent=self.root)
            return
        
        final_rating, steps = self.calculate_combined_rating()
        
        if final_rating is None:
            messagebox.showinfo("No Service Connected Disabilities", 
                "No service connected disabilities with ratings found.",
                parent=self.root)
            return
        
        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("VA Disability Rating Calculation")
        dialog.geometry("900x600")
        dialog.transient(self.root)
        
        # Main frame with scrollbar
        main_frame = ttk.Frame(dialog)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = ttk.Label(main_frame, 
                               text="Combined VA Disability Rating Breakdown",
                               font=('TkDefaultFont', 12, 'bold'))
        title_label.pack(pady=(0, 10))
        
        # Create scrolled text for explanation
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, width=100, height=30)
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        # Build the explanation
        explanation = "VA DISABILITY RATING CALCULATION\n"
        explanation += "=" * 80 + "\n\n"
        
        explanation += "How VA Math Works:\n"
        explanation += "-" * 80 + "\n"
        explanation += "The VA uses a specific formula to combine multiple disability ratings.\n"
        explanation += "Instead of adding percentages directly, the VA considers how much of you\n"
        explanation += "remains 'able-bodied' after each disability.\n\n"
        
        explanation += "Formula: New Combined = Prior Combined + (100 - Prior Combined) × New Rating ÷ 100\n\n"
        
        explanation += "Step-by-Step Calculation:\n"
        explanation += "-" * 80 + "\n\n"
        
        # Add each step
        for step in steps:
            explanation += f"Step {step['step']}: {step['condition']}\n"
            explanation += f"  Individual Rating: {step['rating']}%\n"
            explanation += f"  Calculation: {step['calculation']}\n"
            explanation += f"  Combined (rounded): {step['combined_rounded']}%\n\n"
        
        # Final result
        combined_before_final = steps[-1]['combined_rounded']
        explanation += "=" * 80 + "\n"
        explanation += f"Combined Rating (before final rounding): {combined_before_final}%\n"
        explanation += f"Final VA Rating (rounded to nearest 10%): {final_rating}%\n"
        explanation += "=" * 80 + "\n\n"
        
        # Add summary table
        explanation += "Summary Table:\n"
        explanation += "-" * 80 + "\n"
        explanation += f"{'Step':<6} {'Condition':<40} {'Rating':<8} {'Combined':<10}\n"
        explanation += "-" * 80 + "\n"
        
        for step in steps:
            condition_short = step['condition'][:38] + ".." if len(step['condition']) > 40 else step['condition']
            explanation += f"{step['step']:<6} {condition_short:<40} {step['rating']:>6}% {step['combined_rounded']:>8}%\n"
        
        explanation += "-" * 80 + "\n"
        explanation += f"{'FINAL RATING (rounded to nearest 10%):':<56} {final_rating:>8}%\n"
        explanation += "=" * 80 + "\n\n"
        
        explanation += "Note: Only Service Connected disabilities are included in the combined rating.\n"
        explanation += "Disabilities are combined from highest to lowest percentage.\n"
        
        # Insert text
        text_widget.insert("1.0", explanation)
        text_widget.config(state=tk.DISABLED)
        
        # Close button
        close_btn = ttk.Button(main_frame, text="Close", command=dialog.destroy)
        close_btn.pack(pady=(10, 0))

    def update_rating_display(self):
        """Update the total rating display"""
        final_rating, _ = self.calculate_combined_rating()
        
        if final_rating is not None:
            self.rating_label.config(text=f"Total VA Rating: {final_rating}% (click for details)")
        else:
            self.rating_label.config(text="Total VA Rating: --% (click for details)")

    def load_from_web(self):
        """Open VA.gov login page, then provide link to API in dialog"""
        
        # Open VA.gov login page
        login_url = "https://www.va.gov/?next=loginModal&oauth=false"
        api_url = "https://api.va.gov/v0/rated_disabilities"
        
        try:
            webbrowser.open(login_url)
        except Exception as e:
            messagebox.showerror("Browser Error", 
                f"Could not open browser:\n{e}\n\n"
                f"Please manually navigate to:\n{login_url}",
                parent=self.root)
        
        # Create dialog for JSON input - dynamically sized
        dialog = tk.Toplevel(self.root)
        dialog.title("Paste JSON from VA.gov")
        dialog.transient(self.root)
        
        # Get screen dimensions
        screen_width = dialog.winfo_screenwidth()
        screen_height = dialog.winfo_screenheight()
        
        # Set dialog size to be reasonable for screen (80% of height, fixed width)
        dialog_width = 750
        dialog_height = min(int(screen_height * 0.8), 750)
        
        # Set initial geometry (will center later after widgets are added)
        dialog.geometry(f"{dialog_width}x{dialog_height}")
        
        # Main container with padding
        main_container = ttk.Frame(dialog)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Instructions with embedded link
        instructions_frame = ttk.Frame(main_container)
        instructions_frame.pack(pady=(0, 10), fill=tk.X)
        
        # Part 1: Instructions before the link
        instructions_part1 = (
            "The VA.gov login page should now be open in your browser.\n\n"
            "Steps:\n"
            "1. Log in to VA.gov (ID.me, Login.gov, DS Logon, or My HealtheVet)\n"
            "2. Complete any authentication steps\n"
            "3. Once logged in, "
        )
        
        # Part 2: Instructions after the link
        instructions_part2 = (
            " to open the API page\n"
            "4. You'll see JSON data on that page\n"
            "5. Select ALL the text (Ctrl+A or Cmd+A)\n"
            "6. Copy it (Ctrl+C or Cmd+C)\n"
            "7. Paste it into the box below (Ctrl+V or Cmd+V)\n"
            "8. Click 'Load Data'\n"
        )
        
        if self.is_wsl:
            wsl_note = (
                "\nWSL2 Note: The page opened in your Windows browser. That's normal!\n"
            )
        else:
            wsl_note = "\n"
        
        instructions_part2 += wsl_note + "\nThe JSON should start with { and contain 'data' and 'attributes'..."
        
        # First part of instructions (steps 1-2 and beginning of step 3)
        label1 = ttk.Label(instructions_frame, text=instructions_part1, justify=tk.LEFT, wraplength=700)
        label1.pack(anchor="w")
        
        # Step 3 continuation with inline link
        step3_frame = ttk.Frame(instructions_frame)
        step3_frame.pack(anchor="w")
        
        step3_label_before = ttk.Label(step3_frame, text="click here → ")
        step3_label_before.pack(side=tk.LEFT)
        
        api_link = tk.Label(step3_frame, text="Open API Page", fg="blue", cursor="hand2", 
                           font=('TkDefaultFont', 9, 'underline bold'))
        api_link.pack(side=tk.LEFT)
        api_link.bind("<Button-1>", lambda e: webbrowser.open(api_url))
        
        step3_label_after = ttk.Label(step3_frame, text=" ← ")
        step3_label_after.pack(side=tk.LEFT)
        
        # Remaining instructions (steps 4-8)
        label2 = ttk.Label(instructions_frame, text=instructions_part2, justify=tk.LEFT, wraplength=700)
        label2.pack(anchor="w")
        
        # JSON input area
        ttk.Label(main_container, text="Paste JSON here:", font=('TkDefaultFont', 9, 'bold')).pack(pady=(10, 5), anchor="w")
        
        # Create frame for text widget with better sizing
        text_frame = ttk.Frame(main_container)
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        json_text = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, height=15)
        json_text.pack(fill=tk.BOTH, expand=True)
        
        # Add placeholder text
        placeholder = "Paste the JSON data here..."
        json_text.insert("1.0", placeholder)
        json_text.config(fg='grey')
        
        # Clear placeholder on focus
        def on_focus_in(event):
            if json_text.get("1.0", tk.END).strip() == placeholder:
                json_text.delete("1.0", tk.END)
                json_text.config(fg='black')
        
        def on_focus_out(event):
            if not json_text.get("1.0", tk.END).strip():
                json_text.insert("1.0", placeholder)
                json_text.config(fg='grey')
        
        json_text.bind("<FocusIn>", on_focus_in)
        json_text.bind("<FocusOut>", on_focus_out)
        
        result = {"json_data": None}
        
        def on_load():
            json_str = json_text.get("1.0", tk.END).strip()
            
            if not json_str or json_str == placeholder:
                messagebox.showwarning("No Data", "Please paste the JSON data first.", parent=dialog)
                return
            
            try:
                # Try to parse the JSON
                json_data = json.loads(json_str)
                result["json_data"] = json_data
                dialog.destroy()
            except json.JSONDecodeError as e:
                messagebox.showerror("Invalid JSON", 
                    f"Could not parse JSON data:\n{e}\n\n"
                    "Make sure you copied ALL the text from the browser page.\n"
                    "The data should start with { and end with }",
                    parent=dialog)
        
        def on_cancel():
            dialog.destroy()
        
        def on_open_url_again():
            """Re-open the login URL if user closed the browser"""
            try:
                webbrowser.open(login_url)
                messagebox.showinfo("Browser Opened", 
                    "VA.gov login page opened.\n\nAfter logging in, click the 'Open API Page' link above.",
                    parent=dialog)
            except:
                pass
        
        # Buttons - always visible at bottom
        btn_frame = ttk.Frame(main_container)
        btn_frame.pack(pady=(10, 0))
        
        ttk.Button(btn_frame, text="Load Data", command=on_load).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Re-open Login Page", command=on_open_url_again).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Cancel", command=on_cancel).pack(side=tk.LEFT, padx=5)
        
        # NOW center the dialog over parent window after all widgets are added
        dialog.update_idletasks()  # Force geometry update
        
        # Get parent window position and size
        parent_x = self.root.winfo_x()
        parent_y = self.root.winfo_y()
        parent_width = self.root.winfo_width()
        parent_height = self.root.winfo_height()
        
        # Calculate position to center over parent
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        # Ensure dialog stays on screen
        x = max(0, min(x, screen_width - dialog_width))
        y = max(0, min(y, screen_height - dialog_height))
        
        dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
        
        dialog.grab_set()
        
        # Wait for dialog to close
        self.root.wait_window(dialog)
        
        # Process the data if we got it
        if result["json_data"]:
            try:
                self.process_json_data(result["json_data"])
                self.status["text"] = "Successfully loaded data from VA.gov"
            except Exception as e:
                messagebox.showerror("Error", 
                    f"Could not process the data:\n{e}\n\n"
                    "The JSON structure may be different than expected.",
                    parent=self.root)

    def load_file(self):
        """Load JSON from file"""
        # For WSL2, suggest Windows Downloads as initial directory
        initial_dir = None
        if self.is_wsl:
            import glob
            downloads_matches = glob.glob("/mnt/c/Users/*/Downloads")
            if downloads_matches:
                initial_dir = downloads_matches[0]
        
        path = filedialog.askopenfilename(
            initialdir=initial_dir,
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if path:
            self.load_file_from_path(path)

    def load_file_from_path(self, path):
        """Load and process JSON from a file path"""
        try:
            with open(path, "r") as f:
                json_data = json.load(f)
            self.process_json_data(json_data)
            self.status["text"] = f"Loaded: {os.path.basename(path)}"
        except json.JSONDecodeError as e:
            messagebox.showerror("Invalid JSON", 
                f"Could not parse JSON file:\n{e}",
                parent=self.root)
        except Exception as e:
            messagebox.showerror("Error", 
                f"Could not load file:\n{e}",
                parent=self.root)

    def process_json_data(self, json_data):
        """Process JSON data into DataFrame"""
        try:
            ratings = json_data["data"]["attributes"]["individual_ratings"]
        except KeyError as e:
            messagebox.showerror("Data Error", 
                f"Unexpected JSON structure. Missing key: {e}\n\n"
                "Expected structure:\n"
                "{\n"
                '  "data": {\n'
                '    "attributes": {\n'
                '      "individual_ratings": [...]\n'
                "    }\n"
                "  }\n"
                "}\n\n"
                "The VA.gov API format may have changed.",
                parent=self.root)
            return
        
        if not ratings:
            messagebox.showwarning("No Data", 
                "The JSON contains no disability ratings.\n\n"
                "This might mean:\n"
                "- You don't have any rated disabilities\n"
                "- You're not logged in properly\n"
                "- The API returned empty data",
                parent=self.root)
            return
        
        df = pd.DataFrame([
            {
                "Decision": r.get("decision"),
                "Rating %": r.get("rating_percentage"),
                "Code": r.get("diagnostic_type_code"),
                "Condition": r.get("diagnostic_type_name"),
                "Description": r.get("diagnostic_text"),
                "Static": r.get("static_ind")
            }
            for r in ratings
        ])
        
        df["Rating %"] = df["Rating %"].fillna("N/A")
        df["Code"] = df["Code"].fillna("N/A")
        
        # Capitalize first letter of condition and description for readability
        df["Condition"] = df["Condition"].apply(lambda x: x.capitalize() if isinstance(x, str) else x)
        df["Description"] = df["Description"].apply(lambda x: x.capitalize() if isinstance(x, str) else x)
        
        df["Static"] = df["Static"].apply(lambda x: "Yes" if x is True else ("No" if x is False else "N/A"))
        
        self.data = df.copy()
        self.original_data = df.copy()
        self.filtered_data = df.copy()
        self.current_sort_col = None
        self.display_data(df, default_sort=True)
        
        # Update rating display
        self.update_rating_display()
        
        # Show summary
        total_count = len(df)
        service_connected = len(df[df["Decision"] == "Service Connected"])
        
        final_rating, _ = self.calculate_combined_rating()
        rating_text = f"{final_rating}%" if final_rating is not None else "N/A"
        
        messagebox.showinfo("Data Loaded", 
            f"Successfully loaded {total_count} disability ratings\n\n"
            f"Service Connected: {service_connected}\n"
            f"Not Service Connected: {total_count - service_connected}\n\n"
            f"Combined VA Rating: {rating_text}",
            parent=self.root)

    def display_data(self, df, default_sort=False):
        """Display data in the tree view"""
        for row in self.tree.get_children():
            self.tree.delete(row)

        if default_sort:
            df = self.custom_default_sort(df)

        for _, row in df.iterrows():
            values = list(row.values)
            self.tree.insert("", "end", values=values)

    def custom_default_sort(self, df):
        """Default sort: Service Connected first, then by rating percentage descending"""
        def sort_key(row):
            decision = row["Decision"]
            pct = row["Rating %"]
            try:
                pct_val = float(pct) if pct != "N/A" else -1
            except:
                pct_val = -1
            service_conn_priority = 0 if decision == "Service Connected" else 1
            return (service_conn_priority, -pct_val)

        sorted_df = df.copy()
        sorted_df["__sort_key__"] = sorted_df.apply(sort_key, axis=1)
        sorted_df = sorted_df.sort_values("__sort_key__").drop(columns="__sort_key__")
        return sorted_df

    def sort_by_column(self, col):
        """Sort by clicked column"""
        if self.filtered_data.empty:
            return

        desc = True
        if self.current_sort_col == col:
            desc = not self.current_sort_desc

        self.current_sort_col = col
        self.current_sort_desc = desc

        df = self.filtered_data.copy()
        try:
            df[col] = df[col].replace("N/A", -1).astype(float)
        except:
            pass

        df = df.sort_values(by=col, ascending=not desc)
        self.display_data(df)

    def apply_filters_and_search(self, event=None):
        """Apply filters and search to data"""
        df = self.original_data.copy()

        svc_filter = self.service_var.get()
        static_filter = self.static_var.get()

        if svc_filter == "Service Connected":
            df = df[df["Decision"] == "Service Connected"]
        elif svc_filter == "Not Service Connected":
            df = df[df["Decision"] == "Not Service Connected"]

        if static_filter == "Static":
            df = df[df["Static"] == "Yes"]
        elif static_filter == "Non-Static":
            df = df[df["Static"] == "No"]

        query = self.search_var.get().strip().lower()
        if query:
            df = df[df.apply(lambda row: query in str(row).lower(), axis=1)]

        self.filtered_data = df
        self.display_data(df, default_sort=True)

    def export_prompt(self):
        """Prompt for export format"""
        if self.filtered_data.empty:
            messagebox.showinfo("Export", "No data to export.", parent=self.root)
            return

        prompt_text = (
            "Select export format by number:\n"
            "1 - CSV\n"
            "2 - TXT (tab-separated)\n"
            "3 - Markdown\n"
            "4 - XLSX (Excel)"
        )
        choice = simpledialog.askstring("Export Format", prompt_text, parent=self.root)
        if not choice:
            return

        choice = choice.strip()
        if choice == "1":
            self.export_csv()
        elif choice == "2":
            self.export_txt()
        elif choice == "3":
            self.export_md()
        elif choice == "4":
            self.export_xlsx()
        else:
            messagebox.showerror("Export", "Invalid choice. Please enter 1, 2, 3, or 4.", parent=self.root)

    def export_csv(self):
        """Export to CSV"""
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            self.filtered_data.to_csv(path, index=False)
            messagebox.showinfo("Export", f"CSV exported to:\n{path}", parent=self.root)
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export CSV:\n{e}", parent=self.root)

    def export_txt(self):
        """Export to tab-separated text file"""
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if not path:
            return
        try:
            self.filtered_data.to_csv(path, index=False, sep="\t")
            messagebox.showinfo("Export", f"Text file exported to:\n{path}", parent=self.root)
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export text file:\n{e}", parent=self.root)

    def export_md(self):
        """Export to Markdown table"""
        path = filedialog.asksaveasfilename(defaultextension=".md", filetypes=[("Markdown files", "*.md")])
        if not path:
            return
        try:
            md_table = self.filtered_data.to_markdown(index=False)
            with open(path, "w", encoding="utf-8") as f:
                f.write(md_table)
            messagebox.showinfo("Export", f"Markdown file exported to:\n{path}", parent=self.root)
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export markdown file:\n{e}", parent=self.root)

    def export_xlsx(self):
        """Export to Excel file"""
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
        if not path:
            return
        try:
            self.filtered_data.to_excel(path, index=False)
            messagebox.showinfo("Export", f"Excel file exported to:\n{path}", parent=self.root)
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export Excel file:\n{e}", parent=self.root)

    def reset_sort(self):
        """Reset to default sort"""
        if not self.filtered_data.empty:
            self.display_data(self.filtered_data, default_sort=True)

if __name__ == "__main__":
    root = tk.Tk()
    app = VAParserApp(root)
    root.mainloop()
