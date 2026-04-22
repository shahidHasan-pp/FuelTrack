from datetime import UTC, datetime
from io import BytesIO

import exifread


class EXIFExtractionError(Exception):
    pass


def _to_float(number) -> float:
    if hasattr(number, "num") and hasattr(number, "den"):
        return float(number.num) / float(number.den)
    return float(number)


def dms_to_decimal(dms_values, ref: str) -> float:
    degrees = _to_float(dms_values[0])
    minutes = _to_float(dms_values[1])
    seconds = _to_float(dms_values[2])
    decimal = degrees + (minutes / 60.0) + (seconds / 3600.0)
    if ref in ("S", "W"):
        decimal *= -1
    return decimal


def extract_exif_data(image_bytes: bytes) -> dict:
    tags = exifread.process_file(BytesIO(image_bytes), details=False)

    lat_tag = tags.get("GPS GPSLatitude")
    lng_tag = tags.get("GPS GPSLongitude")
    lat_ref_tag = tags.get("GPS GPSLatitudeRef")
    lng_ref_tag = tags.get("GPS GPSLongitudeRef")
    dt_tag = tags.get("EXIF DateTimeOriginal") or tags.get("Image DateTime")

    if not lat_tag or not lng_tag or not lat_ref_tag or not lng_ref_tag:
        raise EXIFExtractionError("Missing GPS metadata. Use camera, not gallery.")

    lat = dms_to_decimal(lat_tag.values, str(lat_ref_tag.values))
    lng = dms_to_decimal(lng_tag.values, str(lng_ref_tag.values))

    exif_time = None
    if dt_tag:
        parsed = datetime.strptime(str(dt_tag.values), "%Y:%m:%d %H:%M:%S")
        exif_time = parsed.replace(tzinfo=UTC)

    return {
        "lat": lat,
        "lng": lng,
        "time": exif_time,
    }
