import tkinter as tk
from tkinter import ttk, messagebox

from database import (
    connect_db, add_patient, get_patients,
    add_doctor, get_doctors,
    add_appointment, get_appointments,
    add_bill, get_bills,
    get_appointment_count, get_bill_count
)

root = tk.Tk()
root.title("Hospital Management System")
root.geometry("1100x650")
root.minsize(900, 550)
root.configure(bg="#F1F5F9")

sidebar = tk.Frame(root, bg="#1E293B", width=220)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(sidebar,text="HOSPITAL\nMANAGEMENT",bg="#1E293B",fg="white",font=("Arial", 16, "bold")).pack(pady=30)
content = tk.Frame(root, bg="#F1F5F9")
content.pack(side="left", fill="both", expand=True)

header = tk.Frame(content, bg="white", height=70)
header.pack(fill="x")
header.pack_propagate(False)

header_label = tk.Label(header,text="Hospital Dashboard",bg="white",fg="#1E293B",font=("Arial", 20, "bold"))
header_label.pack(side="left", padx=25, pady=18)

page_frame = tk.Frame(content, bg="#F1F5F9")
page_frame.pack(fill="both", expand=True, padx=25, pady=20)

def page_title(title):
    tk.Label(page_frame,text=title,bg="#F1F5F9",fg="#1E293B",font=("Arial", 20, "bold")).pack(anchor="w", pady=10)
