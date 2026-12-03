
from tkinter import *
from tkinter import ttk, messagebox
import mysql.connector

# DATABASE CONNECTION

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="ayush0811",
        database="campus_bus_db"
    )


root = Tk()
root.title("Campus Bus Management System")
root.geometry("1120x750")
root.configure(bg="#EEE6F7")


# COMMON FUNCTIONS

def clear():
    for widget in root.winfo_children():
        widget.destroy()


def heading(text):
    Label(root, text=text,
          font=("Calibri", 23, "bold"),
          bg="#EEE6F7", fg="#674486").pack(pady=20)


# LOGIN PAGE

def login_page():
    clear()
    heading("CAMPUS BUS MANAGEMENT SYSTEM")

    Label(root, text="LOGIN",
          font=("Calibri", 19, "bold"),
          bg="#EEE6F7").pack(pady=20)

    Label(root, text="Username",
          font=("Calibri", 14), bg="#EEE6F7").pack()

    username = Entry(root, font=("Calibri", 14))
    username.pack(pady=8)

    Label(root, text="Password",
          font=("Calibri", 14), bg="#EEE6F7").pack()

    password = Entry(root, show="*", font=("Calibri", 14))
    password.pack(pady=8)

    def login():
        u = username.get().strip()
        p = password.get().strip()

        if u == "admin" and p == "admin123":
            admin_dashboard()
            return

        try:
            db = connect_db()
            cur = db.cursor()

            cur.execute("""
                SELECT student_id FROM students
                WHERE register_no=%s AND student_name=%s
            """, (u, p))

            result = cur.fetchone()
            db.close()

            if result:
                student_dashboard(result[0])
            else:
                messagebox.showerror(
                    "Error", "Invalid Username or Password"
                )

        except Exception as e:
            messagebox.showerror("Error", str(e))

    Button(root, text="LOGIN",
           width=22, bg="#9472B4", fg="white",
           font=("Calibri", 13, "bold"),
           command=login).pack(pady=20)

    Label(root,
          text="Student Login: Register Number and Student Name",
          bg="#EEE6F7", fg="#674486").pack()


# DISPLAY DATABASE TABLE

def show_table(table, student_id=None):
    clear()
    heading(table.upper() + " DETAILS")

    try:
        db = connect_db()
        cur = db.cursor()

        if table == "bookings" and student_id is not None:
            cur.execute(
                "SELECT * FROM bookings WHERE student_id=%s",
                (student_id,)
            )
        else:
            cur.execute("SELECT * FROM " + table)

        columns = [d[0] for d in cur.description]

        frame = Frame(root)
        frame.pack(fill=BOTH, expand=True, padx=15, pady=10)

        tree = ttk.Treeview(
            frame, columns=columns,
            show="headings", height=20
        )

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=130)

        for row in cur.fetchall():
            tree.insert("", END, values=row)

        tree.pack(fill=BOTH, expand=True)

        db.close()

        def go_back():
            if student_id is None:
                admin_dashboard()
            else:
                student_dashboard(student_id)

        Button(root, text="BACK",
               command=go_back).pack(pady=12)

    except Exception as e:
        messagebox.showerror("Error", str(e))


# ADMIN ADD / UPDATE / DELETE

