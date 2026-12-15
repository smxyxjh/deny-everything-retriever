"""Deny Everything: The Golden Retriever Sofa Cushion Contest entry.

The joke: a golden retriever sits dead-center in the exploded sofa cushion,
surrounded by stuffing, wearing the most innocent "wasn't me" expression
imaginable -- denying everything despite being caught at the scene.

This script copies the bundled entry.jpg to /output/entry.png for judging.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def find_entry() -> str:
    # Prefer the image bundled next to this script; fall back to the
    # current working directory in case the runner flattens the layout.
    for candidate in (os.path.join(HERE, "entry.jpg"), os.path.join(os.getcwd(), "entry.jpg")):
        if os.path.isfile(candidate):
            return candidate
    raise FileNotFoundError("entry.jpg not found next to main.py or in cwd")


def jpeg_dimensions(path: str) -> tuple[int, int]:
    """Validate JPEG magic bytes and return (width, height) from a SOF segment.

    Pure-stdlib parsing so the entry has no Pillow dependency at judging time.
    """
    with open(path, "rb") as fh:
        data = fh.read()
    assert data[:3] == b"\xff\xd8\xff", "entry.jpg is not a JPEG (bad magic bytes)"
    i = 2
    sof_markers = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                   0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in sof_markers:
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg_len = int.from_bytes(data[i + 2:i + 4], "big")
        assert seg_len >= 2, f"corrupt JPEG segment at offset {i}"
        i += 2 + seg_len
    raise ValueError("no JPEG SOF segment found; image may be truncated")


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    src = find_entry()
    size = os.path.getsize(src)
    assert size > 0, "entry.jpg is empty"
    assert size <= 1024 * 1024, f"entry.jpg too large: {size} bytes"
    width, height = jpeg_dimensions(src)
    assert 256 <= width <= 4096, f"entry.jpg width out of range: {width}px"
    assert 256 <= height <= 4096, f"entry.jpg height out of range: {height}px"
    dst = "/output/entry.png"
    shutil.copyfile(src, dst)
    out_size = os.path.getsize(dst)
    assert out_size == size, f"copy size mismatch: {size} -> {out_size} bytes"
    print(f"copied {src} ({size} bytes, {width}x{height} JPEG) -> {dst}")


if __name__ == "__main__":
    main()
