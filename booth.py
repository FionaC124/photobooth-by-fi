"""Run the booth: python booth.py

A window shows the live, already-cropped camera view.
  SPACE  start the 3-2-1 countdown and take a photo
  Q      quit
"""

import time

import cv2
import numpy as np
from PIL import Image

import config
from camera import Camera, CameraError
from imaging import crop_to_ratio, prepare_photo
from printers import PrinterError, make_printer
from receipt import build_receipt

WINDOW = "photobooth by fi"
COUNTDOWN_SECONDS = 3


def to_screen(photo: Image.Image, label: str = "") -> np.ndarray:
    """Turn a Pillow image back into an OpenCV frame, with optional big text."""
    frame = cv2.cvtColor(np.array(photo), cv2.COLOR_RGB2BGR)
    if label:
        h, w = frame.shape[:2]
        font, scale, thick = cv2.FONT_HERSHEY_DUPLEX, h / 120, max(2, h // 60)
        (tw, th), _ = cv2.getTextSize(label, font, scale, thick)
        cv2.putText(frame, label, ((w - tw) // 2, (h + th) // 2), font, scale,
                    (255, 255, 255), thick, cv2.LINE_AA)
    return frame


def live_view(camera: Camera) -> Image.Image:
    """One cropped frame: the exact framing that will be printed."""
    return crop_to_ratio(camera.read(), config.PHOTO_RATIO)


def countdown_and_capture(camera: Camera) -> Image.Image:
    end = time.time() + COUNTDOWN_SECONDS
    while (remaining := end - time.time()) > 0:
        cv2.imshow(WINDOW, to_screen(live_view(camera), str(int(remaining) + 1)))
        cv2.waitKey(1)
    photo = live_view(camera)
    flash = Image.new("RGB", photo.size, "white")
    cv2.imshow(WINDOW, to_screen(flash))  # quick white flash so guests know it fired
    cv2.waitKey(150)
    return photo


def main() -> None:
    try:
        camera = Camera(index=0)
    except CameraError as error:
        print(error)
        return

    printer = make_printer()
    number = len(list(printer.folder.glob("receipt_*.png"))) + 1
    print("Booth ready. SPACE to take a photo, Q to quit.")

    try:
        while True:
            cv2.imshow(WINDOW, to_screen(live_view(camera)))
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord(" "):
                photo = countdown_and_capture(camera)
                prepared = prepare_photo(photo, config.PAPER_WIDTH_DOTS, config.PHOTO_RATIO, config.PHOTO_DARKNESS)
                try:
                    printer.print_receipt(build_receipt(prepared, number))
                except PrinterError as error:
                    print(error)  # keep the booth running; the PNG is still saved
                number += 1
    except CameraError as error:
        print(error)
    finally:
        camera.close()  # always let go of the camera, even after an error
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
