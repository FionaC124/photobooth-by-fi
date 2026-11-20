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

# 80mm printers are 576 dots wide; 58mm printers are 384.
PAPER_WIDTH_DOTS = 576

# Where the fake printer saves its "prints".
OUTPUT_FOLDER = "output"

# Photo shape (width / height). 1.0 = square.
# The webcam preview uses this too, so the screen matches the print.
PHOTO_RATIO = 1.0