from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS, IFD


def _decode_value(value):
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace").strip("\x00")
    return str(value)


def extract_image_metadata(image_file):
    with Image.open(image_file) as img:
        metadata = {
            "Filename": getattr(image_file, "name", "Unknown"),
            "File Size (Bytes)": getattr(image_file, "size", "Unknown"),
            "Format": img.format,
            "Mode": img.mode,
            "Width": img.width,
            "Height": img.height,
        }

        exif = img.getexif()
        if not exif:
            return metadata

        # Standard top-level EXIF tags (Make, Model, DateTime, etc.)
        for tag_id, value in exif.items():
            tag_name = TAGS.get(tag_id, f"Tag_{tag_id}")
            if tag_name in ("ExifOffset", "GPSInfo"):
                continue
            metadata[str(tag_name)] = _decode_value(value)

        # Nested Camera Settings (ISO, ExposureTime, FNumber, LensModel, etc.)
        exif_ifd = exif.get_ifd(IFD.Exif)
        for tag_id, value in exif_ifd.items():
            tag_name = TAGS.get(tag_id, f"ExifTag_{tag_id}")
            metadata[str(tag_name)] = _decode_value(value)

        # Nested GPS Information
        gps_ifd = exif.get_ifd(IFD.GPSInfo)
        if gps_ifd:
            gps_data = {}
            for gps_tag_id, value in gps_ifd.items():
                gps_tag = GPSTAGS.get(gps_tag_id, f"GPSTag_{gps_tag_id}")
                gps_data[str(gps_tag)] = _decode_value(value)
            metadata["GPSInfo"] = gps_data

    return metadata