def make_table(columns, widths=None):
    frame = tk.Frame(page_frame, bg="white")
    frame.pack(fill="both", expand=True, pady=10)

    tree = ttk.Treeview(frame,columns=columns,show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=(widths or {}).get(col, 130))

    scroll = ttk.Scrollbar(frame,orient="vertical",command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    scroll.pack(side="right", fill="y")
    tree.pack(fill="both", expand=True)

    return tree


def make_button(parent, text, command, color="#2563EB", width=12):
    tk.Button(parent,text=text,command=command,bg=color,fg="white",width=width).pack(side="left", padx=5)
def delete_record(table, record_id):
    conn = connect_db()
    conn.execute(f"DELETE FROM {table} WHERE id=?",(record_id,))
    conn.commit()
    conn.close()

def dashboard_page():
    page_title("Welcome to Hospital Management System")

    cards = tk.Frame(page_frame, bg="#F1F5F9")
    cards.pack(fill="x", pady=20)

    values = [
        ("Total Patients", len(get_patients())),
        ("Total Doctors", len(get_doctors())),
        ("Appointments", get_appointment_count()),
        ("Total Bills", get_bill_count())
    ]

    for title, value in values:
        card = tk.Frame(cards, bg="white", height=110)
        card.pack(side="left", padx=8, fill="both", expand=True)
        card.pack_propagate(False)
        tk.Label(card,text=title,bg="white",fg="#64748B",font=("Arial", 12)).pack(pady=(20, 8))
        tk.Label(card,text=str(value),bg="white",fg="#0F172A",font=("Arial", 22, "bold")).pack()

def person_page(kind):
    is_patient = kind == "Patient"
    table_name = "patients" if is_patient else "doctors"
    prefix = "P" if is_patient else "D"
    get_data = get_patients if is_patient else get_doctors
    add_data = add_patient if is_patient else add_doctor

    if is_patient:
        fields = [
            ("Name", "entry", 25),
            ("Age", "entry", 15),
            ("Gender", ["Male", "Female", "Other"], 22),
            ("Phone", "entry", 15),
            ("Address", "entry", 25)
        ]

        columns = ("ID", "Name", "Age", "Gender", "Phone", "Address")
        widths = {"ID": 70, "Address": 200}

    else:
        fields = [
            ("Name", "entry", 25),
            ("Specialization", [
                "Cardiology", "Neurology", "Orthopedics",
                "Dermatology", "Pediatrics", "General Medicine",
                "Gynecology", "ENT", "Other"
            ], 22),
            ("Phone", "entry", 25),
            ("Email", "entry", 25)
        ]

        columns = ("ID", "Name", "Specialization", "Phone", "Email")
        widths = {"ID": 80}

    page_title(kind + " Management")

    form = tk.Frame(page_frame, bg="white", padx=15, pady=10)
    form.pack(fill="x", pady=5)

    variables = {}

    for index, (name, field_type, width) in enumerate(fields):
        row, pair = divmod(index, 2)
        col = pair * 2
        var = tk.StringVar()
        variables[name] = var
        tk.Label(form,text=name,bg="white").grid(row=row, column=col, sticky="w")
        if field_type == "entry":
            widget = tk.Entry(form,textvariable=var,width=width)
        else:
            widget = ttk.Combobox(
                form,
                textvariable=var,
                values=field_type,
                width=width,
                state="readonly" if is_patient else "normal"
            )

        widget.grid(row=row, column=col + 1, padx=10, pady=5)

    tree = make_table(columns, widths)
    search_var = tk.StringVar()

    def display_rows(rows=None):

        tree.delete(*tree.get_children())

        for item in rows if rows is not None else get_data():

            values = (f"{prefix}{item[0]:03d}",) + tuple(item[1:])

            tree.insert(
                "",
                "end",
                iid=str(item[0]),
                values=values
            )

    def clear_fields():

        for var in variables.values():
            var.set("")

        if tree.selection():
            tree.selection_remove(tree.selection())

    def get_values():

        data = [var.get().strip() for var in variables.values()]

        if not all(data):
            messagebox.showerror("Error", "Fill all fields")
            return None

        if is_patient:

            name, age, gender, phone, address = data

            if not age.isdigit() or not 0 <= int(age) <= 120:
                messagebox.showerror("Error", "Invalid age")
                return None

            if not phone.isdigit() or len(phone) != 10:
                messagebox.showerror(
                    "Error",
                    "Phone must contain 10 digits"
                )
                return None

            return [name, int(age), gender, phone, address]

        name, specialization, phone, email = data

        if not phone.isdigit() or len(phone) != 10:
            messagebox.showerror(
                "Error",
                "Phone must contain 10 digits"
            )
            return None

        if "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showerror("Error", "Enter a valid email")
            return None

        return data

    def select_row(event):

        selected = tree.selection()

        if selected:

            values = tree.item(selected[0], "values")[1:]

            for var, value in zip(variables.values(), values):
                var.set(value)

    def register():

        data = get_values()

        if data is None:
            return

        record_id = add_data(*data)

        messagebox.showinfo(
            "Success",
            f"{kind} {prefix}{record_id:03d} registered"
        )

        display_rows()
        clear_fields()

    def update():

        selected = tree.selection()
        data = get_values()

        if not selected:
            messagebox.showerror(
                "Error",
                f"Select a {kind.lower()}"
            )
            return

        if data is None:
            return

        if is_patient:

            sql = """
                UPDATE patients
                SET name=?, age=?, gender=?, phone=?, address=?
                WHERE id=?
            """

        else:

            sql = """
                UPDATE doctors
                SET name=?, specialization=?, phone=?, email=?
                WHERE id=?
            """

        conn = connect_db()

        conn.execute(
            sql,
            (*data, int(selected[0]))
        )

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", f"{kind} updated")

        display_rows()
        clear_fields()

    def delete():

        selected = tree.selection()

        if not selected:
            messagebox.showerror(
                "Error",
                f"Select a {kind.lower()}"
            )
            return

        if messagebox.askyesno(
            "Confirm",
            f"Delete this {kind.lower()}?"
        ):

            delete_record(table_name, int(selected[0]))

            display_rows()
            clear_fields()

            messagebox.showinfo("Success", f"{kind} deleted")

    tree.bind("<<TreeviewSelect>>", select_row)

    buttons = tk.Frame(form, bg="white")

    buttons.grid(
        row=(len(fields) + 1) // 2,
        column=0,
        columnspan=4,
        pady=10
    )

    make_button(buttons, "Register", register)
    make_button(buttons, "Update", update, "#D97706")
    make_button(buttons, "Delete", delete, "#DC2626")
    make_button(buttons, "Clear", clear_fields, "#64748B")

    search_frame = tk.Frame(page_frame, bg="#F1F5F9")
    search_frame.pack(fill="x", pady=5)

    tk.Label(
        search_frame,
        text=f"Search {kind}:",
        bg="#F1F5F9"
    ).pack(side="left", padx=5)

    tk.Entry(
        search_frame,
        textvariable=search_var,
        width=25
    ).pack(side="left", padx=5)

    def search():

        keyword = search_var.get().strip().lower()

        matches = [
            item for item in get_data()
            if keyword in f"{prefix}{item[0]:03d}".lower()
            or keyword in str(item[1]).lower()
        ]

        display_rows(matches)

    make_button(search_frame, "Search", search, "#0F766E")
    make_button(search_frame, "Show All", display_rows, "#64748B")

    display_rows()


def patient_page():
    person_page("Patient")


def doctor_page():
    person_page("Doctor")
def appointment_page():
    page_title("Appointment Management")

    form = tk.Frame(
        page_frame,
        bg="white",
        padx=15,
        pady=10
    )

    form.pack(fill="x", pady=5)

    patient_var = tk.StringVar()
    doctor_var = tk.StringVar()
    date_var = tk.StringVar()
    time_var = tk.StringVar()
    reason_var = tk.StringVar()

    patients = {
        f"P{p[0]:03d} - {p[1]}": p[0]
        for p in get_patients()
    }

    doctors = {
        f"D{d[0]:03d} - {d[1]}": d[0]
        for d in get_doctors()
    }

    def add_field(label, var, row, col, choices=None):

        tk.Label(
            form,
            text=label,
            bg="white"
        ).grid(row=row, column=col, sticky="w")

        if choices is None:

            widget = tk.Entry(
                form,
                textvariable=var,
                width=30
            )

        else:

            widget = ttk.Combobox(
                form,
                textvariable=var,
                values=list(choices),
                state="readonly",
                width=28
            )

        widget.grid(row=row, column=col + 1, padx=10, pady=5)

    add_field("Patient", patient_var, 0, 0, patients)
    add_field("Doctor", doctor_var, 0, 2, doctors)
    add_field("Date", date_var, 1, 0)
    add_field("Time", time_var, 1, 2)
    add_field("Reason", reason_var, 2, 0)

    tree = make_table(
        ("ID", "Patient", "Doctor", "Date", "Time", "Reason"),
        {"ID": 70, "Reason": 200}
    )

    def load():

        tree.delete(*tree.get_children())

        for item in get_appointments():

            tree.insert(
                "",
                "end",
                iid=str(item[0]),
                values=(f"A{item[0]:03d}", *item[1:6])
            )

    def clear():

        for var in (
            patient_var,
            doctor_var,
            date_var,
            time_var,
            reason_var
        ):
            var.set("")

        if tree.selection():
            tree.selection_remove(tree.selection())

    def book():

        values = (
            patient_var,
            doctor_var,
            date_var,
            time_var,
            reason_var
        )

        if not all(v.get().strip() for v in values):
            messagebox.showerror(
                "Error",
                "Please fill all fields"
            )
            return

        appointment_id = add_appointment(
            patients[patient_var.get()],
            doctors[doctor_var.get()],
            date_var.get().strip(),
            time_var.get().strip(),
            reason_var.get().strip()
        )

        messagebox.showinfo(
            "Success",
            f"Appointment A{appointment_id:03d} booked"
        )

        load()
        clear()

    def delete():

        selected = tree.selection()

        if not selected:
            messagebox.showerror(
                "Error",
                "Select an appointment"
            )

        elif messagebox.askyesno(
            "Confirm",
            "Delete this appointment?"
        ):

            delete_record("appointments", int(selected[0]))

            load()
            clear()

            messagebox.showinfo(
                "Success",
                "Appointment deleted"
            )

    buttons = tk.Frame(form, bg="white")

    buttons.grid(
        row=3,
        column=0,
        columnspan=4,
        pady=10
    )

    make_button(buttons, "Book Appointment", book, width=16)
    make_button(buttons, "Delete", delete, "#DC2626")
    make_button(buttons, "Clear", clear, "#64748B")

    load()
def billing_page():

    page_title("Billing Management")

    form = tk.Frame(
        page_frame,
        bg="white",
        padx=15,
        pady=10
    )

    form.pack(fill="x", pady=5)

    patient_var = tk.StringVar()
    consultation_var = tk.StringVar()
    medicine_var = tk.StringVar()
    other_var = tk.StringVar()

    total_var = tk.StringVar(value="Total: ₹0.00")

    patients = {
        f"P{p[0]:03d} - {p[1]}": p[0]
        for p in get_patients()
    }

    def add_field(label, var, row, col, choices=None):

        tk.Label(
            form,
            text=label,
            bg="white"
        ).grid(row=row, column=col, sticky="w")

        if choices is not None:

            widget = ttk.Combobox(
                form,
                textvariable=var,
                values=list(choices),
                state="readonly",
                width=28
            )

        else:

            widget = tk.Entry(
                form,
                textvariable=var,
                width=25
            )

        widget.grid(row=row, column=col + 1, padx=10, pady=5)

    add_field("Patient", patient_var, 0, 0, patients)
    add_field("Consultation Fee", consultation_var, 0, 2)
    add_field("Medicine Charges", medicine_var, 1, 0)
    add_field("Other Charges", other_var, 1, 2)

    tk.Label(
        form,
        textvariable=total_var,
        bg="white",
        fg="#2563EB",
        font=("Arial", 16, "bold")
    ).grid(row=2, column=0, columnspan=4, pady=10)

    tree = make_table(
        (
            "ID",
            "Patient",
            "Consultation",
            "Medicines",
            "Other Charges",
            "Total"
        ),
        {"ID": 70}
    )

    def load():

        tree.delete(*tree.get_children())

        for bill in get_bills():

            tree.insert(
                "",
                "end",
                iid=str(bill[0]),
                values=(
                    f"B{bill[0]:03d}",
                    bill[1],
                    f"₹{bill[2]:.2f}",
                    f"₹{bill[3]:.2f}",
                    f"₹{bill[4]:.2f}",
                    f"₹{bill[5]:.2f}"
                )
            )

    def get_charges():

        try:

            amounts = [
                float(v.get() or 0)
                for v in (
                    consultation_var,
                    medicine_var,
                    other_var
                )
            ]

            if min(amounts) < 0:
                raise ValueError

            return amounts

        except ValueError:

            messagebox.showerror(
                "Error",
                "Enter valid charges (zero or more)"
            )

            return None

    def calculate():

        amounts = get_charges()

        if amounts is not None:
            total_var.set(f"Total: ₹{sum(amounts):.2f}")

    def clear():

        for var in (
            patient_var,
            consultation_var,
            medicine_var,
            other_var
        ):
            var.set("")

        total_var.set("Total: ₹0.00")

        if tree.selection():
            tree.selection_remove(tree.selection())

    def save():

        if not patient_var.get():
            messagebox.showerror(
                "Error",
                "Select a patient"
            )
            return

        amounts = get_charges()

        if amounts is None:
            return

        total = sum(amounts)

        bill_id = add_bill(
            patients[patient_var.get()],
            *amounts,
            total
        )

        messagebox.showinfo(
            "Success",
            f"Bill B{bill_id:03d} saved"
        )

        load()
        clear()

    def delete():

        selected = tree.selection()

        if not selected:
            messagebox.showerror(
                "Error",
                "Select a bill"
            )

        elif messagebox.askyesno(
            "Confirm",
            "Delete this bill?"
        ):

            delete_record("bills", int(selected[0]))

            load()
            clear()

            messagebox.showinfo(
                "Success",
                "Bill deleted"
            )

    buttons = tk.Frame(form, bg="white")

    buttons.grid(
        row=3,
        column=0,
        columnspan=4,
        pady=10
    )

    make_button(buttons, "Calculate Total", calculate, "#0F766E", 15)
    make_button(buttons, "Save Bill", save)
    make_button(buttons, "Delete", delete, "#DC2626")
    make_button(buttons, "Clear", clear, "#64748B")

    load()
def show_page(name):

    for widget in page_frame.winfo_children():
        widget.destroy()

    header_label.config(text=name)

    pages = {
        "Dashboard": dashboard_page,
        "Patients": patient_page,
        "Doctors": doctor_page,
        "Appointments": appointment_page,
        "Billing": billing_page
    }

    pages[name]()
for name in (
    "Dashboard",
    "Patients",
    "Doctors",
    "Appointments",
    "Billing"
):

    tk.Button(
        sidebar,
        text=name,
        bg="#1E293B",
        fg="white",
        font=("Arial", 12),
        bd=0,
        anchor="w",
        padx=25,
        pady=12,
        activebackground="#334155",
        activeforeground="white",
        command=lambda page=name: show_page(page)
    ).pack(fill="x", padx=10, pady=3)

show_page("Dashboard")
root.mainloop()