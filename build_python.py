import os
import sys
import subprocess
import platform

def build_python_executable():
    """Build standalone Python executable for Flask app"""

    # Get the directory where this script is located (project root)
    project_root = os.path.dirname(os.path.abspath(__file__))

    # Set folder paths
    template_dir = os.path.join(project_root, "views")
    static_dir = os.path.join(project_root, "assets")
    functions_dir = os.path.join(project_root, "functions")

    if not os.path.isdir(template_dir):
        print(f"Missing views folder: {template_dir}")
        sys.exit(1)
    if not os.path.isdir(static_dir):
        print(f"Missing assets folder: {static_dir}")
        sys.exit(1)
    if not os.path.isdir(functions_dir):
        print(f"Missing functions folder: {functions_dir}")
        sys.exit(1)

    # Use platform-specific separator for --add-data
    sep = ";" if platform.system() == "Windows" else ":"

    # Install dependencies
    print("Installing dependencies...")
    pip_result = subprocess.run([sys.executable, "-m", "pip", "install", "-r", os.path.join(project_root, "requirements", "development.txt")])
    if pip_result.returncode != 0:
        print("Failed to install dependencies.")
        sys.exit(1)

    print("Building standalone executable with PyInstaller...")

    cmd = [
        "pyinstaller",
        "--onefile",
        "--name", "flask-server",
        "--distpath", "python-dist",
        "--workpath", "build",
        "--specpath", "build",
        "--clean",  # Clear cached build files
        "--hidden-import", "waitress",
        "--hidden-import", "flask",
        f"--add-data={template_dir}{sep}views",
        f"--add-data={static_dir}{sep}assets",
        f"--add-data={functions_dir}{sep}functions",
        os.path.join(project_root, "wsgi.py")
    ]

    result = subprocess.run(cmd)
    if result.returncode != 0:
        print("PyInstaller build failed.")
        sys.exit(1)

    print("Build completed. Executable is in: python-dist/flask-server.exe")

if __name__ == "__main__":
    build_python_executable()
