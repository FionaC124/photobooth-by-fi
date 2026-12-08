"""Receipt layout: stack the header, photo, and footer into one tall image."""

from datetime import datetime

from PIL import Image, ImageDraw, ImageFont

import config

# Fonts to try, in order. The first one that exists on this computer wins.
FONT_CANDIDATES = [
    "/System/Library/Fonts/Menlo.ttc",  # macOS
    "/System/Library/Fonts/Courier.ttc",  # macOS fallback
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",  # Linux
]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        try:
            # .ttc files hold several styles; style 1 is Bold in Menlo and Courier.
            index = 1 if bold and path.endswith(".ttc") else 0
            return ImageFont.truetype(path, size, index=index)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def text_block(
    lines: list[str], width: int, size: int, weight: int | None = None
) -> Image.Image:
    """Draw centred lines of text onto a white strip.

    weight: 0 = regular, 1 = bold, 2 = bold with an extra outline (heaviest).
    """
    if weight is None:
        weight = getattr(config, "TEXT_WEIGHT", 0)
    font = load_font(size, bold=weight >= 1)
    stroke = 1 if weight >= 2 else 0
    line_height = int(size * 1.4)
    block = Image.new("1", (width, line_height * len(lines) + 10), 1)  # 1 = white
    draw = ImageDraw.Draw(block)
    for i, line in enumerate(lines):
        draw.text(
            (width // 2, 5 + i * line_height), line, font=font, fill=0, anchor="mt",
            stroke_width=stroke, stroke_fill=0,
        )
    return block


def divider(width: int) -> Image.Image:
    """A dashed line, like the ones on real receipts."""
    strip = Image.new("1", (width, 24), 1)
    draw = ImageDraw.Draw(strip)
    for x in range(0, width, 16):
        draw.line((x, 12, x + 8, 12), fill=0, width=2)
    return strip


def stack(parts: list[Image.Image], width: int) -> Image.Image:
    """Glue images together top to bottom."""
    total_height = sum(part.height for part in parts)
    receipt = Image.new("1", (width, total_height), 1)
    y = 0
    for part in parts:
        receipt.paste(part, (0, y))
        y += part.height
    return receipt


def crop_photo(receipt: Image.Image) -> Image.Image:
    """Cut out just the photo, which always sits between the two dashed lines."""
    width = receipt.width
    strip = divider(width).convert("L")
    dash = strip.crop((0, 12, width, 13)).tobytes()

    def matching_rows(image: Image.Image) -> list[int]:
        pixels = image.tobytes()
        return [y for y in range(image.height) if pixels[y * width : (y + 1) * width] == dash]

    dash_rows = matching_rows(strip)  # which rows of a divider are the dashes
    rows = matching_rows(receipt.convert("L"))  # where dashes appear in this receipt
    if not rows:
        return receipt
    top = rows[0] - dash_rows[0] + strip.height  # just below the first divider
    bottom = rows[-1] - dash_rows[-1]  # just above the last divider
    return receipt.crop((0, top, width, bottom)) if top < bottom else receipt


def build_receipt(photo: Image.Image, number: int) -> Image.Image:
    """The full receipt: header, photo, footer. `photo` must already be prepared."""
    width = config.PAPER_WIDTH_DOTS
    timestamp = datetime.now().strftime("%b %d %Y  %I:%M %p")
    header = text_block([f"* {config.EVENT_NAME} *"], width, size=40)
    details = text_block([config.SUBTITLE, timestamp], width, size=24, weight=1)  # bold: thin lines fade
    footer = text_block(config.FOOTER_LINES + [f"#{number:04d}"], width, size=24)
    return stack([header, details, divider(width), photo, divider(width), footer], width)
