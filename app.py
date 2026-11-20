"""Run the web booth: python app.py, then open http://localhost:5000

The browser (client) shows the camera and takes the photo.
This Python server receives the photo, builds the receipt, and prints it.
"""

import threading

from flask import Flask, jsonify, render_template, request, send_from_directory
from PIL import Image, ImageOps, UnidentifiedImageError

import config
from imaging import prepare_photo
from printers import FilePrinter
from receipt import build_receipt

# Print exactly what guests saw in the mirrored preview? (Challenge 5 is your call.)
MIRROR_PRINT = getattr(config, "MIRROR_PRINT", True)

app = Flask(__name__)
printer = FilePrinter(config.OUTPUT_FOLDER)
print_lock = threading.Lock()  # one print at a time, even if two clicks arrive together


@app.get("/")
def index():
    return render_template("index.html", ratio=config.PHOTO_RATIO)


@app.post("/snap")
def snap():
    upload = request.files.get("photo")
    if upload is None:
        return jsonify(error="No photo was sent."), 400
    try:
        photo = Image.open(upload.stream).convert("RGB")
    except UnidentifiedImageError:
        return jsonify(error="That wasn't a readable image."), 400

    if MIRROR_PRINT:
        photo = ImageOps.mirror(photo)

    with print_lock:
        number = len(list(printer.folder.glob("receipt_*.png"))) + 1
        prepared = prepare_photo(photo, config.PAPER_WIDTH_DOTS, config.PHOTO_RATIO)
        path = printer.print_receipt(build_receipt(prepared, number))

    return jsonify(receipt=f"/receipts/{path.name}")


@app.get("/receipts/<name>")
def receipt_image(name):
    return send_from_directory(printer.folder.resolve(), name)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
