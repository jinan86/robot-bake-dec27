#!/usr/bin/env python3
"""Write the entry image: a tiny flour-dusted kitchen robot proudly
hoisting its hilariously lopsided first sourdough loaf.

The image (entry.jpg, 1024x1024 JPEG) sits beside this program; running
the program copies its bytes unchanged to /output/entry.png, so every
run writes exactly the same whole image. No network, no dependencies.
"""

import pathlib
import shutil

HERE = pathlib.Path(__file__).resolve().parent
SOURCE = HERE / "entry.jpg"
TARGET = pathlib.Path("/output/entry.png")


def validate(data: bytes) -> None:
    """Refuse anything that is not a whole 1024x1024 JPEG under 1 MiB."""
    if not 0 < len(data) <= 1_048_576:
        raise ValueError(f"image is {len(data)} bytes, over the 1 MiB cap")
    if data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise ValueError("image is not a whole JPEG (missing SOI/EOI)")
    # Walk the JPEG markers to the start-of-frame segment, which carries
    # the pixel dimensions, and check them before anything is written.
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG marker stream")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            if (width, height) != (1024, 1024):
                raise ValueError(f"image is {width}x{height}, not 1024x1024")
            return
        length = int.from_bytes(data[i + 2 : i + 4], "big")
        i += 2 + length
    raise ValueError("no JPEG start-of-frame segment found")


def main() -> None:
    data = SOURCE.read_bytes()
    validate(data)
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)


if __name__ == "__main__":
    main()
