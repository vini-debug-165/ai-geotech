"""Supplementary matched baseline. Feed Tesseract the exact PNG files used by vision.py."""
from pathlib import Path
from ocr import run
import json

if __name__ == '__main__':
    Path('raw').mkdir(exist_ok=True)
    readings = []
    for path in sorted(Path('inputs').glob('*/*.png')):
        for psm in (6, 11):
            readings.append(run((path.parent.name, path.stem, 144, psm, path.read_bytes())))
    Path('matched_ocr.json').write_text(json.dumps(readings, indent=2))
