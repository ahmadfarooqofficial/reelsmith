"""Download the three fonts (SIL Open Font License) from Google Fonts' GitHub repository.

Usage: python fetch_fonts.py   (run from the project root)
"""
import os
import urllib.request

BASE = "https://github.com/google/fonts/raw/main/ofl/"
FILES = {
    "Inter.ttf": "inter/Inter%5Bopsz,wght%5D.ttf",
    "ImperialScript-Regular.ttf": "imperialscript/ImperialScript-Regular.ttf",
    "DMSerifDisplay-Regular.ttf": "dmserifdisplay/DMSerifDisplay-Regular.ttf",
    "OFL-Inter.txt": "inter/OFL.txt",
    "OFL-ImperialScript.txt": "imperialscript/OFL.txt",
    "OFL-DMSerifDisplay.txt": "dmserifdisplay/OFL.txt",
}

os.makedirs("assets/fonts", exist_ok=True)
for name, path in FILES.items():
    dest = os.path.join("assets/fonts", name)
    if os.path.exists(dest):
        print("have", name)
        continue
    urllib.request.urlretrieve(BASE + path, dest)
    print("got ", name)
