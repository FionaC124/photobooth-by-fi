"""Camera: the only file that talks to the webcam.

Hardware is messy (it can be missing, busy, or not allowed), so all of that
mess is kept in here, at the edge of the app. Everything else just asks for
a frame and gets back a normal Pillow image.
"""

import cv2
from PIL import Image


class CameraError(Exception):
    """Raised when the webcam can't be opened or stops sending frames."""


class Camera:
    def __init__(self, index: int = 0):
        self.capture = cv2.VideoCapture(index)
        if not self.capture.isOpened():
            raise CameraError(
                f"Couldn't open camera {index}. Check System Settings > "
                "Privacy & Security > Camera, and allow Terminal."
            )
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    def read(self, mirror: bool = True) -> Image.Image:
        """Grab one frame and return it as a Pillow image."""
        ok, frame = self.capture.read()
        if not ok:
            raise CameraError("The camera stopped sending frames.")
        if mirror:
            frame = cv2.flip(frame, 1)  # flip left-right, like a mirror
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # OpenCV stores colours as BGR
        return Image.fromarray(frame)

    def close(self) -> None:
        self.capture.release()
