
import tkinter as tk
from tkinter import ttk, messagebox
import database as db
from datetime import datetime

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# APPLICATION COLORS
BG = "#F3F6FB"
SIDEBAR = "#172554"
PRIMARY = "#2563EB"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
GREEN = "#16A34A"
RED = "#DC2626"
ORANGE = "#EA8A15"


class InventoryApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Inventory Management System")
        self.root.geometry("1250x750")
        self.root.minsize(1050, 650)
        self.root.configure(bg=BG)

        self.selected_product_id = None

        self.setup_style()
        self.create_layout()
        self.show_dashboard()

    # STYLE
    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=WHITE,
            foreground=TEXT,
            rowheight=30,
            fieldbackground=WHITE,
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground=TEXT,
            font=("Arial", 10, "bold")
        )

    # MAIN LAYOUT
    def create_layout(self):

        self.sidebar = tk.Frame(
            self.root, bg=SIDEBAR, width=220
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="📦 INVENTORY",
            bg=SIDEBAR,
            fg=WHITE,
            font=("Arial", 17, "bold")
        ).pack(pady=(30, 8))

        tk.Label(
            self.sidebar,
            text="Management System",
            bg=SIDEBAR,
            fg="#CBD5E1"
        ).pack(pady=(0, 30))

        menu_items = [
            ("Dashboard 1", self.show_dashboard),
            ("Dashboard 2", self.show_analytics),
            ("Products", self.show_products),
            ("Stock Management", self.show_stock),
            ("Monthly Reports", self.show_reports)
        ]

        for name, command in menu_items:
            tk.Button(
                self.sidebar,
                text="  " + name,
                command=command,
                bg=SIDEBAR,
                fg=WHITE,
                activebackground=PRIMARY,
                activeforeground=WHITE,
                relief="flat",
                anchor="w",
                padx=15,
                pady=13,
                font=("Arial", 11),
                cursor="hand2"
            ).pack(fill="x", padx=8, pady=3)

        tk.Label(
            self.sidebar,
            text="Python + SQLite",
            bg=SIDEBAR,
            fg="#94A3B8"
        ).pack(side="bottom", pady=20)

        self.main_area = tk.Frame(self.root, bg=BG)
        self.main_area.pack(
            side="left", fill="both", expand=True
        )

    # CLEAR SCREEN
    def clear_screen(self):
        for widget in self.main_area.winfo_children():
            widget.destroy()

    # HEADER
    def page_header(self, title, subtitle):
        header = tk.Frame(self.main_area, bg=BG)
        header.pack(fill="x", padx=25, pady=(20, 15))

        tk.Label(
            header, text=title, bg=BG, fg=TEXT,
            font=("Arial", 22, "bold")
        ).pack(anchor="w")

        tk.Label(
            header, text=subtitle, bg=BG,
            fg="#64748B", font=("Arial", 10)
        ).pack(anchor="w", pady=5)

    # SUMMARY CARD
    def create_card(self, parent, title, value, color):
        card = tk.Frame(
            parent, bg=WHITE,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )

        tk.Label(
            card, text=title, bg=WHITE,
            fg="#64748B", font=("Arial", 10)
        ).pack(anchor="w", padx=15, pady=(15, 5))

        tk.Label(
            card, text=str(value), bg=WHITE,
            fg=color, font=("Arial", 18, "bold")
        ).pack(anchor="w", padx=15, pady=(0, 15))

        return card

    # DASHBOARD 1
    def show_dashboard(self):
        self.clear_screen()

        self.page_header(
            "Inventory Overview",
            "Welcome to your Inventory Management Dashboard"
        )

        total = db.get_total_products()
        stock = db.get_total_stock()
        low = len(db.get_low_stock_products())
        out = len(db.get_out_of_stock())
        value = db.get_inventory_value()

        cards = tk.Frame(self.main_area, bg=BG)
        cards.pack(fill="x", padx=25)

        card_data = [
            ("Total Products", total, PRIMARY),
            ("Total Stock Units", stock, GREEN),
            ("Low Stock Items", low, ORANGE),
            ("Out of Stock", out, RED),
            ("Inventory Value", f"Rs. {value:,.2f}", SIDEBAR)
        ]

        for i, (title, amount, color) in enumerate(card_data):
            card = self.create_card(
                cards, title, amount, color
            )
            card.grid(
                row=0, column=i, sticky="nsew",
                padx=5, pady=5
            )
            cards.columnconfigure(i, weight=1)

        section = tk.LabelFrame(
            self.main_area,
            text="Recent Products",
            bg=WHITE, fg=TEXT,
            font=("Arial", 11, "bold"),
            padx=10, pady=10
        )
        section.pack(
            fill="both", expand=True,
            padx=25, pady=20
        )

        columns = (
            "ID", "Name", "Category",
            "Supplier", "Quantity", "Purchase Price"
        )

        table = ttk.Treeview(
            section, columns=columns,
            show="headings", height=10
        )

        for col in columns:
            table.heading(col, text=col)
            table.column(col, width=125, anchor="center")

        table.pack(fill="both", expand=True)

        for row in db.get_products()[:15]:
            table.insert(
                "", "end",
                values=(
                    row[0], row[1], row[2],
                    row[3], row[4], f"Rs. {row[5]:.2f}"
                )
            )

        tk.Button(
            section, text="Manage Products",
            command=self.show_products,
            bg=PRIMARY, fg=WHITE,
            relief="flat", padx=15, pady=8
        ).pack(anchor="e", pady=10)

    # DASHBOARD 2
    def show_analytics(self):
        self.clear_screen()

        self.page_header(
            "Inventory Analytics",
            "Visual analysis of products and stock"
        )

        categories = db.get_category_totals()
        monthly = db.get_monthly_movements()

        charts = tk.Frame(self.main_area, bg=BG)
        charts.pack(fill="both", expand=True, padx=20, pady=10)

        pie_frame = tk.LabelFrame(
            charts,
            text="Category-wise Stock Distribution",
            bg=WHITE, padx=10, pady=10
        )
        pie_frame.pack(
            side="left", fill="both",
            expand=True, padx=5
        )

        fig1 = Figure(figsize=(5, 4), dpi=90)
        ax1 = fig1.add_subplot(111)

        labels = [r[0] for r in categories]
        quantities = [r[1] for r in categories]

        if quantities and sum(quantities) > 0:
            ax1.pie(
                quantities, labels=labels,
                autopct="%1.1f%%", startangle=90
            )
            ax1.set_title("Stock by Category")
        else:
            ax1.text(
                0.5, 0.5, "No stock data available",
                ha="center", va="center"
            )

        canvas1 = FigureCanvasTkAgg(fig1, pie_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill="both", expand=True)

        bar_frame = tk.LabelFrame(
            charts,
            text="Monthly Stock Movement",
            bg=WHITE, padx=10, pady=10
        )
        bar_frame.pack(
            side="left", fill="both",
            expand=True, padx=5
        )

        fig2 = Figure(figsize=(5, 4), dpi=90)
        ax2 = fig2.add_subplot(111)

        months = [r[0] for r in monthly]
        stock_in = [r[1] for r in monthly]
        stock_out = [r[2] for r in monthly]

        if months:
            x = list(range(len(months)))

            ax2.bar(
                [i - 0.2 for i in x],
                stock_in, width=0.4, label="Stock In"
            )
            ax2.bar(
                [i + 0.2 for i in x],
                stock_out, width=0.4, label="Stock Out"
            )

            ax2.set_xticks(x)
            ax2.set_xticklabels(months, rotation=30)
            ax2.legend()
            ax2.set_ylabel("Quantity")
            ax2.set_title("Monthly Stock In / Out")
        else:
            ax2.text(
                0.5, 0.5, "No movement data available",
                ha="center", va="center"
            )

        fig2.tight_layout()

        canvas2 = FigureCanvasTkAgg(fig2, bar_frame)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill="both", expand=True)

    # PRODUCT MANAGEMENT
    def show_products(self):
        self.clear_screen()

        self.page_header(
            "Product Management",
            "Add, edit, delete, search and filter products"
        )

        form = tk.LabelFrame(
            self.main_area, text="Product Details",
            bg=WHITE, padx=10, pady=10
        )
        form.pack(fill="x", padx=25, pady=5)

        self.entries = {}

        fields = [
            ("Product Name", "name"),
            ("Category", "category"),
            ("Supplier", "supplier"),
            ("Quantity", "quantity"),
            ("Purchase Price", "purchase"),
            ("Selling Price", "selling"),
            ("Low Stock Limit", "low")
        ]

        for i, (label, key) in enumerate(fields):
            r = i // 4
            c = (i % 4) * 2

            tk.Label(
                form, text=label, bg=WHITE, fg=TEXT
            ).grid(row=r, column=c, sticky="w", padx=5, pady=5)

            entry = tk.Entry(form, width=18)
            entry.grid(row=r, column=c + 1, padx=5, pady=5)
            self.entries[key] = entry

        buttons = tk.Frame(form, bg=WHITE)
        buttons.grid(
            row=2, column=0, columnspan=8,
            sticky="w", pady=10
        )

        self.make_button(buttons, "Add Product", self.add_product)
        self.make_button(buttons, "Update Product", self.edit_product)
        self.make_button(buttons, "Delete Product", self.remove_product)
        self.make_button(buttons, "Clear Form", self.clear_form)

        search_frame = tk.Frame(self.main_area, bg=BG)
        search_frame.pack(fill="x", padx=25, pady=10)

        tk.Label(
            search_frame, text="Search:", bg=BG
        ).pack(side="left")

        self.search_var = tk.StringVar()

        tk.Entry(
            search_frame, textvariable=self.search_var,
            width=25
        ).pack(side="left", padx=8)

        self.search_var.trace_add(
            "write", lambda *args: self.refresh_products()
        )

        tk.Label(
            search_frame, text="Category:", bg=BG
        ).pack(side="left", padx=5)

        self.category_var = tk.StringVar(value="All")

        self.category_combo = ttk.Combobox(
            search_frame,
            textvariable=self.category_var,
            values=["All"] + db.get_categories(),
            state="readonly", width=18
        )
        self.category_combo.pack(side="left", padx=5)

        self.category_combo.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_products()
        )

        table_frame = tk.Frame(self.main_area, bg=WHITE)
        table_frame.pack(
            fill="both", expand=True,
            padx=25, pady=5
        )

        columns = (
            "ID", "Name", "Category", "Supplier",
            "Quantity", "Purchase", "Selling", "Low Limit"
        )

        self.product_table = ttk.Treeview(
            table_frame, columns=columns,
            show="headings"
        )

        for col in columns:
            self.product_table.heading(col, text=col)
            self.product_table.column(
                col, width=110, anchor="center"
            )

        self.product_table.pack(fill="both", expand=True)

        self.product_table.bind(
            "<<TreeviewSelect>>", self.select_product
        )

        self.refresh_products()

    def make_button(self, parent, text, command):
        tk.Button(
            parent, text=text, command=command,
            bg=PRIMARY, fg=WHITE, relief="flat",
            padx=10, pady=7, cursor="hand2"
        ).pack(side="left", padx=5)

    def clear_form(self):
        self.selected_product_id = None
        for entry in self.entries.values():
            entry.delete(0, tk.END)

        if hasattr(self, "product_table"):
            for item in self.product_table.selection():
                self.product_table.selection_remove(item)

    def refresh_products(self):
        if not hasattr(self, "product_table"):
            return

        for item in self.product_table.get_children():
            self.product_table.delete(item)

        rows = db.get_products(
            self.search_var.get(),
            self.category_var.get()
        )

        for row in rows:
            self.product_table.insert(
                "", "end", values=row[:8]
            )

        self.category_combo["values"] = (
            ["All"] + db.get_categories()
        )

    def select_product(self, event):
        selected = self.product_table.selection()

        if not selected:
            return

        values = self.product_table.item(
            selected[0], "values"
        )

        self.selected_product_id = int(values[0])

        keys = [
            "name", "category", "supplier",
            "quantity", "purchase", "selling", "low"
        ]

        for key, value in zip(keys, values[1:]):
            self.entries[key].delete(0, tk.END)
            self.entries[key].insert(0, str(value))

    def add_product(self):
        try:
            name = self.entries["name"].get().strip()
            category = self.entries["category"].get().strip()
            supplier = self.entries["supplier"].get().strip()

            quantity = int(self.entries["quantity"].get())
            purchase = float(self.entries["purchase"].get())
            selling = float(self.entries["selling"].get())
            low = int(self.entries["low"].get())

            if not name or not category:
                raise ValueError("Name and category are required.")

            if quantity < 0 or purchase < 0 or selling < 0 or low < 0:
                raise ValueError("Values cannot be negative.")

            db.add_product(
                name, category, supplier,
                quantity, purchase, selling, low
            )

            messagebox.showinfo("Success", "Product added successfully!")
            self.clear_form()
            self.refresh_products()
            self.show_dashboard()

        except (ValueError, TypeError) as e:
            messagebox.showerror("Input Error", str(e))
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def edit_product(self):
        if not self.selected_product_id:
            messagebox.showwarning("Select Product", "Select a product first.")
            return

        try:
            name = self.entries["name"].get().strip()
            category = self.entries["category"].get().strip()
            supplier = self.entries["supplier"].get().strip()

            purchase = float(self.entries["purchase"].get())
            selling = float(self.entries["selling"].get())
            low = int(self.entries["low"].get())

            if not name or not category:
                raise ValueError("Name and category are required.")

            if purchase < 0 or selling < 0 or low < 0:
                raise ValueError("Values cannot be negative.")

            updated = db.update_product(
                self.selected_product_id,
                name, category, supplier,
                purchase, selling, low
            )

            if updated:
                messagebox.showinfo("Success", "Product updated!")
            else:
                messagebox.showwarning("Not Found", "Product not found.")

            self.clear_form()
            self.refresh_products()

        except (ValueError, TypeError) as e:
            messagebox.showerror("Input Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def remove_product(self):
        if not self.selected_product_id:
            messagebox.showwarning("Select Product", "Select a product first.")
            return

        if messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this product?"
        ):
            try:
                db.delete_product(self.selected_product_id)
                messagebox.showinfo("Deleted", "Product deleted successfully!")
                self.clear_form()
                self.refresh_products()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    # STOCK MANAGEMENT
    def show_stock(self):
        self.clear_screen()

        self.page_header(
            "Stock Management",
            "Record stock received and stock issued"
        )

        form = tk.LabelFrame(
            self.main_area, text="Stock Transaction",
            bg=WHITE, padx=15, pady=15
        )
        form.pack(fill="x", padx=25, pady=10)

        tk.Label(form, text="Product ID:", bg=WHITE).grid(row=0, column=0, padx=5)
        self.stock_product = tk.Entry(form, width=15)
        self.stock_product.grid(row=0, column=1, padx=5)

        tk.Label(form, text="Movement:", bg=WHITE).grid(row=0, column=2, padx=5)

        self.stock_type = ttk.Combobox(
            form, values=["IN", "OUT"],
            state="readonly", width=12
        )
        self.stock_type.set("IN")
        self.stock_type.grid(row=0, column=3, padx=5)

        tk.Label(form, text="Quantity:", bg=WHITE).grid(row=1, column=0, padx=5, pady=10)
        self.stock_quantity = tk.Entry(form, width=15)
        self.stock_quantity.grid(row=1, column=1, padx=5)

        tk.Label(form, text="Note:", bg=WHITE).grid(row=1, column=2, padx=5)
        self.stock_note = tk.Entry(form, width=20)
        self.stock_note.grid(row=1, column=3, padx=5)

        tk.Button(
            form, text="Save Transaction",
            command=self.save_stock,
            bg=GREEN, fg=WHITE, padx=15, pady=8
        ).grid(row=1, column=4, padx=10)

        history = tk.LabelFrame(
            self.main_area, text="Recent Stock Movements",
            bg=WHITE, padx=10, pady=10
        )
        history.pack(fill="both", expand=True, padx=25, pady=10)

        columns = ("ID", "Product", "Type", "Quantity", "Note", "Date")

        self.stock_table = ttk.Treeview(
            history, columns=columns, show="headings"
        )

        for col in columns:
            self.stock_table.heading(col, text=col)
            self.stock_table.column(col, width=130, anchor="center")

        self.stock_table.pack(fill="both", expand=True)
        self.refresh_stock()

    def save_stock(self):
        try:
            product_id = int(self.stock_product.get())
            quantity = int(self.stock_quantity.get())
            movement = self.stock_type.get()
            note = self.stock_note.get().strip()

            db.update_stock(product_id, movement, quantity, note)

            messagebox.showinfo("Success", "Stock updated successfully!")

            self.stock_product.delete(0, tk.END)
            self.stock_quantity.delete(0, tk.END)
            self.stock_note.delete(0, tk.END)

            self.refresh_stock()

        except (ValueError, TypeError) as e:
            messagebox.showerror("Stock Error", str(e))
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def refresh_stock(self):
        for item in self.stock_table.get_children():
            self.stock_table.delete(item)

        for row in db.get_recent_movements():
            self.stock_table.insert("", "end", values=row)

    # MONTHLY REPORT
    def show_reports(self):
        self.clear_screen()

        self.page_header(
            "Monthly Inventory Reports",
            "View monthly stock in and stock out summaries"
        )

        frame = tk.Frame(
            self.main_area, bg=WHITE, padx=20, pady=20
        )
        frame.pack(fill="both", expand=True, padx=25, pady=15)

        tk.Label(
            frame, text="Select Month:",
            bg=WHITE, font=("Arial", 11, "bold")
        ).pack(anchor="w")

        self.report_month = tk.StringVar()

        months = db.get_available_months()
        if not months:
            months = [datetime.now().strftime("%Y-%m")]

        self.report_month.set(months[0])

        combo = ttk.Combobox(
            frame, textvariable=self.report_month,
            values=months, state="readonly", width=20
        )
        combo.pack(anchor="w", pady=10)

        tk.Button(
            frame, text="Generate Report",
            command=self.generate_report,
            bg=PRIMARY, fg=WHITE, padx=15, pady=8
        ).pack(anchor="w", pady=5)

        self.report_output = tk.Text(
            frame, height=15,
            font=("Consolas", 11),
            bg="#F8FAFC", fg=TEXT
        )
        self.report_output.pack(fill="both", expand=True, pady=15)

        self.generate_report()

    def generate_report(self):
        month = self.report_month.get()
        rows = db.get_monthly_report(month)

        stock_in = stock_out = 0
        count_in = count_out = 0

        for movement, quantity, count in rows:
            if movement == "IN":
                stock_in, count_in = quantity, count
            elif movement == "OUT":
                stock_out, count_out = quantity, count

        self.report_output.delete("1.0", tk.END)

        self.report_output.insert(
            tk.END,
            f"""
========================================
       MONTHLY INVENTORY REPORT
========================================

Month                  : {month}

Total Stock Received   : {stock_in}
Total Stock Issued     : {stock_out}

Stock IN Transactions  : {count_in}
Stock OUT Transactions : {count_out}

Net Stock Movement     : {stock_in - stock_out}

========================================
       END OF REPORT
========================================
"""
        )


def run_app():
    root = tk.Tk()
    InventoryApp(root)
    root.mainloop()