def manage_table(table):
    clear()
    heading(table.upper() + " MANAGEMENT")

    try:
        db = connect_db()
        cur = db.cursor()
        cur.execute("SHOW COLUMNS FROM " + table)
        details = cur.fetchall()
        columns = [row[0] for row in details]

        auto_columns = [
            row[0] for row in details
            if "auto_increment" in str(row[5]).lower()
        ]

        cur.execute(
            "SHOW KEYS FROM " + table +
            " WHERE Key_name='PRIMARY'"
        )
        primary_keys = [row[4] for row in cur.fetchall()]
        db.close()

        if not primary_keys:
            messagebox.showerror(
                "Error", "Primary key not found"
            )
            admin_dashboard()
            return

        entries = {}

        form = Frame(root, bg="#EEE6F7")
        form.pack(pady=10)

        for i, col in enumerate(columns):
            if col in auto_columns:
                continue

            Label(form, text=col,
                  bg="#EEE6F7",
                  font=("Calibri", 11)).grid(
                      row=i // 4 * 2,
                      column=i % 4,
                      padx=8, pady=3
                  )

            ent = Entry(form, width=18)
            ent.grid(
                row=i // 4 * 2 + 1,
                column=i % 4,
                padx=8, pady=3
            )
            entries[col] = ent

        tree = ttk.Treeview(
            root, columns=columns,
            show="headings", height=12
        )
        tree.pack(fill=BOTH, expand=True, padx=15, pady=8)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)

        selected = [None]

        def refresh():
            tree.delete(*tree.get_children())

            db = connect_db()
            cur = db.cursor()
            cur.execute("SELECT * FROM " + table)

            for row in cur.fetchall():
                tree.insert("", END, values=row)

            db.close()
            selected[0] = None

        def select_record(event):
            item = tree.focus()

            if not item:
                return

            values = tree.item(item, "values")
            selected[0] = values

            for col, ent in entries.items():
                ent.delete(0, END)
                ent.insert(0, values[columns.index(col)])

        tree.bind("<<TreeviewSelect>>", select_record)

        def add_record():
            try:
                names = list(entries.keys())
                values = [entries[c].get() for c in names]

                if any(v.strip() == "" for v in values):
                    messagebox.showerror(
                        "Error", "Fill all fields"
                    )
                    return

                db = connect_db()
                cur = db.cursor()

                marks = ",".join(["%s"] * len(names))

                cur.execute(
                    "INSERT INTO " + table +
                    " (" + ",".join(names) +
                    ") VALUES (" + marks + ")",
                    values
                )

                db.commit()
                db.close()

                messagebox.showinfo("Success", "Record Added")
                refresh()

            except Exception as e:
                messagebox.showerror("Error", str(e))

        def update_record():
            if selected[0] is None:
                messagebox.showerror(
                    "Error", "Select a record first"
                )
                return

            try:
                update_cols = [
                    c for c in entries if c not in primary_keys
                ]

                if not update_cols:
                    messagebox.showerror(
                        "Error", "No fields to update"
                    )
                    return

                set_values = [entries[c].get() for c in update_cols]

                where = " AND ".join(
                    pk + "=%s" for pk in primary_keys
                )

                key_values = [
                    selected[0][columns.index(pk)]
                    for pk in primary_keys
                ]

                db = connect_db()
                cur = db.cursor()

                cur.execute(
                    "UPDATE " + table + " SET " +
                    ",".join(c + "=%s" for c in update_cols) +
                    " WHERE " + where,
                    set_values + key_values
                )

                db.commit()
                db.close()

                messagebox.showinfo("Success", "Record Updated")
                refresh()

            except Exception as e:
                messagebox.showerror("Error", str(e))

        def delete_record():
            if selected[0] is None:
                messagebox.showerror(
                    "Error", "Select a record first"
                )
                return

            if messagebox.askyesno(
                "Confirm", "Do you want to delete this record?"
            ):
                try:
                    where = " AND ".join(
                        pk + "=%s" for pk in primary_keys
                    )

                    key_values = [
                        selected[0][columns.index(pk)]
                        for pk in primary_keys
                    ]

                    db = connect_db()
                    cur = db.cursor()

                    cur.execute(
                        "DELETE FROM " + table +
                        " WHERE " + where,
                        key_values
                    )

                    db.commit()
                    db.close()

                    messagebox.showinfo(
                        "Success", "Record Deleted"
                    )
                    refresh()

                except Exception as e:
                    messagebox.showerror("Error", str(e))

        buttons = Frame(root, bg="#EEE6F7")
        buttons.pack(pady=8)

        Button(buttons, text="ADD",
               command=add_record).grid(
                   row=0, column=0, padx=8
               )

        Button(buttons, text="UPDATE",
               command=update_record).grid(
                   row=0, column=1, padx=8
               )

        Button(buttons, text="DELETE",
               command=delete_record).grid(
                   row=0, column=2, padx=8
               )

        Button(buttons, text="REFRESH",
               command=refresh).grid(
                   row=0, column=3, padx=8
               )

        Button(root, text="BACK TO DASHBOARD",
               command=admin_dashboard).pack(pady=10)

        refresh()

    except Exception as e:
        messagebox.showerror("Error", str(e))


# ADMIN DASHBOARD

def admin_dashboard():
    clear()
    heading("ADMIN DASHBOARD")

    Label(root, text="Welcome, Admin!",
          font=("Calibri", 16),
          bg="#EEE6F7").pack()

    frame = Frame(root, bg="#EEE6F7")
    frame.pack(pady=25)

    modules = [
        ("Student Details", "students"),
        ("Driver Details", "drivers"),
        ("Bus Details", "buses"),
        ("Bus Seat Details", "bus_seats"),
        ("Route Details", "routes"),
        ("Stop Details", "stops"),
        ("Route Stop Details", "route_stops"),
        ("Trip Details", "trips"),
        ("Booking Details", "bookings")
    ]

    for i, (name, table) in enumerate(modules):
        Button(
            frame, text=name,
            width=24, height=2,
            bg="#9472B4", fg="white",
            font=("Calibri", 12),
            command=lambda t=table: manage_table(t)
        ).grid(
            row=i // 3, column=i % 3,
            padx=10, pady=10
        )

    Button(root, text="LOGOUT",
           bg="#674486", fg="white",
           command=login_page).pack(pady=15)


# STUDENT DASHBOARD

def student_dashboard(student_id):
    clear()
    heading("STUDENT DASHBOARD")

    Label(root, text="Welcome, Student!",
          font=("Calibri", 16),
          bg="#EEE6F7").pack()

    frame = Frame(root, bg="#EEE6F7")
    frame.pack(pady=30)

    options = [
        ("My Profile", "students"),
        ("Driver Details", "drivers"),
        ("Bus Details", "buses"),
        ("Route Details", "routes"),
        ("Stop Details", "stops"),
        ("Trip Details", "trips"),
        ("My Bookings", "bookings")
    ]

    for i, (name, table) in enumerate(options):
        Button(
            frame, text=name,
            width=24, height=2,
            bg="#9472B4", fg="white",
            font=("Calibri", 12),
            command=lambda t=table: show_table(
                t, student_id
            )
        ).grid(
            row=i // 2, column=i % 2,
            padx=12, pady=10
        )

    Button(
        root, text="LOGOUT",
        bg="#674486", fg="white",
        command=login_page
    ).pack(pady=20)


# START APPLICATION

login_page()
root.mainloop()
