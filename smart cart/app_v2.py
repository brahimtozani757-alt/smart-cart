import customtkinter as ctk
from tkinter import ttk  # Import ttk for Treeview

# Product prices and names
products = {
    1: {"name": "Apple", "price": 0.5},
    2: {"name": "Banana", "price": 0.8},
    3: {"name": "Orange", "price": 1.2},
    4: {"name": "Grapes", "price": 1.5},
    5: {"name": "Mango", "price": 2.0},
    6: {"name": "Pineapple", "price": 3.0},
    7: {"name": "Strawberry", "price": 2.5},
    8: {"name": "Blueberry", "price": 4.0},
    9: {"name": "Watermelon", "price": 3.5},
    10: {"name": "Peach", "price": 5.0},
    11: {"name": "Cherry", "price": 6.0},
}

# Function to load inventory from inventory.txt
def load_inventory():
    inventory = {}
    try:
        with open("inventory.txt", "r") as file:
            for line in file:
                if ":" in line:
                    product_id, quantity = map(int, line.strip().split(":"))
                    inventory[product_id] = quantity
    except FileNotFoundError:
        display_error("Error: inventory.txt not found.")
        exit()
    return inventory

# Function to save inventory back to inventory.txt
def save_inventory(inventory):
    try:
        with open("inventory.txt", "w") as file:
            for product_id, quantity in inventory.items():
                file.write(f"{product_id}:{quantity}\n")
    except Exception as e:
        display_error(f"Error: Failed to save inventory: {e}")

# Function to display errors as red text on the left edge
def display_error(message):
    error_label.configure(text=message)

# Function to handle adding products to the cart
def add_to_cart():
    try:
        product_id = int(product_id_entry.get())
        quantity = int(quantity_entry.get())

        if product_id not in products:
            display_error(f"Error: Product ID {product_id} not found.")
            return

        if product_id not in inventory:
            display_error(f"Error: Product ID {product_id} not found in inventory.")
            return

        if inventory[product_id] < quantity:
            display_error(f"Error: Insufficient stock for Product ID {product_id}. Only {inventory[product_id]} left.")
            return

        # Add to cart and update inventory
        product_name = products[product_id]["name"]
        product_price = products[product_id]["price"]
        cart.append((product_id, product_name, quantity))
        inventory[product_id] -= quantity
        cart_tree.insert("", "end", values=(product_id, product_name, quantity, f"${product_price * quantity:.2f}"))
        product_id_entry.delete(0, "end")
        quantity_entry.delete(0, "end")
        display_error("")  # Clear error message

    except ValueError:
        display_error("Error: Please enter valid product ID and quantity.")

# Function to remove a selected order from the cart
def remove_order():
    selected_item = cart_tree.focus()
    if not selected_item:
        display_error("Error: No order selected to remove.")
        return

    # Get the selected item's values
    item = cart_tree.item(selected_item)
    product_id, product_name, quantity, _ = item["values"]

    # Remove the item from the cart and update inventory
    cart_tree.delete(selected_item)
    cart.remove((product_id, product_name, quantity))
    inventory[product_id] += quantity  # Restore the quantity back to inventory
    display_error(f"Success: Order for {product_name} removed.")

# Function to calculate the total price
def calculate_total():
    total_price = 0
    try:
        for product_id, product_name, quantity in cart:
            total_price += products[product_id]["price"] * quantity
        save_inventory(inventory)  # Save updated inventory to file
        display_error(f"Total price for all products: ${total_price:.2f}")
        restart_app()  # Restart the application after showing the total
    except Exception as e:
        display_error(f"Error: Failed to calculate total: {e}")

# Function to restart the application
def restart_app():
    global cart
    cart.clear()  # Clear the cart
    cart_tree.delete(*cart_tree.get_children())  # Clear the Treeview
    product_id_entry.delete(0, "end")
    quantity_entry.delete(0, "end")
    display_error("The application has been reset.")

# Function to toggle full-screen mode
def toggle_fullscreen(event=None):
    global fullscreen
    fullscreen = not fullscreen
    if fullscreen:
        root.overrideredirect(True)  # Remove window decorations
        root.geometry(f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}+0+0")  # Full-screen dimensions
    else:
        root.overrideredirect(False)  # Restore window decorations

# Function to exit full-screen mode
def exit_fullscreen(event=None):
    global fullscreen
    fullscreen = False
    root.overrideredirect(False)  # Restore window decorations

# Load inventory
inventory = load_inventory()
cart = []  # List to store product IDs, names, and quantities

# Create the GUI window
ctk.set_appearance_mode("Dark")  # Modes: "System" (default), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (default), "green", "dark-blue"

root = ctk.CTk()
root.title("Place Holder")
fullscreen = True
root.overrideredirect(True)  # Remove window decorations for full-screen
root.geometry(f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}+0+0")  # Full-screen dimensions

# Error label (left edge)
error_label = ctk.CTkLabel(root, text="", font=("Roboto", 14), text_color="red", anchor="w")
error_label.pack(fill="x", padx=10, pady=5)

# Title label
title_label = ctk.CTkLabel(root, text="Place Holder", font=("Roboto", 28, "bold"))
title_label.pack(pady=20)

# Product ID input
input_frame = ctk.CTkFrame(root, corner_radius=15)
input_frame.pack(pady=20, padx=20, fill="x")

ctk.CTkLabel(input_frame, text="Product ID:", font=("Roboto", 16)).grid(row=0, column=0, padx=10, pady=10)
product_id_entry = ctk.CTkEntry(input_frame, font=("Roboto", 14), width=300)
product_id_entry.grid(row=0, column=1, padx=10, pady=10)

ctk.CTkLabel(input_frame, text="Quantity:", font=("Roboto", 16)).grid(row=1, column=0, padx=10, pady=10)
quantity_entry = ctk.CTkEntry(input_frame, font=("Roboto", 14), width=300)
quantity_entry.grid(row=1, column=1, padx=10, pady=10)

# Add to cart button
add_button = ctk.CTkButton(root, text="Add to Cart", command=add_to_cart, corner_radius=15, height=50, width=200)
add_button.pack(pady=10)

# Cart list
cart_frame = ctk.CTkFrame(root, corner_radius=15)
cart_frame.pack(pady=20, padx=20, fill="both", expand=True)

columns = ("Product ID", "Product Name", "Quantity", "Subtotal")
cart_tree = ttk.Treeview(cart_frame, columns=columns, show="headings", height=10)
cart_tree.heading("Product ID", text="Product ID")
cart_tree.heading("Product Name", text="Product Name")
cart_tree.heading("Quantity", text="Quantity")
cart_tree.heading("Subtotal", text="Subtotal")
cart_tree.column("Product ID", anchor="center", width=100)
cart_tree.column("Product Name", anchor="center", width=300)  # Adjusted width for Product Name
cart_tree.column("Quantity", anchor="center", width=100)
cart_tree.column("Subtotal", anchor="center", width=150)
cart_tree.pack(fill="both", expand=True)

# Remove order button
remove_button = ctk.CTkButton(root, text="Remove Order", command=remove_order, corner_radius=15, height=50, width=200)
remove_button.pack(pady=10)

# Calculate total button
calculate_button = ctk.CTkButton(root, text="Calculate Total", command=calculate_total, corner_radius=15, height=50, width=200)
calculate_button.pack(pady=10)

# Bind F11 for full-screen toggle and Escape to exit full-screen
root.bind("<F11>", toggle_fullscreen)
root.bind("<Escape>", exit_fullscreen)

# Run the GUI event loop
root.mainloop()