"""Publish the completed transit feed by recording its UTC time in milliseconds."""

import json
from pathlib import Path
from time import time_ns

# Both the publishing command and the API use this file beside the script.
STAMP = Path(__file__).with_name("last_changed.json")


def set_last_changed():
    """Call after all transit files have been saved."""
    # Use Unix milliseconds so the app can compare this number directly with its saved time.
    now = time_ns() // 1_000_000
    # Replace the file in one step so readers always get complete JSON.
    temporary = STAMP.with_suffix(".tmp")
    temporary.write_text(json.dumps({"last_changed": now}) + "\n", encoding="utf-8")
    temporary.replace(STAMP)
    # Import scripts can log the exact time that phones will receive on their next check.
    return now


# Running python update_transit.py publishes immediately. Importing the helper leaves the time alone.
if __name__ == "__main__":
    print(set_last_changed())
