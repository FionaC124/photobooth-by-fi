"""Run it: python main.py path/to/photo.jpg

Loads a photo, turns it into a receipt, and prints it (real printer or PNG, see config.PRINTER).
"""

import sys
from pathlib import Path

from PIL import Image, UnidentifiedImageError

# iPhone photos are HEIC. Pillow can't read them unless this plugin is installed.
try:
    from pillow_heif import register_heif_opener

    register_heif_opener()
except ImportError:
    pass

import config
from imaging import prepare_photo
from printers import make_printer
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

    try:
        photo = Image.open(photo_path).convert("RGB")
    except UnidentifiedImageError:
        print(f"Can't read {photo_path.name} as an image.")
        if photo_path.suffix.lower() in (".heic", ".heif"):
            print("For iPhone HEIC photos, run: pip install pillow-heif")
        sys.exit(1)
    printer = make_printer()

    prepared = prepare_photo(photo, config.PAPER_WIDTH_DOTS, config.PHOTO_RATIO, config.PHOTO_DARKNESS)
    receipt = build_receipt(prepared, number=1)
    printer.print_receipt(receipt)


if __name__ == "__main__":
    main()
