"""Photo pipeline: turn any photo into something a thermal printer can print.

Every function here is "pure": an image goes in, a new image comes out,
nothing else changes. That makes each step easy to test on its own.
"""

from PIL import Image, ImageEnhance, ImageFilter, ImageOps


def crop_to_ratio(photo: Image.Image, ratio: float = 4 / 3) -> Image.Image:
    """Crop the centre of the photo to a width:height ratio (4:3 by default)."""
    width, height = photo.size
    if width / height > ratio:  # too wide: trim the sides
        new_width = int(height * ratio)
        left = (width - new_width) // 2
        return photo.crop((left, 0, left + new_width, height))
    new_height = int(width / ratio)  # too tall: trim top and bottom
    top = (height - new_height) // 2
    return photo.crop((0, top, width, top + new_height))


def to_grayscale(photo: Image.Image) -> Image.Image:
    """The printer only knows black, so colour has to go first."""
    return ImageOps.grayscale(photo)


def boost_contrast(photo: Image.Image) -> Image.Image:
    """Stretch darks and lights apart so faces don't melt into the background."""
    photo = ImageOps.autocontrast(photo, cutoff=2)
    photo = ImageEnhance.Contrast(photo).enhance(1.2)
    return photo.filter(ImageFilter.UnsharpMask(radius=2, percent=120, threshold=2))


def darken(photo: Image.Image, amount: float = 1.0) -> Image.Image:
    """Push mid-grays darker. Thermal paper prints light, so photos need extra ink.

    1.0 = no change; bigger = darker. Pure black and pure white stay put.
    """
    if amount == 1.0:
        return photo
    return photo.point(lambda v: round(255 * (v / 255) ** amount))


def resize_to_width(photo: Image.Image, width: int) -> Image.Image:
    """Shrink to exactly the printer's width in dots."""
    height = int(photo.height * width / photo.width)
    return photo.resize((width, height), Image.LANCZOS)


def dither(photo: Image.Image) -> Image.Image:
    """Turn shades of gray into patterns of pure black and white dots."""
    return photo.convert("1")  # Pillow uses Floyd-Steinberg dithering here


def prepare_photo(
    photo: Image.Image, width: int, ratio: float = 4 / 3, darkness: float = 1.0
) -> Image.Image:
    """Run every step in order. This is the whole pipeline in one place."""
    photo = crop_to_ratio(photo, ratio)
    photo = to_grayscale(photo)
    photo = boost_contrast(photo)
    photo = darken(photo, darkness)
    photo = resize_to_width(photo, width)
    return dither(photo)
