"""Frame metadata, read from PNG headers without a pixel decoder. Pure."""
from __future__ import annotations

from typing import Tuple
from .errors import Refused


def png_size(data: bytes) -> Tuple[int, int]:
    if len(data) < 33 or data[:8] != b'\x89PNG\r\n\x1a\n' or data[8:16] != b'\0\0\0\rIHDR':
        raise Refused('frame needs a PNG IHDR header')
    width, height = int.from_bytes(data[16:20], 'big'), int.from_bytes(data[20:24], 'big')
    if not width or not height:
        raise Refused('frame dimensions must be positive')
    return width, height
