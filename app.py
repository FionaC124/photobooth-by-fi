"""Run the web booth: python app.py, then open http://localhost:5001

The browser (client) shows the camera and takes the photo.
This Python server receives the photo, builds the receipt, and prints it.
"""

import io
import re
import threading

from flask import (
    Flask,
    abort,
    jsonify,
    make_response,
    render_template,
    request,
    send_file,
    send_from_directory,
)
from PIL import Image, ImageOps, UnidentifiedImageError

import config
from imaging import prepare_photo
from printers import PrinterError, make_printer
from receipt import build_receipt, crop_photo

# Print exactly what guests saw in the mirrored preview? (Challenge 5 is your call.)
MIRROR_PRINT = getattr(config, "MIRROR_PRINT", True)

app = Flask(__name__)
printer = make_printer()
print_lock = threading.Lock()  # one print at a time, even if two clicks arrive together


@app.get("/")
def index():
    return render_template("index.html", ratio=config.PHOTO_RATIO)


def read_prepared_photo() -> Image.Image:
    """Turn the uploaded photo into print-ready dots."""
    upload = request.files.get("photo")
    if upload is None:
        abort(make_response(jsonify(error="No photo was sent."), 400))
    try:
        photo = Image.open(upload.stream).convert("RGB")
    except UnidentifiedImageError:
        abort(make_response(jsonify(error="That wasn't a readable image."), 400))

    if MIRROR_PRINT:
        photo = ImageOps.mirror(photo)
    return prepare_photo(photo, config.PAPER_WIDTH_DOTS, config.PHOTO_RATIO, config.PHOTO_DARKNESS)


def png_response(image: Image.Image):
    """Send an image to the browser without saving it to disk."""
    buffer = io.BytesIO()
    image.save(buffer, "PNG")
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png")


@app.post("/print")
def print_photo():
    """Only runs when the guest presses Print."""
    prepared = read_prepared_photo()
    with print_lock:
        number = len(list(printer.folder.glob("receipt_*.png"))) + 1
        try:
            path = printer.print_receipt(build_receipt(prepared, number))
        except PrinterError as error:
            return jsonify(error=str(error)), 503

    return jsonify(receipt=f"/receipts/{path.name}")


@app.get("/receipts/<name>")
def receipt_image(name):
    return send_from_directory(printer.folder.resolve(), name)


@app.get("/photos")
def photo_list():
    """Every photo for the filmstrip, newest first."""
    names = sorted((path.name for path in printer.folder.glob("receipt_*.png")), reverse=True)
    return jsonify(photos=[f"/photos/{name}" for name in names])


@app.get("/photos/<name>")
def photo_image(name):
    """Just the photo part of a saved receipt."""
    path = printer.folder / name
    # Only accept our own filenames, so a URL can't reach other files on the computer.
    if not re.fullmatch(r"receipt_\d+\.png", name) or not path.is_file():
        abort(404)
    with Image.open(path) as receipt:
        photo = crop_photo(receipt)
    return png_response(photo)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
