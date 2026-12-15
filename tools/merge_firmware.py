"""Merge PlatformIO ESP32 build outputs into a single flash image for offset 0x0.

Layout for ESP32 Arduino framework:
    0x1000  bootloader.bin
    0x8000  partitions.bin
    0xE000  boot_app0.bin
    0x10000 firmware.bin (application)

Usage:
    python tools/merge_firmware.py <build_dir> <boot_app0.bin> <out.bin>
"""
import sys
from pathlib import Path

LAYOUT = (
    (0x1000, "bootloader.bin"),
    (0x8000, "partitions.bin"),
    (0xE000, None),  # boot_app0.bin passed as argument
    (0x10000, "firmware.bin"),
)


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    build_dir = Path(sys.argv[1])
    boot_app0 = Path(sys.argv[2])
    out = Path(sys.argv[3])

    image = bytearray(b"\xff" * 0x1000)
    for offset, name in LAYOUT:
        path = boot_app0 if name is None else build_dir / name
        data = path.read_bytes()
        if len(image) < offset:
            image.extend(b"\xff" * (offset - len(image)))
        image[offset:offset + len(data)] = data
    out.write_bytes(bytes(image))
    print("merged %s (%d bytes): %s" % (out, len(image), ", ".join(
        "%s@0x%x" % (name or "boot_app0.bin", off) for off, name in LAYOUT)))


if __name__ == "__main__":
    main()
