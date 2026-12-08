# photobooth by fi

A photo booth that prints your picture on a receipt.

Take a photo with the webcam (or pick one from disk), and it gets laid out as a
receipt with a header, timestamp and footer, then sent to a USB thermal receipt
printer, or saved as a PNG in `output/` if no printer is set up.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Ways to run it

| Double-click | Or run | What it does |
| --- | --- | --- |
| `Start Web Booth.command` | `python app.py` | Booth in the browser at http://localhost:5001 |
| `Start Camera Booth.command` | `python booth.py` | Camera window: SPACE takes a photo, Q quits |
| `Print a Photo.command` | `python main.py photo.jpg` | Turn an existing photo into a receipt |

## Customizing

Edit `config.py` to change the receipt text, photo shape, printer and print darkness.
