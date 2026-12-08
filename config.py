"""Settings you can change without touching the rest of the code.

Keeping these in one place means "what the receipt says" is separate from
"how the receipt gets made".
"""

EVENT_NAME = "YOUR RECEIPT"
SUBTITLE = ":) thank you :) "
FOOTER_LINES = [
    "ITEM: 1 x good time",
    "SMILES ......... 100%",
    "TOTAL .......... $0.00",
    "",
    "come again soon!",
]

# How many dots fit across one printed line.
# Bixolon SRP-350III (180 dpi, 80mm paper) = 512. Many 203 dpi 80mm printers = 576; 58mm = 384.
PAPER_WIDTH_DOTS = 512

# "usb" prints on the real receipt printer; "file" only saves PNGs (no printer needed).
PRINTER = "usb"

# Where the fake printer saves its "prints".
OUTPUT_FOLDER = "output"

# Photo shape (width / height). 1.0 = square.
# The webcam preview uses this too, so the screen matches the print.
PHOTO_RATIO = 1.0

# How dark photos print. 1.0 = as-is; bigger = darker mid-tones (below 1.0 = lighter).
# Thermal paper prints a bit light, so a little extra helps faces show up.
PHOTO_DARKNESS = 1.5

# How hot the printer burns every dot (text too). 0 = printer default,
# -6 (lightest) .. +6 (darkest). Darker prints a little slower.
PRINT_DENSITY = 0

# How heavy the receipt text is (the photo isn't affected).
# 0 = regular, 1 = bold, 2 = extra bold.
TEXT_WEIGHT = 0
