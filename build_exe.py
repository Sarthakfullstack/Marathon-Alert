import os
import sys
import subprocess
from pathlib import Path

def build():
    current_dir = Path(__file__).parent.resolve()
    assets_dir = current_dir / "assets"
    icon_path = assets_dir / "icon.ico"
    yolo_model = current_dir / "yolov8n.pt"

    cmd = [
        sys.executable,
        "-m", "PyInstaller",
        "--noconsole",
        "--name", "Marathon Alert",
        f"--icon={icon_path}",
        f"--add-data={yolo_model};.",
        f"--add-data={assets_dir};assets",
        "--collect-all", "customtkinter",
        "--collect-all", "ultralytics",
        "--hidden-import", "PIL",
        "--hidden-import", "mss",
        "--hidden-import", "cv2",
        "--hidden-import", "requests",
        "--clean",
        "-y",
        "main.py"
    ]

    print("Building standalone Marathon Alert executable with PyInstaller...")
    ret = subprocess.run(cmd, cwd=str(current_dir))
    if ret.returncode == 0:
        print("\n[SUCCESS] Build completed successfully! Check the 'dist/Marathon Alert' directory.")
    else:
        print("\n[ERROR] PyInstaller build failed with return code:", ret.returncode)

if __name__ == "__main__":
    build()
