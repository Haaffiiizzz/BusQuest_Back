import subprocess
import sys
from pathlib import Path
from update_transit import setLastChanged
from utility.downloadGTFS import downloadGTFS
from utility.createRoutes import createRoutes
from utility.csvToJson import csvToJson

ROOT = Path(__file__).resolve().parent

def processGTFS():
    downloadGTFS()
    csvToJson()
    createRoutes()
    lastChanged = setLastChanged() #update time since last change
    print(f"GTFS updated successfully: {lastChanged}")

if __name__ == "__main__":
    processGTFS()