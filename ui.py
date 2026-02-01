"""GUI module for password wallet using tkinter."""

import tkinter as tk
from tkinter import ttk, messagebox
import pyperclip
import os
from crypto import hash_master_password, verify_master_password, derive_key_from_password
from crypto import encrypt_password, decrypt_password
from db import (
    init_database, database_exists, set_master_password, get_master_password_hash,
    add_password, get_passwords, get_password, delete_password
)


class PasswordWalletApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Password Wallet")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
        self.master_password = None
        self.encryption_key = None
        
        if not database_exists():
            init_database()
        
        self.show_login_screen()
    
    def show_login_screen(self):
        """Display login/setup screen."""
        self.clear_window()
        
        frame = ttk.Frame(self.root, padding="20")
        frame.pack(expand=True)
        
        ttk.Label(frame, text="Password Wallet", font=("Arial", 18, "bold")).pack(pady=10)
        
        hash_data = get_master_password_hash()
        is_first_time = hash_data is None
        
        if is_first_time:
            ttk.Label(frame, text="Set Master Password", font=("Arial", 12)).pack(pady=10)
        else:
            ttk.Label(frame, text="Enter Master Password", font=("Arial", 12)).pack(pady=10)
        
        ttk.Label(frame, text="Master Password:").pack(anchor="w", pady=(10, 0))
        password_entry = ttk.Entry(frame, show="*", width=40)
        password_entry.pack(pady=5)
        
        if is_first_time:
            ttk.Label(frame, text="Confirm Password:").pack(anchor="w", pady=(10, 0))
            confirm_entry = ttk.Entry(frame, show="*", width=40)
            confirm_entry.pack(pady=5)
            
            def setup_password():
                pwd = password_entry.get()
                confirm = confirm_entry.get()
                
                if not pwd:
                    messagebox.showerror("Error", "Password cannot be empty")
                    return
                
                if pwd != confirm:
                    messagebox.showerror("Error", "Passwords do not match")
                    return
                
                if len(pwd) < 6:
                    messagebox.showerror("Error", "Password must be at least 6 characters")
                    return
                
                hash_hex, salt_hex = hash_master_password(pwd)
                set_master_password(hash_hex, salt_hex)
                
                self.master_password = pwd
                self.encryption_key = derive_key_from_password(pwd, bytes.fromhex(salt_hex))
                self.show_dashboard()
            
            ttk.Button(frame, text="Set Password", command=setup_password).pack(pady=20)
        else:
            def login():
                pwd = password_entry.get()
                hash_data = get_master_password_hash()
                
                if not verify_master_password(pwd, hash_data[0], hash_data[1]):
                    messagebox.showerror("Error", "Invalid master password")
                    return
                
                self.master_password = pwd
                self.encryption_key = derive_key_from_password(pwd, bytes.fromhex(hash_data[1]))
                self.show_dashboard()
            
            ttk.Button(frame, text="Login", command=login).pack(pady=20)
    
    def show_dashboard(self):
        """Display main dashboard."""
        self.clear_window()
        
        frame = ttk.Frame(self.root, padding="10")
        frame.pack(fill="both", expand=True)
        
        ttk.Label(frame, text="Password Wallet", font=("Arial", 16, "bold")).pack(pady=10)
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=10)
        
        ttk.Button(button_frame, text="Add Password", command=self.show_add_password).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Logout", command=self.logout).pack(side="left", padx=5)
        
        ttk.Label(frame, text="Your Passwords:", font=("Arial", 11, "bold")).pack(anchor="w", pady=(20, 10))
        
        # Create scrollable frame for passwords
        canvas = tk.Canvas(frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        passwords = get_passwords()
        
        if not passwords:
            ttk.Label(scrollable_frame, text="No passwords stored yet.").pack(pady=20)
        else:
            for account_id, service, username in passwords:
                self.create_password_item(scrollable_frame, account_id, service, username)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_password_item(self, parent, account_id, service, username):
        """Create a password item widget."""
        item_frame = ttk.Frame(parent, relief="solid", borderwidth=1)
        item_frame.pack(fill="x", pady=5)
        
        info_frame = ttk.Frame(item_frame)
        info_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(info_frame, text=f"{service} - {username}", font=("Arial", 10, "bold")).pack(anchor="w")
        
        button_frame = ttk.Frame(item_frame)
        button_frame.pack(fill="x", padx=10, pady=5)
        
        def view_password():
            encrypted = get_password(account_id)[2]
            decrypted = decrypt_password(encrypted, self.encryption_key)
            messagebox.showinfo(f"{service}", f"Password: {decrypted}")
        
        def copy_password():
            encrypted = get_password(account_id)[2]
            decrypted = decrypt_password(encrypted, self.encryption_key)
            try:
                pyperclip.copy(decrypted)
                messagebox.showinfo("Success", "Password copied to clipboard")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to copy: {e}")
        
        def delete_acc():
            if messagebox.askyesno("Confirm", f"Delete {service}?"):
                delete_password(account_id)
                self.show_dashboard()
        
        ttk.Button(button_frame, text="View", command=view_password).pack(side="left", padx=2)
        ttk.Button(button_frame, text="Copy", command=copy_password).pack(side="left", padx=2)
        ttk.Button(button_frame, text="Delete", command=delete_acc).pack(side="left", padx=2)
    
    def show_add_password(self):
        """Display add password form."""
        self.clear_window()
        
        frame = ttk.Frame(self.root, padding="20")
        frame.pack(fill="both", expand=True)
        
        ttk.Label(frame, text="Add Password", font=("Arial", 16, "bold")).pack(pady=10)
        
        ttk.Label(frame, text="Service:").pack(anchor="w", pady=(10, 0))
        service_entry = ttk.Entry(frame, width=40)
        service_entry.pack(pady=5)
        
        ttk.Label(frame, text="Username:").pack(anchor="w", pady=(10, 0))
        username_entry = ttk.Entry(frame, width=40)
        username_entry.pack(pady=5)
        
        ttk.Label(frame, text="Password:").pack(anchor="w", pady=(10, 0))
        password_entry = ttk.Entry(frame, show="*", width=40)
        password_entry.pack(pady=5)
        
        def save_password():
            service = service_entry.get().strip()
            username = username_entry.get().strip()
            password = password_entry.get()
            
            if not all([service, username, password]):
                messagebox.showerror("Error", "All fields are required")
                return
            
            encrypted = encrypt_password(password, self.encryption_key)
            add_password(service, username, encrypted)
            messagebox.showinfo("Success", "Password saved successfully")
            self.show_dashboard()
        
        button_frame = ttk.Frame(frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Save", command=save_password).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Cancel", command=self.show_dashboard).pack(side="left", padx=5)
    
    def logout(self):
        """Logout and return to login screen."""
        self.master_password = None
        self.encryption_key = None
        self.show_login_screen()
    
    def clear_window(self):
        """Clear all widgets from window."""
        for widget in self.root.winfo_children():
            widget.destroy()


def main():
    root = tk.Tk()
    app = PasswordWalletApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
