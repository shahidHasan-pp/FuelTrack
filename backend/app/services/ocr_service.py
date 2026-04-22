import re
from pathlib import Path

import pytesseract
from PIL import Image


def extract_liters_from_text(raw_text: str) -> float | None:
    # Find values around litre tokens (L, litre, liters)
    pattern = r"(\d+(?:\.\d+)?)\s*(?:l|litre|liter|liters)\b"
    match = re.search(pattern, raw_text, flags=re.IGNORECASE)
    if not match:
        return None
    return float(match.group(1))


def read_receipt_ocr(path: Path) -> tuple[str, float | None]:
    text = pytesseract.image_to_string(Image.open(path))
    liters = extract_liters_from_text(text)
    return text, liters
