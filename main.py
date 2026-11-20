"""Run it: python main.py path/to/photo.jpg

Loads a photo, turns it into a receipt, and "prints" it with the fake printer.
"""

import sys
from pathlib import Path

from PIL import Image

import config
from imaging import prepare_photo
from printers import FilePrinter
from receipt import build_receipt


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python main.py path/to/photo.jpg")
        sys.exit(1)

    photo_path = Path(sys.argv[1]).expanduser()
    if not photo_path.is_file():
        print(f"Can't find a photo at {photo_path}")
        print("Tip: type 'python main.py ' then drag a photo into Terminal.")
        sys.exit(1)

    photo = Image.open(photo_path).convert("RGB")
    printer = FilePrinter(config.OUTPUT_FOLDER)

    prepared = prepare_photo(photo, config.PAPER_WIDTH_DOTS)
    receipt = build_receipt(prepared, number=1)
    printer.print_receipt(receipt)


if __name__ == "__main__":
    main()
