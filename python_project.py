import tkinter as tk
from tkinter import scrolledtext
from datetime import datetime

class InventoryCLIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🛒 Inventory / Store Management CLI GUI")
        self.root.geometry("900x700")
        self.root.config(bg="#111")

        # Store items as: { name: {"qty": int, "qty_unit": str, "price": float, "price_unit": str} }
        self.inventory = {}
        # Sales record: list of dicts
        self.sales_record = []

        # Console output
        self.console = scrolledtext.ScrolledText(
            root, width=100, height=16, state='disabled',
            bg='black', fg='lime', font=('Consolas', 10)
        )
        self.console.pack(padx=10, pady=10)

        # Command entry field
        self.entry = tk.Entry(root, width=100, bg='black', fg='white', insertbackground='white', font=('Consolas', 10))
        self.entry.pack(padx=10, pady=(0,10))
        self.entry.bind("<Return>", self.run_command)

        # Function key shortcuts
        self.root.bind("<F1>", lambda e: self.show_help())
        self.root.bind("<F2>", lambda e: self.show_inventory())
        self.root.bind("<F3>", lambda e: self.run_command_text("add_item"))
        self.root.bind("<F4>", lambda e: self.run_command_text("update"))
        self.root.bind("<F5>", lambda e: self.run_command_text("remove_item"))
        self.root.bind("<F6>", lambda e: self.run_command_text("buy"))
        self.root.bind("<F7>", lambda e: self.clear_inventory())
        self.root.bind("<F8>", lambda e: self.log_shortcuts())

        # Canvas display
        self.canvas = tk.Canvas(root, width=850, height=320, bg="#222", highlightthickness=0)
        self.canvas.pack(padx=10, pady=10, fill="both", expand=True)

        self.log("🛍️ Welcome to the Inventory Management System!")
        self.log("Type commands below or press F1–F8 for shortcuts.")
        self.show_help()

    # ====== Logging ======
    def log(self, msg):
        self.console.config(state='normal')
        self.console.insert(tk.END, msg + "\n")
        self.console.config(state='disabled')
        self.console.see(tk.END)

    def run_command_text(self, cmd):
        self.entry.delete(0, tk.END)
        self.entry.insert(0, cmd)
        self.entry.focus()

    # ====== Command Handler ======
    def run_command(self, event):
        cmd_text = self.entry.get().strip()
        self.entry.delete(0, tk.END)
        if not cmd_text:
            return

        self.log(f"> {cmd_text}")
        parts = cmd_text.split()
        cmd = parts[0].lower()

        try:
            if cmd == "add_item" and len(parts) >= 6:
                name = parts[1]
                qty = int(parts[2])
                qty_unit = parts[3]
                price = float(parts[4])
                price_unit = parts[5]
                self.add_item(name, qty, qty_unit, price, price_unit)

            elif cmd == "update" and len(parts) >= 6:
                name = parts[1]
                qty = int(parts[2])
                qty_unit = parts[3]
                price = float(parts[4])
                price_unit = parts[5]
                self.update_item(name, qty, qty_unit, price, price_unit)

            elif cmd == "remove_item" and len(parts) >= 2:
                name = parts[1]
                self.remove_item(name)

            elif cmd == "buy" and len(parts) >= 4:
                name = parts[1]
                qty = int(parts[2])
                qty_unit = parts[3]
                self.buy_item(name, qty, qty_unit)

            elif cmd == "list":
                self.show_inventory()

            elif cmd == "sales":
                self.show_sales()

            elif cmd == "clear":
                self.clear_inventory()

            elif cmd == "help":
                self.show_help()

            else:
                self.log("❓ Unknown command. Type 'help' or press F1 for help.")

        except ValueError:
            self.log("⚠️ Error: Quantity and price must be numbers.")
        except Exception as e:
            self.log(f"❗ Error: {e}")

        self.update_canvas()

    # ====== Inventory Core ======
    def add_item(self, name, qty, qty_unit, price, price_unit):
        if name in self.inventory:
            self.log(f"⚠️ Item '{name}' already exists! Use update instead.")
        else:
            self.inventory[name] = {
                "qty": qty,
                "qty_unit": qty_unit,
                "price": price,
                "price_unit": price_unit
            }
            self.log(f"✅ Added '{name}' — {qty} {qty_unit}, ₱{price:.2f}/{price_unit}")
        self.update_canvas()

    def update_item(self, name, qty, qty_unit, price, price_unit):
        if name in self.inventory:
            self.inventory[name].update({
                "qty": qty,
                "qty_unit": qty_unit,
                "price": price,
                "price_unit": price_unit
            })
            self.log(f"✏️ Updated '{name}' — {qty} {qty_unit}, ₱{price:.2f}/{price_unit}")
        else:
            self.log(f"❌ Item '{name}' not found.")
        self.update_canvas()

    def remove_item(self, name):
        if name in self.inventory:
            del self.inventory[name]
            self.log(f"🗑️ Removed '{name}' from inventory.")
        else:
            self.log(f"❌ Item '{name}' not found.")
        self.update_canvas()

    def buy_item(self, name, qty, qty_unit):
        if name not in self.inventory:
            self.log(f"❌ Item '{name}' not found.")
            return

        item = self.inventory[name]
        if item["qty_unit"] != qty_unit:
            self.log(f"⚠️ Unit mismatch! '{name}' is tracked in {item['qty_unit']}, not {qty_unit}.")
            return

        if item["qty"] >= qty:
            item["qty"] -= qty
            total_cost = qty * item["price"]
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            # Record the sale
            sale = {
                "datetime": timestamp,
                "item": name,
                "qty": qty,
                "qty_unit": qty_unit,
                "total": total_cost,
                "price": item["price"],
                "price_unit": item["price_unit"]
            }
            self.sales_record.append(sale)

            self.log(f"🛒 Purchased {qty} {qty_unit} of '{name}' for ₱{total_cost:.2f} ({item['price']:.2f}/{item['price_unit']})")
            self.log(f"🕒 Sale recorded at {timestamp}")

            if item["qty"] == 0:
                self.log(f"⚠️ '{name}' is now out of stock!")
        else:
            self.log(f"⚠️ Not enough stock for '{name}'. Available: {item['qty']} {item['qty_unit']}")
        self.update_canvas()

    def clear_inventory(self):
        self.inventory.clear()
        self.log("🧹 Inventory cleared.")
        self.update_canvas()

    # ====== Display ======
    def show_inventory(self):
        if not self.inventory:
            self.log("[Inventory is empty]")
        else:
            self.log("📦 Current Inventory:")
            for item, info in self.inventory.items():
                self.log(f" - {item}: {info['qty']} {info['qty_unit']}, ₱{info['price']:.2f}/{info['price_unit']}")

    def show_sales(self):
        if not self.sales_record:
            self.log("[No sales recorded yet]")
            return

        self.log("🧾 Sales Record:")
        for sale in self.sales_record:
            self.log(
                f" {sale['datetime']} | {sale['item']} | {sale['qty']} {sale['qty_unit']} | ₱{sale['total']:.2f} "
                f"({sale['price']:.2f}/{sale['price_unit']})"
            )

    def show_help(self):
        self.log("📘 Available Commands:")
        self.log(" add_item <name> <qty> <qty_unit> <price> <price_unit>  - Add item (e.g. add_item rice 10 sacks 45.00 sack)")
        self.log(" update <name> <qty> <qty_unit> <price> <price_unit>    - Update item info")
        self.log(" remove_item <name>                                    - Remove an item")
        self.log(" buy <name> <qty> <qty_unit>                           - Purchase items (reduce stock + record sale)")
        self.log(" list                                                  - Display inventory list")
        self.log(" sales                                                 - Show sales record")
        self.log(" clear                                                 - Clear all inventory")
        self.log(" help                                                  - Show help message")
        self.log(" 💡 Shortcuts: F1=Help | F2=List | F3=Add | F4=Update | F5=Remove | F6=Buy | F7=Clear | F8=Keys")

    def log_shortcuts(self):
        self.log("🎹 Function Key Shortcuts:")
        self.log(" F1 - Help")
        self.log(" F2 - List Inventory")
        self.log(" F3 - Add Item (prefills command box)")
        self.log(" F4 - Update Item (prefills command box)")
        self.log(" F5 - Remove Item (prefills command box)")
        self.log(" F6 - Buy Item (prefills command box)")
        self.log(" F7 - Clear Inventory")
        self.log(" F8 - Show Shortcut Keys")

    # ====== Canvas ======
    def update_canvas(self):
        self.canvas.delete("all")
        if not self.inventory:
            self.canvas.create_text(425, 150, text="(Inventory Empty)", fill="gray", font=("Arial", 14))
            return

        x, y = 30, 40
        col_width = 180
        row_height = 100
        max_cols = 4

        for i, (name, info) in enumerate(self.inventory.items()):
            qty, qty_unit, price, price_unit = info["qty"], info["qty_unit"], info["price"], info["price_unit"]
            color = "#4CAF50" if qty > 0 else "#FF4444"

            self.canvas.create_rectangle(x, y, x + 150, y + 80, fill=color, outline="white", width=2)
            self.canvas.create_text(x + 75, y + 15, text=name, fill="white", font=('Arial', 10, 'bold'))
            self.canvas.create_text(x + 75, y + 40, text=f"Qty: {qty} {qty_unit}", fill="yellow", font=('Arial', 9))
            self.canvas.create_text(x + 75, y + 65, text=f"₱{price:.2f}/{price_unit}", fill="cyan", font=('Arial', 9))

            x += col_width
            if (i + 1) % max_cols == 0:
                x = 30
                y += row_height


# ====== Run App ======
if __name__ == "__main__":
    root = tk.Tk()
    app = InventoryCLIApp(root)
    root.mainloop()
