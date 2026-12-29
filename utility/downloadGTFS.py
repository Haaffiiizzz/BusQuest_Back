from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
import requests



GTFS_URL = "https://gtfs.winnipegtransit.com/google_transit.zip"
ROOT = Path(__file__).resolve().parents[1]
RAW_FOLDER = ROOT / "data" / "raw gtfs"

REQUIRED_FILES = {
    "routes.txt",
    "trips.txt",
    "stops.txt",
    "stop_times.txt",
    "shapes.txt"
}


def downloadGTFS():
    print("Downloading GTFS data...")

    response = requests.get(GTFS_URL, timeout=60)
    response.raise_for_status()

    zipData = BytesIO(response.content)

    with ZipFile(zipData) as zipFile:
        missingFiles = REQUIRED_FILES - set(zipFile.namelist())

        if missingFiles:
            raise ValueError(f"Missing GTFS files: {missingFiles}")

        corruptedFile = zipFile.testzip()

        if corruptedFile:
            raise ValueError(f"Corrupted file: {corruptedFile}")

        RAW_FOLDER.mkdir(parents=True, exist_ok=True)
        zipFile.extractall(RAW_FOLDER, members=REQUIRED_FILES)

    print("GTFS data downloaded and extracted successfully.")

if __name__ == "__main__":
    downloadGTFS()
