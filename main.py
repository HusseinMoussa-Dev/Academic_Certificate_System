import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path

from university import create_certificate, issue_certificate
from student import (
    process_certificate_package,
    decrypt_certificate_for_testing
)

from cryptography_operations import verify_certificate_signature

import json

from cryptography.exceptions import InvalidTag


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

root = tk.Tk()

root.title("Academic Certificate Exchange System")
root.geometry("850x650")
root.resizable(False, False)

BG_COLOR = "#F3F6FA"
PRIMARY_COLOR = "#183B66"
SUCCESS_COLOR = "#198754"
DANGER_COLOR = "#DC3545"

root.configure(bg=BG_COLOR)

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "TButton",
    font=("Arial", 11),
    padding=8
)

style.configure(
    "TLabel",
    background=BG_COLOR,
    font=("Arial", 11)
)


# ==========================================
# CLEAR WINDOW
# ==========================================

def clear_window():

    for widget in root.winfo_children():
        widget.destroy()


# ==========================================
# WELCOME SCREEN
# ==========================================

def show_home():

    clear_window()

    title = tk.Label(
        root,
        text="Academic Certificate Exchange System",
        font=("Arial", 23, "bold"),
        bg=BG_COLOR,
        fg=PRIMARY_COLOR
    )

    title.pack(pady=65)

    subtitle = tk.Label(
        root,
        text="Secure Academic Certificate Issuance and Verification",
        font=("Arial", 12),
        bg=BG_COLOR
    )

    subtitle.pack(pady=10)

    tk.Label(
        root,
        text="Select your role",
        font=("Arial", 15, "bold"),
        bg=BG_COLOR
    ).pack(pady=35)

    ttk.Button(
        root,
        text="University",
        command=show_university,
        width=25
    ).pack(pady=12)

    ttk.Button(
        root,
        text="Student",
        command=show_student,
        width=25
    ).pack(pady=12)

    tk.Label(
        root,
        text="Cryptography Course Project | 2026",
        bg=BG_COLOR,
        fg="gray"
    ).pack(side="bottom", pady=25)


# ==========================================
# UNIVERSITY DASHBOARD
# ==========================================

def show_university():

    clear_window()

    tk.Label(
        root,
        text="University Dashboard",
        font=("Arial", 22, "bold"),
        bg=BG_COLOR,
        fg=PRIMARY_COLOR
    ).pack(pady=25)

    form = tk.Frame(root, bg=BG_COLOR)
    form.pack(pady=15)

    fields = [
        ("Student Name", ""),
        ("Student ID", ""),
        ("Degree", ""),
        ("GPA", ""),
        ("Graduation Year", "")
    ]

    entries = {}

    for index, (label_text, default_value) in enumerate(fields):

        tk.Label(
            form,
            text=label_text,
            bg=BG_COLOR,
            font=("Arial", 11, "bold")
        ).grid(row=index, column=0, padx=15, pady=12, sticky="w")

        entry = ttk.Entry(form, width=40)

        entry.insert(0, default_value)

        entry.grid(row=index, column=1, padx=15, pady=12)

        entries[label_text] = entry

    def issue():

        try:

            student_name = entries["Student Name"].get().strip()
            student_id = entries["Student ID"].get().strip()
            degree = entries["Degree"].get().strip()
            gpa = entries["GPA"].get().strip()
            graduation_year = (
                entries["Graduation Year"].get().strip()
            )

            if not all([student_name, student_id, degree, gpa]):
                messagebox.showerror(
                    "Invalid Input",
                    "Please complete all fields."
                )
                return

            if not graduation_year.isdigit():
                messagebox.showerror(
                    "Invalid Input",
                    "Graduation year must be numeric."
                )
                return

            graduation_year = int(graduation_year)

            if not 1900 <= graduation_year <= 2100:
                messagebox.showerror(
                    "Invalid Input",
                    "Please enter a valid graduation year."
                )
                return

            certificate = create_certificate(
                student_name,
                student_id,
                degree,
                gpa,
                graduation_year
            )

            package_path = issue_certificate(certificate)

            messagebox.showinfo(
                "Success",
                f"Certificate issued successfully!\n\n"
                f"Certificate ID:\n{certificate['certificate_id']}\n\n"
                f"Encrypted package saved at:\n{package_path}"
            )

        except ValueError:

            messagebox.showerror(
                "Invalid Input",
                "Graduation year must be a valid number."
            )

        except Exception as error:

            messagebox.showerror(
                "Issuance Error",
                str(error)
            )

    ttk.Button(
        root,
        text="Issue Certificate",
        command=issue,
        width=25
    ).pack(pady=25)

    ttk.Button(
        root,
        text="Back to Home",
        command=show_home
    ).pack()


# ==========================================
# STUDENT DASHBOARD
# ==========================================

