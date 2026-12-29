import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_FOLDER = ROOT / "data" / "raw gtfs"
MAIN_FOLDER = ROOT / "data" / "main"


def csvToJson():
    MAIN_FOLDER.mkdir(parents=True, exist_ok=True)

    # Convert the transit agency files into lookup tables used to build routes for the app.
    uniqueHeader = ["routes", "stops"]
    allHeaders = ["shapes", "stop_times", "trips", "routes", "stops"]

    uniqueFiles = [RAW_FOLDER / f"{name}.txt" for name in uniqueHeader] #files where we can use the first column as key since they are all unique
    allFiles = [RAW_FOLDER / f"{name}.txt" for name in allHeaders]


    # Each input file produces one JSON file. Its first column provides the lookup key.
    for file in allFiles:
        with open(file, "r") as txtFile:
            txtFile = txtFile.readlines()
            headers = txtFile[0].split(",")[1:] #all other headers asides first one

            newDict = {}

            n = len(headers)
            for line in txtFile[1:]:
                # Splitting on commas can split quoted stop names. The API reads original stop names with a CSV reader.
                lineList = line.split(",")

                # One route or stop ID identifies a single record.
                if file in uniqueFiles:
                    newDict[lineList[0]] = {headers[i].strip(): lineList[i+1].strip() for i in range(n)}

                else:
                    # Repeated keys group points by shape, stop times by trip and trips by route.
                    if lineList[0] in newDict:
                        newDict[lineList[0]].append({headers[i].strip(): lineList[i+1].strip() for i in range(n)})
                    else:
                        newDict[lineList[0]] = [{headers[i].strip(): lineList[i+1].strip() for i in range(n)}]

            # The route builder uses these files before the completed feed is published.
            outputFile = MAIN_FOLDER / file.with_suffix(".json").name

            with open(outputFile, "w") as newFile:
                json.dump(newDict, newFile, indent=4)

if __name__ == "__main__":
    csvToJson()