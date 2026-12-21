#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Of course. Right on the last pin.

The sheet is still in his hand, the final clothespin is not
even closed yet, and one smug little cloud has already dropped
three fat splashes across the white laundry. Everything else
is sunshine. He knows. The cloud knows he knows.

This entry ships that single frame as picture.jpg. Before
handing it to the judge as entry.png, the program checks the
bundled file with nothing beyond the standard library: it
must be a complete JPEG, exactly 1024 by 1024, and no larger
than one mebibyte.
"""

import os
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURE = os.path.join(HERE, "picture.jpg")
SIDE = 1024
LIMIT = 1024 * 1024

# Start-of-frame markers carry the picture dimensions. The
# Huffman-table (C4), JPGn (C8) and arithmetic-conditioning
# (CC) markers sit in the same numeric range but are not
# frame headers, so they stay out of this set.
FRAME_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_dimensions(data):
    """Walk the marker segments until a frame header turns up."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("picture.jpg does not start like a JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"expected a marker at byte {pos}")
        # Padding bytes before a marker are all 0xFF; skip them.
        while pos + 1 < len(data) and data[pos + 1] == 0xFF:
            pos += 1
        marker = data[pos + 1]
        if marker in FRAME_MARKERS:
            height, width = struct.unpack(
                ">HH", data[pos + 5:pos + 9])
            return width, height
        if marker == 0xD9:  # end of image, no frame found
            break
        segment = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + segment
    raise ValueError("no frame header found; file looks truncated")


def checked_picture():
    """Read the bundled frame and refuse anything off-spec."""
    with open(PICTURE, "rb") as fh:
        data = fh.read()
    if len(data) > LIMIT:
        raise ValueError(
            f"picture is {len(data)} bytes, cap is {LIMIT}")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("picture.jpg is missing its end marker")
    width, height = jpeg_dimensions(data)
    if (width, height) != (SIDE, SIDE):
        raise ValueError(
            f"picture is {width}x{height}, need {SIDE}x{SIDE}")
    return data


def output_folder():
    for name in ("MAKEFUN_OUTPUT_DIR", "OUTPUT_DIR"):
        value = os.environ.get(name)
        if value:
            return value
    return "/output"


def main():
    data = checked_picture()
    folder = output_folder()
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "entry.png")
    with open(target, "wb") as fh:
        fh.write(data)
    print(f"wrote {target}: {SIDE}x{SIDE}, {len(data)} bytes; "
          "the cloud waited for the last pin")


if __name__ == "__main__":
    main()