def show_student():

    clear_window()

    tk.Label(
        root,
        text="Student Dashboard",
        font=("Arial", 22, "bold"),
        bg=BG_COLOR,
        fg=PRIMARY_COLOR
    ).pack(pady=30)

    tk.Label(
        root,
        text="Select an encrypted certificate package",
        font=("Arial", 12),
        bg=BG_COLOR
    ).pack(pady=20)

    selected_file = tk.StringVar()

    ttk.Entry(
        root,
        textvariable=selected_file,
        width=65,
        state="readonly"
    ).pack(pady=10)

    result_frame = tk.Frame(root, bg=BG_COLOR)
    result_frame.pack(pady=20)

    result_frame_ref = [result_frame]

    def browse():

        file_path = filedialog.askopenfilename(
            title="Select Certificate Package",
            initialdir="received_packages",
            filetypes=[("JSON Files", "*.json")]
        )

        if file_path:
            selected_file.set(file_path)

            result_frame_ref[0].destroy()

            new_frame = tk.Frame(root, bg=BG_COLOR)
            new_frame.pack(pady=20)

            result_frame_ref[0] = new_frame

    def verify():

        package_path = selected_file.get()

        if not package_path:
            messagebox.showwarning(
                "Warning",
                "Please select a certificate package."
            )
            return

        try:

            is_valid, certificate = process_certificate_package(
                package_path
            )

            frame = result_frame_ref[0]

            for widget in frame.winfo_children():
                widget.destroy()

            if is_valid:

                tk.Label(
                    frame,
                    text="CERTIFICATE VERIFIED SUCCESSFULLY",
                    font=("Arial", 14, "bold"),
                    fg=SUCCESS_COLOR,
                    bg=BG_COLOR
                ).pack(pady=10)

                certificate_text = tk.Text(
                    frame,
                    width=75,
                    height=10,
                    font=("Consolas", 10)
                )

                certificate_text.pack()

                certificate_text.insert(
                    "1.0",
                    json.dumps(
                        certificate,
                        indent=4,
                        ensure_ascii=False
                    )
                )

                certificate_text.config(state="disabled")

            else:

                tk.Label(
                    frame,
                    text="CERTIFICATE VERIFICATION FAILED",
                    font=("Arial", 14, "bold"),
                    fg=DANGER_COLOR,
                    bg=BG_COLOR
                ).pack(pady=20)

        except InvalidTag:

            messagebox.showerror(
                "Security Error",
                "Certificate authentication failed!\n"
                "The encrypted package may have been modified."
            )

        except Exception as error:

            messagebox.showerror(
                "Verification Error",
                str(error)
            )

    # ======================================
    # S5 - INTERACTIVE RSA-PSS TAMPERING
    # ======================================

    def simulate_tampering():

        package_path = selected_file.get()

        if not package_path:
            messagebox.showwarning(
                "Warning",
                "Please select a certificate package first."
            )
            return

        try:

            certificate, signature = decrypt_certificate_for_testing(
                package_path
            )

            tamper_window = tk.Toplevel(root)
            tamper_window.title(
                "S5 - Certificate Tampering Simulation"
            )
            tamper_window.geometry("700x600")
            tamper_window.configure(bg=BG_COLOR)

            tk.Label(
                tamper_window,
                text="Simulate Certificate Tampering",
                font=("Arial", 17, "bold"),
                bg=BG_COLOR,
                fg=PRIMARY_COLOR
            ).pack(pady=15)

            tk.Label(
                tamper_window,
                text="Modify any certificate field below, then verify its signature.",
                bg=BG_COLOR,
                font=("Arial", 10)
            ).pack(pady=5)

            certificate_text = tk.Text(
                tamper_window,
                width=75,
                height=19,
                font=("Consolas", 10)
            )

            certificate_text.pack(pady=15)

            certificate_text.insert(
                "1.0",
                json.dumps(
                    certificate,
                    indent=4,
                    ensure_ascii=False
                )
            )

            def verify_modified_certificate():

                try:

                    modified_certificate = json.loads(
                        certificate_text.get("1.0", "end-1c")
                    )

                    is_valid = verify_certificate_signature(
                        modified_certificate,
                        signature
                    )

                    if is_valid:

                        messagebox.showinfo(
                            "RSA-PSS Verification",
                            "Signature verification SUCCESSFUL!\n"
                            "Certificate integrity is preserved."
                        )

                    else:

                        messagebox.showerror(
                            "RSA-PSS Verification",
                            "SIGNATURE VERIFICATION FAILED!\n\n"
                            "The certificate has been modified.\n"
                            "Its authenticity and integrity cannot be verified."
                        )

                except json.JSONDecodeError:

                    messagebox.showerror(
                        "Invalid JSON",
                        "Please enter valid JSON certificate data."
                    )

            ttk.Button(
                tamper_window,
                text="Verify Digital Signature",
                command=verify_modified_certificate,
                width=30
            ).pack(pady=15)

        except InvalidTag:

            messagebox.showerror(
                "Security Error",
                "AES-GCM authentication failed!"
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

    # ======================================
    # DASHBOARD BUTTONS
    # ======================================

    ttk.Button(
        root,
        text="Browse Certificate",
        command=browse,
        width=25
    ).pack(pady=10)

    ttk.Button(
        root,
        text="Verify Certificate",
        command=verify,
        width=25
    ).pack(pady=10)

    ttk.Button(
        root,
        text="Simulate Certificate Tampering",
        command=simulate_tampering,
        width=35
    ).pack(pady=10)

    ttk.Button(
        root,
        text="Back to Home",
        command=show_home
    ).pack(pady=15)


# ==========================================
# START APPLICATION
# ==========================================
show_home()

root.mainloop()
