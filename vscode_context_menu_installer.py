#!/usr/bin/env python3
"""
VS Code Context Menu Installer - GUI Version
Adds "Open with VS Code" to Windows context menu
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import winreg
import os
import sys
import ctypes
from pathlib import Path

class VSCodeContextMenuInstaller:
    def __init__(self, root):
        self.root = root
        self.root.title("VS Code Context Menu Installer")
        self.root.geometry("813x813")
        self.root.resizable(True, True)
        
        # VS Code path (selected)
        self.vscode_path = tk.StringVar()
        # Detected paths list
        self.detected_paths = []
        self.selected_detected_path = tk.StringVar()
        
        # Options
        self.install_background = tk.BooleanVar(value=True)
        self.install_folder = tk.BooleanVar(value=True)
        self.install_file = tk.BooleanVar(value=True)
        self.force_new_window = tk.BooleanVar(value=False)
        self.menu_text = tk.StringVar(value="Open with VS Code")
        self.scope = tk.StringVar(value="system")  # system | user
        
        self.setup_ui()
        self.auto_detect_vscode()
        
    def setup_ui(self):
        """Setup the user interface"""
        main_frame = ttk.Frame(self.root, padding="18")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        title_label = ttk.Label(main_frame, text="VS Code Context Menu Installer", font=("Segoe UI", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=4, pady=(0, 14))
        
        # VS Code path section
        path_frame = ttk.LabelFrame(main_frame, text="VS Code Installation", padding="10")
        path_frame.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 14))
        path_frame.columnconfigure(1, weight=1)
        
        ttk.Label(path_frame, text="Detected installations:").grid(row=0, column=0, sticky=tk.W)
        self.detect_combo = ttk.Combobox(path_frame, textvariable=self.selected_detected_path, state="readonly", width=55)
        self.detect_combo.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=(4,4))
        ttk.Button(path_frame, text="Use", command=self.use_selected_detected).grid(row=0, column=3, padx=(4,0))
        
        ttk.Label(path_frame, text="Path to Code.exe:").grid(row=1, column=0, sticky=tk.W, pady=(10,2))
        self.path_entry = ttk.Entry(path_frame, textvariable=self.vscode_path, width=60)
        self.path_entry.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=(4,4))
        ttk.Button(path_frame, text="Browse...", command=self.browse_vscode).grid(row=1, column=3)
        
        ttk.Button(path_frame, text="Auto Detect", command=self.auto_detect_vscode).grid(row=2, column=0, pady=(10,0))
        ttk.Button(path_frame, text="Test Path", command=self.test_vscode_path).grid(row=2, column=1, sticky=tk.W, pady=(10,0))
        
        # Scope & menu text
        config_frame = ttk.LabelFrame(main_frame, text="Configuration", padding="10")
        config_frame.grid(row=2, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0,14))
        config_frame.columnconfigure(1, weight=1)
        
        ttk.Label(config_frame, text="Menu text:").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(config_frame, textvariable=self.menu_text, width=40).grid(row=0, column=1, sticky=(tk.W, tk.E), padx=4)
        
        scope_frame = ttk.Frame(config_frame)
        scope_frame.grid(row=0, column=2, padx=8, sticky=tk.W)
        ttk.Label(scope_frame, text="Scope:").grid(row=0, column=0, sticky=tk.W)
        ttk.Radiobutton(scope_frame, text="System (all users)", value="system", variable=self.scope).grid(row=0, column=1, padx=(4,0))
        ttk.Radiobutton(scope_frame, text="Current user", value="user", variable=self.scope).grid(row=0, column=2, padx=(4,0))
        
        ttk.Checkbutton(config_frame, text="Force new window (--new-window)", variable=self.force_new_window).grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=(8,0))
        
        # Installation targets
        options_frame = ttk.LabelFrame(main_frame, text="Install For", padding="10")
        options_frame.grid(row=3, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 14))
        
        ttk.Checkbutton(options_frame, text="Background (right-click empty space)", variable=self.install_background).grid(row=0, column=0, sticky=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="Folders", variable=self.install_folder).grid(row=1, column=0, sticky=tk.W, pady=2)
        ttk.Checkbutton(options_frame, text="Files", variable=self.install_file).grid(row=2, column=0, sticky=tk.W, pady=2)
        
        # Buttons
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=4, column=0, columnspan=4, pady=(0,14))
        ttk.Button(buttons_frame, text="Install / Update", command=self.install_context_menu, style="Accent.TButton").grid(row=0, column=0, padx=4)
        ttk.Button(buttons_frame, text="Uninstall", command=self.uninstall_context_menu).grid(row=0, column=1, padx=4)
        ttk.Button(buttons_frame, text="Exit", command=self.root.quit).grid(row=0, column=2, padx=4)
        
        # Status
        status_frame = ttk.LabelFrame(main_frame, text="Status", padding="8")
        status_frame.grid(row=5, column=0, columnspan=4, sticky=(tk.W, tk.E))
        self.status_text = tk.Text(status_frame, height=10, width=90, wrap=tk.WORD)
        yscroll = ttk.Scrollbar(status_frame, orient=tk.VERTICAL, command=self.status_text.yview)
        self.status_text.configure(yscrollcommand=yscroll.set)
        self.status_text.grid(row=0, column=0, sticky='nsew')
        yscroll.grid(row=0, column=1, sticky='ns')
        status_frame.columnconfigure(0, weight=1)
        
        # Admin warning
        self.admin_warning_frame = ttk.Frame(main_frame)
        self.admin_warning_frame.grid(row=6, column=0, columnspan=4, pady=(8,0))
        if not self.is_admin():
            self.render_admin_warning()
        
        main_frame.columnconfigure(0, weight=1)
        self.log("Application started.")
        
    def render_admin_warning(self):
        for w in self.admin_warning_frame.winfo_children():
            w.destroy()
        ttk.Label(self.admin_warning_frame, text="⚠ Administrator privileges recommended for system scope", foreground="#cc3300").grid(row=0, column=0, sticky=tk.W)
        ttk.Button(self.admin_warning_frame, text="Restart as Admin", command=self.restart_as_admin).grid(row=0, column=1, padx=8)
        ttk.Label(self.admin_warning_frame, text="(You can still install for current user without admin)").grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(4,0))
        
    def log(self, message: str):
        self.status_text.insert(tk.END, message + "\n")
        self.status_text.see(tk.END)
        self.status_text.update_idletasks()
        
    def is_admin(self) -> bool:
        try:
            return bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            return False
        
    def restart_as_admin(self):
        try:
            ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join([f'\"{a}\"' for a in sys.argv]), None, 1)
            self.root.quit()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to elevate: {e}")
        
    def browse_vscode(self):
        """Browse for VS Code executable"""
        filename = filedialog.askopenfilename(
            title="Select Code.exe",
            filetypes=[("Executable files", "*.exe"), ("All files", "*.*")],
            defaultextension=".exe"
        )
        if filename:
            self.vscode_path.set(filename)
            self.log(f"Selected: {filename}")
    
    def use_selected_detected(self):
        sel = self.selected_detected_path.get()
        if sel:
            # item format: label | fullpath
            if '|' in sel:
                path = sel.split('|',1)[1].strip()
            else:
                path = sel
            self.vscode_path.set(path)
            self.log(f"Using detected path: {path}")
    
    def auto_detect_vscode(self):
        """Automatically detect VS Code installation"""
        self.log("Detecting VS Code installations...")
        paths = []
        candidates = [
            os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
            os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code Insiders\Code - Insiders.exe"),
            r"C:\Program Files\Microsoft VS Code\Code.exe",
            r"C:\Program Files\Microsoft VS Code Insiders\Code - Insiders.exe",
            r"C:\Program Files (x86)\Microsoft VS Code\Code.exe",
            r"C:\Program Files (x86)\Microsoft VS Code Insiders\Code - Insiders.exe",
        ]
        # Registry
        reg_targets = [
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\Code.exe"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\Code - Insiders.exe"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\Code.exe"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\Code - Insiders.exe"),
        ]
        for h, p in reg_targets:
            try:
                with winreg.OpenKey(h, p) as k:
                    val,_ = winreg.QueryValueEx(k, "")
                    candidates.append(val)
            except FileNotFoundError:
                pass
        seen = set()
        for c in candidates:
            if c and os.path.exists(c):
                norm = os.path.normpath(c)
                if norm not in seen:
                    seen.add(norm)
                    paths.append(norm)
        if not paths:
            self.log("No installations found. Please browse manually.")
            self.detect_combo['values'] = []
            return
        # Build display list
        display = []
        for p in paths:
            label = "Insiders" if 'Insiders' in p else "Stable"
            display.append(f"{label} | {p}")
        self.detected_paths = paths
        self.detect_combo['values'] = display
        self.detect_combo.current(0)
        self.selected_detected_path.set(display[0])
        # Set the main path if empty
        if not self.vscode_path.get():
            self.vscode_path.set(paths[0])
        self.log(f"Detected {len(paths)} installation(s).")
    
    def test_vscode_path(self):
        """Test if the VS Code path is valid"""
        path = self.vscode_path.get().strip()
        if not path:
            messagebox.showwarning("Warning", "Specify Code.exe path first")
            return
        if not os.path.exists(path):
            messagebox.showerror("Error", f"Not found: {path}")
            return
        if not path.lower().endswith('code.exe') and 'insiders' not in path.lower():
            # Permit Insiders exe name too
            messagebox.showwarning("Warning", "This does not look like a VS Code executable name")
        import subprocess
        try:
            res = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=8)
            combined = (res.stdout or '') + "\n" + (res.stderr or '')
            lines = [l.strip() for l in combined.splitlines() if l.strip()]
            if res.returncode == 0 and lines:
                ver = lines[0]
                self.log(f"Version detected: {ver}")
                messagebox.showinfo("VS Code", f"Valid executable. Version: {ver}")
            else:
                # If no version line, still treat existing exe as valid, just warn
                self.log("--version produced no readable output; exe exists and seems runnable.")
                messagebox.showwarning(
                    "Warning",
                    "Executable found, but --version produced no output.\nIt may still be fine."
                )
        except FileNotFoundError:
            messagebox.showerror("Error", "Executable disappeared (file not found).")
        except subprocess.TimeoutExpired:
            self.log("--version timed out; treating as valid path anyway.")
            messagebox.showwarning("Timeout", "--version timed out. Path still exists, continuing.")
        except Exception as e:
            self.log(f"Error running --version: {e}")
            messagebox.showwarning("Warning", f"Could not run --version: {e}")
    
    def install_context_menu(self):
        """Install context menu entries"""
        path = self.vscode_path.get().strip()
        if not path or not os.path.exists(path):
            messagebox.showerror("Error", "Provide a valid Code.exe path")
            return
        if not any([self.install_background.get(), self.install_folder.get(), self.install_file.get()]):
            messagebox.showwarning("Warning", "Select at least one target (background/folders/files)")
            return
        scope = self.scope.get()
        if scope == 'system' and not self.is_admin():
            messagebox.showerror("Error", "System scope requires administrator rights. Choose 'Current user' or elevate.")
            return
        label = self.menu_text.get().strip() or "Open with VS Code"
        new_window_flag = '--new-window' if self.force_new_window.get() else ''
        self.log(f"Installing (scope={scope}, label='{label}', newWindow={bool(new_window_flag)}) ...")
        try:
            root_key, prefix = (winreg.HKEY_CLASSES_ROOT, '') if scope == 'system' else (winreg.HKEY_CURRENT_USER, r'Software\\Classes\\')
            targets = []
            if self.install_background.get():
                targets.append((f"{prefix}Directory\\Background\\shell\\VSCode", '%V'))
            if self.install_folder.get():
                targets.append((f"{prefix}Directory\\shell\\VSCode", '%1'))
            if self.install_file.get():
                targets.append((f"{prefix}*\\shell\\VSCode", '%1'))
            for reg_path, param in targets:
                self.create_registry_entry(root_key, reg_path, path, param, label, new_window_flag)
            self.log("Installation completed.")
            messagebox.showinfo("Success", "Context menu entries installed.")
        except PermissionError:
            self.log("Permission denied while writing registry.")
            messagebox.showerror("Error", "Permission denied. Try running as administrator or use Current user scope.")
        except Exception as e:
            self.log(f"Failed: {e}")
            messagebox.showerror("Error", f"Installation failed: {e}")
    
    def create_registry_entry(self, root_key, reg_path, vscode_path, param, label, new_window_flag):
        """Create a registry entry for context menu"""
        self.log(f"Creating: {reg_path}")
        command_key_path = reg_path + r"\\command"
        # Ensure parent key
        with winreg.CreateKey(root_key, reg_path) as k:
            winreg.SetValue(k, '', winreg.REG_SZ, label)
            winreg.SetValueEx(k, 'Icon', 0, winreg.REG_SZ, f'"{vscode_path}"')
        with winreg.CreateKey(root_key, command_key_path) as ck:
            # Quote param placeholder – Windows replaces %1/%V
            parts = [f'"{vscode_path}"']
            if new_window_flag:
                parts.append(new_window_flag)
            parts.append('"%s"' % param)
            command = ' '.join(parts)
            winreg.SetValue(ck, '', winreg.REG_SZ, command)
        self.log("✔ Added")
    
    def uninstall_context_menu(self):
        """Remove context menu entries"""
        scope = self.scope.get()
        self.log(f"Uninstall requested (scope={scope}) ...")
        # Always attempt user scope removal; if admin & system scope selected attempt system removal
        jobs = [(winreg.HKEY_CURRENT_USER, r'Software\\Classes\\')]
        if scope == 'system' and self.is_admin():
            jobs.append((winreg.HKEY_CLASSES_ROOT, ''))
        removed_any = False
        for root_key, prefix in jobs:
            for sub in [r"Directory\\Background\\shell\\VSCode", r"Directory\\shell\\VSCode", r"*\\shell\\VSCode"]:
                full = prefix + sub
                try:
                    winreg.DeleteKey(root_key, full + r"\\command")
                    winreg.DeleteKey(root_key, full)
                    self.log(f"Removed: {full}")
                    removed_any = True
                except FileNotFoundError:
                    self.log(f"Not found: {full}")
                except PermissionError:
                    self.log(f"Permission denied: {full}")
                except Exception as e:
                    self.log(f"Error removing {full}: {e}")
        if removed_any:
            messagebox.showinfo("Uninstall", "Entries removed (some messages may show Not found if not present).")
        else:
            messagebox.showinfo("Uninstall", "No entries were removed (none existed or permission issue).")
        self.log("Uninstall finished.")

def main():
    root = tk.Tk()
    try:
        root.iconbitmap(default="vscode.ico")
    except Exception:
        pass
    VSCodeContextMenuInstaller(root)
    root.mainloop()

if __name__ == "__main__":
    main()
