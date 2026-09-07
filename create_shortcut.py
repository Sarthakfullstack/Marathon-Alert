import os
import sys
from pathlib import Path
import subprocess

def create_shortcuts():
    current_dir = Path(__file__).parent.resolve()
    exe_path = current_dir / "dist" / "Marathon Alert" / "Marathon Alert.exe"
    icon_ico = current_dir / "assets" / "icon.ico"
    main_py = current_dir / "main.py"

    # Windows Desktop folder
    desktop = Path(os.environ.get("USERPROFILE", "")) / "Desktop"
    if not desktop.exists():
        desktop = Path.home() / "Desktop"

    desktop_shortcut = desktop / "Marathon Alert.lnk"
    folder_shortcut = current_dir / "Marathon Alert.lnk"

    # Choose target: Compiled EXE if exists, else pythonw
    if exe_path.exists():
        target_path = str(exe_path)
        work_dir = str(exe_path.parent)
        args = ""
        icon_target = f"{target_path}, 0"
        print("[Target] Using compiled Windows Executable: Marathon Alert.exe")
    else:
        python_dir = Path(sys.executable).parent
        pythonw_exe = python_dir / "pythonw.exe"
        if not pythonw_exe.exists():
            pythonw_exe = Path(sys.executable)
        target_path = str(pythonw_exe)
        work_dir = str(current_dir)
        args = f'"{main_py}"'
        icon_target = f"{icon_ico}, 0"
        print("[Target] Using Python Launcher: pythonw.exe")

    for s_path in [desktop_shortcut, folder_shortcut]:
        ps_cmd = f"""
$ws = New-Object -ComObject WScript.Shell
$s = $ws.CreateShortcut('{s_path}')
$s.TargetPath = '{target_path}'
$s.Arguments = '{args}'
$s.WorkingDirectory = '{work_dir}'
$s.IconLocation = '{icon_target}'
$s.Description = 'Marathon Alert - Lecture Break Monitor'
$s.Save()
"""
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, text=True)
        if res.returncode == 0 and s_path.exists():
            print(f"[OK] Shortcut created: {s_path.name}")
        else:
            print(f"[ERROR] Failed creating shortcut: {res.stderr}")

if __name__ == "__main__":
    create_shortcuts()
