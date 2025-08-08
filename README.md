## VS Code Context Menu Installer

English GUI utility (Python + Tkinter) for adding / removing the **“Open with VS Code”** entry to the Windows File Explorer context menu. Supports per‑user (no admin) and system‑wide (all users, admin required) installation, with auto‑detection of both Stable and Insiders builds.

---
### ✨ Features
| Category | Details |
|----------|---------|
| Detection | Auto-detect Stable & Insiders (common paths + registry) + manual browse |
| Targets | Background (empty space), Folders, Files – selectable independently |
| Scope | Current user (HKCU\Software\Classes) or System (HKCR) |
| Customization | Custom menu text + optional `--new-window` flag |
| Safety | Per-user install doesn’t need elevation; uninstall cleans chosen scope(s) |
| Logging | Real‑time status panel for operations and errors |

---
### 🧠 How it works
Creates registry keys (scope depends on choice):
```
Directory\Background\shell\VSCode
Directory\shell\VSCode
*\shell\VSCode
```
With a `command` subkey pointing to e.g.:
```
"C:\\Path\\Code.exe" --new-window "%V"   # background (folder context)
"C:\\Path\\Code.exe" "%1"                # folder or file
```
User scope = `HKCU\Software\Classes\...` (overlays system view, no admin). System scope = HKCR (admin required).

---
### ✅ Requirements
* Windows 10 / 11
* Python 3.8+ (if running as a script) — or package as a standalone `.exe`
* Administrator rights only for system‑wide install

---
### ▶️ Run (script mode)
```powershell
py .\vscode_context_menu_installer.py
```
If you pick “System (all users)” without elevation, the app will ask you to restart as admin.

---
### 📦 Build a single EXE (optional)
```powershell
pip install pyinstaller
pyinstaller --onefile --noconsole -n VSCodeContextMenuInstaller vscode_context_menu_installer.py
```
Result: `dist/VSCodeContextMenuInstaller.exe` (add `--icon vscode.ico` if you have an icon).

---
### 🛠 Usage Steps
1. Launch the app.
2. Click **Auto Detect** (optional) – pick a detected installation and press **Use**.
3. Or **Browse…** to a custom `Code.exe` / `Code - Insiders.exe`.
4. Adjust “Menu text” if desired.
5. Choose scope: Current user (no admin) or System (admin).
6. Select targets (Background / Folders / Files).
7. Optionally enable **Force new window**.
8. Press **Install / Update**.
9. To remove entries, press **Uninstall**.

Explorer may need a restart (or full logoff) to refresh context menus.

---
### 🔍 Test Path
The **Test Path** button runs `Code.exe --version`. If it prints a version line, great. If not, but the file exists, the path can still be used.

---
### 🧩 Troubleshooting
| Issue | Cause | Fix |
|-------|-------|-----|
| Entry not visible | Explorer cached menus | Restart Explorer (`taskkill /F /IM explorer.exe` then `start explorer`) or reboot |
| Permission denied | System scope without admin | Run app as Administrator or pick Current user |
| VS Code not detected | Non-standard path | Browse manually to `Code.exe` |
| Duplicate entries | Old + new keys | Run Uninstall (both scopes) then Install again |
| Wrong / missing icon | Icon cache | Rebuild Windows icon cache (optional) |

---
### 🔐 Registry Example
```
Directory\shell\VSCode
	(Default) = Open with VS Code
	Icon      = "C:\\Path\\Code.exe"
	command\(Default) = "C:\\Path\\Code.exe" "%1"
```

---
### 📂 Repository Contents
| File | Purpose |
|------|---------|
| `vscode_context_menu_installer.py` | Main Tkinter GUI application |
| `run_installer.bat` | Convenience launcher (if Python on PATH) |
| `click_on_background.reg` / `click_on_file.reg` | Sample manual registry snippets |
| `LICENSE` | MIT License |
| `.gitignore` | Standard Python ignores |

---
### 🤝 Contributing
Ideas & PRs welcome:
* Custom icon path
* CLI silent mode
* Portable VS Code detection
* i18n / translations
* GitHub Actions build workflow

Please include a brief rationale and any testing notes.

---
### 🗺 Roadmap Ideas
* [ ] JSON export/import of settings
* [ ] CLI flags: `--silent --scope user --targets bg,files`
* [ ] Custom icon file selection
* [ ] Additional menu variant “Open with VS Code (New Window)” side-by-side
* [ ] Optional update checker

---
### 🔒 Safety
Only well-defined context menu registry keys are created/removed. No unrelated system areas are touched. Creating a system restore point is still a good precaution before registry changes.

---
### 📄 License
MIT – see `LICENSE`.

---
### 🧾 Short Summary
Lightweight Python (Tkinter) GUI to add/remove “Open with VS Code” context menu entries (background / folder / file) per-user or system-wide, auto-detecting Stable & Insiders builds, with customizable label, optional `--new-window`, and safe uninstall.

---
If you need a GitHub Actions workflow or a Polish translation again, open an issue.

