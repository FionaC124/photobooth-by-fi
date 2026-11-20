"""Printers. Every printer has the same method: print_receipt(image).

The rest of the app only ever calls that method, so it never needs to know
which printer it's talking to. In Phase 5 we add a real printer class here
with the same method, and nothing else in the app has to change.
"""

from pathlib import Path

from PIL import Image


class FilePrinter:
    """A fake printer that saves each receipt as a PNG instead of printing it."""

    def __init__(self, folder: str):
        self.folder = Path(folder)
        self.folder.mkdir(exist_ok=True)

    def print_receipt(self, receipt: Image.Image) -> Path:
        count = len(list(self.folder.glob("receipt_*.png"))) + 1
        path = self.folder / f"receipt_{count:04d}.png"
        receipt.save(path)
        print(f"Saved {path}")
        return path
