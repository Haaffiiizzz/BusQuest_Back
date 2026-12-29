import subprocess
import sys
from pathlib import Path
from update_transit import setLastChanged

ROOT = Path(__file__).resolve().parent

def processGTFS():
    scripts = [
        "utility/csvToJson.py",
        "utility/createRoutes.py"
    ]

    for script in scripts:
        print(f"Running {script}...")
        subprocess.run(
            [sys.executable, script],
            cwd=ROOT,
            check=True
        )

    lastChanged = setLastChanged()
    print(f"GTFS updated successfully: {lastChanged}")

if __name__ == "__main__":
    processGTFS()