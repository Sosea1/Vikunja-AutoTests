from io import BytesIO
from pathlib import Path

import allure
from PIL import Image
from pixelmatch.core import pixelmatch


def compare(actual: bytes, baseline: Path):
    def attach(data, name):
        allure.attach(data, name=name, attachment_type=allure.attachment_type.PNG)

    if not baseline.exists():
        attach(actual, "actual")
        raise AssertionError(f"Missing baseline: {baseline}")

    expected = baseline.read_bytes()
    if actual == expected:
        return
    before = Image.open(BytesIO(expected)).convert("RGBA")
    after = Image.open(BytesIO(actual)).convert("RGBA")
    if before.size != after.size:
        attach(expected, "expected")
        attach(actual, "actual")
        raise AssertionError(f"Size changed: {before.size} -> {after.size}")

    pixels = bytearray(before.width * before.height * 4)
    count = pixelmatch(
        before.tobytes(), after.tobytes(), *before.size, pixels, threshold=0.1
    )
    if count:
        attach(expected, "expected")
        attach(actual, "actual")
        buffer = BytesIO()
        Image.frombytes("RGBA", before.size, bytes(pixels)).save(buffer, "PNG")
        attach(buffer.getvalue(), "diff")
        raise AssertionError(f"{baseline.name}: {count} changed pixels")
