"""Printers. Every printer has the same method: print_receipt(image).

The rest of the app only ever calls that method, so it never needs to know
which printer it's talking to. FilePrinter is the fake one; UsbPrinter sends
the receipt to a real thermal printer (and still keeps a PNG copy).
"""

from pathlib import Path

from PIL import Image


class PrinterError(Exception):
    """Something went wrong talking to the real printer."""


class FilePrinter:
    """A fake printer that saves each receipt as a PNG instead of printing it."""

    def __init__(self, folder: str):
        self.folder = Path(folder)
        self.folder.mkdir(exist_ok=True)

    def print_receipt(self, receipt: Image.Image) -> Path:
        count = len(list(self.folder.glob("receipt_*.png"))) + 1
        path = self.folder / f"receipt_{count:04d}.png"
        receipt.save(path)
        print(f"Saved {path}")
        return path


class UsbPrinter(FilePrinter):
    """A real ESC/POS receipt printer plugged in by USB.

    It saves the PNG first (so the filmstrip still works), then prints it.
    The printer is found fresh for every print, so unplugging it and plugging
    it back in, or switching it off and on, just works.
    """

    PRINTER_CLASS = 7  # the USB code for "this is a printer"

    def __init__(
        self,
        folder: str,
        vendor_id: int | None = None,
        product_id: int | None = None,
        density: int = 0,
    ):
        super().__init__(folder)
        self.vendor_id = vendor_id
        self.product_id = product_id
        self.density = density

    def print_receipt(self, receipt: Image.Image) -> Path:
        path = super().print_receipt(receipt)
        self.send(self.escpos_bytes(receipt))
        return path

    def escpos_bytes(self, receipt: Image.Image) -> bytes:
        """Translate the image into the commands the printer understands."""
        from escpos.printer import Dummy

        commands = Dummy()  # records commands instead of sending them
        commands.hw("INIT")
        # GS ( K, function 49: print density. -6 (lightest) .. +6 (darkest), 0 = default.
        # Sent every time, so the printer never keeps a leftover setting.
        commands._raw(b"\x1d\x28\x4b\x02\x00\x31" + bytes([self.density % 256]))
        commands.image(receipt, impl="bitImageRaster")
        commands.cut()  # feeds the paper past the blade, then cuts
        return commands.output

    def find_device(self):
        import libusb_package
        import usb.core

        def is_printer(device) -> bool:
            if self.vendor_id is not None and device.idVendor != self.vendor_id:
                return False
            if self.product_id is not None and device.idProduct != self.product_id:
                return False
            return any(
                interface.bInterfaceClass == self.PRINTER_CLASS
                for config in device
                for interface in config
            )

        backend = libusb_package.get_libusb1_backend()
        device = usb.core.find(custom_match=is_printer, backend=backend)
        if device is None:
            raise PrinterError("Printer not found. Is it switched on and plugged in?")
        return device

    def send(self, data: bytes) -> None:
        import usb.core
        import usb.util

        device = self.find_device()
        try:
            interface = next(
                i for i in device.get_active_configuration()
                if i.bInterfaceClass == self.PRINTER_CLASS
            )
            out = usb.util.find_descriptor(
                interface,
                custom_match=lambda e: usb.util.endpoint_direction(e.bEndpointAddress)
                == usb.util.ENDPOINT_OUT,
            )
            usb.util.claim_interface(device, interface)
            try:
                # The printer only takes data as fast as it prints, so a long
                # receipt can take a while. Give up only if it's truly stuck.
                out.write(data, timeout=60_000)
            finally:
                usb.util.release_interface(device, interface)
        except usb.core.USBTimeoutError as error:
            raise PrinterError("Printer stopped responding. Check paper and lid.") from error
        except usb.core.USBError as error:
            raise PrinterError(f"Printer problem: {error}. Check paper and lid.") from error
        finally:
            usb.util.dispose_resources(device)


def make_printer():
    """Pick the printer named in config.py."""
    import config

    if getattr(config, "PRINTER", "file") == "usb":
        return UsbPrinter(config.OUTPUT_FOLDER, density=getattr(config, "PRINT_DENSITY", 0))
    return FilePrinter(config.OUTPUT_FOLDER)
