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


def load_font(size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def text_block(lines: list[str], width: int, size: int) -> Image.Image:
    """Draw centred lines of text onto a white strip."""
    font = load_font(size)
    line_height = int(size * 1.4)
    block = Image.new("1", (width, line_height * len(lines) + 10), 1)  # 1 = white
    draw = ImageDraw.Draw(block)
    for i, line in enumerate(lines):
        draw.text((width // 2, 5 + i * line_height), line, font=font, fill=0, anchor="mt")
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


def build_receipt(photo: Image.Image, number: int) -> Image.Image:
    """The full receipt: header, photo, footer. `photo` must already be prepared."""
    width = config.PAPER_WIDTH_DOTS
    timestamp = datetime.now().strftime("%b %d %Y  %I:%M %p")
    header = text_block([f"* {config.EVENT_NAME} *"], width, size=40)
    details = text_block([config.SUBTITLE, timestamp], width, size=24)
    footer = text_block(config.FOOTER_LINES + [f"#{number:04d}"], width, size=24)
    return stack([header, details, divider(width), photo, divider(width), footer], width)
