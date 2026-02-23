import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


class ContactManager:

    def __init__(self, root):
        self.root = root
        self.root.title("Contact Management System")
        self.root.geometry("850x500")
        self.root.resizable(False, False)

        self.create_database()
        self.create_variables()
        self.create_ui()
        self.load_contacts()

    # ---------------- Database ---------------- #

    def create_database(self):
        self.conn = sqlite3.connect("contacts.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT,
                address TEXT
            )
        """)
        self.conn.commit()

    # ---------------- Variables ---------------- #

    def create_variables(self):
        self.name_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.address_var = tk.StringVar()
        self.search_var = tk.StringVar()

    # ---------------- UI ---------------- #

    def create_ui(self):

        # Left Frame (Form)
        form_frame = tk.LabelFrame(self.root, text="Contact Details", padx=15, pady=15)
        form_frame.place(x=20, y=20, width=300, height=450)

        tk.Label(form_frame, text="Name").grid(row=0, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.name_var, width=25).grid(row=1, column=0, pady=5)

        tk.Label(form_frame, text="Phone").grid(row=2, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.phone_var, width=25).grid(row=3, column=0, pady=5)

        tk.Label(form_frame, text="Email").grid(row=4, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.email_var, width=25).grid(row=5, column=0, pady=5)

        tk.Label(form_frame, text="Address").grid(row=6, column=0, sticky="w")
        ttk.Entry(form_frame, textvariable=self.address_var, width=25).grid(row=7, column=0, pady=5)

        ttk.Button(form_frame, text="Add", command=self.add_contact).grid(row=8, column=0, pady=10, sticky="ew")
        ttk.Button(form_frame, text="Update", command=self.update_contact).grid(row=9, column=0, pady=5, sticky="ew")
        ttk.Button(form_frame, text="Delete", command=self.delete_contact).grid(row=10, column=0, pady=5, sticky="ew")
        ttk.Button(form_frame, text="Clear", command=self.clear_fields).grid(row=11, column=0, pady=5, sticky="ew")

        # Right Frame (Table)
        table_frame = tk.Frame(self.root)
        table_frame.place(x=350, y=20, width=480, height=450)

        tk.Label(table_frame, text="Search").pack(anchor="w")
        ttk.Entry(table_frame, textvariable=self.search_var).pack(fill="x", pady=5)
        ttk.Button(table_frame, text="Search", command=self.search_contact).pack(pady=5)

        columns = ("ID", "Name", "Phone", "Email", "Address")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=90)

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.select_contact)

    # ---------------- CRUD Operations ---------------- #

    def add_contact(self):
        if not self.name_var.get() or not self.phone_var.get():
            messagebox.showwarning("Validation Error", "Name and Phone are required.")
            return

        self.cursor.execute("""
            INSERT INTO contacts (name, phone, email, address)
            VALUES (?, ?, ?, ?)
        """, (
            self.name_var.get(),
            self.phone_var.get(),
            self.email_var.get(),
            self.address_var.get()
        ))
        self.conn.commit()
        self.load_contacts()
        self.clear_fields()

    def load_contacts(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        self.cursor.execute("SELECT * FROM contacts")
        rows = self.cursor.fetchall()

        for row in rows:
            self.tree.insert("", "end", values=row)

    def delete_contact(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Selection Error", "Please select a contact.")
            return

        values = self.tree.item(selected, "values")
        self.cursor.execute("DELETE FROM contacts WHERE id=?", (values[0],))
        self.conn.commit()
        self.load_contacts()
        self.clear_fields()

    def update_contact(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Selection Error", "Please select a contact.")
            return

        values = self.tree.item(selected, "values")

        self.cursor.execute("""
            UPDATE contacts
            SET name=?, phone=?, email=?, address=?
            WHERE id=?
        """, (
            self.name_var.get(),
            self.phone_var.get(),
            self.email_var.get(),
            self.address_var.get(),
            values[0]
        ))
        self.conn.commit()
        self.load_contacts()
        self.clear_fields()

    def search_contact(self):
        query = self.search_var.get()

        for item in self.tree.get_children():
            self.tree.delete(item)

        self.cursor.execute("""
            SELECT * FROM contacts
            WHERE name LIKE ? OR phone LIKE ?
        """, (f"%{query}%", f"%{query}%"))

        for row in self.cursor.fetchall():
            self.tree.insert("", "end", values=row)

    def select_contact(self, event):
        selected = self.tree.focus()
        values = self.tree.item(selected, "values")

        if values:
            self.name_var.set(values[1])
            self.phone_var.set(values[2])
            self.email_var.set(values[3])
            self.address_var.set(values[4])

    def clear_fields(self):
        self.name_var.set("")
        self.phone_var.set("")
        self.email_var.set("")
        self.address_var.set("")


# ---------------- Run Application ---------------- #

if __name__ == "__main__":
    root = tk.Tk()
    app = ContactManager(root)
    root.mainloop()