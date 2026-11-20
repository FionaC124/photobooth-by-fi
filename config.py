"""Settings you can change without touching the rest of the code.

Keeping these in one place means "what the receipt says" is separate from
"how the receipt gets made".
"""

EVENT_NAME = "PHOTO BOOTH"
SUBTITLE = "Friday night hangout"
FOOTER_LINES = [
    "ITEM: 1 x good vibes",
    "SMILES ......... 100%",
    "TOTAL .......... $0.00",
    "",
    "thanks for coming!",
]

# 80mm printers are 576 dots wide; 58mm printers are 384.
PAPER_WIDTH_DOTS = 576

# Where the fake printer saves its "prints".
OUTPUT_FOLDER = "output"
