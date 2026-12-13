"""
Step 1: Download real IPL ball-by-ball data from Cricsheet.

Source: https://cricsheet.org/downloads/ipl_json.zip
Licence: Open Data Commons Attribution License (ODC-By 1.0) — credit
Cricsheet when you publish this project. The zip contains one JSON file
per match (1,200+ matches, 2008 to the latest completed season).

The file is cached in data/raw/ so re-running the pipeline is fast and
works offline after the first download.
"""

import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZIP_PATH = ROOT / "data" / "raw" / "ipl_json.zip"
URL = "https://cricsheet.org/downloads/ipl_json.zip"


def main(force: bool = False) -> Path:
    ZIP_PATH.parent.mkdir(parents=True, exist_ok=True)
    if ZIP_PATH.exists() and not force:
        print(f"Using cached download: {ZIP_PATH} "
              f"({ZIP_PATH.stat().st_size / 1e6:.1f} MB)")
        return ZIP_PATH
    print(f"Downloading {URL} ...")
    urllib.request.urlretrieve(URL, ZIP_PATH)
    print(f"Downloaded: {ZIP_PATH} ({ZIP_PATH.stat().st_size / 1e6:.1f} MB)")
    return ZIP_PATH


if __name__ == "__main__":
    main()
